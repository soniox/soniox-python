from __future__ import annotations

import re
from base64 import b64decode
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError, model_validator

from ..errors import SonioxValidationError
from .api import SupportedLanguage

InputAudioFormat = Literal[
    "auto",
    "mulaw",
    "alaw",
    "pcm_s8",
    "pcm_u8",
    "pcm_s16le",
    "pcm_s16be",
    "pcm_u16le",
    "pcm_u16be",
    "pcm_s24le",
    "pcm_s24be",
    "pcm_u24le",
    "pcm_u24be",
    "pcm_s32le",
    "pcm_s32be",
    "pcm_u32le",
    "pcm_u32be",
    "pcm_f32le",
    "pcm_f32be",
    "pcm_f64le",
    "pcm_f64be",
]

OutputAudioFormat = Literal[
    "pcm_f32le", "pcm_s16le", "mulaw", "alaw", "wav", "aac", "mp3", "opus", "flac"
]

InteractionSampleRate = Literal[8000, 16000, 24000, 44100, 48000]

InteractionTransport = Literal["websocket", "webrtc"]

EventSource = Literal["user", "system"]

AgentOutputCancelCause = Literal["user", "agent", "app", "error", "shutdown"]

ToolStatus = Literal["ok", "error", "cancelled"]

InteractionVoiceGender = Literal["male", "female", "neutral"]

InteractionVoiceAge = Literal["young", "middle_aged", "old"]

InteractionTranscriptSort = Literal["sequence_asc", "sequence_desc"]

InteractionWebSocketEndReason = Literal[
    "max_duration",
    "client_stop",
    "client_disconnect",
    "client_stalled",
    "server_error",
    "server_shutdown",
    "tool_setup_failed",
    "invalid_request",
    "context_limit_exceeded",
]

InteractionEndReason = Literal[InteractionWebSocketEndReason, "unknown", "never_connected"]

InteractionStatus = Literal["in_progress", "completed", "error", "rejected"]


class UserOpening(BaseModel):
    """Omnio waits for the user to speak first."""

    mode: Literal["user"] = "user"


class AgentOpening(BaseModel):
    """Omnio speaks first, with `text` when given and its own words otherwise."""

    mode: Literal["agent"] = "agent"

    text: str | None = Field(default=None, max_length=1000)
    """The exact opening, in the initial language."""


InteractionOpening = Annotated[UserOpening | AgentOpening, Field(discriminator="mode")]


class IceServer(BaseModel):
    """A TURN server, in the shape of an `RTCPeerConnection` ice server entry."""

    urls: list[str]
    """The TURN server's URLs, for UDP, TCP and TLS."""

    username: str | None = None
    """The username of the TURN credential."""
    credential: str | None = None
    """The password of the TURN credential."""


class RecognitionContextItem(BaseModel):
    key: str
    """What the fact is, such as "domain"."""

    value: str
    """The fact itself."""


class RecognitionContext(BaseModel):
    """Names and terms to expect, so recognition gets them right."""

    general: list[RecognitionContextItem] | None = None
    """Facts about the conversation as key-value pairs, such as the domain."""

    text: str | None = None
    """Free text about the conversation, counted in the 10,000-character limit."""

    terms: list[str] | None = None
    """Names and words to expect, each spelled as it should come out."""


class FunctionTool(BaseModel):
    """A tool the client runs and answers with `tool_result`. `timeout_seconds` defaults to 60."""

    type: Literal["function"] = "function"

    name: str = Field(min_length=1, max_length=64)
    """What the tool is called. `tool_call` names it, and so does `tool_result`."""

    description: str = Field(max_length=1024)
    """What the tool does, for Omnio to decide when to call it."""

    parameters: dict[str, object]
    """The arguments Omnio fills in, as a whole JSON Schema object: `{"type":
    "object", "properties": {...}, "required": [...]}`."""

    timeout_seconds: int | None = Field(default=None, ge=1)
    """Seconds the server waits for the result before it ends the call as failed."""


