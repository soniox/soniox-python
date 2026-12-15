---
title: "Types"
description: "Soniox Python SDK - Types Reference"
keywords: "# api.py, # common.py, # interactions.py, # realtime.py, # webhooks.py, AgentOpening, AgentOutputAudio, AgentOutputCancel, AgentOutputCancelCause, AgentOutputEnd, AgentOutputHeard, AgentOutputStart, AgentOutputText, AgentOutputTextEnd, ApiError, ApiErrorValidationError, ApiKeyPermission, AudioTimestamps, ConcurrencyCurrentValues, ConcurrencyLimitValues, ConcurrencyScopeValues, ConcurrentStreamKind, ConcurrentStreamsHistoryEntry, ConcurrentStreamsPeriodSec, CreateInteractionPayload, CreateInteractionResponse, CreateProjectApiKeyPayload, CreateProjectApiKeyResponse, CreateTemporaryApiKeyPayload, CreateTemporaryApiKeyResponse, CreateTranscriptionConfig, CreateTranscriptionPayload, CreateTtsConfig, CreateTtsPayload, DeleteInteractionPayload, EventMessage, EventRecorded, EventRejected, EventSource, File, FunctionTool, GetConcurrencyLimitsResponse, GetConcurrentStreamsHistoryPayload, GetConcurrentStreamsHistoryResponse, GetFilesCountResponse, GetFilesPayload, GetFilesResponse, GetInteractionModelsResponse, GetInteractionTranscriptPayload, GetInteractionTranscriptResponse, GetInteractionsPayload, GetModelsResponse, GetOrganizationBalanceResponse, GetOrganizationLimitsResponse, GetOrganizationMonthlyUsagePayload, GetOrganizationMonthlyUsageResponse, GetOrganizationProjectsResponse, GetOrganizationResponse, GetOrganizationUsageSummaryResponse, GetProjectApiKeysResponse, GetSharedVoicesPayload, GetSharedVoicesResponse, GetTTSModelsResponse, GetTranscriptionsCountResponse, GetTranscriptionsPayload, GetTranscriptionsResponse, GetTtsModelsResponse, GetUsageLogsPayload, GetUsageLogsResponse, GetUsageSummaryPayload, GetUsageSummaryResponse, GetVoicesCountResponse, GetVoicesPayload, GetVoicesResponse, Headers, IceRestart, IceServer, InputAudioFormat, InteractionConfig, InteractionEndReason, InteractionEnded, InteractionError, InteractionMessage, InteractionModel, InteractionOpening, InteractionReady, InteractionResponse, InteractionSampleRate, InteractionStatus, InteractionSummary, InteractionTool, InteractionTranscriptSort, InteractionTransport, InteractionVoice, InteractionVoiceAge, InteractionVoiceGender, InteractionWebSocketEndReason, KnownInteractionMessage, Language, LanguageCode, ListInteractionsResponse, McpServer, MessageRejected, Model, OrganizationProjectEntry, OrganizationUsageSummaryProject, OutputAudioFormat, PlaybackPosition, PositionMessage, ProjectApiKeyEntry, ProjectMonthlyUsageEntry, RealtimeEvent, RealtimeSTTAudioFormat, RealtimeSTTConfig, RealtimeSTTHeaderFormat, RealtimeSTTRawFormat, RealtimeTTSConfig, RealtimeTTSEvent, RealtimeTTSTextMessage, RecognitionContext, RecognitionContextItem, RecomputeVoicePayload, RegionLimitsEntry, ResumeInteractionConfig, ResumeInteractionPayload, StateMessage, StateRejected, StructuredContext, StructuredContextGeneralInput, StructuredContextGeneralItem, StructuredContextInput, StructuredContextTranslationTerm, StructuredContextTranslationTermsInput, SupportedLanguage, TOKEN_TEXT_END, TOKEN_TEXT_FIN, TTSModel, TTSVoice, TTSVoiceAge, TTSVoiceDetails, TemporaryApiKeyUsageType, Token, ToolCall, ToolCancel, ToolPending, ToolResult, ToolResultMessage, ToolStart, ToolStatus, TranscriptAgentOutput, TranscriptAgentSilence, TranscriptEvent, TranscriptInterruption, TranscriptItem, TranscriptToolCall, TranscriptToolResult, TranscriptUserInput, Transcription, TranscriptionStatus, TranscriptionTranscript, TranslationConfig, TranslationConfigInput, TranslationTarget, TranslationType, TtsAudioFormat, TtsBitrate, TtsModel, TtsSampleRate, TtsTimestamps, TtsVoice, TtsVoiceAge, TtsVoiceDetails, TtsVoiceGender, UnknownMessage, UploadFilePayload, UsageLogEntry, UsageLogsSort, UsageSummaryEntry, UserHearing, UserInput, UserOpening, UserTextMessage, UserTextRejected, ValidationErrorDetail, Voice, VoiceModel, VoiceModelStatus, WebhookAuthConfig, WebhookEvent, WebhookTool, validate_interaction_message"
---

---

## AgentOpening

Omnio speaks first, with `text` when given and its own words otherwise.

<a id="agentopening-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `mode` | `Literal['agent']` | - |
| `text` | `str \| None` | The exact opening, in the initial language. |

---

## AgentOutputAudio

<a id="agentoutputaudio-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_output_audio']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |
| `audio` | `str` | Base64, as the wire carries it. `audio_bytes()` decodes it. |
| `timestamps` | `AudioTimestamps \| None` | Per-character times, with `return_timestamps`. Carried without audio at times. |

<a id="agentoutputaudio-audio_bytes"></a>

### audio_bytes()

```python
audio_bytes() -> bytes
```

Decode and return the audio of this chunk.

**Returns**

`bytes`

---

## AgentOutputCancel

Stop the output and drop its unplayed audio, then report the position.

<a id="agentoutputcancel-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_output_cancel']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |
| `cause` | `AgentOutputCancelCause` | Who or what stopped it: the user, Omnio, the application, an error, a shutdown. |

---

<a id="agentoutputcancelcause"></a>

## AgentOutputCancelCause

```python
AgentOutputCancelCause = Literal["user", "agent", "app", "error", "shutdown"]
```

---

## AgentOutputEnd

All the audio of the output has been sent.

<a id="agentoutputend-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_output_end']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |

---

## AgentOutputHeard

The part of the output the user heard. The last message for this output.

<a id="agentoutputheard-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_output_heard']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |
| `text` | `str` | What the user heard of the output. Empty means they heard none of it. |

---

## AgentOutputStart

<a id="agentoutputstart-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_output_start']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |

---

## AgentOutputText

<a id="agentoutputtext-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_output_text']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |
| `text` | `str` | One chunk of the output's text, as Omnio generates it. |

---

## AgentOutputTextEnd

The complete text of the output. It replaces the chunks collected so far.

<a id="agentoutputtextend-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_output_text_end']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |
| `text` | `str` | The whole output. Replace the chunks collected so far with this. |

---

## ApiError

Structured representation of a non-2xx API response payload.

<a id="apierror-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `status_code` | `int` | HTTP status code. |
| `error_type` | `str` | High-level error code (e.g., 'bad_request', 'quota_exceeded') for programmatic handling. |
| `message` | `str` | Detailed error message describing the failure. |
| `validation_errors` | `list[ApiErrorValidationError]` | List of specific field validation failures, if applicable. |
| `request_id` | `str \| None` | Unique identifier for the request, useful for troubleshooting. |
| `more_info` | `str \| None` | Optional URL pointing to documentation for resolving this error. |

---

## ApiErrorValidationError

Details a single validation error reported by the Soniox API.

<a id="apierrorvalidationerror-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `error_type` | `str` | The category of validation error. |
| `location` | `str` | The location of the error, e.g. ['body', 'audio_url']. |
| `message` | `str` | A human-readable description of the validation failure. |

---

<a id="apikeypermission"></a>

## ApiKeyPermission

```python
ApiKeyPermission = Literal[
    "stt_rt:write",
    "stt_async:read",
    "stt_async:write",
    "files:read",
    "files:write",
    "tts_rt:write",
    "voices:read",
    "voices:write",
    "voice_agent:read",
    "voice_agent:write",
    "usage:read",
    "models:read",
    "temporary_keys:write",
    "legacy:write",
]
```

API key permission as `resource:level`; write includes read.

---

## AudioTimestamps

<a id="audiotimestamps-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `characters` | `list[str]` | One entry per character (Unicode codepoint) of the spoken text. |
| `character_start_times_seconds` | `list[float]` | Start time of each character, in seconds. |
| `character_end_times_seconds` | `list[float]` | End time of each character, in seconds. |

---

## ConcurrencyCurrentValues

Live counts of concurrent sessions.

<a id="concurrencycurrentvalues-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `transcribe_concurrent` | `int` | Number of concurrent realtime STT sessions currently active. |
| `tts_concurrent` | `int` | Number of concurrent realtime TTS sessions currently active. |
| `interaction_concurrent` | `int` | Number of interactions currently active, over either transport. |

---

## ConcurrencyLimitValues

Configured concurrency limits. None means no limit.

<a id="concurrencylimitvalues-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `transcribe_concurrent` | `int \| None` | Maximum concurrent realtime STT sessions, or None if unlimited. |
| `tts_concurrent` | `int \| None` | Maximum concurrent realtime TTS sessions, or None if unlimited. |
| `interaction_concurrent` | `int \| None` | Maximum concurrent interactions, or None if unlimited. |

---

## ConcurrencyScopeValues

Current and limit values for a single scope (project or organization).

<a id="concurrencyscopevalues-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `current` | `ConcurrencyCurrentValues` | Live counts of active sessions. |
| `limits` | `ConcurrencyLimitValues` | Configured limits. |

---

<a id="concurrentstreamkind"></a>

## ConcurrentStreamKind

```python
ConcurrentStreamKind = Literal["stt", "tts", "interaction"]
```

Stream kind: `stt` for STT sessions, `tts` for TTS streams, `interaction` for interactions.

