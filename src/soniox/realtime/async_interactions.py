from __future__ import annotations

import asyncio
import warnings
from collections.abc import AsyncIterator, Awaitable, Callable, Sequence
from types import TracebackType
from typing import TYPE_CHECKING

from pydantic import ValidationError

from ..errors import SonioxError, SonioxRealtimeError, SonioxValidationError
from ..types.interactions import (
    AgentOutputAudio,
    AgentOutputCancel,
    AgentOutputEnd,
    AgentOutputHeard,
    AgentOutputStart,
    AgentOutputText,
    AgentOutputTextEnd,
    EventMessage,
    EventSource,
    IceServer,
    InputAudioFormat,
    InteractionConfig,
    InteractionError,
    InteractionMessage,
    InteractionReady,
    InteractionSampleRate,
    OutputAudioFormat,
    PositionMessage,
    ResumeInteractionConfig,
    StateMessage,
    ToolCall,
    ToolCancel,
    ToolResult,
    ToolResultMessage,
    UserTextMessage,
    validate_interaction_message,
)
from ._constants import MAX_AUDIO_MESSAGE_BYTES, SIMULATED_POSITION_INTERVAL_SEC
from ._transport import AsyncWebSocketConnection
from ._utils import (
    DEFAULT_CONNECT_TIMEOUT_SEC,
    KeepaliveTask,
    SimulatedPlayback,
    validate_connect_timeout_sec,
    validate_format_can_be_timed,
    why_it_ended,
    why_not_ready,
)

if TYPE_CHECKING:
    # aiortc comes with the `webrtc` extra, so it is absent in a plain install.
    from aiortc import MediaStreamTrack  # ty: ignore[import-not-found]

    from ..client import AsyncSonioxClient
    from ._transport.webrtc import AsyncWebRTCConnection