class WebhookTool(BaseModel):
    """A tool Soniox runs, by POSTing the arguments to `url`. `timeout_seconds` defaults to 10."""

    type: Literal["webhook"] = "webhook"
    name: str = Field(min_length=1, max_length=64)
    """The tool's name, as Omnio sees it."""
    description: str = Field(max_length=1024)
    """What the tool does, for Omnio to decide when to call it."""
    parameters: dict[str, object]
    url: str = Field(max_length=2048)
    headers: dict[str, str] | None = None
    """Only `Authorization` and `X-*`; `X-Soniox-*` is reserved."""

    timeout_seconds: int | None = Field(default=None, ge=1, le=30)

    send_session_headers: bool | None = None
    """Add `X-Soniox-Interaction-Id` and `X-Soniox-Client-Reference-Id` to each call."""


class McpServer(BaseModel):
    """A remote MCP server whose tools Soniox discovers and runs. `timeout_seconds` defaults to 10."""

    type: Literal["mcp"] = "mcp"
    server_label: str
    """Omnio sees each tool as `{server_label}_{tool}`."""

    url: str = Field(max_length=2048)
    headers: dict[str, str] | None = None
    allowed_tools: list[str] | None = Field(default=None, max_length=128)
    """The server's tools to offer Omnio. All of them when not given."""
    timeout_seconds: int | None = Field(default=None, ge=1, le=30)

    send_session_headers: bool | None = None
    """Add `X-Soniox-Interaction-Id` and `X-Soniox-Client-Reference-Id` to each call."""


InteractionTool = Annotated[FunctionTool | WebhookTool | McpServer, Field(discriminator="type")]


class TranscriptUserInput(BaseModel):
    type: Literal["user_input"] = "user_input"
    text: str
    """What the user said or typed."""
    typed: bool | None = None


class TranscriptAgentOutput(BaseModel):
    type: Literal["agent_output"] = "agent_output"
    text: str
    """What Omnio said."""


class TranscriptAgentSilence(BaseModel):
    """Omnio considered responding and stayed silent."""

    type: Literal["agent_silence"] = "agent_silence"


class TranscriptInterruption(BaseModel):
    """The user interrupted the output before this item."""

    type: Literal["interruption"] = "interruption"


class TranscriptEvent(BaseModel):
    type: Literal["event"] = "event"
    content: str
    source: EventSource


class TranscriptToolCall(BaseModel):
    type: Literal["tool_call"] = "tool_call"
    call_id: str
    name: str
    """The tool Omnio called."""
    arguments: str
    """The arguments Omnio chose, as a JSON string."""


class TranscriptToolResult(BaseModel):
    type: Literal["tool_result"] = "tool_result"
    call_id: str
    output: str
    status: ToolStatus
    """How the call finished."""


TranscriptItem = Annotated[
    TranscriptUserInput
    | TranscriptAgentOutput
    | TranscriptAgentSilence
    | TranscriptInterruption
    | TranscriptEvent
    | TranscriptToolCall
    | TranscriptToolResult,
    Field(discriminator="type"),
]