---

## ConcurrentStreamsHistoryEntry

Concurrent stream counts aggregated over one period.

<a id="concurrentstreamshistoryentry-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `period_start` | `datetime` | Start of the aggregation period, UTC. Aligned to a multiple of ``period_sec``. |
| `period_sec` | `int` | Aggregation period in seconds. |
| `sample_min` | `int` | Lowest recorded count in the period. Always 0; use ``sample_max`` for the peak. |
| `sample_max` | `int` | Peak concurrent stream count in the period. Exact even when rolled up to hours or days. |
| `sample_sum` | `int` | Sum of recorded concurrency values. Divide by ``sample_count`` for the average while streams were active, or by ``total_count`` to count idle slots as zero. |
| `sample_count` | `int` | Number of values actually recorded in the period. 0 when the period had no activity. |
| `total_count` | `int` | Number of slots the period covers: 1 for per-minute, 60 for hourly, 24 for daily. |

---

<a id="concurrentstreamsperiodsec"></a>

## ConcurrentStreamsPeriodSec

```python
ConcurrentStreamsPeriodSec = Literal[60, 3600, 86400]
```

Aggregation period in seconds: per-minute, hourly, or daily.

---

## CreateInteractionPayload

The body of a create: the interaction, plus how long it waits for its client.

<a id="createinteractionpayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `connect_timeout_ms` | `int \| None` | How long the server waits for a client to connect. A minute by default. |

---

## CreateInteractionResponse

What create and resume return: where a client connects, and with which key.

<a id="createinteractionresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | Interaction identifier. |
| `model` | `str` | Speech-to-text model to use. |
| `ws_url` | `str` | The WebSocket to connect to. It names the interaction, so use it as given. |
| `temp_api_key` | `str` | Single use, for one connection to this interaction. |
| `max_duration_ms` | `int` | How long the interaction may run. One hour by default, two at most. |
| `expires_at` | `datetime` | When the key stops admitting a connection. |
| `resumed_from` | `str \| None` | The interaction this one continues. |
| `webrtc_url` | `str \| None` | Where the client POSTs its SDP offer. None on the WebSocket transport. |
| `ice_servers` | `list[IceServer] \| None` | The TURN servers the peer connection must relay through. |

---

## CreateProjectApiKeyPayload

Payload for creating an API key in a project.

<a id="createprojectapikeypayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `name` | `str` | - |
| `permissions` | `list[ApiKeyPermission]` | - |

---

## CreateProjectApiKeyResponse

A newly created API key. The only response that carries the secret.

<a id="createprojectapikeyresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier. |
| `key` | `str` | The secret. Returned once, at creation, and never again. |
| `key_prefix` | `str` | Leading characters of the key, enough to recognize it in a list. |
| `name` | `str \| None` | - |
| `permissions` | `list[ApiKeyPermission]` | - |
| `created_at` | `datetime` | - |
| `created_by` | `str` | - |
| `created_by_key_id` | `str` | API key that created this one, or None when a person did. |

---

## CreateTemporaryApiKeyPayload

Payload for requesting a temporary API key (e.g., websocket).

<a id="createtemporaryapikeypayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `usage_type` | `TemporaryApiKeyUsageType` | Intended usage of the temporary API key. |
| `expires_in_seconds` | `int` | Duration in seconds until the temporary API key expires |
| `client_reference_id` | `str \| None` | Optional tracking identifier string. Does not need to be unique |
| `single_use` | `bool \| None` | When true, restricts the temporary API key to a single use. |
| `max_session_duration_seconds` | `int \| None` | Maximum connection duration in seconds for WebSocket and TTS HTTP streaming endpoints. |

---

## CreateTemporaryApiKeyResponse

Response data for a temp API key request.

<a id="createtemporaryapikeyresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `api_key` | `str` | Created temporary API key. |
| `expires_at` | `datetime` | UTC timestamp indicating when generated temporary API key will expire |

---

## CreateTranscriptionConfig

Helper config used when building transcription payloads.

<a id="createtranscriptionconfig-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str \| None` | Deprecated: pass ``model`` to the create call instead. |
| `language_hints` | `list[LanguageCode] \| None` | Array of expected ISO language codes to bias recognition. |
| `language_hints_strict` | `bool \| None` | When true, model relies more heavily on language hints. |
| `enable_speaker_diarization` | `bool \| None` | Enable speaker diarization to identify different speakers. |
| `enable_language_identification` | `bool \| None` | Enable automatic language identification |
| `translation` | `TranslationConfigInput \| None` | Translation configuration |
| `context` | `StructuredContextInput \| None` | Additional context to improve transcription accuracy and formatting of specialized terms. |
| `webhook_url` | `str \| None` | URL to receive webhook notifications when transcription is completed or fails. |
| `webhook_auth_header_name` | `str \| None` | Name of the authentication header sent with webhook notifications |
| `webhook_auth_header_value` | `str \| None` | Authentication header value sent with webhook notifications |
| `client_reference_id` | `str \| None` | Deprecated: pass ``client_reference_id`` to the create call instead. |

---

## CreateTranscriptionPayload

Payload sent to create an asynchronous transcription job.

<a id="createtranscriptionpayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `audio_url` | `str \| None` | URL of a publicly accessible audio file. |
| `file_id` | `str \| None` | ID of a previously uploaded file (UUID). |
| `language_hints` | `list[LanguageCode] \| None` | Array of expected ISO language codes to bias recognition. |
| `language_hints_strict` | `bool \| None` | When true, model relies more heavily on language hints (best results with one language hint set). |
| `enable_speaker_diarization` | `bool \| None` | Enable speaker diarization to identify different speakers. |
| `enable_language_identification` | `bool \| None` | Enable automatic language identification. |
| `translation` | `TranslationConfigInput \| None` | Translation configuration. |
| `context` | `StructuredContextInput \| None` | Additional context to improve transcription accuracy and formatting of specialized terms. |
| `webhook_url` | `str \| None` | URL to receive webhook notifications when transcription is completed or fails. |
| `webhook_auth_header_name` | `str \| None` | Name of the authentication header sent with webhook notifications |
| `webhook_auth_header_value` | `str \| None` | Authentication header value sent with webhook notifications. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |

---

## CreateTtsConfig

Helper config used when building Text-to-Speech payloads.

<a id="createttsconfig-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str \| None` | Deprecated: pass ``model`` to generate()/generate_to_file() instead. |
| `language` | `str \| None` | Deprecated: pass ``language`` to generate()/generate_to_file() instead. |
| `voice` | `str \| None` | Deprecated: pass ``voice`` to generate()/generate_to_file() instead. |
| `audio_format` | `TtsAudioFormat \| None` | Requested output audio format. |
| `sample_rate` | `TtsSampleRate \| None` | Output sample rate in Hz. |
| `bitrate` | `TtsBitrate \| None` | Output bitrate in bits-per-second for compressed formats. |
| `speed` | `float \| None` | Speaking rate multiplier from 0.7 to 1.3; 1.0 (default) is normal speed. |
| `reduce_silence` | `bool \| None` | Shorten the pauses between words. Only for models with 'supports_silence_reduction'. |

---

## CreateTtsPayload

Payload sent to generate speech audio from text via REST.

<a id="createttspayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Text-to-Speech model to use. |
| `language` | `str` | Language code for Text-to-Speech (e.g., "en"). |
| `voice` | `str` | Voice identifier to generate speech audio with. |
| `audio_format` | `TtsAudioFormat` | Requested output audio format. |
| `sample_rate` | `TtsSampleRate \| None` | Output sample rate in Hz. |
| `bitrate` | `TtsBitrate \| None` | Output bitrate in bits-per-second for compressed formats. |
| `speed` | `float \| None` | Speaking rate multiplier from 0.7 to 1.3; 1.0 (default) is normal speed. |
| `reduce_silence` | `bool \| None` | Shorten the pauses between words. Only for models with 'supports_silence_reduction'. |
| `text` | `str` | Input text to generate into speech. |

---

## DeleteInteractionPayload

<a id="deleteinteractionpayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `detach_continuations` | `bool \| None` | Delete even when another interaction resumed this one, which the server otherwise refuses. |

---

## EventMessage

Something that happened: the user acted, or the backend changed.

<a id="eventmessage-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['event']` | - |
| `content` | `str` | None clears the name. |
| `source` | `EventSource` | The source term to translate. |
| `allow_interrupting_user` | `bool` | Let Omnio take the event up at once and speak over the user. |

---

## EventRecorded

<a id="eventrecorded-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['event_recorded']` | - |
| `content` | `str` | None clears the name. |
| `source` | `EventSource` | The source term to translate. |

---

## EventRejected

<a id="eventrejected-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['event_rejected']` | - |
| `reason` | `Literal['too_long', 'rate_limited', 'events_disabled']` | `turn_draining` is one reason. Restart for any reason, including new ones. |
| `message` | `str` | Why, in words. |

---

<a id="eventsource"></a>

## EventSource

```python
EventSource = Literal["user", "system"]
```

---

## File

Metadata describing an uploaded file in the Soniox API.

Uploaded files are automatically deleted 30 days after upload.

<a id="file-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier of the file (UUID). |
| `filename` | `str` | Name of the file. |
| `size` | `int` | Size of the file in bytes. |
| `created_at` | `datetime` | UTC timestamp indicating when the file was uploaded. |
| `client_reference_id` | `str \| None` | Optional tracking identifier string. |

---

## FunctionTool

A tool the client runs and answers with `tool_result`. `timeout_seconds` defaults to 60.

<a id="functiontool-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['function']` | - |
| `name` | `str` | What the tool is called. `tool_call` names it, and so does `tool_result`. |
| `description` | `str` | What the tool does, for Omnio to decide when to call it. |
| `parameters` | `dict[str, object]` | The arguments Omnio fills in, as a whole JSON Schema object: `{"type": "object", "properties": {...}, "required": [...]}`. |
| `timeout_seconds` | `int \| None` | Seconds the server waits for the result before it ends the call as failed. |

