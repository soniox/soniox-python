"""
The WebRTC interaction session, over a connection that carries no real peer.

The session is the same protocol as the WebSocket one with the playback half
removed, so these tests pin what it sends, what it refuses, and that the
transport's own messages - `playback_position`, `ice_restart` - arrive as
messages like any other.
"""

from __future__ import annotations

import asyncio
import json
import signal
import threading

import pytest

from soniox.errors import SonioxRealtimeError, SonioxValidationError
pytest.importorskip("aiortc", reason="the webrtc extra is not installed")

from aiortc.mediastreams import MediaStreamError  # noqa: E402
from av import AudioFrame  # noqa: E402

from soniox.client import AsyncSonioxClient, SonioxClient  # noqa: E402
from soniox.realtime.async_interactions import AsyncRealtimeInteractionWebRTCSession
from soniox.realtime.interactions import (
    AGENT_AUDIO_FRAMES_HELD,
    RealtimeInteractionWebRTCSession,
)
from soniox.types.interactions import IceServer

_READY = {
    "type": "interaction_ready",
    "interaction_id": "i-1",
    "input_format": "pcm_s16le",
    "input_sample_rate": 16000,
    "input_num_channels": 1,
    "output_format": "pcm_s16le",
    "output_sample_rate": 48000,
}


class FakeTrack:
    """One frame of the agent's speech, then the end of the track."""

    def __init__(self) -> None:
        self.frames = 1

    async def recv(self) -> AudioFrame:
        if self.frames == 0:
            raise MediaStreamError
        self.frames -= 1
        frame = AudioFrame(format="s16", layout="stereo", samples=960)
        frame.sample_rate = 48000
        return frame


class FakeWebRTCConnection:
    """A peer connection's promises, with a scripted data channel."""

    def __init__(self, *messages: dict) -> None:
        self._frames: list[bytes | None] = [json.dumps(m).encode() for m in messages]
        self._frames.append(None)
        self.sent: list[object] = []
        self.audio: list[bytes] = []
        self.opened = False
        self.closed = False
        self.agent_audio = FakeTrack()

    @property
    def is_open(self) -> bool:
        return self.opened and not self.closed

    @property
    def url(self) -> str:
        return "https://example.invalid/offer"

    async def open(self, timeout_sec: float) -> None:
        self.opened = True

    async def send_json(self, message: dict[str, object]) -> None:
        self.sent.append(message)

    async def send_audio(self, chunk: bytes) -> None:
        self.audio.append(chunk)

    async def recv(self, timeout_sec: float | None) -> bytes | None:
        return self._frames.pop(0) if self._frames else None

    async def close(self) -> None:
        self.closed = True


def _tool_call(call_id: str, name: str = "find_slots") -> dict:
    return {"type": "tool_call", "call_id": call_id, "name": name, "arguments": "{}"}


def _session(*messages: dict) -> tuple[AsyncRealtimeInteractionWebRTCSession, FakeWebRTCConnection]:
    connection = FakeWebRTCConnection(_READY, *messages)
    session = AsyncRealtimeInteractionWebRTCSession(connection=connection)
    return session, connection


async def test_the_session_reads_the_formats_the_server_fixed() -> None:
    session, connection = _session()

    async with session:
        assert session.interaction_id == "i-1"
        assert session.input_sample_rate == 16000  # the server fixes these two
        assert session.output_sample_rate == 48000
        assert session.agent_audio is connection.agent_audio

    assert connection.sent == [{"type": "stop"}]
    assert connection.closed


async def test_the_sends_carry_the_same_shapes_as_the_websocket_session() -> None:
    session, connection = _session(_tool_call("c-1"))

    async with session:
        _ = await session.receive_message()  # the call the result below answers
        await session.send_audio(b"\x00\x01")
        await session.send_user_text("hello")
        await session.send_event("tapped Thu 3:30", source="user")
        await session.send_state("page", None)
        await session.send_tool_result("c-1", result="sunny")
        await session.stop_agent_output()

    assert connection.audio == [b"\x00\x01"]  # audio goes on the track, not the channel
    assert connection.sent[:5] == [
        {"type": "user_text", "text": "hello"},
        {
            "type": "event",
            "content": "tapped Thu 3:30",
            "source": "user",
            "allow_interrupting_user": False,
        },
        {"type": "state", "name": "page", "content": None},
        {"type": "tool_result", "call_id": "c-1", "result": "sunny"},
        {"type": "stop_agent_output"},
    ]


