from __future__ import annotations

import json
from base64 import b64decode
from enum import Enum
from typing import Self, get_args

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .api import (
    LanguageCode,
    RealtimeSTTAudioFormat,
    RealtimeSTTRawFormat,
    StructuredContextInput,
    TranslationConfigInput,
    TtsAudioFormat,
    TtsBitrate,
    TtsSampleRate,
)
from .common import Token

_RAW_FORMAT_VALUES = set(get_args(RealtimeSTTRawFormat))


class RealtimeEvent(BaseModel):
    """Event payload received from the realtime STT websocket."""

    model_config = ConfigDict(extra="allow")

    type: str | None = None
    """Protocol message type, for messages that are not a transcription result."""

    seq: int | None = None
    """Position of this response in the stream, when reconnect is enabled."""

    id: int | None = None
    """The id of the ping this pong answers."""

    reconnect_token: str | None = None
    """Token that lets a new connection continue this stream."""

    reconnect_url: str | None = None
    """URL to connect to when continuing this stream."""

    last_request: int | None = None
    """How many of our messages the server received, in a `reconnected` message."""

    tokens: list[Token] = Field(default=[])
    """Tokens in this result."""

    final_audio_proc_ms: int | None = None
    """Milliseconds of audio that have been finalized."""

    total_audio_proc_ms: int | None = None
    """Total milliseconds of audio processed."""

    finished: bool = False
    """Whether this is the final result (session ending)."""

    error_code: int | None = None
    """Error code if the realtime operation failed."""

    error_type: str | None = None
    """
    Which error this is.

    `connection_replaced` means a newer connection continued the stream. The
    stream continues there, so this is the end of this session but not of the
    stream.
    """

    error_message: str | None = None
    """Human-readable description of the error."""

    @classmethod
    def validate_event(cls, raw: str | bytes) -> RealtimeEvent:
        payload = raw.decode("utf-8") if isinstance(raw, bytes | bytearray) else raw
        return cls.model_validate(json.loads(payload))


class RealtimeSTTConfig(BaseModel):
    """Configuration for initiating a realtime transcription session."""

    model: str
    """Speech-to-text model to use."""

    audio_format: RealtimeSTTAudioFormat = "auto"
    """Audio format. Use 'auto' for automatic detection of container formats."""

    num_channels: int | None = None
    """Number of audio channels (required for raw audio formats)."""

    sample_rate: int | None = None
    """Sample rate in Hz (required for PCM formats)."""

    language_hints: list[LanguageCode] | None = None
    """Expected languages in the audio (ISO language codes)."""

    language_hints_strict: bool | None = None
    """When true, recognition is strongly biased toward language hints (best results when using one language in language_hints)."""

    context: StructuredContextInput | None = None
    """Additional context to improve transcription accuracy."""

    enable_speaker_diarization: bool | None = None
    """Enable speaker identification."""

    enable_language_identification: bool | None = None
    """Enable automatic language detection."""

    enable_endpoint_detection: bool | None = None
    """Enable endpoint detection for utterance boundaries."""

    enable_agent_text_input: bool | None = None
    """
    Accept `send_agent_text()` on this session, so words your agent speaks are
    recognized when the user says them back. The model must support it
    (`Model.supports_agent_text_input`), or the server refuses the session.
    """

    enable_reconnect: bool | None = None
    """
    Let the session continue on a new connection when this one drops, without
    losing or repeating any part of the transcript.

    The session then pings the server to notice a drop within seconds, and keeps
    the messages a pong has not confirmed so it can send them again. A
    `reconnected` event among the results says a drop was recovered from; a
    caller that would rather stop there can close the session.
    """

    idle_timeout_ms: int | None = Field(default=None, ge=3000, le=20000)
    """
    How long the server keeps the session when nothing arrives, in
    milliseconds. Between 3000 and 20000; the default is 20000.

    With `enable_reconnect` it is also how long the stream waits to be taken
    over after a drop, and the session paces its pings by it.
    """

    max_endpoint_delay_ms: int | None = Field(default=None, ge=500, le=3000)
    """
    Maximum delay between the end of speech and returned endpoint.
    Allowed values for maximum delay are between 500ms and 3000ms. The default value is 2000ms
    """

    endpoint_sensitivity: float | None = Field(default=None, ge=-1.0, le=1.0)
    """
    Adjusts how likely the model is to emit an endpoint. Higher values make
    endpoints more likely (finalizing sooner); lower values make them less
    likely. Allowed values are between -1.0 and 1.0; the default is 0.0.
    Introduced in the Soniox v5 model; earlier models reject it.
    """

    endpoint_latency_adjustment_level: int | None = Field(default=None, ge=0, le=3)
    """
    Fine-tunes the latency/accuracy trade-off of endpoint detection. Allowed
    values are integers from 0 to 3.
    """

    translation: TranslationConfigInput | None = None
    """Translation configuration."""

    client_reference_id: str | None = Field(default=None, max_length=256)
    """Optional tracking identifier (max 256 chars)."""

    @model_validator(mode="after")
    def _raw_formats_require_rate_and_channels(self) -> Self:
        if self.audio_format not in _RAW_FORMAT_VALUES:
            return self
        missing: list[str] = []
        if self.sample_rate is None:
            missing.append("sample_rate")
        if self.num_channels is None:
            missing.append("num_channels")
        if missing:
            raise ValueError(
                f"audio_format={self.audio_format!r} has no header and requires "
                f"{' and '.join(missing)} to be set explicitly"
            )
        return self