---

## GetConcurrencyLimitsResponse

Response returned when fetching concurrency limits.

<a id="getconcurrencylimitsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `project` | `ConcurrencyScopeValues` | Project-scoped current counts and configured limits. |
| `organization` | `ConcurrencyScopeValues` | Organization-scoped current counts and configured limits. |

---

## GetConcurrentStreamsHistoryPayload

Parameters accepted by the concurrent streams history endpoint.

<a id="getconcurrentstreamshistorypayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `start_time` | `str` | Start of the window (inclusive), ISO 8601 UTC. Filters by ``period_start``. |
| `end_time` | `str` | End of the window (exclusive), ISO 8601 UTC. Must be strictly after ``start_time``. |
| `period_sec` | `ConcurrentStreamsPeriodSec` | Aggregation period. Also caps how long the requested window may be. |
| `kind` | `ConcurrentStreamKind` | Stream kind to return. |

---

## GetConcurrentStreamsHistoryResponse

Per-period concurrent stream aggregates for a project.

<a id="getconcurrentstreamshistoryresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `kind` | `ConcurrentStreamKind` | Stream kind these entries describe. |
| `entries` | `list[ConcurrentStreamsHistoryEntry]` | Aggregates ordered by ``period_start`` ascending. Every period in the window is present with no gaps; periods without activity have every field set to 0. |

---

## GetFilesCountResponse

Breakdown of uploaded file counts by source.

<a id="getfilescountresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `total` | `int` | Total number of files across all sources. |
| `public_api` | `int` | Number of files uploaded via Public API. |
| `playground` | `int` | Number of files uploaded via the Playground. |

---

## GetFilesPayload

Parameters accepted by the file listing endpoint.

<a id="getfilespayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of files to return. |
| `cursor` | `str \| None` | Pagination cursor for the next page of results. |

---

## GetFilesResponse

Paginated response returned when listing uploaded files.

<a id="getfilesresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `files` | `list[File]` | List of uploaded files. |
| `next_page_cursor` | `str \| None` | A pagination token that references the next page of results. When None, no additional results are available. |

---

## GetInteractionModelsResponse

<a id="getinteractionmodelsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `models` | `list[InteractionModel]` | Every Omnio model this project may use. |

---

## GetInteractionTranscriptPayload

<a id="getinteractiontranscriptpayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of items to return. |
| `cursor` | `str \| None` | Pagination cursor for the next page. |
| `sort` | `InteractionTranscriptSort \| None` | Sort order by end_time. Use `end_time_desc` to get the most recent entries first. |

---

## GetInteractionTranscriptResponse

<a id="getinteractiontranscriptresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `transcript` | `list[TranscriptItem]` | The conversation, in the order the `sort` asked for. |
| `next_page_cursor` | `str \| None` | Pass as `cursor` for the next page, or None at the last one. |

---

## GetInteractionsPayload

<a id="getinteractionspayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of items to return. |
| `cursor` | `str \| None` | Pagination cursor for the next page. |

---

## GetModelsResponse

Response returned when listing available models.

<a id="getmodelsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `models` | `list[Model]` | List of all available models. |

---

## GetOrganizationBalanceResponse

Prepaid balance and payment settings for the organization.

<a id="getorganizationbalanceresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `available_balance_usd` | `str` | Balance left to spend: paid credit plus whatever free credit remains. |
| `free_balance_usd` | `str` | - |
| `used_balance_usd` | `str` | - |
| `invoice_billing_enabled` | `bool` | True when usage is invoiced rather than drawn from the balance. |
| `balance_exhausted` | `bool` | True when the balance can no longer cover requests. |
| `autopay_enabled` | `bool` | - |
| `autopay_threshold_usd` | `str \| None` | Balance at which autopay tops up, or None when autopay is off. |
| `autopay_amount_usd` | `str \| None` | Amount each autopay charge adds, or None when autopay is off. |
| `has_payment_method` | `bool` | - |
| `has_payment_error` | `bool` | - |

---

## GetOrganizationLimitsResponse

Budget and per-region limits for the organization.

<a id="getorganizationlimitsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `monthly_budget_usd` | `str` | Project budget, or None when the project has none of its own. |
| `monthly_budget_max_usd` | `str` | - |
| `monthly_budget_notification_usd` | `str \| None` | Spend at which a notification is sent, or None when none is configured. |
| `regions` | `list[RegionLimitsEntry]` | Rate and quota limits configured for one region. |

---

## GetOrganizationMonthlyUsagePayload

Parameters accepted by the organization monthly usage endpoint.

<a id="getorganizationmonthlyusagepayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `month` | `str \| None` | Calendar month as ``YYYY-MM``, UTC. None means the current month. |

---

## GetOrganizationMonthlyUsageResponse

A calendar month of organization usage, split per project.

<a id="getorganizationmonthlyusageresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `month` | `str` | Month covered, as ``YYYY-MM`` in UTC. |
| `usage_usd` | `str` | - |
| `free_usage_usd` | `str` | - |
| `invoiced_usage_usd` | `str` | - |
| `api_usage_usd` | `str` | - |
| `playground_usage_usd` | `str` | - |
| `monthly_budget_usd` | `str \| None` | Project budget, or None when the project has none of its own. |
| `monthly_budget_notification_usd` | `str \| None` | Spend at which a notification is sent, or None when none is configured. |
| `remaining_budget_usd` | `str \| None` | Budget left for the month, or None when no budget is set. |
| `budget_exhausted` | `bool \| None` | True once the budget is spent; None when no budget is set. |
| `projects` | `list[ProjectMonthlyUsageEntry]` | One project's share of a month's organization usage. |

---

## GetOrganizationProjectsResponse

Every project in the organization.

<a id="getorganizationprojectsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `projects` | `list[OrganizationProjectEntry]` | A project in the organization. |

---

## GetOrganizationResponse

Identity of the organization the API key belongs to.

<a id="getorganizationresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier. |
| `name` | `str` | - |
| `created_at` | `datetime` | - |

---

## GetOrganizationUsageSummaryResponse

Daily cost and activity for the organization, per project.

<a id="getorganizationusagesummaryresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `total` | `UsageSummaryEntry` | Totals across every project. Its ``model`` is None. |
| `projects` | `list[OrganizationUsageSummaryProject]` | One project's daily usage inside an organization summary. |

---

## GetProjectApiKeysResponse

Every API key of one project.

<a id="getprojectapikeysresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `api_keys` | `list[ProjectApiKeyEntry]` | An API key of a project, without the secret. |

---

## GetSharedVoicesPayload

Parameters for listing the shared voices of a Text-to-Speech model.

<a id="getsharedvoicespayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Id of the TTS model whose voices to return. |
| `gender` | `TtsVoiceGender \| None` | Only return voices of this gender. |
| `age` | `TtsVoiceAge \| None` | Only return voices of this age. |
| `accent` | `str \| None` | Only return voices with this accent. |
| `use_case` | `list[Annotated[str, Field(max_length=40)]] \| None` | Only return voices tagged with every listed use case. |
| `style` | `list[Annotated[str, Field(max_length=40)]] \| None` | Only return voices tagged with every listed style. |
| `limit` | `int` | Maximum number of voices to return. |
| `cursor` | `str \| None` | Pagination cursor. Pass the same filters alongside it; it points into the filtered list. |

---

## GetSharedVoicesResponse

Response returned when listing the shared voices of a Text-to-Speech model.

<a id="getsharedvoicesresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `voices` | `list[TtsVoiceDetails]` | List of voices matching the filters. |
| `next_page_cursor` | `str \| None` | Pagination token for the next page of results, or None when no more results. |

---

<a id="getttsmodelsresponse"></a>

## GetTTSModelsResponse

```python
GetTTSModelsResponse = GetTtsModelsResponse
```

---

## GetTranscriptionsCountResponse

Breakdown of transcription counts by scope.

<a id="gettranscriptionscountresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `total` | `int` | Total number of transcriptions across all scopes. |
| `public_api` | `int` | Number of transcriptions created via Public API. |
| `playground` | `int` | Number of transcriptions created via the Playground. |

---

## GetTranscriptionsPayload

Parameters for listing transcription jobs.

<a id="gettranscriptionspayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of transcriptions to return. |
| `cursor` | `str \| None` | Pagination cursor for the next page of results. |

---

## GetTranscriptionsResponse

Paginated response for transcription listings.

<a id="gettranscriptionsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `transcriptions` | `list[Transcription]` | List of transcriptions. |
| `next_page_cursor` | `str \| None` | A pagination token that references the next page of results. When None, no additional results are available. |

---

## GetTtsModelsResponse

Response returned when listing available Text-to-Speech models.

<a id="getttsmodelsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `models` | `list[TtsModel]` | List of available Text-to-Speech models. |

---

## GetUsageLogsPayload

Parameters accepted by the usage logs listing endpoint.

<a id="getusagelogspayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `start_time` | `str` | Start of the time window (inclusive). Filters by request end time. |
| `end_time` | `str` | End of the time window (exclusive). Filters by request end time. |
| `limit` | `int` | Maximum number of usage log entries to return. |
| `sort` | `UsageLogsSort` | Sort order by end_time. Use `end_time_desc` to get the most recent entries first. |
| `cursor` | `str \| None` | Pagination cursor for the next page of results. |

---

## GetUsageLogsResponse

Paginated response for usage-log listings.

<a id="getusagelogsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `usage_logs` | `list[UsageLogEntry]` | Per-request usage log entries ordered by end_time. |
| `next_page_cursor` | `str \| None` | Pagination cursor for the next page of results. None if no more pages. |

---

## GetUsageSummaryPayload

Parameters accepted by the usage summary endpoint.

<a id="getusagesummarypayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `start_time` | `str` | Start of the time window (inclusive), ISO 8601 UTC. |
| `end_time` | `str` | End of the time window (exclusive), ISO 8601 UTC. At most 366 days after start. |

