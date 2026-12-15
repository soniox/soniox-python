END_AUDIO = ""
"""An empty text frame ends the audio; `b""` is an empty audio chunk and does not."""

MAX_TTS_STREAMS_PER_CONNECTION = 5
TTS_STREAM_EVENT_TIMEOUT_SEC = 60.0
TTS_KEEP_ALIVE_INTERVAL_SEC = 25.0

SIMULATED_POSITION_INTERVAL_SEC = 0.25
"""The server asks for a playback position about every 250 ms."""

WEBRTC_DATA_CHANNEL_LABEL = "interactions"
"""The label the server expects on a WebRTC interaction's data channel."""

WEBRTC_INPUT_SAMPLE_RATE = 16000
"""The rate of the audio a client sends over WebRTC, mono. The transport fixes it."""

MAX_AUDIO_MESSAGE_BYTES = 65536
"""The server's cap on one audio message. Over it the interaction ends."""