async def test_this_transport_takes_no_position_reports() -> None:
    session, _ = _session()

    # The server plays the audio and reports the position itself.
    assert not hasattr(session, "report_position")
    assert not hasattr(session, "playback_remaining_s")


async def test_the_servers_playback_reports_arrive_as_messages() -> None:
    session, _ = _session(
        {"type": "playback_position", "output_index": 4, "played_s": 1.75, "done": False},
        {"type": "ice_restart", "reason": "the server lost the path"},
        {"type": "interaction_ended", "reason": "client_stop", "message": None},
    )

    async with session:
        types = [message.type async for message in session.receive_messages()]

    assert types == ["playback_position", "ice_restart", "interaction_ended"]
    assert session.last_message is not None
    assert session.last_message.type == "interaction_ended"


async def test_a_server_error_raises() -> None:
    session, _ = _session(
        {
            "type": "error",
            "error_code": 403,
            "error_type": "invalid_request",
            "error_message": "This interaction uses the WebSocket transport.",
            "more_info": "https://soniox.com/docs/omnio/webrtc",
        }
    )

    async with session:
        with pytest.raises(SonioxRealtimeError, match="WebSocket transport"):
            async for _message in session.receive_messages():
                pass


async def test_a_tool_result_carries_either_an_output_or_an_error() -> None:
    session, _ = _session()

    async with session:
        with pytest.raises(SonioxValidationError):
            await session.send_tool_result("c-1", result="a", error="b")
        with pytest.raises(SonioxValidationError):
            await session.send_tool_result("c-2")


async def test_a_first_message_that_is_not_ready_fails_the_connection() -> None:
    connection = FakeWebRTCConnection({"type": "user_input", "text": "too early", "typed": False})
    session = AsyncRealtimeInteractionWebRTCSession(connection=connection)

    with pytest.raises(SonioxRealtimeError, match="did not start"):
        async with session:
            pass

    assert connection.closed  # and the peer connection does not stay open


async def test_sending_before_the_connection_opens_fails() -> None:
    connection = FakeWebRTCConnection(_READY)
    session = AsyncRealtimeInteractionWebRTCSession(connection=connection)

    with pytest.raises(SonioxRealtimeError, match="not connected"):
        await session.send_user_text("too early")


async def test_a_data_channel_that_dies_mid_interaction_raises() -> None:
    session, _ = _session()  # the script ends without interaction_ended

    async with session:
        with pytest.raises(SonioxRealtimeError, match="closed before the interaction ended"):
            async for _message in session.receive_messages():
                pass
        assert await session.receive_message() is None  # and it does not raise twice