---

## GetUsageSummaryResponse

Daily cost and activity for a project, per model and across all models.

<a id="getusagesummaryresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `total` | `UsageSummaryEntry` | Totals across all models. Its ``model`` is None. |
| `models` | `list[UsageSummaryEntry]` | One entry per model that recorded usage. Empty when the project had none. |

---

## GetVoicesCountResponse

Total number of voices in the project.

<a id="getvoicescountresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `total` | `int` | Total number of voices in the project. |

---

## GetVoicesPayload

Parameters for listing voices.

<a id="getvoicespayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of voices to return. |
| `cursor` | `str \| None` | Pagination cursor for the next page of results. |

---

## GetVoicesResponse

Response returned when listing voices.

<a id="getvoicesresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `voices` | `list[Voice]` | List of voices. |
| `next_page_cursor` | `str \| None` | Pagination token for the next page of results, or None when no more results. |

---

<a id="headers"></a>

## Headers

```python
Headers = Mapping[str, str]
```

---

## IceRestart

The server asks the client to restart ICE and PATCH the new offer.

Only on the WebRTC data channel. A client that does not restart loses the
peer connection, and the interaction ends as `client_disconnect`.

<a id="icerestart-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['ice_restart']` | - |
| `reason` | `str` | `turn_draining` is one reason. Restart for any reason, including new ones. |

---

## IceServer

A TURN server, in the shape of an `RTCPeerConnection` ice server entry.

<a id="iceserver-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `urls` | `list[str]` | The TURN server's URLs, for UDP, TCP and TLS. |
| `username` | `str \| None` | The username of the TURN credential. |
| `credential` | `str \| None` | The password of the TURN credential. |

---

<a id="inputaudioformat"></a>

## InputAudioFormat

```python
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
```

---

## InteractionConfig

What an interaction is: the fields of a `create`, on REST and on the WebSocket.

<a id="interactionconfig-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | An Omnio model, as `client.interaction_models.list()` names them. |
| `instructions` | `str` | What Omnio is and how it behaves. With the tools, at most 32,000 characters. |
| `voice` | `str` | A voice the model offers, or a cloned voice's ID. |
| `transport` | `InteractionTransport \| None` | With "webrtc" the server fixes the audio formats and rejects any format set here. |
| `opening` | `InteractionOpening \| None` | Who speaks first. Omnio waits for the user when this is not set. |
| `tools` | `list[InteractionTool] \| None` | At most 64 tools, of which at most 8 are MCP servers. |
| `initial_state` | `dict[str, str \| None] \| None` | What the application is showing when the interaction starts, by name. |
| `history` | `list[TranscriptItem] \| None` | An earlier conversation to continue, in transcript form. |
| `speed` | `float \| None` | Speaking rate multiplier from 0.7 to 1.3; 1.0 (default) is normal speed. |
| `timezone` | `str \| None` | The user's IANA time zone. Omnio uses UTC without it. |
| `language_hints` | `list[str] \| None` | The languages to expect, as codes from the model's `languages`. At most 20. |
| `initial_language` | `str \| None` | The language to open in, as a code from the model's `languages`. |
| `single_language` | `bool \| None` | Hold one language for the whole interaction instead of following the user. |
| `recognition_context` | `RecognitionContext \| None` | Words and phrases to expect, at most 10,000 characters of them. |
| `typing_enabled` | `bool \| None` | Without it the server rejects `user_text`, so the user can only speak. |
| `user_events_enabled` | `bool \| None` | Without it an event with source "user" is rejected as `events_disabled`. |
| `system_events_enabled` | `bool \| None` | Without it an event with source "system" is rejected as `events_disabled`. |
| `input_audio_format` | `InputAudioFormat \| None` | The format of the audio the client sends. "auto" reads it from the container. |
| `input_sample_rate` | `InteractionSampleRate \| None` | The rate of the audio the client sends. Not set with the "auto" format. |
| `input_num_channels` | `int \| None` | The channels of the audio the client sends. Not set with the "auto" format. |
| `output_audio_format` | `OutputAudioFormat \| None` | The format Omnio's audio arrives in. |
| `output_sample_rate` | `InteractionSampleRate \| None` | The rate Omnio's audio arrives at. |
| `return_timestamps` | `bool \| None` | Carry per-character timestamps in `agent_output_audio`. |
| `voice_isolation_enabled` | `bool \| None` | Strip the background from the user's audio before Omnio hears it. |
| `max_duration_ms` | `int \| None` | How long the interaction may run. One hour by default, two at most. |
| `client_reference_id` | `str \| None` | The caller's own ID for this interaction, at most 256 characters. |

---

<a id="interactionendreason"></a>

## InteractionEndReason

```python
InteractionEndReason = Literal[InteractionWebSocketEndReason, "unknown", "never_connected"]
```

---

## InteractionEnded

<a id="interactionended-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['interaction_ended']` | - |
| `reason` | `InteractionWebSocketEndReason` | `turn_draining` is one reason. Restart for any reason, including new ones. |
| `message` | `str \| None` | More about why it ended, when the server had more to say. |

---

## InteractionError

A failure that ends the interaction. The connection then closes with code 1000.

<a id="interactionerror-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['error']` | - |
| `error_code` | `int` | The HTTP status the same failure would carry over REST. |
| `error_type` | `str` | What went wrong, as a stable name to branch on. |
| `error_message` | `str` | What went wrong, in words. |
| `more_info` | `str` | Optional URL pointing to documentation for resolving this error. |
| `request_id` | `str \| None` | Unique identifier for the request, useful for troubleshooting. |
| `validation_errors` | `list[ValidationErrorDetail] \| None` | List of specific field validation failures, if applicable. |

---

<a id="interactionmessage"></a>

## InteractionMessage

```python
InteractionMessage = KnownInteractionMessage | UnknownMessage
```

---

## InteractionModel

One Omnio model, with the voices it speaks in.

<a id="interactionmodel-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier. |
| `name` | `str` | The model's name for a person to read. Pass `id` to the config. |
| `voices` | `list[InteractionVoice]` | The voices this model offers, one of whose `id` goes in the config. |
| `supports_voice_cloning` | `bool` | If model supports cloned voices created with ``client.voices.create()``. |
| `languages` | `list[SupportedLanguage]` | The languages to name in `language_hints` and `initial_language`. |

---

<a id="interactionopening"></a>

## InteractionOpening

```python
InteractionOpening = Annotated[UserOpening | AgentOpening, Field(discriminator="mode")]
```

---

## InteractionReady

The first message of every connection. It settles the audio formats.

<a id="interactionready-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['interaction_ready']` | - |
| `interaction_id` | `str` | Interaction identifier. |
| `input_format` | `InputAudioFormat` | The format the server will read the client's audio as. |
| `input_sample_rate` | `InteractionSampleRate \| None` | None when `input_format` is "auto": the server reads the container. |
| `input_num_channels` | `int \| None` | The channels of the audio the client sends. Not set with the "auto" format. |
| `output_sample_rate` | `InteractionSampleRate` | The rate Omnio's audio arrives at. |
| `output_format` | `OutputAudioFormat` | The format Omnio's audio arrives in. |

---

## InteractionResponse

One stored interaction, with the configuration it ran with.

<a id="interactionresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `dict[str, object]` | The configuration as the server holds it, with its defaults filled in and secrets masked. |

---

<a id="interactionsamplerate"></a>

## InteractionSampleRate

```python
InteractionSampleRate = Literal[8000, 16000, 24000, 44100, 48000]
```

---

<a id="interactionstatus"></a>

## InteractionStatus

```python
InteractionStatus = Literal["in_progress", "completed", "error", "rejected"]
```

---

## InteractionSummary

A stored interaction, as the list reports it.

<a id="interactionsummary-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | Interaction identifier. |
| `model` | `str` | Speech-to-text model to use. |
| `created_at` | `datetime` | When the interaction was created, which is before any client connected. |
| `connected_at` | `datetime \| None` | When a client first connected, or None if none ever did. |
| `ended_at` | `datetime \| None` | When it ended, or None while it is still running. |
| `duration_ms` | `int \| None` | How long it ran, or None while it is still running. |
| `max_duration_ms` | `int` | How long the interaction may run. One hour by default, two at most. |
| `status` | `InteractionStatus` | The interaction is in_progress until it ends, then says how it ended. |
| `end_reason` | `InteractionEndReason \| None` | Why it ended, or None while it is still running. |
| `end_reason_message` | `str \| None` | More about why it ended, when the server had more to say. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `resumed_from` | `str \| None` | The interaction this one continues. |

---

<a id="interactiontool"></a>

## InteractionTool

```python
InteractionTool = Annotated[FunctionTool | WebhookTool | McpServer, Field(discriminator="type")]
```

---

<a id="interactiontranscriptsort"></a>

## InteractionTranscriptSort

```python
InteractionTranscriptSort = Literal["sequence_asc", "sequence_desc"]
```

---

<a id="interactiontransport"></a>

## InteractionTransport

```python
InteractionTransport = Literal["websocket", "webrtc"]
```

---

## InteractionVoice

One voice a model offers. Pass its `id` as the config's `voice`.

<a id="interactionvoice-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier. |
| `description` | `str` | How the voice sounds, in the catalogue's own words. |
| `gender` | `InteractionVoiceGender` | The voice's gender, as the catalogue labels it. |
| `age` | `InteractionVoiceAge` | How old the voice sounds. |
| `accent` | `str` | The accent the voice speaks with, such as "american". |
| `use_case` | `list[str]` | What the voice is meant for, such as "narration". |
| `style` | `list[str]` | How the voice delivers, such as "warm". |

---

<a id="interactionvoiceage"></a>

## InteractionVoiceAge

```python
InteractionVoiceAge = Literal["young", "middle_aged", "old"]
```

---

<a id="interactionvoicegender"></a>

## InteractionVoiceGender

```python
InteractionVoiceGender = Literal["male", "female", "neutral"]
```

