import asyncio
import time

from soniox.client import AsyncSonioxClient
from soniox.types import (
    AgentOpening,
    AgentOutputAudio,
    AgentOutputCancel,
    AgentOutputEnd,
    AgentOutputHeard,
    AgentOutputText,
    InteractionConfig,
    OutputAudioFormat,
)

MODEL = "omnio-v1"
VOICE = "Daniel"
AUDIO_FORMAT: OutputAudioFormat = "pcm_s16le"
SAMPLE_RATE = 24000
BYTES_PER_SECOND = SAMPLE_RATE * 2
QUESTION = "Three days in Ljubljana in May. What should I pack?"
REPORT_EVERY_SEC = 0.25  # how often the client reports, as the documentation asks
AUDIO_ENDED = b""  # what this example's backend sends its player at the end of an output


async def main() -> None:
    client = AsyncSonioxClient()
    config = InteractionConfig(
        model=MODEL,
        instructions="You are a terse travel clerk. Answer in one short sentence.",
        voice=VOICE,
        opening=AgentOpening(text="Where would you like to go?"),
        typing_enabled=True,  # this example types to Omnio instead of speaking
        output_audio_format=AUDIO_FORMAT,
        output_sample_rate=SAMPLE_RATE,
    )
    # What the client is sent, and what it sends back.
    to_player: asyncio.Queue[tuple[int, bytes | None]] = asyncio.Queue()
    positions: asyncio.Queue[tuple[int, float, bool]] = asyncio.Queue()

    # This backend forwards Omnio's audio to a client that plays it: a browser,
    # or a phone. The client plays, so the client knows the position, and it
    # sends that back here. `report_position` passes each one on, and Omnio
    # continues from the last word the user heard. Without the reports Omnio
    # records every output as unheard and repeats itself after an interruption.
    # `simulate_playback` stays off, because this session has a real position
    # to pass on, and the two reports would disagree.
    # docs: omnio/playback-and-interruptions.mdx
    async with client.realtime.interactions.connect(config=config) as session:

        async def player() -> None:
            # Stands in for the client that plays: a browser, or a phone. The
            # playhead follows the clock, and stops where the audio in hand
            # stops: a player cannot play what has not arrived.
            # NOTE: one output plays at a time here, which is all this example
            # makes Omnio send. A client that is sent the next output while
            # still playing the one before it keeps a playhead for each.
            output_index: int | None = None
            buffered_s = played_s = 0.0
            audio_ended = False
            last_tick = last_report = time.monotonic()
            while True:
                try:
                    index, chunk = to_player.get_nowait()
                except asyncio.QueueEmpty:
                    # A `get` with a timeout would drop the chunk that arrives
                    # as the timeout fires.
                    await asyncio.sleep(0.05)
                else:
                    if index != output_index:
                        output_index, buffered_s, played_s = index, 0.0, 0.0
                        audio_ended = False
                    if chunk is None:
                        # Omnio stopped this output: the speaker goes quiet
                        # where it is, and that position is the final one.
                        positions.put_nowait((index, played_s, True))
                        output_index = None
                        continue
                    if chunk == AUDIO_ENDED:
                        audio_ended = True
                    buffered_s += len(chunk) / BYTES_PER_SECOND
                now = time.monotonic()
                played_s = min(played_s + (now - last_tick), buffered_s)
                last_tick = now
                if output_index is None:
                    continue
                played_out = audio_ended and played_s >= buffered_s
                if played_out or now - last_report >= REPORT_EVERY_SEC:
                    positions.put_nowait((output_index, played_s, played_out))
                    last_report = now
                    if played_out:
                        output_index = None

        async def relay_positions() -> None:
            # The client's reports go out while Omnio is still speaking, so
            # they cannot wait for the reading loop below to come round.
            asked = False
            while True:
                output_index, played_s, done = await positions.get()
                await session.report_position(output_index, played_s, done=done)
                if not done:
                    continue
                # The client has finished with this output, played out or cut
                # off, which is when this backend takes its next turn.
                if asked:
                    await session.stop()
                else:
                    await session.send_user_text(QUESTION)
                    asked = True

        playing = asyncio.create_task(player())
        relaying = asyncio.create_task(relay_positions())
        try:
            async for message in session.receive_messages():
                if isinstance(message, AgentOutputText):
                    print(message.text, end="", flush=True)
                elif isinstance(message, AgentOutputAudio):
                    # A real backend forwards these bytes over its own
                    # connection to the client. Here the player only times
                    # them. A message that carries timestamps and no audio is
                    # not the end of one.
                    audio = message.audio_bytes()
                    if audio:
                        to_player.put_nowait((message.output_index, audio))
                elif isinstance(message, AgentOutputEnd):
                    to_player.put_nowait((message.output_index, AUDIO_ENDED))
                elif isinstance(message, AgentOutputCancel):
                    to_player.put_nowait((message.output_index, None))
                elif isinstance(message, AgentOutputHeard):
                    # Follows any cancel, `stop` included: the part of the
                    # output the reports above convinced Omnio the user heard.
                    # docs: api-reference/interactions/websocket-api.mdx#agent_output_heard
                    print(f"\nheard: {message.text}")
        finally:
            playing.cancel()
            relaying.cancel()
            await asyncio.gather(playing, relaying, return_exceptions=True)

    print("Ended:", session.last_message)


asyncio.run(main())