def test_the_sync_session_runs_the_whole_interaction_and_leaves_no_thread_behind(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    connection = FakeWebRTCConnection(_READY)
    monkeypatch.setattr(
        "soniox.realtime._transport.webrtc.AsyncWebRTCConnection",
        lambda *_args: connection,
    )
    threads_before = threading.active_count()

    with RealtimeInteractionWebRTCSession(
        webrtc_url="https://example.invalid/offer",
        temp_api_key="k",
        ice_servers=None,
        connect_timeout_sec=5.0,
    ) as session:
        assert threading.active_count() > threads_before
        assert session.interaction_id == "i-1"
        session.send_user_text("hi")
        session.send_audio(b"\x00" * 640)
        # The loop drains the track, so the bytes arrive without the plane's
        # padding: 960 samples, two channels, two bytes each. The track ends
        # after its one frame, which is what ends the iterator.
        assert [len(chunk) for chunk in session.receive_audio_chunks()] == [960 * 2 * 2]
        assert session.output_sample_rate == 48000

    assert {"type": "user_text", "text": "hi"} in connection.sent
    assert connection.audio == [b"\x00" * 640]
    assert connection.closed
    assert threading.active_count() == threads_before
    # The end reason is read after the block, so these answer past the close.
    assert session.interaction_id == "i-1"
    assert session.last_message is not None
    # The same words the async half gives for a send after the end.
    with pytest.raises(SonioxRealtimeError, match="The interaction has ended"):
        session.send_user_text("too late")


async def test_the_sync_session_refuses_to_open_inside_an_event_loop() -> None:
    # Its calls block the thread, and here that thread runs this loop.
    session = RealtimeInteractionWebRTCSession(
        webrtc_url="https://example.invalid/offer",
        temp_api_key="k",
        ice_servers=None,
        connect_timeout_sec=5.0,
    )

    with pytest.raises(SonioxValidationError, match="AsyncSonioxClient"):
        _ = session.enter()


def test_the_sync_session_drops_the_oldest_frame_when_the_caller_does_not_read() -> None:
    session = RealtimeInteractionWebRTCSession(
        webrtc_url="https://example.invalid/offer",
        temp_api_key="k",
        ice_servers=None,
        connect_timeout_sec=5.0,
    )

    for index in range(AGENT_AUDIO_FRAMES_HELD + 2):
        session._hold(index.to_bytes(2, "little"))  # pyright: ignore[reportPrivateUsage]

    # Nothing was ever entered, so the iterator ends when the queue runs dry
    # rather than waiting for a track that does not exist.
    chunks = list(session.receive_audio_chunks())

    assert session.frames_dropped == 2
    assert len(chunks) == AGENT_AUDIO_FRAMES_HELD
    # The two oldest went, so the first chunk left is the third one held.
    assert chunks[0] == (2).to_bytes(2, "little")


def test_an_interrupt_during_the_open_closes_the_connection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The wait runs in short steps so the signal lands at all. One long wait
    # left a stalled connect unkillable, SIGKILL aside.
    class HangingConnection(FakeWebRTCConnection):
        async def open(self, timeout_sec: float) -> None:
            self.opened = True
            await asyncio.sleep(3600)

    connection = HangingConnection(_READY)
    monkeypatch.setattr(
        "soniox.realtime._transport.webrtc.AsyncWebRTCConnection",
        lambda *_args: connection,
    )
    session = RealtimeInteractionWebRTCSession(
        webrtc_url="https://example.invalid/offer",
        temp_api_key="k",
        ice_servers=None,
        connect_timeout_sec=60.0,
    )
    threads_before = threading.active_count()
    threading.Timer(0.5, lambda: signal.raise_signal(signal.SIGINT)).start()

    with pytest.raises(KeyboardInterrupt):
        _ = session.enter()

    assert connection.opened and connection.closed
    assert threading.active_count() == threads_before


def test_the_sync_sessions_sends_match_the_async_twins(monkeypatch: pytest.MonkeyPatch) -> None:
    connection = FakeWebRTCConnection(_READY, _tool_call("c-1"))
    monkeypatch.setattr(
        "soniox.realtime._transport.webrtc.AsyncWebRTCConnection",
        lambda *_args: connection,
    )

    with RealtimeInteractionWebRTCSession(
        webrtc_url="https://example.invalid/offer",
        temp_api_key="k",
        ice_servers=None,
        connect_timeout_sec=5.0,
    ) as session:
        _ = session.receive_message()  # the call the result below answers
        session.send_user_text("hello")
        session.send_event("tapped Thu 3:30", source="user")
        session.send_state("page", "Riverside")
        session.send_tool_result("c-1", result="sunny")
        session.stop_agent_output()
        session.stop()

        assert session.input_format == "pcm_s16le"
        assert session.input_sample_rate == 16000
        assert session.input_num_channels == 1
        assert session.output_format == "pcm_s16le"
        assert session.output_sample_rate == 48000

    assert connection.sent == [
        {"type": "user_text", "text": "hello"},
        {
            "type": "event",
            "content": "tapped Thu 3:30",
            "source": "user",
            "allow_interrupting_user": False,
        },
        {"type": "state", "name": "page", "content": "Riverside"},
        {"type": "tool_result", "call_id": "c-1", "result": "sunny"},
        {"type": "stop_agent_output"},
        {"type": "stop"},
        # Leaving the block sends `stop` again, because nothing records that
        # the caller already sent one. Dev tolerates the second silently and
        # still ends the interaction as `client_stop`.
        {"type": "stop"},
    ]


def test_the_sync_session_reads_messages_and_hands_them_to_a_handler(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    connection = FakeWebRTCConnection(
        _READY,
        {"type": "playback_position", "output_index": 0, "played_s": 0.5, "done": False},
        {"type": "interaction_ended", "reason": "client_stop", "message": None},
    )
    monkeypatch.setattr(
        "soniox.realtime._transport.webrtc.AsyncWebRTCConnection",
        lambda *_args: connection,
    )
    seen: list[str] = []

    with RealtimeInteractionWebRTCSession(
        webrtc_url="https://example.invalid/offer",
        temp_api_key="k",
        ice_servers=None,
        connect_timeout_sec=5.0,
    ) as session:
        session.handle_messages(lambda message: seen.append(message.type))

        assert session.last_message is not None
        assert session.last_message.type == "interaction_ended"
        # The interaction ended, so asking again is not an error.
        assert session.receive_message() is None

    assert seen == ["playback_position", "interaction_ended"]


def test_the_sync_factory_passes_the_offer_through(monkeypatch: pytest.MonkeyPatch) -> None:
    built: list[tuple[object, ...]] = []
    connection = FakeWebRTCConnection(_READY)

    def record(*args: object) -> FakeWebRTCConnection:
        built.append(args)
        return connection

    monkeypatch.setattr("soniox.realtime._transport.webrtc.AsyncWebRTCConnection", record)
    client = SonioxClient(api_key="x")
    servers = [IceServer(urls=["turn:example.invalid"], username="u", credential="c")]

    with client.realtime.interactions.join_webrtc(
        webrtc_url="https://example.invalid/offer",
        temp_api_key="tmp",
        ice_servers=servers,
    ) as session:
        assert session.interaction_id == "i-1"

    assert built == [("https://example.invalid/offer", "tmp", servers)]


async def test_the_async_factory_passes_the_offer_through(monkeypatch: pytest.MonkeyPatch) -> None:
    built: list[tuple[object, ...]] = []
    connection = FakeWebRTCConnection(_READY)

    def record(*args: object) -> FakeWebRTCConnection:
        built.append(args)
        return connection

    monkeypatch.setattr("soniox.realtime._transport.webrtc.AsyncWebRTCConnection", record)
    client = AsyncSonioxClient(api_key="x")

    async with client.realtime.interactions.join_webrtc(
        webrtc_url="https://example.invalid/offer",
        temp_api_key="tmp",
    ) as session:
        assert session.interaction_id == "i-1"

    assert built == [("https://example.invalid/offer", "tmp", None)]


async def test_an_async_webrtc_session_refuses_to_start_twice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    connection = FakeWebRTCConnection(_READY)
    monkeypatch.setattr(
        "soniox.realtime._transport.webrtc.AsyncWebRTCConnection",
        lambda *_args: connection,
    )
    client = AsyncSonioxClient(api_key="x")
    session = client.realtime.interactions.join_webrtc(
        webrtc_url="https://example.invalid/offer", temp_api_key="tmp"
    )

    async with session:
        with pytest.raises(SonioxRealtimeError, match="started already"):
            _ = await session.__aenter__()


async def test_a_failed_peer_connection_ends_the_session() -> None:
    # A sender loop asks `ended` instead of catching a failed send, so the
    # read that raised must leave `ended` true.
    class FailingConnection(FakeWebRTCConnection):
        async def recv(self, timeout_sec: float | None) -> bytes | None:
            frame = await super().recv(timeout_sec)
            if frame is None:
                raise SonioxRealtimeError("The peer connection failed")
            return frame

    connection = FailingConnection(_READY)
    session = AsyncRealtimeInteractionWebRTCSession(connection=connection)

    async with session:
        with pytest.raises(SonioxRealtimeError, match="peer connection failed"):
            _ = await session.receive_message()
        assert session.ended


def test_a_sync_webrtc_start_that_fails_raises_a_soniox_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The async twin wraps the library's own exception, so this one does too:
    # a caller catching SonioxError catches both.
    class RefusingConnection(FakeWebRTCConnection):
        async def open(self, timeout_sec: float) -> None:
            raise RuntimeError("the offer never left")

    monkeypatch.setattr(
        "soniox.realtime._transport.webrtc.AsyncWebRTCConnection",
        lambda *_args: RefusingConnection(_READY),
    )
    client = SonioxClient(api_key="x")

    with pytest.raises(SonioxRealtimeError, match="Failed to start the interaction"):
        with client.realtime.interactions.join_webrtc(
            webrtc_url="https://example.invalid/offer", temp_api_key="tmp"
        ):
            pass