---

<a id="interactionwebsocketendreason"></a>

## InteractionWebSocketEndReason

```python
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
```

---

<a id="knowninteractionmessage"></a>

## KnownInteractionMessage

```python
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
```

---

## Language

Deprecated alias for :class:`SupportedLanguage`.

---

<a id="languagecode"></a>

## LanguageCode

```python
LanguageCode = Annotated[str, Field(min_length=2, max_length=2)]
```

ISO 639-1 two-letter language code (e.g. ``"en"``, ``"fr"``).

---

## ListInteractionsResponse

<a id="listinteractionsresponse-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `interactions` | `list[InteractionSummary]` | A stored interaction, as the list reports it. |
| `next_page_cursor` | `str \| None` | Pass as `cursor` for the next page, or None at the last one. |

---

## McpServer

A remote MCP server whose tools Soniox discovers and runs. `timeout_seconds` defaults to 10.

<a id="mcpserver-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['mcp']` | - |
| `server_label` | `str` | Omnio sees each tool as `{server_label}_{tool}`. |
| `url` | `str` | WebSocket URL for realtime transcription. |
| `headers` | `dict[str, str] \| None` | Only `Authorization` and `X-*`; `X-Soniox-*` is reserved. |
| `allowed_tools` | `list[str] \| None` | The server's tools to offer Omnio. All of them when not given. |
| `timeout_seconds` | `int \| None` | Seconds the server waits for the result before it ends the call as failed. |
| `send_session_headers` | `bool \| None` | Add `X-Soniox-Interaction-Id` and `X-Soniox-Client-Reference-Id` to each call. |

---

## MessageRejected

One message the server could not use. The interaction continues.

<a id="messagerejected-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['message_rejected']` | - |
| `reason` | `Literal['invalid_json', 'unknown_type', 'invalid_message']` | `turn_draining` is one reason. Restart for any reason, including new ones. |
| `message` | `str` | What went wrong, in words. |
| `message_type` | `str \| None` | The rejected message's own type, when the server could read it. |

---

## Model

Describes a Soniox transcription model.

<a id="model-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier of the model. |
| `aliased_model_id` | `str \| None` | If this is an alias, the id of the aliased model. None for non-alias models. |
| `name` | `str` | Name of the model. |
| `context_version` | `int \| None` | Version of context supported. |
| `transcription_mode` | `TranscriptionMode` | Transcription mode of the model. |
| `languages` | `list[SupportedLanguage]` | List of languages supported by the model. |
| `supports_language_hints_strict` | `bool` | If model supports 'language_hints_strict' option. |
| `supports_max_endpoint_delay` | `bool` | If model supports 'max_endpoint_delay_ms' option. |
| `supports_endpoint_sensitivity` | `bool` | If model supports the 'endpoint_sensitivity' option. |
| `supports_endpoint_latency_adjustment` | `bool` | If model supports the 'endpoint_latency_adjustment_level' option. |
| `endpoint_latency_adjustment_max_level` | `int` | Maximum endpoint_latency_adjustment_level the model accepts (0 means unsupported). |
| `supports_agent_text_input` | `bool` | If model supports the 'enable_agent_text_input' option. |
| `translation_targets` | `list[TranslationTarget]` | List of supported one-way translation targets. If list is empty, check for one_way_translation field. |
| `two_way_translation_pairs` | `list[str]` | List of supported two-way translation pairs. If list is empty, check for one_way_translation field. |
| `one_way_translation` | `str \| None` | When contains string 'all_languages', any language from languages can be used |
| `two_way_translation` | `str \| None` | When contains string 'all_languages',' any language pair from languages can be used |

---

## OrganizationProjectEntry

A project in the organization.

<a id="organizationprojectentry-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier. |
| `name` | `str` | - |
| `description` | `str` | - |
| `region` | `str` | - |
| `created_at` | `datetime` | - |

---

## OrganizationUsageSummaryProject

One project's daily usage inside an organization summary.

<a id="organizationusagesummaryproject-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier. |
| `name` | `str` | - |
| `total` | `UsageSummaryEntry` | Totals across the project's models. Its ``model`` is None. |
| `models` | `list[UsageSummaryEntry]` | One entry per model that recorded usage in the project. |

---

<a id="outputaudioformat"></a>

## OutputAudioFormat

```python
OutputAudioFormat = Literal[
    "pcm_f32le", "pcm_s16le", "mulaw", "alaw", "wav", "aac", "mp3", "opus", "flac"
]
```

---

## PlaybackPosition

How much of an output the user has heard, as Soniox reports it.

Only on the WebRTC data channel: Soniox handles playback there, so the
client never reports a position.

<a id="playbackposition-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['playback_position']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |
| `played_s` | `float` | Seconds of this output the user has heard. |
| `done` | `bool` | The output has played out, or stopped where it was. |

---

## PositionMessage

How much of an output the user has heard, from the player's clock.

<a id="positionmessage-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['position']` | - |
| `output_index` | `int` | Which output this is, from 0 on this connection. It rises and may skip. |
| `played_s` | `float` | Seconds of this output the user has heard. |
| `done` | `bool` | The output has played out, or stopped where it was. |

---

## ProjectApiKeyEntry

An API key of a project, without the secret.

<a id="projectapikeyentry-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier. |
| `key_prefix` | `str` | Leading characters of the key, enough to recognize it in a list. |
| `name` | `str \| None` | - |
| `permissions` | `list[ApiKeyPermission]` | - |
| `created_at` | `datetime` | - |
| `created_by` | `str` | - |
| `created_by_key_id` | `str \| None` | API key that created this one, or None when a person did. |

---

## ProjectMonthlyUsageEntry

One project's share of a month's organization usage.

<a id="projectmonthlyusageentry-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier. |
| `name` | `str` | - |
| `usage_usd` | `str` | - |
| `free_usage_usd` | `str` | - |
| `invoiced_usage_usd` | `str` | - |
| `api_usage_usd` | `str` | - |
| `playground_usage_usd` | `str` | - |
| `monthly_budget_usd` | `str \| None` | Project budget, or None when the project has none of its own. |

---

## RealtimeEvent

Event payload received from the realtime STT websocket.

<a id="realtimeevent-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `str \| None` | Protocol message type, for messages that are not a transcription result. |
| `seq` | `int \| None` | Position of this response in the stream, when reconnect is enabled. |
| `id` | `int \| None` | The id of the ping this pong answers. |
| `reconnect_token` | `str \| None` | Token that lets a new connection continue this stream. |
| `reconnect_url` | `str \| None` | URL to connect to when continuing this stream. |
| `last_request` | `int \| None` | How many of our messages the server received, in a `reconnected` message. |
| `tokens` | `list[Token]` | Tokens in this result. |
| `final_audio_proc_ms` | `int \| None` | Milliseconds of audio that have been finalized. |
| `total_audio_proc_ms` | `int \| None` | Total milliseconds of audio processed. |
| `finished` | `bool` | Whether this is the final result (session ending). |
| `error_code` | `int \| None` | Error code if the realtime operation failed. |
| `error_type` | `str \| None` | Which error this is.  `connection_replaced` means a newer connection continued the stream. The stream continues there, so this is the end of this session but not of the stream. |
| `error_message` | `str \| None` | Human-readable description of the error. |

<a id="realtimeevent-validate_event"></a>

### validate_event()