class AsyncRealtimeInteractionsClient:
    """Factory for asynchronous interaction sessions, on a connection each."""

    def __init__(self, client: AsyncSonioxClient) -> None:
        self._client = client

    def connect(
        self,
        *,
        config: InteractionConfig,
        api_key: str | None = None,
        connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC,
        simulate_playback: bool = False,
    ) -> AsyncRealtimeInteractionSession:
        """
        Create an interaction on a connection of our own.

        The session opens the endpoint with the project API key and sends
        ``create`` as its first message, so this call is what creates the
        interaction: `client.interactions.create()` is the other way to make
        one, for a client that connects elsewhere, and calling both leaves an
        interaction nobody joins. The returned session is not connected until
        entered as a context manager.

        Args:
            config:
                What the interaction is: the model, the instructions, the
                voice, the tools, the audio formats.
            api_key:
                Optional API key override. The client's own key by default.
            connect_timeout_sec:
                Maximum seconds to wait for the handshake, and then for
                `interaction_ready`.
            simulate_playback:
                Report the playback position without a player. The session
                counts Omnio's audio as playing in real time from the moment
                it arrives, so the caller never calls `report_position`. It is
                wrong by whatever a real player buffers, and it needs an
                uncompressed output format. Report from the player when there
                is one.

        Returns:
            A new AsyncRealtimeInteractionSession.
        """
        if config.transport == "webrtc":
            raise SonioxValidationError(
                "A WebRTC interaction is created over REST, which returns the webrtc_url "
                "a client joins with: create it with client.interactions.create() and join "
                "it with realtime.interactions.join_webrtc()"
            )
        if simulate_playback and config.output_audio_format is not None:
            # Here, not after `interaction_ready`: a check that late leaves an
            # interaction created, connected and billed for a config mistake.
            validate_format_can_be_timed(config.output_audio_format)
        first_message = config.model_dump(exclude_none=True)
        # `transport` belongs to the REST create, which hands a client a URL to
        # connect to. `ClientCreate` has no such field.
        # docs: api-reference/interactions/websocket-api.mdx#create
        first_message.pop("transport", None)
        first_message["type"] = "create"
        return AsyncRealtimeInteractionSession(
            connection=AsyncWebSocketConnection(
                self._client.interactions_websocket_base_url, api_key or self._client.api_key
            ),
            first_message=first_message,
            config=config,
            connect_timeout_sec=connect_timeout_sec,
            simulate_playback=simulate_playback,
        )

    def resume(
        self,
        interaction_id: str,
        *,
        config: ResumeInteractionConfig | None = None,
        api_key: str | None = None,
        connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC,
        simulate_playback: bool = False,
    ) -> AsyncRealtimeInteractionSession:
        """
        Continue an ended interaction on a connection of our own.

        The session sends ``resume`` as its first message, and the server
        answers with the id of the new interaction it created.

        Args:
            interaction_id:
                The ended interaction to continue.
            config:
                The fields that describe the new connection, such as the
                opening and the state of the application now.
            api_key:
                Optional API key override. The client's own key by default.
            connect_timeout_sec:
                Maximum seconds to wait for the handshake, and then for
                `interaction_ready`.
            simulate_playback:
                Report the playback position without a player. The session
                counts Omnio's audio as playing in real time from the moment
                it arrives, so the caller never calls `report_position`. It is
                wrong by whatever a real player buffers, and it needs an
                uncompressed output format. Report from the player when there
                is one.

        Returns:
            A new AsyncRealtimeInteractionSession.
        """
        first_message = config.model_dump(exclude_none=True) if config else {}
        first_message["type"] = "resume"
        first_message["interaction_id"] = interaction_id
        return AsyncRealtimeInteractionSession(
            connection=AsyncWebSocketConnection(
                self._client.interactions_websocket_base_url, api_key or self._client.api_key
            ),
            first_message=first_message,
            config=None,
            connect_timeout_sec=connect_timeout_sec,
            simulate_playback=simulate_playback,
        )

    def join_webrtc(
        self,
        *,
        webrtc_url: str,
        temp_api_key: str,
        ice_servers: Sequence[IceServer] | None = None,
        connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC,
    ) -> AsyncRealtimeInteractionWebRTCSession:
        """
        Join an interaction created with the `webrtc` transport.

        The session POSTs its SDP offer to `webrtc_url`, carries the audio on
        the tracks of the peer connection, and the rest of the messages on the
        data channel. Needs the `webrtc` extra, which installs `aiortc`.

        Args:
            webrtc_url:
                The URL from the create or resume response.
            temp_api_key:
                The key from the same response, sent as a bearer token on the
                offer.
            ice_servers:
                The TURN servers from the same response, which relay the media.
            connect_timeout_sec:
                Maximum seconds to wait for the peer connection to open.

        Returns:
            A new AsyncRealtimeInteractionWebRTCSession.
        """
        # Imported here, not at the top: aiortc ships in the `webrtc` extra,
        # and every other transport works without it.
        from ._transport.webrtc import AsyncWebRTCConnection

        if not webrtc_url:
            # `create` answers with `webrtc_url: None` unless the config asked
            # for the WebRTC transport, and httpx then reports the None.
            raise SonioxValidationError(
                "This interaction has no webrtc_url, so it was not created with"
                ' transport="webrtc". Create it with that transport, or join it with'
                " realtime.interactions.join()."
            )
        return AsyncRealtimeInteractionWebRTCSession(
            connection=AsyncWebRTCConnection(webrtc_url, temp_api_key, ice_servers),
            connect_timeout_sec=connect_timeout_sec,
        )

    def join(
        self,
        *,
        ws_url: str,
        temp_api_key: str,
        connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC,
        simulate_playback: bool = False,
    ) -> AsyncRealtimeInteractionSession:
        """
        Join an interaction a backend already created over REST.

        The key admits one connection, to that interaction, until it expires.
        The session sends no first message, and learns the audio formats from
        ``interaction_ready``.

        Args:
            ws_url:
                The URL from the create or resume response. It names the
                interaction.
            temp_api_key:
                The key from the same response.
            connect_timeout_sec:
                Maximum seconds to wait for the handshake, and then for
                `interaction_ready`.
            simulate_playback:
                Report the playback position without a player. The session
                counts Omnio's audio as playing in real time from the moment
                it arrives, so the caller never calls `report_position`. It is
                wrong by whatever a real player buffers, and it needs an
                uncompressed output format. Report from the player when there
                is one.

        Returns:
            A new AsyncRealtimeInteractionSession.
        """
        return AsyncRealtimeInteractionSession(
            connection=AsyncWebSocketConnection(ws_url, temp_api_key),
            first_message=None,
            config=None,
            connect_timeout_sec=connect_timeout_sec,
            simulate_playback=simulate_playback,
        )