class InteractionConfig(BaseModel):
    """What an interaction is: the fields of a `create`, on REST and on the WebSocket."""

    model: str
    """An Omnio model, as `client.interaction_models.list()` names them."""

    instructions: str = Field(min_length=1, max_length=32000)
    """What Omnio is and how it behaves. With the tools, at most 32,000 characters."""

    voice: str = Field(min_length=1, max_length=128)
    """A voice the model offers, or a cloned voice's ID."""

    transport: InteractionTransport | None = None
    """With "webrtc" the server fixes the audio formats and rejects any format set here."""

    opening: InteractionOpening | None = None
    """Who speaks first. Omnio waits for the user when this is not set."""

    tools: list[InteractionTool] | None = Field(default=None, max_length=64)
    """At most 64 tools, of which at most 8 are MCP servers."""

    initial_state: dict[str, str | None] | None = None
    """What the application is showing when the interaction starts, by name."""
    history: list[TranscriptItem] | None = Field(default=None, max_length=500)
    """An earlier conversation to continue, in transcript form."""

    speed: float | None = Field(default=None, ge=0.7, le=1.3)
    timezone: str | None = Field(default=None, max_length=64)
    """The user's IANA time zone. Omnio uses UTC without it."""

    language_hints: list[str] | None = Field(default=None, max_length=20)
    """The languages to expect, as codes from the model's `languages`. At most 20."""

    initial_language: str | None = Field(default=None, max_length=10)
    """The language to open in, as a code from the model's `languages`."""

    single_language: bool | None = None
    """Hold one language for the whole interaction instead of following the user."""

    recognition_context: RecognitionContext | None = None
    """Words and phrases to expect, at most 10,000 characters of them."""

    typing_enabled: bool | None = None
    """Without it the server rejects `user_text`, so the user can only speak."""

    user_events_enabled: bool | None = None
    """Without it an event with source "user" is rejected as `events_disabled`."""

    system_events_enabled: bool | None = None
    """Without it an event with source "system" is rejected as `events_disabled`."""

    input_audio_format: InputAudioFormat | None = None
    """The format of the audio the client sends. "auto" reads it from the container."""

    input_sample_rate: InteractionSampleRate | None = None
    """The rate of the audio the client sends. Not set with the "auto" format."""

    input_num_channels: int | None = Field(default=None, ge=1, le=2)
    """The channels of the audio the client sends. Not set with the "auto" format."""

    output_audio_format: OutputAudioFormat | None = None
    """The format Omnio's audio arrives in."""

    output_sample_rate: InteractionSampleRate | None = None
    """The rate Omnio's audio arrives at."""

    return_timestamps: bool | None = None
    """Carry per-character timestamps in `agent_output_audio`."""

    voice_isolation_enabled: bool | None = None
    """Strip the background from the user's audio before Omnio hears it."""
    max_duration_ms: int | None = Field(default=None, ge=1000, le=7_200_000)
    """How long the interaction may run. One hour by default, two at most."""

    client_reference_id: str | None = Field(default=None, max_length=256)
    """The caller's own ID for this interaction, at most 256 characters."""


class ResumeInteractionConfig(BaseModel):
    """The fields a resume may change. Everything else comes from the interaction resumed."""

    opening: InteractionOpening | None = None
    timezone: str | None = Field(default=None, max_length=64)
    speed: float | None = Field(default=None, ge=0.7, le=1.3)
    typing_enabled: bool | None = None
    user_events_enabled: bool | None = None
    system_events_enabled: bool | None = None

    initial_state: dict[str, str | None] | None = None
    """The state of the application now. A name with `None` clears it."""

    max_duration_ms: int | None = Field(default=None, ge=1000, le=7_200_000)
    client_reference_id: str | None = None


class CreateInteractionPayload(InteractionConfig):
    """The body of a create: the interaction, plus how long it waits for its client."""

    connect_timeout_ms: int | None = Field(default=None, ge=1000, le=3_600_000)
    """How long the server waits for a client to connect. A minute by default."""


class ResumeInteractionPayload(ResumeInteractionConfig):
    """The body of a resume: what the new interaction changes, plus the wait for its client."""

    connect_timeout_ms: int | None = Field(default=None, ge=1000, le=3_600_000)
    """How long the server waits for a client to connect. A minute by default."""


class GetInteractionsPayload(BaseModel):
    limit: int = Field(default=100, ge=1, le=1000)
    cursor: str | None = None


class DeleteInteractionPayload(BaseModel):
    detach_continuations: bool | None = None
    """Delete even when another interaction resumed this one, which the server otherwise refuses."""


class GetInteractionTranscriptPayload(BaseModel):
    limit: int = Field(default=100, ge=1, le=1000)
    cursor: str | None = None
    sort: InteractionTranscriptSort | None = None