```python
validate_event(raw: str | bytes) -> RealtimeEvent
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `raw` | `str \| bytes` | Raw event payload from the realtime API. |

**Returns**

`RealtimeEvent`

---

<a id="realtimesttaudioformat"></a>

## RealtimeSTTAudioFormat

```python
RealtimeSTTAudioFormat = Literal["auto"] | RealtimeSTTHeaderFormat | RealtimeSTTRawFormat
```

Audio formats accepted by the realtime STT websocket.

---

## RealtimeSTTConfig

Configuration for initiating a realtime transcription session.

<a id="realtimesttconfig-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `audio_format` | `RealtimeSTTAudioFormat` | Audio format. Use 'auto' for automatic detection of container formats. |
| `num_channels` | `int \| None` | Number of audio channels (required for raw audio formats). |
| `sample_rate` | `int \| None` | Sample rate in Hz (required for PCM formats). |
| `language_hints` | `list[LanguageCode] \| None` | Expected languages in the audio (ISO language codes). |
| `language_hints_strict` | `bool \| None` | When true, recognition is strongly biased toward language hints (best results when using one language in language_hints). |
| `context` | `StructuredContextInput \| None` | Additional context to improve transcription accuracy. |
| `enable_speaker_diarization` | `bool \| None` | Enable speaker identification. |
| `enable_language_identification` | `bool \| None` | Enable automatic language detection. |
| `enable_endpoint_detection` | `bool \| None` | Enable endpoint detection for utterance boundaries. |
| `enable_agent_text_input` | `bool \| None` | Accept `send_agent_text()` on this session, so words your agent speaks are recognized when the user says them back. The model must support it (`Model.supports_agent_text_input`), or the server refuses the session. |
| `enable_reconnect` | `bool \| None` | Let the session continue on a new connection when this one drops, without losing or repeating any part of the transcript.  The session then pings the server to notice a drop within seconds, and keeps the messages a pong has not confirmed so it can send them again. A `reconnected` event among the results says a drop was recovered from; a caller that would rather stop there can close the session. |
| `idle_timeout_ms` | `int \| None` | How long the server keeps the session when nothing arrives, in milliseconds. Between 3000 and 20000; the default is 20000.  With `enable_reconnect` it is also how long the stream waits to be taken over after a drop, and the session paces its pings by it. |
| `max_endpoint_delay_ms` | `int \| None` | Maximum delay between the end of speech and returned endpoint. Allowed values for maximum delay are between 500ms and 3000ms. The default value is 2000ms |
| `endpoint_sensitivity` | `float \| None` | Adjusts how likely the model is to emit an endpoint. Higher values make endpoints more likely (finalizing sooner); lower values make them less likely. Allowed values are between -1.0 and 1.0; the default is 0.0. Introduced in the Soniox v5 model; earlier models reject it. |
| `endpoint_latency_adjustment_level` | `int \| None` | Fine-tunes the latency/accuracy trade-off of endpoint detection. Allowed values are integers from 0 to 3. |
| `translation` | `TranslationConfigInput \| None` | Translation configuration. |
| `client_reference_id` | `str \| None` | Optional tracking identifier (max 256 chars). |

---

<a id="realtimesttheaderformat"></a>

## RealtimeSTTHeaderFormat

```python
RealtimeSTTHeaderFormat = Literal[
    "aac",
    "aiff",
    "amr",
    "asf",
    "flac",
    "mp3",
    "ogg",
    "wav",
    "webm",
]
```

Container formats whose header carries sample rate and channels.

---

<a id="realtimesttrawformat"></a>

## RealtimeSTTRawFormat

```python
RealtimeSTTRawFormat = Literal[
    "pcm_s8",
    "pcm_s16le",
    "pcm_s16be",
    "pcm_s24le",
    "pcm_s24be",
    "pcm_s32le",
    "pcm_s32be",
    "pcm_u8",
    "pcm_u16le",
    "pcm_u16be",
    "pcm_u24le",
    "pcm_u24be",
    "pcm_u32le",
    "pcm_u32be",
    "pcm_f32le",
    "pcm_f32be",
    "pcm_f64le",
    "pcm_f64be",
    "mulaw",
    "alaw",
]
```

Raw formats with no header - require ``sample_rate`` and ``num_channels``.

---

## RealtimeTTSConfig

Configuration for initiating a realtime Text-to-Speech stream.

<a id="realtimettsconfig-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `stream_id` | `str` | Client stream identifier unique among active streams on a connection. |
| `model` | `str` | Text-to-Speech model to use. |
| `language` | `str` | Language code for Text-to-Speech (e.g., "en"). |
| `voice` | `str` | Voice identifier to generate speech audio with. |
| `audio_format` | `TtsAudioFormat` | Requested output audio format. |
| `sample_rate` | `TtsSampleRate \| None` | Output sample rate in Hz. |
| `bitrate` | `TtsBitrate \| None` | Output bitrate in bits-per-second for compressed formats. |
| `speed` | `float \| None` | Speaking rate multiplier from 0.7 to 1.3; 1.0 (default) is normal speed. |
| `reduce_silence` | `bool \| None` | Shorten the pauses between words. Only for models with 'supports_silence_reduction'. |
| `return_timestamps` | `bool \| None` | Request character-to-audio timestamps on response events. Defaults to false. |
| `client_reference_id` | `str \| None` | Optional tracking identifier (max 256 chars). Ignored with a temporary API key. |

---

## RealtimeTTSEvent

Event payload received from the realtime Text-to-Speech websocket.

<a id="realtimettsevent-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `stream_id` | `str \| None` | Stream identifier associated with this event. |
| `audio` | `str \| None` | Base64 encoded audio chunk, when present. |
| `audio_end` | `bool` | Whether this event contains the last audio payload for the stream. |
| `terminated` | `bool` | Whether the stream has been fully terminated. |
| `error_code` | `int \| None` | Error code if the Text-to-Speech stream failed. |
| `error_message` | `str \| None` | Human-readable error message. |
| `timestamps` | `TtsTimestamps \| None` | Character-to-audio alignment for this chunk, when ``return_timestamps`` is set. |

<a id="realtimettsevent-validate_event"></a>

### validate_event()

```python
validate_event(raw: str | bytes) -> RealtimeTTSEvent
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `raw` | `str \| bytes` | Raw event payload from the realtime API. |

**Returns**

`RealtimeTTSEvent`

***

<a id="realtimettsevent-audio_bytes"></a>

### audio_bytes()

```python
audio_bytes() -> bytes | None
```

Decode and return the audio bytes for this event, if present.

**Returns**

`bytes | None`

---

## RealtimeTTSTextMessage

Text chunk message sent over realtime Text-to-Speech websocket.

<a id="realtimettstextmessage-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | Text chunk to generate into speech. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |
| `stream_id` | `str` | Stream identifier the chunk belongs to. |

---

## RecognitionContext

Names and terms to expect, so recognition gets them right.

<a id="recognitioncontext-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `general` | `list[RecognitionContextItem] \| None` | Facts about the conversation as key-value pairs, such as the domain. |
| `text` | `str \| None` | Free text about the conversation, counted in the 10,000-character limit. |
| `terms` | `list[str] \| None` | Names and words to expect, each spelled as it should come out. |

---

## RecognitionContextItem

<a id="recognitioncontextitem-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `key` | `str` | What the fact is, such as "domain". |
| `value` | `str` | The fact itself. |

---

## RecomputeVoicePayload

Body for preparing a voice for additional models.

<a id="recomputevoicepayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str \| None` | Model to prepare the voice for. If None, prepares it for every not-yet-ready model. |

---

## RegionLimitsEntry

Rate and quota limits configured for one region.

<a id="regionlimitsentry-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `region` | `str` | - |
| `transcribe_rpm` | `str` | - |
| `transcribe_concurrent` | `int` | - |
| `tts_rpm` | `str` | - |
| `tts_concurrent` | `int` | - |
| `transcribe_async_rpm` | `str` | - |
| `transcribe_async_concurrent` | `int` | - |
| `transcribe_async_total_num_files` | `int` | - |
| `transcribe_async_pending_num_files` | `int` | - |
| `files_rpm` | `str` | - |
| `files_total_size_gb` | `str` | - |
| `files_total_count` | `int` | - |
| `voices_rpm` | `str` | - |
| `voices_total_count` | `int` | - |
| `webhooks_concurrent` | `int` | - |

---

## ResumeInteractionConfig

The fields a resume may change. Everything else comes from the interaction resumed.

<a id="resumeinteractionconfig-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `opening` | `InteractionOpening \| None` | Who speaks first. Omnio waits for the user when this is not set. |
| `timezone` | `str \| None` | The user's IANA time zone. Omnio uses UTC without it. |
| `speed` | `float \| None` | Speaking rate multiplier from 0.7 to 1.3; 1.0 (default) is normal speed. |
| `typing_enabled` | `bool \| None` | Without it the server rejects `user_text`, so the user can only speak. |
| `user_events_enabled` | `bool \| None` | Without it an event with source "user" is rejected as `events_disabled`. |
| `system_events_enabled` | `bool \| None` | Without it an event with source "system" is rejected as `events_disabled`. |
| `initial_state` | `dict[str, str \| None] \| None` | The state of the application now. A name with `None` clears it. |
| `max_duration_ms` | `int \| None` | How long the interaction may run. One hour by default, two at most. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |

---

## ResumeInteractionPayload

The body of a resume: what the new interaction changes, plus the wait for its client.

<a id="resumeinteractionpayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `connect_timeout_ms` | `int \| None` | How long the server waits for a client to connect. A minute by default. |

---

## StateMessage

What the user sees or has selected now, under a name of the client's own.

<a id="statemessage-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['state']` | - |
| `name` | `str` | What this state is, such as "page". Sending the name again replaces it. |
| `content` | `str \| None` | None clears the name. |

---

## StateRejected

<a id="staterejected-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['state_rejected']` | - |
| `reason` | `Literal['too_long', 'rate_limited', 'too_many_names']` | `turn_draining` is one reason. Restart for any reason, including new ones. |
| `name` | `str` | The state the server dropped. Its earlier content still stands. |
| `message` | `str` | Why, in words. |

---

## StructuredContext

Optional structured context provided to the transcription engine.

For ergonomics, ``general`` and ``translation_terms`` also accept a plain
dict in addition to the typed item lists:

- ``general={"domain": "Healthcare"}`` (dict of key -> value)
- ``translation_terms={"Mr. Smith": "Sr. Smith"}`` (dict of source -> target)

<a id="structuredcontext-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `general` | `Annotated[StructuredContextGeneralInput, Field(union_mode='left_to_right')] \| None` | Structured key-value pairs describing domain, topic, intent, participant names, etc. |
| `text` | `str \| None` | Longer free-form background text, prior interaction history, reference documents, or meeting notes. |
| `terms` | `list[str] \| None` | Domain-specific or uncommon words to recognize. |
| `translation_terms` | `Annotated[StructuredContextTranslationTermsInput, Field(union_mode='left_to_right')] \| None` | Custom translations for ambiguous terms. |

---

<a id="structuredcontextgeneralinput"></a>

## StructuredContextGeneralInput

```python
StructuredContextGeneralInput = list[StructuredContextGeneralItem] | dict[str, str]
```

Accepted input shapes for ``StructuredContext.general``.

---

## StructuredContextGeneralItem

Single general context key/value pair for transcription context.

<a id="structuredcontextgeneralitem-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `key` | `str` | The key describing the context type (e.g., "domain", "topic", "doctor"). |
| `value` | `str` | The value for the context key. |

---

<a id="structuredcontextinput"></a>

## StructuredContextInput

```python
StructuredContextInput = StructuredContext | dict[str, Any]
```

Accepted input for the ``context`` field - typed object or a plain dict.

---

## StructuredContextTranslationTerm

Defines a translation term mapping used in structured context.

<a id="structuredcontexttranslationterm-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `source` | `str` | The source term to translate. |
| `target` | `str` | The target translation for the term. |

---

<a id="structuredcontexttranslationtermsinput"></a>

## StructuredContextTranslationTermsInput

```python
StructuredContextTranslationTermsInput = list[StructuredContextTranslationTerm] | dict[str, str]
```

Accepted input shapes for ``StructuredContext.translation_terms``.

---

## SupportedLanguage

Represents a supported language for transcription or translation.

<a id="supportedlanguage-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `code` | `str` | 2-letter language code (ISO format). |
| `name` | `str` | Language name. |

---

<a id="token_text_end"></a>

## TOKEN_TEXT_END

