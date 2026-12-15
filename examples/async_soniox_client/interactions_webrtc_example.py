import asyncio

from soniox.client import AsyncSonioxClient
from soniox.types import (
    AgentOpening,
    AgentOutputEnd,
    AgentOutputText,
    InteractionConfig,
    PlaybackPosition,
)

MODEL = "omnio-v1"
VOICE = "Daniel"
QUESTION = "Three days in Ljubljana in May. What should I pack?"
# The transport fixes the microphone format: 16 kHz mono 16-bit, little-endian.
# A 20 ms frame is 320 samples, so 640 bytes.
SILENCE_20MS = b"\x00\x00" * 320


async def main() -> None:
    client = AsyncSonioxClient()
    # WebRTC is reached through the REST create, which answers with the URL to
    # offer to and the TURN servers to use, for this transport and no other.
    # `connect()` is the WebSocket.
    created = await client.interactions.create(
        config=InteractionConfig(
            model=MODEL,
            instructions="You are a terse travel clerk. Answer in one short sentence.",
            voice=VOICE,
            opening=AgentOpening(text="Where would you like to go?"),
            typing_enabled=True,  # this example types to Omnio instead of speaking
            transport="webrtc",
        ),
    )
    assert created.webrtc_url is not None
    async with client.realtime.interactions.join_webrtc(
        webrtc_url=created.webrtc_url,
        temp_api_key=created.temp_api_key,
        ice_servers=created.ice_servers,
    ) as session:
        # The peer connection carries the audio, so nothing here reports a
        # playback position: the server knows what it sent down the track and
        # tells the client with `playback_position`.
        async def send_microphone() -> None:
            while True:
                await session.send_audio(SILENCE_20MS)
                await asyncio.sleep(0.02)  # real time, as a microphone would

        async def play_agent_audio() -> None:
            # The agent's voice, as an aiortc track of 48 kHz Opus frames.
            # Something must take the frames or they pile up: play them, or
            # publish the track to wherever the user listens.
            while True:
                await session.agent_audio.recv()  # pyright: ignore[reportUnknownMemberType]

        microphone = asyncio.create_task(send_microphone())
        speaker = asyncio.create_task(play_agent_audio())
        try:
            asked = False
            async for message in session.receive_messages():
                if isinstance(message, AgentOutputText):
                    print(message.text, end="", flush=True)
                elif isinstance(message, PlaybackPosition):
                    print(f"\nplayed {message.played_s:.2f}s of output {message.output_index}")
                elif isinstance(message, AgentOutputEnd):
                    if asked:
                        await session.stop()
                    else:
                        await session.send_user_text(QUESTION)
                        asked = True
        finally:
            microphone.cancel()
            speaker.cancel()
            await asyncio.gather(microphone, speaker, return_exceptions=True)

    print("Ended:", session.last_message)


asyncio.run(main())