class CreateInteractionResponse(BaseModel):
    """What create and resume return: where a client connects, and with which key."""

    interaction_id: str
    model: str

    ws_url: str
    """The WebSocket to connect to. It names the interaction, so use it as given."""
    temp_api_key: str
    """Single use, for one connection to this interaction."""

    max_duration_ms: int
    expires_at: datetime
    """When the key stops admitting a connection."""

    resumed_from: str | None = None

    webrtc_url: str | None = None
    """Where the client POSTs its SDP offer. None on the WebSocket transport."""

    ice_servers: list[IceServer] | None = None
    """The TURN servers the peer connection must relay through."""


class InteractionSummary(BaseModel):
    """A stored interaction, as the list reports it."""

    interaction_id: str
    model: str
    created_at: datetime
    """When the interaction was created, which is before any client connected."""

    connected_at: datetime | None
    """When a client first connected, or None if none ever did."""

    ended_at: datetime | None
    """When it ended, or None while it is still running."""

    duration_ms: int | None
    """How long it ran, or None while it is still running."""

    max_duration_ms: int
    status: InteractionStatus
    """The interaction is in_progress until it ends, then says how it ended."""

    end_reason: InteractionEndReason | None
    """Why it ended, or None while it is still running."""

    end_reason_message: str | None
    """More about why it ended, when the server had more to say."""
    client_reference_id: str | None
    resumed_from: str | None
    """The interaction this one continues."""


class InteractionResponse(InteractionSummary):
    """One stored interaction, with the configuration it ran with."""

    config: dict[str, object]
    """The configuration as the server holds it, with its defaults filled in and secrets masked."""


class ListInteractionsResponse(BaseModel):
    interactions: list[InteractionSummary]
    next_page_cursor: str | None
    """Pass as `cursor` for the next page, or None at the last one."""


class GetInteractionTranscriptResponse(BaseModel):
    transcript: list[TranscriptItem]
    """The conversation, in the order the `sort` asked for."""

    next_page_cursor: str | None
    """Pass as `cursor` for the next page, or None at the last one."""


class InteractionVoice(BaseModel):
    """One voice a model offers. Pass its `id` as the config's `voice`."""

    id: str
    description: str
    """How the voice sounds, in the catalogue's own words."""

    gender: InteractionVoiceGender
    """The voice's gender, as the catalogue labels it."""
    age: InteractionVoiceAge
    """How old the voice sounds."""
    accent: str
    """The accent the voice speaks with, such as "american"."""

    use_case: list[str]
    """What the voice is meant for, such as "narration"."""

    style: list[str]
    """How the voice delivers, such as "warm"."""


class InteractionModel(BaseModel):
    """One Omnio model, with the voices it speaks in."""

    id: str
    name: str
    """The model's name for a person to read. Pass `id` to the config."""

    voices: list[InteractionVoice]
    """The voices this model offers, one of whose `id` goes in the config."""
    supports_voice_cloning: bool
    languages: list[SupportedLanguage]
    """The languages to name in `language_hints` and `initial_language`."""


class GetInteractionModelsResponse(BaseModel):
    models: list[InteractionModel]
    """Every Omnio model this project may use."""


class ValidationErrorDetail(BaseModel):
    error_type: str
    """What went wrong, as a stable name to branch on."""

    location: str
    """Which field of the request the error is about."""

    message: str
    """What went wrong, in words."""


class InteractionReady(BaseModel):
    """The first message of every connection. It settles the audio formats."""

    type: Literal["interaction_ready"] = "interaction_ready"
    interaction_id: str
    input_format: InputAudioFormat
    """The format the server will read the client's audio as."""
    input_sample_rate: InteractionSampleRate | None
    """None when `input_format` is "auto": the server reads the container."""

    input_num_channels: int | None
    output_sample_rate: InteractionSampleRate

    output_format: OutputAudioFormat
    """The format Omnio's audio arrives in."""


class InteractionEnded(BaseModel):
    type: Literal["interaction_ended"] = "interaction_ended"
    reason: InteractionWebSocketEndReason
    message: str | None
    """More about why it ended, when the server had more to say."""