```python
TOKEN_TEXT_END = "<end>"
```

---

<a id="token_text_fin"></a>

## TOKEN_TEXT_FIN

```python
TOKEN_TEXT_FIN = "<fin>"
```

---

<a id="ttsmodel"></a>

## TTSModel

```python
TTSModel = TtsModel
```

---

<a id="ttsvoice"></a>

## TTSVoice

```python
TTSVoice = TtsVoice
```

---

<a id="ttsvoiceage"></a>

## TTSVoiceAge

```python
TTSVoiceAge = TtsVoiceAge
```

---

<a id="ttsvoicedetails"></a>

## TTSVoiceDetails

```python
TTSVoiceDetails = TtsVoiceDetails
```

---

<a id="temporaryapikeyusagetype"></a>

## TemporaryApiKeyUsageType

```python
TemporaryApiKeyUsageType = Literal["transcribe_websocket", "tts_rt"]
```

Intended usage for temporary API keys.

---

## Token

Token metadata emitted during realtime streaming transcriptions.

<a id="token-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | The transcribed text. |
| `start_ms` | `int \| None` | Start time in milliseconds relative to audio start. |
| `end_ms` | `int \| None` | End time in milliseconds relative to audio start. |
| `confidence` | `float \| None` | Confidence score (0.0 to 1.0). |
| `is_final` | `bool \| None` | Whether this is a finalized token. |
| `speaker` | `str \| None` | Speaker identifier (if diarization enabled). |
| `translation_status` | `str \| None` | Translation status of this token. |
| `language` | `str \| None` | Detected language code (if language identification enabled). |
| `source_language` | `str \| None` | Source language for translated tokens. |

---

## ToolCall

A `function` tool to run here. Answer it with `send_tool_result`.

<a id="toolcall-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['tool_call']` | - |
| `call_id` | `str` | Call identifier. |
| `name` | `str` | The tool to run, as the interaction's own tools name it. |
| `arguments` | `str` | The arguments Omnio chose, as a JSON string. |

---

## ToolCancel

The server gave up on the call: it timed out, or the interaction ended.

<a id="toolcancel-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['tool_cancel']` | - |
| `call_id` | `str` | Call identifier. |

---

## ToolPending

The call is still waiting for its result. Repeated while it waits.

<a id="toolpending-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['tool_pending']` | - |
| `call_id` | `str` | Call identifier. |

---

## ToolResult

The outcome of a call, whoever ran it. The last message for this call.

<a id="toolresult-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['tool_result']` | - |
| `call_id` | `str` | Call identifier. |
| `status` | `ToolStatus` | How the call finished. |
| `output` | `str` | What the tool returned, or the error that stopped it. |

---

## ToolResultMessage

The outcome of a tool call the client ran. Carries the output or the error.

<a id="toolresultmessage-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['tool_result']` | - |
| `call_id` | `str` | Call identifier. |
| `result` | `str \| None` | What the tool returned, as a string. |
| `error` | `str \| None` | Why the tool failed, instead of a result. |

---

## ToolStart

Omnio called a tool, of any kind.

<a id="toolstart-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['tool_start']` | - |
| `call_id` | `str` | Call identifier. |
| `name` | `str` | The tool Omnio is calling. |
| `arguments` | `str` | The arguments Omnio chose, as a JSON string. |

---

<a id="toolstatus"></a>

## ToolStatus

```python
ToolStatus = Literal["ok", "error", "cancelled"]
```

---

## TranscriptAgentOutput

<a id="transcriptagentoutput-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_output']` | - |
| `text` | `str` | What Omnio said. |

---

## TranscriptAgentSilence

Omnio considered responding and stayed silent.

<a id="transcriptagentsilence-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['agent_silence']` | - |

---

## TranscriptEvent

<a id="transcriptevent-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['event']` | - |
| `content` | `str` | None clears the name. |
| `source` | `EventSource` | The source term to translate. |

---

## TranscriptInterruption

The user interrupted the output before this item.

<a id="transcriptinterruption-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['interruption']` | - |

---

<a id="transcriptitem"></a>

## TranscriptItem

```python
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
```

---

## TranscriptToolCall

<a id="transcripttoolcall-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['tool_call']` | - |
| `call_id` | `str` | Call identifier. |
| `name` | `str` | The tool Omnio called. |
| `arguments` | `str` | The arguments Omnio chose, as a JSON string. |

---

## TranscriptToolResult

<a id="transcripttoolresult-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['tool_result']` | - |
| `call_id` | `str` | Call identifier. |
| `output` | `str` | What the tool returned, or the error that stopped it. |
| `status` | `ToolStatus` | How the call finished. |

---

## TranscriptUserInput

<a id="transcriptuserinput-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['user_input']` | - |
| `text` | `str` | What the user said or typed. |
| `typed` | `bool \| None` | The user typed this rather than said it. |

---

## Transcription

Represents a transcription job tracked by Soniox.

Transcriptions are automatically deleted 30 days after creation.

<a id="transcription-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier of the transcription (UUID). |
| `status` | `TranscriptionStatus` | Current status of the transcription. |
| `created_at` | `datetime` | UTC timestamp when the transcription was created. |
| `model` | `str` | Speech-to-text model used. |
| `audio_url` | `str \| None` | URL of the audio file being transcribed. |
| `file_id` | `str \| None` | ID of the uploaded file being transcribed (UUID). |
| `filename` | `str` | Name of the file being transcribed. |
| `language_hints` | `list[str] \| None` | Expected languages in the audio. If not specified, languages are automatically detected. |
| `enable_speaker_diarization` | `bool` | When true, speakers are identified and separated in the transcription output. |
| `enable_language_identification` | `bool` | When true, language is detected for each part of the transcription. |
| `audio_duration_ms` | `int \| None` | Duration of the audio in milliseconds. Only available after processing begins. |
| `error_type` | `str \| None` | Error type if transcription failed. None for successful or in-progress transcriptions. |
| `error_message` | `str \| None` | Error message if transcription failed. None for successful or in-progress transcriptions. |
| `webhook_url` | `str \| None` | URL to receive webhook notifications when transcription is completed or fails. |
| `webhook_auth_header_name` | `str \| None` | Name of the authentication header sent with webhook notifications. |
| `webhook_auth_header_value` | `str \| None` | Authentication header value. Always returned masked. |
| `webhook_status_code` | `int \| None` | HTTP status code received from your server when webhook was delivered. None if not yet sent. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |

---

<a id="transcriptionstatus"></a>

## TranscriptionStatus

```python
TranscriptionStatus = Literal["queued", "processing", "completed", "error"]
```

Current status of the transcription job.

---

## TranscriptionTranscript

Transcript data including the full text and tokens.

<a id="transcriptiontranscript-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier of the transcription this transcript belongs to (UUID). |
| `text` | `str` | Complete transcribed text content. |
| `tokens` | `list[Token]` | List of detailed token information with timestamps and metadata. |

---

## TranslationConfig

Configuration describing how translation should be performed.

<a id="translationconfig-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `TranslationType` | Translation type. |
| `target_language` | `LanguageCode \| None` | Target language code for translation (e.g., "fr", "es", "de") (one_way). |
| `language_a` | `LanguageCode \| None` | First language code (two_way). |
| `language_b` | `LanguageCode \| None` | Second language code (two_way). |

<a id="translationconfig-validate_logic"></a>

### validate_logic()

```python
validate_logic() -> TranslationConfig
```

**Returns**

`TranslationConfig`

---

<a id="translationconfiginput"></a>

## TranslationConfigInput

```python
TranslationConfigInput = TranslationConfig | dict[str, Any]
```

Accepted input for the ``translation`` field - typed object or a plain dict.

---

## TranslationTarget

Describes translation targets offered by a model.

<a id="translationtarget-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `target_language` | `str` | Target language code for translation (e.g., "fr", "es", "de") (one_way). |
| `source_languages` | `list[str]` | List of source language codes. |
| `exclude_source_languages` | `list[str]` | Source language codes excluded for this target. |

---

<a id="translationtype"></a>

## TranslationType

```python
TranslationType = Literal["one_way", "two_way"]
```

Supported translation configuration types.

---

<a id="ttsaudioformat"></a>

## TtsAudioFormat

```python
TtsAudioFormat = Literal[
    "pcm_f32le",
    "pcm_s16le",
    "pcm_mulaw",
    "pcm_alaw",
    "wav",
    "aac",
    "mp3",
    "opus",
    "flac",
]
```

Allowed audio formats for Text-to-Speech output.

---

<a id="ttsbitrate"></a>

## TtsBitrate

```python
TtsBitrate = Literal[32000, 64000, 96000, 128000, 192000, 256000, 320000]
```

Allowed output bitrates in bits-per-second for compressed Text-to-Speech formats.

---

## TtsModel

Represents a Text-to-Speech model.

<a id="ttsmodel-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier of the model. |
| `aliased_model_id` | `str \| None` | If this is an alias, the id of the aliased model. None for non-alias models. |
| `name` | `str` | Name of the model. |
| `voices` | `list[TtsVoice]` | Voices supported by this model. |
| `languages` | `list[SupportedLanguage]` | Languages supported by this model. |
| `supports_timestamps` | `bool` | If model supports character-to-audio timestamps ('return_timestamps'). |
| `supports_voice_cloning` | `bool` | If model supports cloned voices created with ``client.voices.create()``. |
| `voice_cloning_max_audio_duration_ms` | `int \| None` | Maximum reference clip duration for voice cloning (None when cloning is unsupported). |
| `supports_speed_adjustment` | `bool` | If model supports adjusting the speaking rate via the 'speed' parameter. |
| `speed_min` | `float \| None` | Minimum supported speaking rate (None when speed adjustment is unsupported). |
| `speed_max` | `float \| None` | Maximum supported speaking rate (None when speed adjustment is unsupported). |
| `supports_silence_reduction` | `bool` | If model supports shortening pauses between words via 'reduce_silence'. |

