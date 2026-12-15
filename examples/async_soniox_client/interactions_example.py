import asyncio

from soniox.client import AsyncSonioxClient
from soniox.types import (
    AgentOpening,
    AgentOutputAudio,
    AgentOutputEnd,
    AgentOutputHeard,
    AgentOutputText,
    InteractionConfig,
    OutputAudioFormat,
)
from soniox.utils import output_file_for_audio_format

MODEL = "omnio-v1"
VOICE = "Daniel"
AUDIO_FORMAT: OutputAudioFormat = "pcm_s16le"
SAMPLE_RATE = 24000
QUESTION = "Three days in Ljubljana in May. What should I pack?"


async def main() -> None:
    client = AsyncSonioxClient()
    output_file = output_file_for_audio_format(AUDIO_FORMAT, "interactions_async")
    config = InteractionConfig(
        model=MODEL,
        instructions="You are a terse travel clerk. Answer in one short sentence.",
        voice=VOICE,
        opening=AgentOpening(text="Where would you like to go?"),
        typing_enabled=True,  # this example types to Omnio instead of speaking
        output_audio_format=AUDIO_FORMAT,
        output_sample_rate=SAMPLE_RATE,
    )
    # Omnio needs to know how much of each output the user heard, or it assumes
    # the user heard none of it and repeats itself after an interruption. This
    # example writes the audio to a file rather than playing it, so it asks the
    # session to report the position as if the audio played in real time from
    # the moment it arrived. An application with a speaker leaves
    # `simulate_playback` off and calls `report_position` from its player.
    # docs: omnio/playback-and-interruptions.mdx
    async with client.realtime.interactions.connect(
        config=config, simulate_playback=True
    ) as session:
        with output_file.open("wb") as audio_file:
            asked = False
            async for message in session.receive_messages():
                if isinstance(message, AgentOutputText):
                    print(message.text, end="", flush=True)
                elif isinstance(message, AgentOutputAudio):
                    audio_file.write(message.audio_bytes())
                elif isinstance(message, AgentOutputEnd):
                    # All of the audio has arrived, and the simulated playback
                    # is still running: wait for it, as a listener would, so
                    # Omnio records the whole output as heard.
                    await asyncio.sleep(await session.playback_remaining_s(message.output_index))
                    if asked:
                        await session.stop()
                    else:
                        await session.send_user_text(QUESTION)
                        asked = True
                elif isinstance(message, AgentOutputHeard):
                    # The part of the output Omnio recorded as heard, which is
                    # what the session's position reports told it.
                    print(f"\nheard: {message.text}")

    print(f"Audio written to {output_file} ({SAMPLE_RATE} Hz, 16-bit mono)")
    print("Ended:", session.last_message)


asyncio.run(main())
