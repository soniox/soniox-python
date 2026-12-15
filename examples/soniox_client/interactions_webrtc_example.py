import threading
import time

from soniox.client import SonioxClient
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


def main() -> None:
    client = SonioxClient()
    # WebRTC is reached through the REST create, which answers with the URL to
    # offer to and the TURN servers to use, for this transport and no other.
    # `connect()` is the WebSocket.
    created = client.interactions.create(
        config=InteractionConfig(
            model=MODEL,
            instructions="You are a terse travel clerk. Answer in one short sentence.",
            voice=VOICE,
            opening=AgentOpening(text="Where would you like to go?"),
            typing_enabled=True,  # this example types to Omnio instead of speaking
            transport="webrtc",
        ),
    )
    # This session runs an event loop on a thread of its own, because WebRTC
    # here is aiortc, which is async code. The microphone below is a thread of
    # this program's own, which is what a sync caller has instead of a task.
    assert created.webrtc_url is not None
    with client.realtime.interactions.join_webrtc(
        webrtc_url=created.webrtc_url,
        temp_api_key=created.temp_api_key,
        ice_servers=created.ice_servers,
    ) as session:
        stop_sending = threading.Event()

        def send_microphone() -> None:
            while not stop_sending.is_set():
                session.send_audio(SILENCE_20MS)
                time.sleep(0.02)  # real time, as a microphone would

        def play_agent_audio() -> None:
            # The agent's voice, 48 kHz stereo 16-bit, the channels
            # interleaved. Each chunk is waited for, which is why this has a
            # thread: write them to the speaker, or wherever the user listens.
            played = 0
            for chunk in session.receive_audio_chunks():
                played += len(chunk)
            print(f"\nplayed {played} bytes of audio")

        microphone = threading.Thread(target=send_microphone, daemon=True)
        microphone.start()
        speaker = threading.Thread(target=play_agent_audio, daemon=True)
        speaker.start()
        try:
            asked = False
            for message in session.receive_messages():
                if isinstance(message, AgentOutputText):
                    print(message.text, end="", flush=True)
                elif isinstance(message, PlaybackPosition):
                    print(f"\nplayed {message.played_s:.2f}s of output {message.output_index}")
                elif isinstance(message, AgentOutputEnd):
                    if asked:
                        session.stop()
                    else:
                        session.send_user_text(QUESTION)
                        asked = True
        finally:
            stop_sending.set()
            microphone.join()

    # Joined after the close, not inside the block: closing is what ends the
    # chunks when the track has not ended on its own.
    speaker.join()

    print("Ended:", session.last_message)


main()
