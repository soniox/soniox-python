"""
The peer connection's own pieces, where no second peer is needed.

The SDP exchange and the ICE path want a real server, so what is pinned here
is the audio the outgoing track produces, the refusal of an offer, and what
the connection promises before it is open. Skipped without the `webrtc` extra.
"""

from __future__ import annotations

import asyncio
import json

import httpx
import pytest
import respx

from soniox.errors import SonioxRealtimeError, SonioxValidationError

pytest.importorskip("aiortc", reason="the webrtc extra is not installed")

from aiortc import RTCDataChannel, RTCPeerConnection, RTCSessionDescription  # noqa: E402
from aiortc.mediastreams import MediaStreamTrack  # noqa: E402
from aiortc.rtcconfiguration import RTCIceTransportPolicy  # noqa: E402
from av import AudioFrame  # noqa: E402

from soniox.realtime._constants import (  # noqa: E402
    WEBRTC_DATA_CHANNEL_LABEL,
    WEBRTC_INPUT_SAMPLE_RATE,
)
from soniox.realtime._transport import webrtc  # noqa: E402
from soniox.realtime._transport.webrtc import (  # noqa: E402
    SAMPLES_PER_FRAME,
    AsyncWebRTCConnection,
    _MicrophoneTrack,
    frame_bytes,
)


def test_the_channel_label_and_rate_are_the_ones_the_server_fixed() -> None:
    assert WEBRTC_DATA_CHANNEL_LABEL == "interactions"
    assert WEBRTC_INPUT_SAMPLE_RATE == 16000
    assert SAMPLES_PER_FRAME == 320  # 20 ms, the frame Opus takes


async def test_the_track_cuts_the_audio_into_frames_of_one_size() -> None:
    track = _MicrophoneTrack()
    track.push(b"\x00\x00" * (SAMPLES_PER_FRAME * 2 + 100))  # two frames and a remainder

    first = await track.recv()
    second = await track.recv()

    assert first.samples == second.samples == SAMPLES_PER_FRAME
    assert first.sample_rate == WEBRTC_INPUT_SAMPLE_RATE
    assert first.pts == 0
    assert second.pts == SAMPLES_PER_FRAME  # the timestamps follow the audio


def test_the_track_refuses_a_chunk_cut_between_two_bytes_of_one_sample() -> None:
    track = _MicrophoneTrack()

    with pytest.raises(SonioxValidationError, match="even number of bytes"):
        track.push(b"\x00\x00\x00")


async def test_a_connection_with_no_agent_track_says_which_of_the_two_it_is() -> None:
    connection = AsyncWebRTCConnection("https://example.invalid/offer", "k", None)

    with pytest.raises(SonioxRealtimeError, match="not open"):
        _ = connection.agent_audio

    connection._pc = RTCPeerConnection()  # pyright: ignore[reportPrivateUsage]
    try:
        with pytest.raises(SonioxRealtimeError, match="no audio track"):
            _ = connection.agent_audio
    finally:
        await connection._pc.close()  # pyright: ignore[reportPrivateUsage]


async def test_the_track_waits_for_audio_rather_than_inventing_silence() -> None:
    track = _MicrophoneTrack()
    track.push(b"\x00\x00" * 10)  # less than a frame

    with pytest.raises(TimeoutError):
        await __import__("asyncio").wait_for(track.recv(), 0.05)


async def test_a_connection_that_was_never_opened_sends_nothing() -> None:
    connection = AsyncWebRTCConnection("https://rt.example/offer", "tmp", None)

    assert not connection.is_open
    with pytest.raises(SonioxRealtimeError, match="not open"):
        await connection.send_json({"type": "stop"})
    with pytest.raises(SonioxRealtimeError, match="not open"):
        await connection.send_audio(b"\x00")
    with pytest.raises(SonioxRealtimeError, match="not open"):
        connection.agent_audio


@respx.mock
async def test_a_refused_offer_reads_as_a_realtime_error() -> None:
    route = respx.post("https://rt.example/offer").mock(
        return_value=httpx.Response(503, json={"error_type": "service_unavailable"})
    )
    connection = AsyncWebRTCConnection("https://rt.example/offer", "tmp", None)

    with pytest.raises(SonioxRealtimeError, match="refused the SDP offer: HTTP 503"):
        await connection.open(5.0)

    request = route.calls.last.request
    assert request.headers["authorization"] == "Bearer tmp"
    assert request.headers["content-type"] == "application/sdp"
    assert b"v=0" in request.content  # the gathered offer, not a JSON body
    await connection.close()


class _AllCandidates:
    """Relay only, except in these tests: the loopback has no TURN server."""

    RELAY = RTCIceTransportPolicy.ALL


async def _answer_as_the_server(
    server: RTCPeerConnection, request: httpx.Request
) -> httpx.Response:
    """Answer an SDP offer the way the server does: 201, the answer, and a session URL."""
    await server.setRemoteDescription(
        RTCSessionDescription(sdp=request.content.decode(), type="offer")
    )
    await server.setLocalDescription(await server.createAnswer())
    return httpx.Response(
        201,
        text=server.localDescription.sdp,
        headers={"Content-Type": "application/sdp", "Location": "/v1/webrtc/sessions/s-1"},
    )


