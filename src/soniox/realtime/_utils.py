from __future__ import annotations

import asyncio
import concurrent.futures as futures
import threading
import time
from collections.abc import Awaitable, Callable, Container, Coroutine
from typing import Any, TypeVar

from ..errors import SonioxRealtimeError, SonioxValidationError
from ..types.interactions import InteractionEnded, InteractionError, InteractionMessage

T = TypeVar("T")

KEEP_ALIVE_INTERVAL_SEC: float = 5.0
DEFAULT_CONNECT_TIMEOUT_SEC: float = 10.0

INTERRUPT_POLL_SEC: float = 0.2
"""How long a sync call waits on the loop at a time, so Ctrl-C still lands."""

_OUTPUT_BYTES_PER_SAMPLE = {"pcm_f32le": 4, "pcm_s16le": 2, "wav": 2, "mulaw": 1, "alaw": 1}


def output_bytes_per_second(audio_format: str, sample_rate: int) -> int:
    """
    How many bytes one second of Omnio's audio takes, for simulated playback.

    A compressed format has no such number: its bytes say nothing about how
    long they play. Simulated playback refuses those, so the caller reports
    the position of its own decoder instead. `wav` counts its 44-byte header
    as audio, which is under a millisecond at every rate the server offers.
    """
    validate_format_can_be_timed(audio_format)
    return _OUTPUT_BYTES_PER_SAMPLE[audio_format] * sample_rate


def validate_format_can_be_timed(audio_format: str) -> None:
    if audio_format not in _OUTPUT_BYTES_PER_SAMPLE:
        raise SonioxValidationError(
            f"simulate_playback cannot time {audio_format!r} audio. Use one of "
            f"{', '.join(sorted(_OUTPUT_BYTES_PER_SAMPLE))}, or report the position "
            "your player gives you."
        )


DEFAULT_IDLE_TIMEOUT_MS: int = 20000
"""
The server's idle timeout when the start request does not ask for one.

It is also how long a stream waits to be continued, counted from when the
server notices the connection failed - on a silent drop, our last message.
"""


def why_not_ready(message: InteractionMessage | None) -> str:
    if message is None:
        return "the connection closed with nothing on it"
    if isinstance(message, InteractionEnded):
        # The reason is the whole answer here: `rejected` for a config the
        # server refused, `max_duration` for an interaction that ran out.
        return f"the server ended the interaction ({message.reason})"
    return f"the server sent {message.type}"


def why_it_ended(message: InteractionMessage | None) -> str:
    if isinstance(message, InteractionEnded):
        return message.reason if message.message is None else f"{message.reason}, {message.message}"
    if isinstance(message, InteractionError):
        return f"{message.error_message} ({message.error_type})"
    return "the connection closed"


def validate_connect_timeout_sec(timeout_sec: float) -> float:
    """Validate a realtime WebSocket connect timeout."""
    if timeout_sec <= 0:
        raise SonioxValidationError("connect_timeout_sec must be greater than zero")
    return timeout_sec


class KeepaliveThread:
    """
    Background thread that periodically invokes a callback until stopped.
    """

    def __init__(self, callback: Callable[[], None], interval: float) -> None:
        """
        Args:
            callback:
                Callable invoked on each tick. If it raises, the loop exits.
            interval:
                Seconds between ticks.
        """
        self._callback = callback
        self._interval = interval
        self._stop_event = threading.Event()
        self._thread = threading.Thread(
            target=self._loop,
            name="soniox-keepalive",
            daemon=True,
        )

    def start(self) -> None:
        """Start the background thread."""
        self._thread.start()

    def stop(self) -> None:
        """Signal the thread to stop and block until it exits."""
        self._stop_event.set()
        self._thread.join()

    def _loop(self) -> None:
        while not self._stop_event.wait(timeout=self._interval):
            try:
                self._callback()
            except Exception:
                break