---

<a id="ttssamplerate"></a>

## TtsSampleRate

```python
TtsSampleRate = Literal[8000, 16000, 24000, 44100, 48000]
```

Allowed output sample rates in Hz for Text-to-Speech.

---

## TtsTimestamps

Character-to-audio alignment attached to realtime Text-to-Speech events.

The three arrays are parallel and equal-length: each index maps one character
of the (preprocessed) spoken text to the audio span that pronounces it.

<a id="ttstimestamps-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `characters` | `list[str]` | One entry per character (Unicode codepoint) of the spoken text. |
| `character_start_times_seconds` | `list[float]` | Start time of each character, in seconds. |
| `character_end_times_seconds` | `list[float]` | End time of each character, in seconds. |

---

## TtsVoice

Represents a Text-to-Speech voice.

<a id="ttsvoice-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier of the voice. |
| `description` | `str` | Description of the voice. |
| `gender` | `TtsVoiceGender` | Gender of the voice. |

---

<a id="ttsvoiceage"></a>

## TtsVoiceAge

```python
TtsVoiceAge = Literal["young", "middle_aged", "old"]
```

Perceived age of a Text-to-Speech voice.

---

## TtsVoiceDetails

A shared Text-to-Speech voice with its descriptive tags.

<a id="ttsvoicedetails-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier of the voice. |
| `description` | `str` | Description of the voice. |
| `gender` | `TtsVoiceGender` | Gender of the voice. |
| `age` | `TtsVoiceAge` | Perceived age of the speaker. |
| `accent` | `str` | Accent of the voice, e.g. 'american', 'british'. |
| `use_case` | `list[str]` | Tags describing what the voice is suited for, e.g. 'narration', 'conversational'. |
| `style` | `list[str]` | Tags describing how the voice sounds, e.g. 'warm', 'energetic'. |

---

<a id="ttsvoicegender"></a>

## TtsVoiceGender

```python
TtsVoiceGender = Literal["male", "female", "neutral"]
```

Reported gender of a Text-to-Speech voice.

---

## UnknownMessage

A message type this version does not know. The server may add types at any time.

<a id="unknownmessage-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `str` | - |

---

## UploadFilePayload

Optional metadata supplied at upload time.

<a id="uploadfilepayload-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `client_reference_id` | `str \| None` | Optional tracking identifier string. Does not need to be unique |

---

## UsageLogEntry

A single usage-log entry describing one API request.

<a id="usagelogentry-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `uuid` | `str` | Unique identifier of the request. |
| `request_scope` | `str` | Scope of the request (api / playground). |
| `client_reference_id` | `str` | Client reference ID supplied on the original request. Empty string if none. |
| `model` | `str` | Model identifier. |
| `start_time` | `datetime` | When the request started. |
| `end_time` | `datetime` | When the request ended. |
| `input_text_tokens` | `int` | - |
| `input_audio_tokens` | `int` | - |
| `input_agent_text_tokens` | `int` | - |
| `input_audio_duration_ms` | `int` | - |
| `output_text_tokens` | `int` | - |
| `output_audio_tokens` | `int` | - |
| `output_audio_duration_ms` | `int` | - |
| `cost_usd` | `str` | - |
| `input_cost_usd` | `str` | - |
| `input_text_cost_usd` | `str` | - |
| `input_audio_cost_usd` | `str` | - |
| `input_agent_text_cost_usd` | `str` | - |
| `output_cost_usd` | `str` | - |
| `output_text_cost_usd` | `str` | - |
| `output_audio_cost_usd` | `str` | - |

---

<a id="usagelogssort"></a>

## UsageLogsSort

```python
UsageLogsSort = Literal["end_time_asc", "end_time_desc"]
```

---

## UsageSummaryEntry

Daily usage rolled up for one model, or for all models when ``model`` is None.

The per-day lists are aligned by index with ``days``; every day in the window is
present, so days without usage are zeros.

<a id="usagesummaryentry-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str \| None` | Model identifier, or None for the entry totalling all models. |
| `days` | `list[date]` | UTC dates covered, ascending. Indexes into every per-day list below. |
| `total_cost_usd` | `str` | - |
| `total_input_cost_usd` | `str` | - |
| `total_output_cost_usd` | `str` | - |
| `total_duration_cost_usd` | `str` | - |
| `total_api_cost_usd` | `str` | - |
| `total_playground_cost_usd` | `str` | - |
| `cost_usd` | `list[str]` | - |
| `input_cost_usd` | `list[str]` | - |
| `output_cost_usd` | `list[str]` | - |
| `duration_cost_usd` | `list[str]` | - |
| `api_cost_usd` | `list[str]` | - |
| `playground_cost_usd` | `list[str]` | - |
| `total_num_requests` | `int` | - |
| `total_input_text_tokens` | `int` | - |
| `total_input_audio_tokens` | `int` | - |
| `total_input_agent_text_tokens` | `int` | - |
| `total_input_audio_duration_ms` | `int` | - |
| `total_output_text_tokens` | `int` | - |
| `total_output_audio_tokens` | `int` | - |
| `total_output_audio_duration_ms` | `int` | - |
| `total_duration_ms` | `int` | - |
| `num_requests` | `list[int]` | - |
| `input_text_tokens` | `list[int]` | - |
| `input_audio_tokens` | `list[int]` | - |
| `input_agent_text_tokens` | `list[int]` | - |
| `input_audio_duration_ms` | `list[int]` | - |
| `output_text_tokens` | `list[int]` | - |
| `output_audio_tokens` | `list[int]` | - |
| `output_audio_duration_ms` | `list[int]` | - |
| `duration_ms` | `list[int]` | How long it ran, or None while it is still running. |

---

## UserHearing

A caption of the speech so far. Each message replaces the one before it.

<a id="userhearing-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['user_hearing']` | - |
| `final` | `str` | The words the server has settled on. |
| `nonfinal` | `str` | The words it may still revise. |

---

## UserInput

The user's words, now part of the conversation.

<a id="userinput-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['user_input']` | - |
| `text` | `str` | What the user said or typed. |
| `typed` | `bool` | The user typed this rather than said it. |

---

## UserOpening

Omnio waits for the user to speak first.

<a id="useropening-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `mode` | `Literal['user']` | - |

---

## UserTextMessage

Text the user typed. The interaction needs `typing_enabled`.

<a id="usertextmessage-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['user_text']` | - |
| `text` | `str` | What the user typed. Omnio takes it as complete input. |

---

## UserTextRejected

<a id="usertextrejected-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['user_text_rejected']` | - |
| `reason` | `Literal['too_long', 'rate_limited', 'typing_disabled']` | `turn_draining` is one reason. Restart for any reason, including new ones. |
| `message` | `str` | Why, in words. |

---

## ValidationErrorDetail

<a id="validationerrordetail-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `error_type` | `str` | What went wrong, as a stable name to branch on. |
| `location` | `str` | Which field of the request the error is about. |
| `message` | `str` | What went wrong, in words. |

---

## Voice

A cloned Text-to-Speech voice created from a reference audio clip.

<a id="voice-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Unique identifier of the voice. |
| `name` | `str` | Name of the voice, unique within the project. |
| `filename` | `str` | Original file name of the uploaded reference clip. |
| `created_at` | `datetime` | UTC timestamp indicating when the voice was created. |
| `models` | `list[VoiceModel]` | Voice readiness status for each available model. |

---

## VoiceModel

Per-model readiness status of a voice.

<a id="voicemodel-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Name of the model. |
| `status` | `VoiceModelStatus` | Has to be 'ready' for the voice to be usable with this model. |
| `error_type` | `str \| None` | Machine-readable error category when status is 'failed'; None otherwise. |
| `error_message` | `str \| None` | Human-readable error message when status is 'failed'; None otherwise. |

---

<a id="voicemodelstatus"></a>

## VoiceModelStatus

```python
VoiceModelStatus = Literal["not_computed", "processing", "ready", "failed"]
```

Readiness of a voice for a given model. Must be 'ready' to use the voice with that model.

---

## WebhookAuthConfig

Configuration for webhook authentication headers.

<a id="webhookauthconfig-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `name` | `str` | Expected header name (case-insensitive comparison). |
| `value` | `str` | Expected header value (exact match). |

---

## WebhookEvent

Basic webhook event metadata.

<a id="webhookevent-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `id` | `str` | Transcription ID (UUID). |
| `status` | `Literal['completed', 'error']` | Transcription result status. |

---

## WebhookTool

A tool Soniox runs, by POSTing the arguments to `url`. `timeout_seconds` defaults to 10.

<a id="webhooktool-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `type` | `Literal['webhook']` | - |
| `name` | `str` | The tool's name, as Omnio sees it. |
| `description` | `str` | What the tool does, for Omnio to decide when to call it. |
| `parameters` | `dict[str, object]` | The arguments Omnio fills in, as a whole JSON Schema object: `{"type": "object", "properties": {...}, "required": [...]}`. |
| `url` | `str` | WebSocket URL for realtime transcription. |
| `headers` | `dict[str, str] \| None` | Only `Authorization` and `X-*`; `X-Soniox-*` is reserved. |
| `timeout_seconds` | `int \| None` | Seconds the server waits for the result before it ends the call as failed. |
| `send_session_headers` | `bool \| None` | Add `X-Soniox-Interaction-Id` and `X-Soniox-Client-Reference-Id` to each call. |

---

<a id="validate_interaction_message"></a>

## validate_interaction_message()

```python
validate_interaction_message(raw: str | bytes) -> InteractionMessage
```

Parse one JSON frame from the server into the message it carries.

A `type` this release does not know arrives as `UnknownMessage`, because the
server may add message types at any time. A type it does know and cannot
read raises instead, so a changed field cannot turn an `error` or an
`interaction_ended` into something the caller skips.
docs: omnio/error-handling.mdx

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `raw` | `str \| bytes` | Raw event payload from the realtime API. |

**Returns**

`InteractionMessage`