class InteractionError(BaseModel):
    """A failure that ends the interaction. The connection then closes with code 1000."""

    type: Literal["error"] = "error"

    error_code: int
    """The HTTP status the same failure would carry over REST."""

    error_type: str
    """What went wrong, as a stable name to branch on."""

    error_message: str
    """What went wrong, in words."""
    more_info: str
    request_id: str | None = None
    validation_errors: list[ValidationErrorDetail] | None = None


class MessageRejected(BaseModel):
    """One message the server could not use. The interaction continues."""

    type: Literal["message_rejected"] = "message_rejected"
    reason: Literal["invalid_json", "unknown_type", "invalid_message"]
    message: str
    """What went wrong, in words."""

    message_type: str | None
    """The rejected message's own type, when the server could read it."""


class UserHearing(BaseModel):
    """A caption of the speech so far. Each message replaces the one before it."""

    type: Literal["user_hearing"] = "user_hearing"

    final: str
    """The words the server has settled on."""

    nonfinal: str
    """The words it may still revise."""


class UserInput(BaseModel):
    """The user's words, now part of the conversation."""

    type: Literal["user_input"] = "user_input"
    text: str
    """What the user said or typed."""

    typed: bool
    """The user typed this rather than said it."""


class EventRecorded(BaseModel):
    type: Literal["event_recorded"] = "event_recorded"
    content: str
    source: EventSource


class UserTextRejected(BaseModel):
    type: Literal["user_text_rejected"] = "user_text_rejected"
    reason: Literal["too_long", "rate_limited", "typing_disabled"]
    message: str
    """Why, in words."""


class EventRejected(BaseModel):
    type: Literal["event_rejected"] = "event_rejected"
    reason: Literal["too_long", "rate_limited", "events_disabled"]
    message: str
    """Why, in words."""


class StateRejected(BaseModel):
    type: Literal["state_rejected"] = "state_rejected"
    reason: Literal["too_long", "rate_limited", "too_many_names"]
    name: str
    """The state the server dropped. Its earlier content still stands."""
    message: str
    """Why, in words."""


class AgentOutputStart(BaseModel):
    type: Literal["agent_output_start"] = "agent_output_start"

    output_index: int
    """Which output this is, from 0 on this connection. It rises and may skip."""


class AgentOutputText(BaseModel):
    type: Literal["agent_output_text"] = "agent_output_text"
    output_index: int

    text: str
    """One chunk of the output's text, as Omnio generates it."""


class AudioTimestamps(BaseModel):
    characters: list[str]
    character_start_times_seconds: list[float]
    character_end_times_seconds: list[float]


class AgentOutputAudio(BaseModel):
    type: Literal["agent_output_audio"] = "agent_output_audio"
    output_index: int
    audio: str
    """Base64, as the wire carries it. `audio_bytes()` decodes it."""

    timestamps: AudioTimestamps | None
    """Per-character times, with `return_timestamps`. Carried without audio at times."""

    def audio_bytes(self) -> bytes:
        """Decode and return the audio of this chunk."""
        try:
            return b64decode(self.audio, validate=True)
        except ValueError as exc:
            raise ValueError("Invalid base64 audio payload in interaction output") from exc


class AgentOutputTextEnd(BaseModel):
    """The complete text of the output. It replaces the chunks collected so far."""

    type: Literal["agent_output_text_end"] = "agent_output_text_end"
    output_index: int
    text: str
    """The whole output. Replace the chunks collected so far with this."""


class AgentOutputEnd(BaseModel):
    """All the audio of the output has been sent."""

    type: Literal["agent_output_end"] = "agent_output_end"
    output_index: int


class AgentOutputCancel(BaseModel):
    """Stop the output and drop its unplayed audio, then report the position."""

    type: Literal["agent_output_cancel"] = "agent_output_cancel"
    output_index: int

    cause: AgentOutputCancelCause
    """Who or what stopped it: the user, Omnio, the application, an error, a shutdown."""