class KeepaliveTask:
    """
    Async background task that periodically invokes a callback until stopped.
    """

    def __init__(self, callback: Callable[[], Awaitable[None]], interval: float) -> None:
        """
        Args:
            callback:
                Coroutine function invoked on each tick. If it raises, the loop exits.
            interval:
                Seconds between ticks.
        """
        self._callback = callback
        self._interval = interval
        self._stop_event = asyncio.Event()
        self._task: asyncio.Task[None] | None = None

    def start(self) -> None:
        """Schedule the background task on the running event loop."""
        self._task = asyncio.create_task(self._loop(), name="soniox-keepalive")

    async def stop(self) -> None:
        """Signal the task to stop and wait for it to finish."""
        self._stop_event.set()
        if self._task is not None:
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    async def _loop(self) -> None:
        while True:
            try:
                # No shield: wait_for cancels what it waits on, and a shield
                # survives that cancel, so every tick would leave an Event
                # waiter and a task behind. At four ticks a second that is
                # 14,000 of each in an hour.
                await asyncio.wait_for(self._stop_event.wait(), timeout=self._interval)
                break
            except TimeoutError:
                pass
            try:
                await self._callback()
            except Exception:
                break


def validate_no_running_event_loop() -> None:
    """
    Stop a sync session from opening inside a coroutine.

    Its calls block the thread they are made on, and in a coroutine that
    thread is running the caller's event loop: everything else on that loop
    stops, and the symptom is a hang with no error.
    """
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return
    raise SonioxValidationError(
        "This session blocks the thread it runs on, which here is running an event loop. "
        "Use AsyncSonioxClient from async code."
    )


class EventLoopThread:
    """
    An event loop running on a thread of its own.

    A sync caller uses this to drive code that only exists as async: aiortc
    has no sync half, so the sync WebRTC session wraps the async one here.
    Starting it spawns one thread and one event loop; stopping it ends both.
    The session that starts it joins it in `close`, so no loop outlives the
    session that owns it.

    Nothing exists until `start`. A loop holds a socket pair from the moment
    it is made, and a session the caller builds and drops never starts one.
    """

    def __init__(self, name: str) -> None:
        self._name = name
        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None

    def _run(self, loop: asyncio.AbstractEventLoop) -> None:
        asyncio.set_event_loop(loop)
        loop.run_forever()

    def start(self) -> None:
        loop = asyncio.new_event_loop()
        self._loop = loop
        self._thread = threading.Thread(
            target=self._run,
            args=(loop,),
            name=self._name,
            daemon=True,
        )
        self._thread.start()

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def run(self, coro: Coroutine[Any, Any, T]) -> T:
        """
        Run a coroutine on the loop and return what it returns, here.

        The wait runs in short steps. A signal reaches this thread only
        between waits, so one long wait on a stalled connection leaves the
        caller no Ctrl-C and no way out but killing the process. Whatever
        stops the wait - an interrupt, or the caller's own timeout - cancels
        the coroutine, which is what lets the session close the connection.
        """
        assert self._loop is not None
        future = asyncio.run_coroutine_threadsafe(coro, self._loop)
        while True:
            try:
                return future.result(timeout=INTERRUPT_POLL_SEC)
            except TimeoutError:
                if future.done():
                    raise  # the coroutine's own TimeoutError, not this wait
                if not self.is_running:
                    # Another thread closed the session. The loop will never
                    # run this coroutine, so waiting for it never ends.
                    _ = future.cancel()
                    raise SonioxRealtimeError("The interaction is not connected") from None
            except (asyncio.CancelledError, futures.CancelledError):
                # Closing the session cancels what the loop was running. The
                # two CancelledError classes are not the same one: the future
                # raises concurrent.futures', the coroutine asyncio's.
                raise SonioxRealtimeError("The interaction is not connected") from None
            except BaseException:
                _ = future.cancel()
                raise

    def stop(self) -> None:
        """End what the loop is still running, then the loop, then the thread."""
        if self._loop is None:
            return
        if self._thread is not None and self._thread.is_alive():
            try:
                self.run(self._end_everything())
            except Exception:
                pass  # closing is the one thing that must not fail
            self._loop.call_soon_threadsafe(self._loop.stop)
            self._thread.join()
        self._loop.close()

    async def _end_everything(self) -> None:
        # A loop closed with a task still pending prints "Task was destroyed
        # but it is pending" from the collector, long after the session went.
        current = asyncio.current_task()
        pending = [task for task in asyncio.all_tasks() if task is not current]
        for task in pending:
            _ = task.cancel()
        _ = await asyncio.gather(*pending, return_exceptions=True)


class _Output:
    """One agent output, as the simulation sees it."""

    def __init__(self) -> None:
        self.audio_s = 0.0
        """Seconds of this output's audio the server has sent."""

        self.played_s = 0.0
        """Seconds of it a player would have played by now."""

        self.audio_ended = False


