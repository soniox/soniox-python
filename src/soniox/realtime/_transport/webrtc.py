"""
The aiortc library and nothing else: the peer connection, the SDP exchange,
the tracks and the data channel.

Imported inside `join_webrtc`, because aiortc ships in the `webrtc` extra.
docs: omnio/webrtc.mdx
"""

from __future__ import annotations

import asyncio
import fractions
import json
from collections.abc import Sequence

import httpx

from ...errors import SonioxRealtimeError, SonioxValidationError

try:
    from aiortc import (  # ty: ignore[import-not-found]
        RTCConfiguration,
        RTCIceServer,
        RTCPeerConnection,
        RTCSessionDescription,
    )
    from aiortc.mediastreams import (  # ty: ignore[import-not-found]
        MediaStreamError,
        MediaStreamTrack,
    )
    from aiortc.rtcconfiguration import (  # ty: ignore[import-not-found]
        RTCIceTransportPolicy,
    )
    from av import AudioFrame  # ty: ignore[import-not-found]
except ImportError as exc:
    raise SonioxValidationError(
        "The WebRTC transport needs aiortc, which ships in the `webrtc` extra. "
        'Install it with: pip install "soniox[webrtc]"'
    ) from exc

from ...types.interactions import IceServer
from .._constants import WEBRTC_DATA_CHANNEL_LABEL, WEBRTC_INPUT_SAMPLE_RATE

SAMPLES_PER_FRAME = 320
"""20 ms of 16 kHz audio: the frame this module hands to the Opus encoder."""


def frame_bytes(frame: AudioFrame) -> bytes:
    """
    The audio of one frame, without the padding the plane may carry.

    A decoded frame's plane runs longer than its audio: a 20 ms stereo frame
    at 48 kHz holds 3,840 bytes of samples in a plane of 23,040, the rest
    zeros. Handing the whole plane to a caller hands them that silence.
    """
    audio_bytes = frame.samples * len(frame.layout.channels) * 2
    return bytes(frame.planes[0])[:audio_bytes]


class _MicrophoneTrack(MediaStreamTrack):
    """
    The user's audio, as a track the peer connection pulls frames from.

    The caller pushes `pcm_s16le` at 16 kHz, mono; this hands it on in 20 ms
    frames and waits when the caller is behind, so the track carries the audio
    at the rate the caller sends it.
    """

    kind = "audio"

    def __init__(self) -> None:
        super().__init__()
        self._chunks: asyncio.Queue[bytes | None] = asyncio.Queue()
        self._pending = bytearray()
        self._samples_sent = 0

    def push(self, chunk: bytes) -> None:
        if len(chunk) % 2 != 0:
            # One sample is two bytes. A chunk cut between the two shifts every
            # later frame by a byte, and the rest of the audio is noise.
            raise SonioxValidationError(
                f"An audio chunk is whole 16-bit samples, so an even number of bytes: {len(chunk)}"
            )
        self._chunks.put_nowait(chunk)

    def end(self) -> None:
        self._chunks.put_nowait(None)

    async def recv(self) -> AudioFrame:
        while len(self._pending) < SAMPLES_PER_FRAME * 2:
            chunk = await self._chunks.get()
            if chunk is None:
                raise MediaStreamError("The caller has stopped sending audio")
            self._pending.extend(chunk)

        samples = bytes(self._pending[: SAMPLES_PER_FRAME * 2])
        del self._pending[: SAMPLES_PER_FRAME * 2]

        frame = AudioFrame(format="s16", layout="mono", samples=SAMPLES_PER_FRAME)
        frame.planes[0].update(samples)
        frame.sample_rate = WEBRTC_INPUT_SAMPLE_RATE
        frame.pts = self._samples_sent
        frame.time_base = fractions.Fraction(1, WEBRTC_INPUT_SAMPLE_RATE)
        self._samples_sent += SAMPLES_PER_FRAME
        return frame