class RealtimeTTSConfig(BaseModel):
    """Configuration for initiating a realtime Text-to-Speech stream."""

    stream_id: str = Field(min_length=1, max_length=256)
    """Client stream identifier unique among active streams on a connection."""

    model: str = Field(min_length=1, max_length=50)
    """Text-to-Speech model to use."""

    language: str = Field(min_length=1, max_length=50)
    """Language code for Text-to-Speech (e.g., "en")."""

    voice: str = Field(min_length=1, max_length=50)
    """Voice identifier to generate speech audio with."""

    audio_format: TtsAudioFormat
    """Requested output audio format."""

    sample_rate: TtsSampleRate | None = Field(default=None)
    """Output sample rate in Hz."""

    bitrate: TtsBitrate | None = Field(default=None)
    """Output bitrate in bits-per-second for compressed formats."""

    speed: float | None = Field(default=None, ge=0.7, le=1.3)
    """Speaking rate multiplier from 0.7 to 1.3; 1.0 (default) is normal speed."""

    reduce_silence: bool | None = None
    """Shorten the pauses between words. Only for models with 'supports_silence_reduction'."""

    return_timestamps: bool | None = None
    """Request character-to-audio timestamps on response events. Defaults to false."""

    client_reference_id: str | None = Field(default=None, max_length=256)
    """Optional tracking identifier (max 256 chars). Ignored with a temporary API key."""


class RealtimeTTSTextMessage(BaseModel):
    """Text chunk message sent over realtime Text-to-Speech websocket."""

    text: str = Field(default="", max_length=5000)
    """Text chunk to generate into speech."""

    text_end: bool = False
    """Whether this message marks the final text chunk for the stream."""

    stream_id: str = Field(min_length=1, max_length=256)
    """Stream identifier the chunk belongs to."""


class RealtimeTTSCancelMessage(BaseModel):
    """Cancel a realtime Text-to-Speech stream."""

    stream_id: str = Field(min_length=1, max_length=256)
    """Stream identifier to cancel."""

    cancel: bool = True
    """Whether to cancel the stream."""


class RealtimeTTSKeepAliveMessage(BaseModel):
    """Keepalive message for realtime Text-to-Speech websocket sessions."""

    keep_alive: bool = True
    """Whether to send a keepalive control message."""


class TtsTimestamps(BaseModel):
    """Character-to-audio alignment attached to realtime Text-to-Speech events.

    The three arrays are parallel and equal-length: each index maps one character
    of the (preprocessed) spoken text to the audio span that pronounces it.
    """

    characters: list[str] = Field(default=[])
    """One entry per character (Unicode codepoint) of the spoken text."""

    character_start_times_seconds: list[float] = Field(default=[])
    """Start time of each character, in seconds."""

    character_end_times_seconds: list[float] = Field(default=[])
    """End time of each character, in seconds."""


class RealtimeTTSEvent(BaseModel):
    """Event payload received from the realtime Text-to-Speech websocket."""

    model_config = ConfigDict(extra="allow")

    stream_id: str | None = None
    """Stream identifier associated with this event."""

    audio: str | None = None
    """Base64 encoded audio chunk, when present."""

    audio_end: bool = False
    """Whether this event contains the last audio payload for the stream."""

    terminated: bool = False
    """Whether the stream has been fully terminated."""

    error_code: int | None = None
    """Error code if the Text-to-Speech stream failed."""

    error_message: str | None = None
    """Human-readable error message."""

    timestamps: TtsTimestamps | None = None
    """Character-to-audio alignment for this chunk, when ``return_timestamps`` is set."""

    @classmethod
    def validate_event(cls, raw: str | bytes) -> RealtimeTTSEvent:
        payload = raw.decode("utf-8") if isinstance(raw, bytes | bytearray) else raw
        return cls.model_validate(json.loads(payload))

    def audio_bytes(self) -> bytes | None:
        """Decode and return the audio bytes for this event, if present."""
        if self.audio is None:
            return None
        try:
            return b64decode(self.audio, validate=True)
        except ValueError as exc:
            raise ValueError(
                "Invalid base64 audio payload in realtime Text-to-Speech event"
            ) from exc


class RealtimeControlType(str, Enum):
    """Control messages that can be sent over a realtime session."""

    FINISH = "finish"
    KEEP_ALIVE = "keep_alive"
    FINALIZE = "finalize"


# Protocol Constants
TOKEN_TEXT_FIN = "<fin>"
TOKEN_TEXT_END = "<end>"