class AgentOutputHeard(BaseModel):
    """The part of the output the user heard. The last message for this output."""

    type: Literal["agent_output_heard"] = "agent_output_heard"
    output_index: int
    text: str
    """What the user heard of the output. Empty means they heard none of it."""


class ToolStart(BaseModel):
    """Omnio called a tool, of any kind."""

    type: Literal["tool_start"] = "tool_start"
    call_id: str
    name: str
    """The tool Omnio is calling."""
    arguments: str


class ToolCall(BaseModel):
    """A `function` tool to run here. Answer it with `send_tool_result`."""

    type: Literal["tool_call"] = "tool_call"
    call_id: str

    name: str
    """The tool to run, as the interaction's own tools name it."""
    arguments: str
    """The arguments Omnio chose, as a JSON string."""


class ToolPending(BaseModel):
    """The call is still waiting for its result. Repeated while it waits."""

    type: Literal["tool_pending"] = "tool_pending"
    call_id: str


class ToolCancel(BaseModel):
    """The server gave up on the call: it timed out, or the interaction ended."""

    type: Literal["tool_cancel"] = "tool_cancel"
    call_id: str


class ToolResult(BaseModel):
    """The outcome of a call, whoever ran it. The last message for this call."""

    type: Literal["tool_result"] = "tool_result"
    call_id: str

    status: ToolStatus
    """How the call finished."""

    output: str
    """What the tool returned, or the error that stopped it."""


class PlaybackPosition(BaseModel):
    """How much of an output the user has heard, as Soniox reports it.

    Only on the WebRTC data channel: Soniox handles playback there, so the
    client never reports a position.
    """

    type: Literal["playback_position"] = "playback_position"
    output_index: int

    played_s: float
    """Seconds of this output the user has heard."""

    done: bool
    """The output has played out, or stopped where it was."""


class IceRestart(BaseModel):
    """The server asks the client to restart ICE and PATCH the new offer.

    Only on the WebRTC data channel. A client that does not restart loses the
    peer connection, and the interaction ends as `client_disconnect`.
    """

    type: Literal["ice_restart"] = "ice_restart"
    reason: str
    """`turn_draining` is one reason. Restart for any reason, including new ones."""


class UnknownMessage(BaseModel):
    """A message type this version does not know. The server may add types at any time."""

    model_config = ConfigDict(extra="allow")

    type: str


KnownInteractionMessage = Annotated[
    InteractionReady
    | InteractionEnded
    | InteractionError
    | MessageRejected
    | UserHearing
    | UserInput
    | EventRecorded
    | UserTextRejected
    | EventRejected
    | StateRejected
    | AgentOutputStart
    | AgentOutputText
    | AgentOutputAudio
    | AgentOutputTextEnd
    | AgentOutputEnd
    | AgentOutputCancel
    | AgentOutputHeard
    | ToolStart
    | ToolCall
    | ToolPending
    | ToolCancel
    | ToolResult
    | PlaybackPosition
    | IceRestart,
    Field(discriminator="type"),
]

InteractionMessage = KnownInteractionMessage | UnknownMessage


# The messages a client sends. The session builds these, so a value the server
# would refuse raises SonioxValidationError from the validator rather than
# reaching the socket.
# docs: api-reference/interactions/websocket-api.mdx


MAX_USER_TEXT_BYTES = 4000
"""
The server's cap on user text and on an event's content, in UTF-8 bytes.

Over it the server answers `user_text_rejected` or `event_rejected` with
reason `too_long`. Exactly 4,000 bytes is accepted. The count is of bytes,
not characters.
docs: omnio/limits-and-quotas.mdx#max-user-text-length
"""

MAX_STATE_CONTENT_BYTES = 4000
"""The server's cap on one state entry's content, in UTF-8 bytes."""


class UserTextMessage(BaseModel):
    """Text the user typed. The interaction needs `typing_enabled`."""

    type: Literal["user_text"] = "user_text"

    text: str
    """What the user typed. Omnio takes it as complete input."""

    @model_validator(mode="after")
    def _check_the_text_fits(self) -> UserTextMessage:
        if len(self.text.encode()) > MAX_USER_TEXT_BYTES:
            raise SonioxValidationError(
                f"User text is at most {MAX_USER_TEXT_BYTES} bytes in UTF-8"
            )
        return self