@pytest.mark.live_webrtc
@pytest.mark.timeout(30)
@respx.mock
async def test_the_connection_runs_against_a_second_peer(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(webrtc, "RTCIceTransportPolicy", _AllCandidates)
    server = RTCPeerConnection()
    from_the_client: asyncio.Queue[str] = asyncio.Queue()
    heard: asyncio.Queue[AudioFrame] = asyncio.Queue()

    @server.on("datachannel")
    def _on_channel(channel: RTCDataChannel) -> None:
        assert channel.label == "interactions"

        @channel.on("message")
        def _on_message(message: str) -> None:
            from_the_client.put_nowait(message)

        channel.send(json.dumps({"type": "interaction_ready", "interaction_id": "i-1"}))

    @server.on("track")
    def _on_track(track: MediaStreamTrack) -> None:
        async def pull() -> None:
            heard.put_nowait(await track.recv())

        asyncio.ensure_future(pull())

    respx.post("https://rt.example/offer").mock(
        side_effect=lambda request: _answer_as_the_server(server, request)
    )
    connection = AsyncWebRTCConnection("https://rt.example/offer", "tmp", None)

    try:
        await asyncio.wait_for(connection.open(15.0), 20.0)

        assert connection.is_open

        ready = await asyncio.wait_for(connection.recv(10.0), 15.0)
        assert ready is not None
        assert json.loads(ready)["type"] == "interaction_ready"

        await connection.send_json({"type": "user_text", "text": "hello"})
        echoed = await asyncio.wait_for(from_the_client.get(), 10.0)
        assert json.loads(echoed) == {"type": "user_text", "text": "hello"}

        # 16 kHz mono in, Opus on the wire, 48 kHz at the far end.
        for _ in range(60):
            await connection.send_audio(b"\x00\x01" * 320)
        frame = await asyncio.wait_for(heard.get(), 20.0)
        assert frame.sample_rate == 48000
        assert frame.samples > 0
    finally:
        await connection.close()
        await server.close()

    assert not connection.is_open
    await connection.close()  # closing twice is allowed


@respx.mock
async def test_a_refused_offer_leaves_no_peer_connection_running(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The peer connection exists before the offer goes out, and the docs tell
    # the client to send the offer again on a 503. Each attempt would otherwise
    # leave a peer connection, its TURN allocation and its ICE tasks behind.
    respx.post("https://rt.example/offer").mock(
        return_value=httpx.Response(503, json={"error_type": "service_unavailable"})
    )
    built: list[RTCPeerConnection] = []

    def record(*args: object, **kwargs: object) -> RTCPeerConnection:
        pc = RTCPeerConnection(*args, **kwargs)  # pyright: ignore[reportArgumentType]
        built.append(pc)
        return pc

    monkeypatch.setattr(webrtc, "RTCPeerConnection", record)
    connection = AsyncWebRTCConnection("https://rt.example/offer", "tmp", None)

    with pytest.raises(SonioxRealtimeError):
        await connection.open(5.0)

    assert not connection.is_open
    assert [pc.connectionState for pc in built] == ["closed"]


async def test_reading_after_the_channel_closed_answers_the_same_way_twice() -> None:
    # The end is one sentinel in a queue, so a second read must not wait on a
    # queue nothing will fill. A session reads again after the end: close()
    # runs while the caller's loop is still draining.
    connection = AsyncWebRTCConnection("https://rt.example/offer", "tmp", None)
    connection._pc = RTCPeerConnection()
    connection._frames.put_nowait(None)

    assert await connection.recv(None) is None
    assert await asyncio.wait_for(connection.recv(None), timeout=1.0) is None

    await connection.close()


async def test_a_failed_connection_raises_every_time_it_is_read() -> None:
    connection = AsyncWebRTCConnection("https://rt.example/offer", "tmp", None)
    connection._pc = RTCPeerConnection()
    connection._failed = "The peer connection failed"
    connection._frames.put_nowait(None)

    for _attempt in range(2):
        with pytest.raises(SonioxRealtimeError, match="The peer connection failed"):
            await asyncio.wait_for(connection.recv(None), timeout=1.0)

    await connection.close()


def test_the_frames_bytes_leave_the_planes_padding_behind() -> None:
    # A frame built here carries no padding, so the slice would pass whatever
    # frame_bytes did. A decoded frame's plane is longer: measured on dev,
    # 23,040 bytes of plane for 3,840 bytes of samples. This stands in for
    # that frame, so the test fails if the padding ever goes out.
    class PaddedPlane:
        def __init__(self, length: int) -> None:
            self._bytes = bytes(range(256)) * (length // 256)

        def __bytes__(self) -> bytes:
            return self._bytes

    class DecodedFrame:
        samples = 960
        layout = AudioFrame(format="s16", layout="stereo", samples=1).layout
        planes = (PaddedPlane(23040),)

    audio = frame_bytes(DecodedFrame())  # pyright: ignore[reportArgumentType]

    assert len(audio) == 960 * 2 * 2
    assert audio == bytes(bytes(DecodedFrame.planes[0])[:3840])