class AsyncRealtimeInteractionSession:
    """
    One interaction, on one connection.

    The connection carries the user's audio as binary messages and everything
    else as JSON, in both directions. The server ends the interaction when the
    connection closes, and a session is never reused: to carry on, resume.

    Omnio cannot end the interaction: give it a `hang_up` tool, let the speech play,
    answer with `send_tool_result`, then `stop`.
    docs: omnio/conversation.mdx#letting-omnio-end-the-conversation
    """

    def __init__(
        self,
        *,
        connection: AsyncWebSocketConnection,
        first_message: dict[str, object] | None,
        config: InteractionConfig | None,
        connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC,
        simulate_playback: bool = False,
    ) -> None:
        self._connection = connection
        self._first_message = first_message
        self._config = config
        self._connect_timeout_sec = validate_connect_timeout_sec(connect_timeout_sec)
        self._ready: InteractionReady | None = None
        self._last_message: InteractionMessage | None = None
        self._ended = False

        self._started = False
        """A start was attempted, whether or not it reached `interaction_ready`."""

        self._reading = False
        """A receive is in flight: a second reader would split the stream."""

        self._open_tool_calls: set[str] = set()
        """`call_id`s of `function` calls waiting for a result."""
        # The outputs whose final report has gone, and those the server
        # cancelled, so the protocol's two rules hold whatever the player does.
        self._done: set[int] = set()
        self._cancelled: set[int] = set()
        # Which outputs were given audio, and whether any position ever went
        # out: together they catch a caller that reports nothing at all.
        self._delivered_outputs: set[int] = set()

        self._announced_outputs: set[int] = set()
        """Output indexes the server has named, so a report for another is a mistake."""
        self._reported_any_position = False
        self._warned_about_position = False
        # With simulate_playback, what a listener would have heard by now.
        self._simulate_playback = simulate_playback
        self._playback: SimulatedPlayback | None = None
        self._playback_ticker: KeepaliveTask | None = None
        # The check of the ledger and the send that follows it belong together:
        # two tasks reporting the same output must not both send its last one.
        self._ledger_lock = asyncio.Lock()

    async def __aenter__(self) -> AsyncRealtimeInteractionSession:
        """Open the connection and return once the server reports `interaction_ready`."""
        if self._started:
            raise SonioxRealtimeError(
                "This session has started already. A session is never reused: resume the"
                " interaction instead."
            )
        self._started = True
        try:
            await self._connection.open(self._connect_timeout_sec)
        except TimeoutError as exc:
            raise SonioxRealtimeError("Connection timed out") from exc
        except SonioxError:
            # A refused handshake already says what was wrong, status code and
            # all. Flattening it here loses the 403 a key without Omnio access
            # gets, which is the first error a new caller meets.
            raise
        except Exception as exc:
            # The host, because a wrong base URL is the common cause.
            raise SonioxRealtimeError(
                f"Failed to start the interaction at {self._connection.url}: {exc}"
            ) from exc

        try:
            if self._first_message is not None:
                try:
                    await self._connection.send_json(self._first_message)
                except Exception as exc:
                    raise SonioxRealtimeError(
                        f"Failed to start the interaction at {self._connection.url}: {exc}"
                    ) from exc
            self._ready = await self._await_ready()
            if self._simulate_playback:
                self._playback = SimulatedPlayback(
                    audio_format=self._ready.output_format,
                    sample_rate=self._ready.output_sample_rate,
                )
                self._playback_ticker = KeepaliveTask(
                    self._tick_playback, SIMULATED_POSITION_INTERVAL_SEC
                )
                self._playback_ticker.start()
            return self
        except BaseException:
            # BaseException, so a cancelled or interrupted connect leaves no
            # socket open and no interaction running on the server.
            await self.close()
            raise

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Send `stop` and close the connection, without waiting for a reply."""
        _ = (exc_type, tb)
        try:
            if self._connection.is_open and not self._ended:
                # `stop` ends the interaction as the client stopping it, rather
                # than as a connection that dropped. Nothing waits for its reply.
                await self.stop()
        except Exception:
            pass
        finally:
            await self.close()
        if exc is None:
            # Last: under `-W error` this raises, and the close must run first.
            self._warn_if_no_position_was_reported()

    enter = __aenter__
    aenter = __aenter__

    async def close(self) -> None:
        """Drop the connection without sending `stop`. The interaction ends either way."""
        if self._playback_ticker is not None:
            await self._playback_ticker.stop()
            self._playback_ticker = None
        await self._report_final_positions()
        self._ended = True
        await self._connection.close()

    async def _report_final_positions(self) -> None:
        """
        Report where the playback stopped, for every output still playing.

        Closing the session stops the player, and the server needs the
        position it stopped at. Only under `simulate_playback`: a caller with
        a player of its own owns these reports.
        """
        if self._playback is None or self._ended or not self._connection.is_open:
            return
        async with self._ledger_lock:
            for output_index, played_s, done in self._playback.final_reports():
                try:
                    await self._report_position(output_index, played_s, done)
                except SonioxError:
                    return  # the connection went on the way out
                self._playback.drop(output_index)

    def _warn_if_no_position_was_reported(self) -> None:
        if self._warned_about_position or self._reported_any_position:
            return
        if not self._delivered_outputs:
            return
        self._warned_about_position = True
        if self._simulate_playback:
            # The session reports the position itself in this mode, so telling
            # the caller to report it is wrong advice. Reaching here means the
            # interaction ended before the ticker sent anything.
            warnings.warn(
                f"This interaction delivered audio for {len(self._delivered_outputs)} agent "
                "outputs and simulate_playback reported no position for any of them, so "
                "Omnio treats them as unheard. The interaction ended before the first "
                "report; a longer interaction reports every "
                f"{SIMULATED_POSITION_INTERVAL_SEC} seconds.",
                stacklevel=3,
            )
            return
        warnings.warn(
            f"This interaction delivered audio for {len(self._delivered_outputs)} agent "
            "outputs and no position was reported, so Omnio treats every one of them "
            "as unheard: after an interruption it repeats what the user already heard. "
            "Call report_position() with the position your player gives you.",
            stacklevel=3,
        )

    @property
    def config(self) -> InteractionConfig | None:
        """What this session asked for, and None when it joined an interaction."""
        return self._config

    @property
    def ended(self) -> bool:
        """
        The interaction has ended, so nothing more can be sent on it.

        True once the server sent `interaction_ended` or `error`, and once the
        connection died. `last_message` says why. A task that sends audio asks
        this instead of catching a failed send.
        """
        return self._ended

    @property
    def interaction_id(self) -> str:
        """The interaction this connection carries, from `interaction_ready`."""
        return self._require_ready().interaction_id

    @property
    def input_format(self) -> InputAudioFormat:
        """The format of the audio to send. Capture in this format, not a hard-coded one."""
        return self._require_ready().input_format

    @property
    def input_sample_rate(self) -> InteractionSampleRate | None:
        """None when the format is "auto": the server reads the rate from the container."""
        return self._require_ready().input_sample_rate

    @property
    def input_num_channels(self) -> int | None:
        """None when the format is "auto"."""
        return self._require_ready().input_num_channels

    @property
    def output_format(self) -> OutputAudioFormat:
        """The format of Omnio's audio."""
        return self._require_ready().output_format

    @property
    def output_sample_rate(self) -> InteractionSampleRate:
        """The sample rate of Omnio's audio."""
        return self._require_ready().output_sample_rate

    async def send_audio(self, chunk: bytes) -> None:
        """
        Send a chunk of the user's audio, 20 to 100 ms of it.

        Send for the whole interaction, silence and Omnio's turns included:
        Omnio listens while it speaks, and the silence tells a finished
        thought from a pause.

        A chunk over 65,536 bytes is refused here, because the server ends the
        interaction over that. Send the audio as it is captured, not in file-
        sized blocks.
        """
        await self._send_audio(chunk)

    async def send_user_text(self, text: str) -> None:
        """
        Send text the user typed.

        Omnio treats it as complete input, and as an interruption when it is
        speaking. The interaction needs ``typing_enabled``.
        """
        self._refuse_what_the_config_forbids("user text", "typing_enabled")
        await self._send_json(UserTextMessage(text=text).model_dump())

    async def send_event(
        self,
        content: str,
        *,
        source: EventSource,
        allow_interrupting_user: bool = False,
    ) -> None:
        """
        Report that something happened: the user acted, or the backend changed.

        Needs `user_events_enabled` or `system_events_enabled`, by source.

        Args:
            content:
                What happened, as plain text or JSON. Omnio receives it
                unchanged.
            source:
                "user" for an action in the application, which Omnio treats as
                done; "system" for a change in the backend.
            allow_interrupting_user:
                Let Omnio consider the event at once and speak over the user.
                For events that cannot wait.
        """
        self._refuse_what_the_config_forbids(f'a "{source}" event', f"{source}_events_enabled")
        await self._send_json(
            EventMessage(
                content=content,
                source=source,
                allow_interrupting_user=allow_interrupting_user,
            ).model_dump()
        )

    async def send_state(self, name: str, content: str | None) -> None:
        """
        Report what the user sees or has selected now, under a name of your own.

        The message replaces the whole content of that one name. ``None``
        clears the name. A state update never makes Omnio speak.
        """
        await self._send_json(StateMessage(name=name, content=content).model_dump())

    async def send_tool_result(
        self,
        call_id: str,
        *,
        result: str | None = None,
        error: str | None = None,
    ) -> None:
        """
        Answer a `tool_call` with its outcome.

        Set exactly one of ``result`` and ``error``, each at most 64 KB.
        Serialize structured data as JSON.
        """
        # The message first: a result that is neither a result nor an error is
        # the caller's own mistake, whatever call it was meant to answer.
        message = ToolResultMessage(call_id=call_id, result=result, error=error)
        self._refuse_an_unanswerable_call(call_id)
        await self._send_json(message.model_dump(exclude_none=True))

    async def stop_agent_output(self) -> None:
        """
        Stop Omnio's speech without ending the interaction, for a skip button.

        The server cancels each playing and queued output with cause "app".
        Omnio does not respond to the stop itself.
        """
        await self._send_json({"type": "stop_agent_output"})

    async def stop(self) -> None:
        """
        End the interaction.

        The server sends `interaction_ended` before it closes the
        connection.
        """
        # docs: interactions.asyncapi.yaml client.stop
        await self._report_final_positions()
        await self._send_json({"type": "stop"})

    async def report_position(
        self, output_index: int, played_s: float, *, done: bool = False
    ) -> None:
        """
        Report how much of an output the user has heard.

        Omnio continues from the last word heard, so a missing report makes it
        repeat itself. Report about every 250 ms while an output plays, from
        wherever the audio is playing: this process, or a client that sends the
        position on to you. Calls after an output's final report are dropped,
        because the protocol allows one `done` per output.

        Raises under `simulate_playback`, which reports the position itself,
        and for an output index the server has not started.

        Args:
            output_index:
                The output the player is playing.
            played_s:
                Seconds of that output's audio played, read from the playback
                position and not from the audio received.
            done:
                The output has played out, or the player stopped it. The first
                report after `agent_output_cancel` is final whatever this says,
                because the player has stopped.
        """
        if self._simulate_playback:
            raise SonioxValidationError(
                "This session simulates playback and reports the position itself. Drop the"
                " report_position call, or the simulate_playback argument."
            )
        async with self._ledger_lock:
            await self._report_position(output_index, played_s, done)

    async def _report_position(self, output_index: int, played_s: float, done: bool) -> None:
        if output_index not in self._announced_outputs:
            # A report for an output that never started would put its index in
            # `_done`, and every real report for it would then be dropped here.
            raise SonioxValidationError(
                f"No agent output {output_index} has started. Started so far:"
                f" {sorted(self._announced_outputs)}"
            )
        if output_index in self._done:
            return
        if output_index in self._cancelled:
            # docs: omnio/playback-and-interruptions.mdx#report-playback-position
            done = True
        await self._send_json(
            PositionMessage(output_index=output_index, played_s=played_s, done=done).model_dump()
        )
        self._reported_any_position = True
        if done:
            self._done.add(output_index)
            self._cancelled.discard(output_index)

    async def playback_remaining_s(self, output_index: int) -> float:
        """
        Seconds of an output still playing, under `simulate_playback`.

        Zero for an output that has played out, one the session never saw, and
        every output when the session does not simulate playback: nothing is
        pending in each of those cases. Wait this long to let the simulated
        audio finish before sending the next thing, as a listener would, and
        keep reading while you wait: the server ends an interaction whose
        client stops reading.

        Raises before the session starts and after it closes, where a zero
        would read as "nothing left to play" rather than "nobody is playing".
        docs: api-reference/interactions/websocket-api.mdx#client_stalled
        """
        if not self._connection.is_open:
            raise SonioxRealtimeError("The interaction is not connected")
        if self._playback is None:
            return 0.0
        async with self._ledger_lock:
            return self._playback.remaining_s(output_index)

    async def _simulate_positions(self, message: InteractionMessage) -> None:
        if self._playback is None:
            return
        if isinstance(message, AgentOutputAudio):
            try:
                audio_bytes = len(message.audio_bytes())
            except ValueError as exc:
                raise SonioxRealtimeError(
                    f"The server sent audio this release cannot read: {exc}"
                ) from exc
            async with self._ledger_lock:
                self._playback.add_audio(message.output_index, audio_bytes)
            return
        if isinstance(message, AgentOutputEnd):
            async with self._ledger_lock:
                self._playback.audio_ended(message.output_index)
            # Report now as well: an interaction that ends within one tick
            # would otherwise report nothing at all.
            await self._tick_playback()
            return
        if isinstance(message, AgentOutputCancel):
            # The player stopped, so report where it stopped now rather than
            # at the next tick.
            await self._tick_playback()

    async def _tick_playback(self) -> None:
        if self._playback is None or self._ended:
            # The interaction is over: nothing more to report.
            return
        # One lock hold for the reports and the sends, so a chunk arriving
        # between them cannot land after its output was called finished.
        async with self._ledger_lock:
            try:
                for output_index, played_s, done in self._playback.reports(self._cancelled):
                    await self._report_position(output_index, played_s, done)
                    if done:
                        self._playback.drop(output_index)
            except SonioxError:
                return  # the connection went on the way out; nothing to report to

    async def receive_message(self) -> InteractionMessage | None:
        """
        Wait for the next message, or None once the interaction has ended.

        Raises when the connection closes before `interaction_ended`: the
        interaction does not reconnect, and a quiet end would read as a
        finished conversation.
        """
        return await self._receive(None)

    def _claim_the_reader(self) -> None:
        # Two tasks reading one socket is the library's own error, in its own
        # words, and on the data channel it is no error at all: the two split
        # the stream between them.
        if self._reading:
            raise SonioxRealtimeError(
                "Something else is already reading this interaction. Read its messages"
                " in one place, and pass them to the others."
            )
        self._reading = True

    async def _receive(self, timeout_sec: float | None) -> InteractionMessage | None:
        self._claim_the_reader()
        try:
            return await self._receive_once(timeout_sec)
        finally:
            self._reading = False

    async def _receive_once(self, timeout_sec: float | None) -> InteractionMessage | None:
        if not self._connection.is_open:
            if self._ended:
                return None
            raise SonioxRealtimeError("The interaction is not connected")
        raw = await self._connection.recv(timeout_sec)
        if raw is None:
            if self._ended:
                return None
            # No `interaction_ended`, so the connection died rather than the
            # interaction finishing, and an interaction does not reconnect.
            self._ended = True
            raise SonioxRealtimeError("The connection closed before the interaction ended")
        try:
            message = validate_interaction_message(raw)
        except ValidationError as exc:
            raise SonioxRealtimeError(
                f"The server sent a message this release cannot read: {exc}"
            ) from exc
        self._last_message = message
        if isinstance(message, InteractionError):
            # An `error` is terminal: the server closes the connection after
            # it. docs: api-reference/interactions/websocket-api.mdx#error
            self._ended = True
            raise SonioxRealtimeError(
                f"{message.error_message} ({message.error_type})",
                error_type=message.error_type,
                error_code=message.error_code,
                request_id=message.request_id,
            )
        if isinstance(
            message,
            (
                AgentOutputStart,
                AgentOutputText,
                AgentOutputTextEnd,
                AgentOutputAudio,
                AgentOutputEnd,
                AgentOutputCancel,
                AgentOutputHeard,
            ),
        ):
            # Which outputs the server has named: a position report for any
            # other index is the caller's mistake, not a late message.
            self._announced_outputs.add(message.output_index)
        if isinstance(message, AgentOutputAudio) and message.audio:
            # Which outputs the caller was given audio for: close() warns when
            # none of them was ever reported as played. A frame carrying
            # timestamps and no audio gives the caller nothing to hear.
            self._delivered_outputs.add(message.output_index)
        if isinstance(message, ToolCall):
            self._open_tool_calls.add(message.call_id)
        if isinstance(message, (ToolCancel, ToolResult)):
            self._open_tool_calls.discard(message.call_id)
        if isinstance(message, AgentOutputCancel):
            # The next report for this output is the final one, whatever the
            # player passes: it stopped, so what it played is what was heard.
            async with self._ledger_lock:
                self._cancelled.add(message.output_index)
        if message.type == "interaction_ended":
            self._ended = True
        if self._simulate_playback:
            await self._simulate_positions(message)
        return message

    async def receive_messages(self) -> AsyncIterator[InteractionMessage]:
        """Yield each message in the order the server sends it, until the interaction ends."""
        while True:
            message = await self.receive_message()
            if message is None:
                break
            yield message

    async def handle_messages(
        self, handler: Callable[[InteractionMessage], Awaitable[None]]
    ) -> None:
        """Call `handler` with each message, until the interaction ends."""
        async for message in self.receive_messages():
            await handler(message)

    @property
    def last_message(self) -> InteractionMessage | None:
        """The message received last, for the end reason after the loop."""
        return self._last_message

    def _require_ready(self) -> InteractionReady:
        if self._ready is None:
            raise SonioxRealtimeError("The interaction is not connected")
        return self._ready

    async def _await_ready(self) -> InteractionReady:
        try:
            message = await self._receive(self._connect_timeout_sec)
        except TimeoutError as exc:
            raise SonioxRealtimeError(
                f"The interaction did not start: no interaction_ready within "
                f"{self._connect_timeout_sec} seconds"
            ) from exc
        if isinstance(message, InteractionReady):
            return message
        raise SonioxRealtimeError(f"The interaction did not start: {why_not_ready(message)}")

    def _refuse_if_ended(self) -> None:
        # The send would fail anyway, with the socket's own words: a caller
        # reading "Failed to send" cannot tell an ended interaction from a
        # broken network, and the reason is in hand.
        if self._ended:
            raise SonioxRealtimeError(
                f"The interaction has ended: {why_it_ended(self._last_message)}"
            )

    def _refuse_what_the_config_forbids(self, what: str, field: str) -> None:
        if self._config is None:
            return  # joined an interaction somebody else configured
        if getattr(self._config, field) is not True:
            raise SonioxValidationError(
                f"This interaction was created without {field}, so the server drops"
                f" {what}. Create it with {field}=True."
            )

    def _refuse_an_unanswerable_call(self, call_id: str) -> None:
        # The server ignores a result for a call that is not waiting for one,
        # so the mistake costs the whole `timeout_seconds` in silence and
        # leaves nothing to read.
        if call_id not in self._open_tool_calls:
            raise SonioxValidationError(
                f"No tool call {call_id!r} is waiting for a result. Waiting:"
                f" {sorted(self._open_tool_calls)}. Answer a call with its call_id,"
                " not its name."
            )
        self._open_tool_calls.discard(call_id)

    async def _send_json(self, message: dict[str, object]) -> None:
        self._refuse_if_ended()
        if not self._connection.is_open:
            raise SonioxRealtimeError("The interaction is not connected")
        try:
            await self._connection.send_json(message)
        except Exception as exc:
            raise SonioxRealtimeError("Failed to send to the interaction") from exc

    async def _send_audio(self, chunk: bytes) -> None:
        self._refuse_if_ended()
        if len(chunk) > MAX_AUDIO_MESSAGE_BYTES:
            raise SonioxValidationError(
                f"An audio message is at most {MAX_AUDIO_MESSAGE_BYTES} bytes"
            )
        if not self._connection.is_open:
            raise SonioxRealtimeError("The interaction is not connected")
        try:
            await self._connection.send_audio(chunk)
        except Exception as exc:
            raise SonioxRealtimeError("Failed to send to the interaction") from exc