class EventMessage(BaseModel):
    """Something that happened: the user acted, or the backend changed."""

    type: Literal["event"] = "event"
    content: str
    source: EventSource

    allow_interrupting_user: bool = False
    """Let Omnio take the event up at once and speak over the user."""

    @model_validator(mode="after")
    def _check_the_content_fits(self) -> EventMessage:
        if len(self.content.encode()) > MAX_USER_TEXT_BYTES:
            raise SonioxValidationError(
                f"An event's content is at most {MAX_USER_TEXT_BYTES} bytes in UTF-8"
            )
        return self


class StateMessage(BaseModel):
    """What the user sees or has selected now, under a name of the client's own."""

    type: Literal["state"] = "state"
    name: str
    """What this state is, such as "page". Sending the name again replaces it."""
    content: str | None
    """None clears the name."""

    @model_validator(mode="after")
    def _check_name(self) -> StateMessage:
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", self.name):
            raise SonioxValidationError(
                f"A state name is 1 to 64 letters, digits, '_', '.' or '-': {self.name!r}"
            )
        if self.content is None:
            return self
        if not self.content.strip():
            # The server refuses blank content. Clearing the name is `None`,
            # and an empty field reads better as words: "Nothing selected".
            raise SonioxValidationError("State content must not be blank; None clears the name")
        if len(self.content.encode()) > MAX_STATE_CONTENT_BYTES:
            raise SonioxValidationError(
                f"State content is at most {MAX_STATE_CONTENT_BYTES} bytes in UTF-8"
            )
        return self


MAX_TOOL_RESULT_BYTES = 65536
"""The server's cap on a tool result. docs: api-reference/interactions/websocket-api.mdx#tool_result"""


class ToolResultMessage(BaseModel):
    """The outcome of a tool call the client ran. Carries the output or the error."""

    type: Literal["tool_result"] = "tool_result"
    call_id: str
    result: str | None = None
    """What the tool returned, as a string."""
    error: str | None = None
    """Why the tool failed, instead of a result."""

    @model_validator(mode="after")
    def _check_one_outcome(self) -> ToolResultMessage:
        if self.result is None and self.error is None:
            raise SonioxValidationError("Provide a result or an error")
        if self.result is not None and self.error is not None:
            raise SonioxValidationError("Provide either result or error, not both")
        if self.result is not None and len(self.result.encode()) > MAX_TOOL_RESULT_BYTES:
            raise SonioxValidationError(
                f"A tool result is at most {MAX_TOOL_RESULT_BYTES} bytes in UTF-8"
            )
        return self


class PositionMessage(BaseModel):
    """How much of an output the user has heard, from the player's clock."""

    type: Literal["position"] = "position"
    output_index: int
    played_s: float
    done: bool = False

    @model_validator(mode="after")
    def _check_position(self) -> PositionMessage:
        if self.output_index < 0 or self.played_s < 0:
            raise SonioxValidationError(
                f"A position is not negative: output_index={self.output_index}, "
                f"played_s={self.played_s}"
            )
        return self


_KNOWN_ADAPTER: TypeAdapter[KnownInteractionMessage] = TypeAdapter(KnownInteractionMessage)


def validate_interaction_message(raw: str | bytes) -> InteractionMessage:
    """Parse one JSON frame from the server into the message it carries.

    A `type` this release does not know arrives as `UnknownMessage`, because the
    server may add message types at any time. A type it does know and cannot
    read raises instead, so a changed field cannot turn an `error` or an
    `interaction_ended` into something the caller skips.
    docs: omnio/error-handling.mdx
    """
    try:
        return _KNOWN_ADAPTER.validate_json(raw)
    except ValidationError as exc:
        if any(error["type"] == "union_tag_invalid" for error in exc.errors()):
            return UnknownMessage.model_validate_json(raw)
        raise