class SimulatedPlayback:
    """
    The simulated playback of one interaction's outputs.

    The caller feeds it every chunk of audio and asks it what to report. It
    does no I/O and knows nothing of the connection: the session sends the
    reports and owns which outputs the server cancelled.

    One player plays one output at a time. The server sends the next output
    while the client is still playing the one before it, so the outputs form a
    queue: the playhead moves through them in order, and only while there is
    audio to play. Wall time with no audio in hand plays nothing, because a
    player that has run out of audio is waiting, not playing.
    docs: omnio/playback-and-interruptions.mdx
    """

    def __init__(self, *, audio_format: str, sample_rate: int) -> None:
        self._bytes_per_second = output_bytes_per_second(audio_format, sample_rate)
        self._outputs: dict[int, _Output] = {}

        self._dropped: set[int] = set()
        """Outputs whose final report has gone out: their audio is history."""
        self._played_up_to: float | None = None
        """When the playhead last moved. None until the first audio arrives."""

    def add_audio(self, output_index: int, audio_bytes: int) -> None:
        """
        Record a chunk of an output's audio, as the bytes the server sent.

        A message that carries timestamps and no audio starts nothing: an
        output with no audio in it has no playback to simulate.
        """
        if audio_bytes == 0:
            return
        if output_index in self._dropped:
            # The output's final report has gone out, so nobody is waiting to
            # hear this. Taking it back would put unplayed audio at the head of
            # the queue, where it stops every output behind it from advancing.
            return
        self._play_up_to_now()
        output = self._outputs.get(output_index)
        if output is None:
            output = self._outputs[output_index] = _Output()
        output.audio_s += audio_bytes / self._bytes_per_second
        if self._played_up_to is None:
            self._played_up_to = time.monotonic()

    def audio_ended(self, output_index: int) -> None:
        """
        Record that the server has sent all of an output's audio.

        Until then the audio in hand is all that has arrived, not all there
        is, so a gap between chunks must not read as the end of the output.
        docs: api-reference/interactions/websocket-api.mdx#agent_output_end
        """
        output = self._outputs.get(output_index)
        if output is not None:
            output.audio_ended = True

    def _play_up_to_now(self) -> None:
        """Play the queue forward to now, one output at a time, in order."""
        if self._played_up_to is None:
            return
        now = time.monotonic()
        seconds = now - self._played_up_to
        self._played_up_to = now
        for output_index in sorted(self._outputs):
            if seconds <= 0.0:
                return
            output = self._outputs[output_index]
            unplayed_s = output.audio_s - output.played_s
            if unplayed_s <= 0.0:
                if output.audio_ended:
                    continue  # played out, so the next output starts here
                return  # the player has run out of this output's audio
            played_s = min(seconds, unplayed_s)
            output.played_s += played_s
            seconds -= played_s
            if seconds > 0.0 and not output.audio_ended:
                # Time is left over, so this output's audio ran out inside this
                # step. One player plays one output at a time, and the rest of
                # the time passed with nothing to play.
                return

    def reports(self, cancelled: Container[int]) -> list[tuple[int, float, bool]]:
        """
        What to report now for each output still playing.

        Returns `(output_index, played_s, done)`, where `done` means the
        output has played out, or the server cancelled it and the player would
        have stopped. Reporting is the caller's to do, so nothing is forgotten
        here until it calls `drop`.
        """
        self._play_up_to_now()
        return [
            (
                output_index,
                output.played_s,
                (output.audio_ended and output.played_s >= output.audio_s)
                or output_index in cancelled,
            )
            for output_index, output in self._outputs.items()
        ]

    def final_reports(self) -> list[tuple[int, float, bool]]:
        """
        What to report for every output left, as a player that stops now.

        A caller that closes the session mid-output stops the playback, and
        the server needs the position it stopped at.
        """
        self._play_up_to_now()
        return [
            (output_index, output.played_s, True) for output_index, output in self._outputs.items()
        ]

    def drop(self, output_index: int) -> None:
        """Forget an output, once its final report has reached the server."""
        self._outputs.pop(output_index, None)
        self._dropped.add(output_index)

    def remaining_s(self, output_index: int) -> float:
        """
        Seconds until an output has played out, the queue ahead of it included.

        Zero for an output that has finished, and for one the server has not
        finished sending, as much of it as has arrived.
        """
        self._play_up_to_now()
        if output_index not in self._outputs:
            return 0.0
        return sum(
            max(output.audio_s - output.played_s, 0.0)
            for index, output in self._outputs.items()
            if index <= output_index
        )