class AsyncWebRTCConnection:
    """
    One peer connection, as an interaction session speaks through it.

    The messages travel on the data channel, the user's audio on an outgoing
    track, and Omnio's speech on the track the server adds. A session opens
    and closes it, and nothing else does.
    docs: omnio/webrtc.mdx
    """

    def __init__(
        self,
        webrtc_url: str,
        temp_api_key: str,
        ice_servers: Sequence[IceServer] | None,
    ) -> None:
        self._webrtc_url = webrtc_url
        self._temp_api_key = temp_api_key
        self._ice_servers = ice_servers or []
        self._pc: RTCPeerConnection | None = None
        self._channel = None
        self._microphone = _MicrophoneTrack()
        self._agent_audio: MediaStreamTrack | None = None
        self._frames: asyncio.Queue[bytes | None] = asyncio.Queue()
        self._failed: str | None = None
        self._closed = False

    @property
    def url(self) -> str:
        """Where this connection offers its SDP. Names the host in a failure to open."""
        return self._webrtc_url

    @property
    def is_open(self) -> bool:
        """The connection has been opened and not closed."""
        return self._pc is not None

    @property
    def agent_audio(self) -> MediaStreamTrack:
        """Omnio's speech, as the track the server added."""
        if self._pc is None:
            raise SonioxRealtimeError("The connection is not open")
        if self._agent_audio is None:
            raise SonioxRealtimeError("The server's answer carried no audio track")
        return self._agent_audio

    async def open(self, timeout_sec: float) -> None:
        """
        Offer, take the answer, and return once the data channel is open.

        The server takes one offer with every candidate in it and accepts only
        the relay candidates of the given TURN servers, so the offer goes out
        after `setLocalDescription` has gathered them.
        docs: omnio/webrtc.mdx#connect-the-client
        """
        ice_servers = [
            RTCIceServer(
                urls=list(server.urls), username=server.username, credential=server.credential
            )
            for server in self._ice_servers
        ]
        self._pc = RTCPeerConnection(
            RTCConfiguration(
                iceServers=ice_servers,
                # The server accepts only the relay candidates of its own TURN
                # servers. docs: omnio/webrtc.mdx#connect-the-client
                iceTransportPolicy=RTCIceTransportPolicy.RELAY,
            )
        )
        self._pc.addTrack(self._microphone)
        self._channel = self._pc.createDataChannel(WEBRTC_DATA_CHANNEL_LABEL)
        opened: asyncio.Future[None] = asyncio.get_running_loop().create_future()

        @self._channel.on("open")
        def _on_open() -> None:
            if not opened.done():
                opened.set_result(None)

        @self._channel.on("message")
        def _on_message(message: str | bytes) -> None:
            # The data channel carries the messages as text; the server
            # ignores binary, and so does this.
            if isinstance(message, str):
                self._frames.put_nowait(message.encode())

        @self._channel.on("close")
        def _on_close() -> None:
            self._frames.put_nowait(None)

        @self._pc.on("track")
        def _on_track(track: MediaStreamTrack) -> None:
            if track.kind == "audio":
                self._agent_audio = track

        @self._pc.on("connectionstatechange")
        def _on_state() -> None:
            # ICE dies with no close frame, so a failed connection has to be
            # told apart from an interaction that ended.
            if self._pc is not None and self._pc.connectionState == "failed":
                self._failed = "The peer connection failed"
                self._frames.put_nowait(None)

        try:
            await self._pc.setLocalDescription(await self._pc.createOffer())
            answer = await self._offer(timeout_sec)
            await self._pc.setRemoteDescription(RTCSessionDescription(sdp=answer, type="answer"))
            try:
                await asyncio.wait_for(opened, timeout_sec)
            except TimeoutError as exc:
                raise SonioxRealtimeError(
                    f"The data channel did not open within {timeout_sec} seconds"
                ) from exc
        except BaseException:
            # The peer connection holds a TURN allocation and its own tasks
            # from the moment it exists. The docs tell the client to offer
            # again after a 503, and each attempt builds a new one.
            await self.close()
            raise

    async def send_json(self, message: dict[str, object]) -> None:
        if self._channel is None:
            raise SonioxRealtimeError("The connection is not open")
        self._channel.send(json.dumps(message))

    async def send_audio(self, chunk: bytes) -> None:
        """Hand a chunk of the user's audio to the outgoing track."""
        if self._pc is None:
            raise SonioxRealtimeError("The connection is not open")
        self._microphone.push(chunk)

    async def recv(self, timeout_sec: float | None) -> bytes | None:
        """
        The next message of the data channel, and None once it closes.

        Raises when the peer connection failed instead, because that is a
        connection lost rather than an interaction ended.
        """
        if self._pc is None:
            raise SonioxRealtimeError("The connection is not open")
        if self._closed:
            # The sentinel is one item in a queue, so without this a second
            # read waits on a queue nothing will ever fill.
            if self._failed is not None:
                raise SonioxRealtimeError(self._failed)
            return None
        frame = await asyncio.wait_for(self._frames.get(), timeout_sec)
        if frame is None:
            self._closed = True
            if self._failed is not None:
                raise SonioxRealtimeError(self._failed)
        return frame

    async def close(self) -> None:
        """Close the peer connection, as often as the caller likes."""
        pc, self._pc = self._pc, None
        self._channel = None
        self._microphone.end()
        if pc is None:
            return
        try:
            await pc.close()
        except Exception:
            pass

    async def _offer(self, timeout_sec: float) -> str:
        """Send the local offer as SDP and return the answer's SDP."""
        if self._pc is None:
            raise SonioxRealtimeError("The connection is not open")
        async with httpx.AsyncClient(timeout=timeout_sec) as client:
            response = await client.post(
                self._webrtc_url,
                content=self._pc.localDescription.sdp,
                headers={
                    "Authorization": f"Bearer {self._temp_api_key}",
                    "Content-Type": "application/sdp",
                },
            )
        if response.status_code != 201:
            raise SonioxRealtimeError(
                f"The server refused the SDP offer: HTTP {response.status_code}"
            )
        return response.text