class AsyncRealtimeInteractionWebRTCSession:
    """
    One interaction, on one WebRTC peer connection.

    The audio travels on the tracks of the peer connection and every other
    message on the data channel. Soniox handles playback and reports the
    position in a `playback_position` message, so the client never sends one:
    this session has no `report_position`.

    Omnio cannot end the interaction: give it a `hang_up` tool, let the speech play,
    answer with `send_tool_result`, then `stop`.
    docs: omnio/conversation.mdx#letting-omnio-end-the-conversation
    """

    def __init__(
        self,
        *,
        connection: AsyncWebRTCConnection,
        connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC,
    ) -> None:
        self._connection = connection
        self._connect_timeout_sec = validate_connect_timeout_sec(connect_timeout_sec)
        self._ready: InteractionReady | None = None
        self._last_message: InteractionMessage | None = None
        self._ended = False

        self._started = False
        """A start was attempted, whether or not it reached `interaction_ready`."""

        self._reading = False
        """A receive is in flight: a second reader would split the stream."""

        self._open_tool_calls: set[str] = set()
        """`call_id`s of `function` calls waiting for a result."""

    async def __aenter__(self) -> AsyncRealtimeInteractionWebRTCSession:
        """Open the peer connection and return once the server reports `interaction_ready`."""
        if self._started:
            raise SonioxRealtimeError(
                "This session has started already. A session is never reused: resume the"
                " interaction instead."
            )
        self._started = True
        try:
            # The peer connection exists before the offer goes out, so a
            # refused offer or a data channel that never opens leaves it, its
            # TURN allocation and its ICE tasks running unless it is closed.
            await self._connection.open(self._connect_timeout_sec)
            self._ready = await self._await_ready()
            return self
        except SonioxError:
            await self.close()
            raise
        except BaseException as exc:
            # BaseException, so a cancelled connect leaves no peer connection
            # open and no interaction running on the server.
            await self.close()
            if isinstance(exc, Exception):
                raise SonioxRealtimeError(
                    f"Failed to start the interaction at {self._connection.url}: {exc}"
                ) from exc
            raise

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Send `stop` and close the peer connection, without waiting for a reply."""
        _ = (exc_type, exc, tb)
        try:
            if self._connection.is_open and not self._ended:
                await self.stop()
        except Exception:
            pass
        finally:
            await self.close()

    enter = __aenter__
    aenter = __aenter__

    async def close(self) -> None:
        """Drop the peer connection without sending `stop`."""
        self._ended = True
        await self._connection.close()

    @property
    def ended(self) -> bool:
        """
        The interaction has ended, so nothing more can be sent on it.

        True once the server sent `interaction_ended` or `error`, and once the
        connection died. `last_message` says why. A task that sends audio asks
        this instead of catching a failed send.
        """
        return self._ended

    @property
    def interaction_id(self) -> str:
        """The interaction this peer connection carries, from `interaction_ready`."""
        return self._require_ready().interaction_id

    @property
    def input_format(self) -> InputAudioFormat:
        """The format of the audio to send. The server fixes it for this transport."""
        return self._require_ready().input_format

    @property
    def input_sample_rate(self) -> InteractionSampleRate | None:
        """16000 Hz on this transport, as `interaction_ready` states it."""
        return self._require_ready().input_sample_rate

    @property
    def input_num_channels(self) -> int | None:
        """One channel on this transport, as `interaction_ready` states it."""
        return self._require_ready().input_num_channels

    @property
    def output_format(self) -> OutputAudioFormat:
        """The format of Omnio's audio."""
        return self._require_ready().output_format

    @property
    def output_sample_rate(self) -> InteractionSampleRate:
        """48000 Hz on this transport, as `interaction_ready` states it."""
        return self._require_ready().output_sample_rate

    @property
    def agent_audio(self) -> MediaStreamTrack:
        """
        Omnio's speech, as the track of the peer connection.

        The audio does not arrive as messages on this transport: play this
        track, or publish it to wherever the user listens. It is an aiortc
        track of 48 kHz frames, and `recv()` waits for the next one. Something
        must take them for the whole interaction, or they pile up.
        """
        return self._connection.agent_audio

    async def send_audio(self, chunk: bytes) -> None:
        """
        Send a chunk of the user's audio, 20 to 100 ms of it.

        The transport fixes the format: 16 kHz mono 16-bit little-endian, so a
        20 ms chunk is 640 bytes. Send it as a microphone would, in real time.

        The session puts the audio on its outgoing track. Send for the whole
        interaction, silence and Omnio's turns included.
        """
        await self._send_audio(chunk)

    async def send_user_text(self, text: str) -> None:
        """Send text the user typed. The interaction needs `typing_enabled`."""
        await self._send_json(UserTextMessage(text=text).model_dump())

    async def send_event(
        self,
        content: str,
        *,
        source: EventSource,
        allow_interrupting_user: bool = False,
    ) -> None:
        """Report what happened. Needs `user_events_enabled` or `system_events_enabled`."""
        await self._send_json(
            EventMessage(
                content=content,
                source=source,
                allow_interrupting_user=allow_interrupting_user,
            ).model_dump()
        )

    async def send_state(self, name: str, content: str | None) -> None:
        """Report what the user sees or has selected now, under a name of your own."""
        await self._send_json(StateMessage(name=name, content=content).model_dump())

    async def send_tool_result(
        self,
        call_id: str,
        *,
        result: str | None = None,
        error: str | None = None,
    ) -> None:
        """Answer a `tool_call` with its outcome. Set exactly one of the two."""
        # The message first: a result that is neither a result nor an error is
        # the caller's own mistake, whatever call it was meant to answer.
        message = ToolResultMessage(call_id=call_id, result=result, error=error)
        self._refuse_an_unanswerable_call(call_id)
        await self._send_json(message.model_dump(exclude_none=True))

    async def stop_agent_output(self) -> None:
        """Stop Omnio's speech without ending the interaction, for a skip button."""
        await self._send_json({"type": "stop_agent_output"})

    async def stop(self) -> None:
        """End the interaction."""
        await self._send_json({"type": "stop"})

    async def receive_message(self) -> InteractionMessage | None:
        """
        Wait for the next message, or None once the interaction has ended.

        Raises when the connection closes before `interaction_ended`: the
        interaction does not reconnect, and a quiet end would read as a
        finished conversation.
        """
        return await self._receive(None)

    async def receive_messages(self) -> AsyncIterator[InteractionMessage]:
        """
        Yield each message of the data channel, until the interaction ends.

        An `ice_restart` is yielded like any other message. Moving the
        interaction to a new network path is the caller's to do: aiortc offers
        no ICE restart, so the server ends the interaction about ten seconds
        after it loses the path, and the way to carry on is to resume it.
        docs: omnio/webrtc.mdx#recover-from-a-network-change
        """
        while True:
            message = await self.receive_message()
            if message is None:
                break
            yield message

    async def handle_messages(
        self, handler: Callable[[InteractionMessage], Awaitable[None]]
    ) -> None:
        """Call `handler` with each message, until the interaction ends."""
        async for message in self.receive_messages():
            await handler(message)

    @property
    def last_message(self) -> InteractionMessage | None:
        """The message received last, for the end reason after the loop."""
        return self._last_message

    def _require_ready(self) -> InteractionReady:
        if self._ready is None:
            raise SonioxRealtimeError("The interaction is not connected")
        return self._ready

    async def _await_ready(self) -> InteractionReady:
        try:
            message = await self._receive(self._connect_timeout_sec)
        except TimeoutError as exc:
            raise SonioxRealtimeError(
                f"The interaction did not start: no interaction_ready within "
                f"{self._connect_timeout_sec} seconds"
            ) from exc
        if isinstance(message, InteractionReady):
            return message
        raise SonioxRealtimeError(f"The interaction did not start: {why_not_ready(message)}")

    def _claim_the_reader(self) -> None:
        # Two tasks reading one socket is the library's own error, in its own
        # words, and on the data channel it is no error at all: the two split
        # the stream between them.
        if self._reading:
            raise SonioxRealtimeError(
                "Something else is already reading this interaction. Read its messages"
                " in one place, and pass them to the others."
            )
        self._reading = True

    async def _receive(self, timeout_sec: float | None) -> InteractionMessage | None:
        self._claim_the_reader()
        try:
            return await self._receive_once(timeout_sec)
        finally:
            self._reading = False

    async def _receive_once(self, timeout_sec: float | None) -> InteractionMessage | None:
        if not self._connection.is_open:
            if self._ended:
                return None
            raise SonioxRealtimeError("The interaction is not connected")
        try:
            raw = await self._connection.recv(timeout_sec)
        except SonioxError:
            # A sender loop reads `ended` rather than catching this.
            self._ended = True
            raise
        if raw is None:
            if self._ended:
                return None
            # No `interaction_ended`, so the connection died rather than the
            # interaction finishing, and an interaction does not reconnect.
            self._ended = True
            raise SonioxRealtimeError("The connection closed before the interaction ended")
        try:
            message = validate_interaction_message(raw)
        except ValidationError as exc:
            raise SonioxRealtimeError(
                f"The server sent a message this release cannot read: {exc}"
            ) from exc
        self._last_message = message
        if isinstance(message, InteractionError):
            # An `error` is terminal: the server closes the connection after
            # it. docs: api-reference/interactions/websocket-api.mdx#error
            self._ended = True
            raise SonioxRealtimeError(
                f"{message.error_message} ({message.error_type})",
                error_type=message.error_type,
                error_code=message.error_code,
                request_id=message.request_id,
            )
        if isinstance(message, ToolCall):
            # Which calls are waiting for a result: the server ignores a
            # result for any other, and says nothing about it.
            self._open_tool_calls.add(message.call_id)
        if isinstance(message, (ToolCancel, ToolResult)):
            self._open_tool_calls.discard(message.call_id)
        if message.type == "interaction_ended":
            self._ended = True
        return message

    def _refuse_if_ended(self) -> None:
        # The send would fail anyway, with the socket's own words: a caller
        # reading "Failed to send" cannot tell an ended interaction from a
        # broken network, and the reason is in hand.
        if self._ended:
            raise SonioxRealtimeError(
                f"The interaction has ended: {why_it_ended(self._last_message)}"
            )

    def _refuse_an_unanswerable_call(self, call_id: str) -> None:
        # The server ignores a result for a call that is not waiting for one,
        # so the mistake costs the whole `timeout_seconds` in silence and
        # leaves nothing to read.
        if call_id not in self._open_tool_calls:
            raise SonioxValidationError(
                f"No tool call {call_id!r} is waiting for a result. Waiting:"
                f" {sorted(self._open_tool_calls)}. Answer a call with its call_id,"
                " not its name."
            )
        self._open_tool_calls.discard(call_id)

    async def _send_json(self, message: dict[str, object]) -> None:
        self._refuse_if_ended()
        if not self._connection.is_open:
            raise SonioxRealtimeError("The interaction is not connected")
        try:
            await self._connection.send_json(message)
        except Exception as exc:
            raise SonioxRealtimeError("Failed to send to the interaction") from exc

    async def _send_audio(self, chunk: bytes) -> None:
        if not self._connection.is_open:
            raise SonioxRealtimeError("The interaction is not connected")
        try:
            await self._connection.send_audio(chunk)
        except Exception as exc:
            raise SonioxRealtimeError("Failed to send to the interaction") from exc
