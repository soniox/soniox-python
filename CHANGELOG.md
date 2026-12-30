# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by Keep a Changelog and this project follows Semantic Versioning.

## Quick Guide for Contributors

- Every PR that changes behavior must update **[Unreleased]**.
- Write from the **user’s perspective** (what changed for SDK users).
- Keep entries short (one clear sentence).
- Use the correct section: **Added**, **Changed**, **Fixed**, **Deprecated**, **Removed**, **Security**.
- Avoid internal details or commit-style messages.

**Release process (maintainers):**

- Rename **[Unreleased]** → new version + date.
- Add a fresh empty **[Unreleased]** section at the top.

### Version Categories Guide

Use the following categories when adding entries:

- **Added** - new features or capabilities.
- **Changed** - updates to existing functionality.
- **Deprecated** - features that will be removed soon.
- **Removed** - features removed in this version.
- **Fixed** - bug fixes.
- **Security** - vulnerability fixes.

---

### Writing Guidelines

- Write entries from the **user's perspective**, not implementation details.
  - ✅ "Added async file uploads"
  - ❌ "Refactored upload handler"

- Keep lines short and scannable.
- Group related changes into one bullet when possible.
- Avoid commit-message noise.
- Every released version should have a date.

---

### Versioning Notes

This project follows Semantic Versioning:

- **MAJOR** version when you make incompatible API changes.
- **MINOR** version when you add functionality in a backward-compatible manner.
- **PATCH** version when you make backward-compatible bug fixes.

Examples:

- `1.0.0` - stable API
- `1.1.0` - new features added
- `1.1.1` - bug fixes only

---

## [Unreleased]

### Fixed

- `stream_audio` and `stream_audio_async` now return full-sized chunks until the final chunk even when a stream returns fewer bytes than requested.

## [2.13.0] - 15 dec 2026

### Added

- Interactions (Omnio), for building voice agents and in-app assistants: `client.interactions` creates, resumes,
  lists, deletes and reads the transcript of an interaction, and
  `client.realtime.interactions` runs the live session. Sync and async.
- A live session sends the user's audio and typed text, reports app events and state,
  answers Omnio's tool calls, and stops Omnio mid-sentence.
- `simulate_playback=True` reports the playback position from a clock, for a caller
  with no audio player to ask. Without it, report what your player played with
  `report_position()`, or Omnio treats every output as unheard.
- The WebRTC transport: `join_webrtc()` carries the audio on the peer connection's
  tracks, and Soniox handles playback. Install the `webrtc`
  extra for it. The sync session runs an event loop on a thread of its own, because
  WebRTC here is `aiortc`, and yields Omnio's speech from
  `receive_audio_chunks()`, as the Text-to-Speech sessions do.
- `interactions.delete_all()` deletes every stored interaction, as `files.delete_all()`
  does for files.

### Changed

- Python 3.11 is now the minimum version. Python 3.10 reached end of life in October 2026.
- `websockets` 14.0 is now the minimum version. Earlier versions do not accept
  the `additional_headers` argument the SDK uses to put the API key on the
  WebSocket handshake.

### Deprecated

### Fixed

- A realtime STT stream that drops while your connection limit is full is now
  continued. The reconnect dial read the server's 429 as a refusal and ended
  the stream; it waits and dials again.

### Removed

---

## [2.12.0] - 23 nov 2026

### Added

- `idle_timeout_ms` on `RealtimeSTTConfig`: how long the server keeps the session when nothing arrives, between 3000 and 20000 milliseconds. With `enable_reconnect` it is also how long the stream waits to be continued, and shortening it below 8000 shortens the session's pings to match.
- `enable_reconnect` on `RealtimeSTTConfig`: a realtime STT session continues on a new connection when one drops, without losing or repeating any part of the transcript. The session pings the server to notice a drop within seconds and sends again what the server did not receive. A `reconnected` event among the results says a drop was recovered from, and `RealtimeEvent` carries `error_type` so a stream a newer connection has taken over can be told apart from one that ended.
  Audio and control messages sent while the session is between connections are kept and go out once the stream has been continued. Attempts are bounded by the window the stream has left and spaced by a jittered wait, so one hung connection cannot use up the window and sessions dropped at the same moment do not all return together. A drop after the audio has ended is continued too, so the final results are not lost.

### Changed

### Deprecated

### Fixed

- A reconnecting realtime STT session counts the window it has to continue a stream from the last message the server sent, not from the last pong. A pong waits behind the audio already sent, so a caller feeding a file faster than the server reads it had a window that had already closed by the time a connection dropped, and the stream was given up on without a single attempt.
- Closing a realtime STT session now closes the connection, which is what tells the server the stream is over. A session that only let the socket go left the stream waiting out its idle timeout, and that wait is billed and holds a concurrent request slot.
- Calling `finish()` again, or closing a realtime STT session after it, no longer sends the end-of-audio message a second time.
- A realtime STT session no longer takes an `error_code` of zero for an error.

### Removed

---

## [2.11.0] - 3 nov 2026

### Added

- `TOKEN_TEXT_END` and `TOKEN_TEXT_FIN` are exported from `soniox.types`: the markers a realtime token carries for a detected endpoint and a finalized segment.
- `SONIOX_API_BASE_URL`, `SONIOX_WS_URL`, `SONIOX_TTS_API_URL` and `SONIOX_TTS_WS_URL`: both clients read every endpoint from the environment, so a deployment can be selected without changing code. A constructor argument still wins.
- `enable_agent_text_input` on `RealtimeSTTConfig` and `session.send_agent_text(text, end_of_segment=...)` (sync and async), which tell Soniox what your agent is saying so those words are recognized when the user says them back. The model must report `supports_agent_text_input`.
- `supports_agent_text_input` on `Model`, and the agent-text token and cost fields on `UsageLogEntry` and `UsageSummaryEntry`.
- `examples/soniox_client/agent_text_example.py` and its async counterpart, and a README section on timing agent text to playback and where echo cancellation belongs.
- `client.organization` (sync and async): the organization's identity, balance, limits, monthly usage, usage summary and projects, plus listing, creating and deleting a project's API keys. These endpoints need an organization API key, not a project key.
- `examples/soniox_client/organization_example.py` and its async counterpart.

### Changed

- `UsageSummaryEntry` carries the `api_cost_usd` and `playground_cost_usd` splits the API now returns, per day and as totals.

### Deprecated

### Fixed

### Removed

---

## [2.10.0] - 2 oct 2026

### Added

- `SonioxPermissionDeniedError`, raised when the API key lacks the [permission](https://soniox.com/docs/guides/api-key-permissions) for a call (HTTP `403`, `error_type` `permission_denied`). It subclasses `SonioxAPIError`; other `403` errors, such as `temp_api_key_session_expired`, still raise `SonioxAuthenticationError`.
- `client.voices.list_shared()` and `list_all_shared()` (and async variants) listing a TTS model's shared voices, filterable by gender, age, accent, use case and style.
- `supports_voice_cloning` and `voice_cloning_max_audio_duration_ms` on `TtsModel`.
- `TtsVoiceDetails`, `TtsVoiceAge`, `GetSharedVoicesPayload` and `GetSharedVoicesResponse` types, plus `TTSVoiceDetails` and `TTSVoiceAge` schema-cased aliases.

### Changed

- Realtime STT and TTS now send the API key as an `Authorization: Bearer` header on the WebSocket handshake instead of in the config message. You pass the key the same way as before, to `SonioxClient()` or to `connect()`.

### Deprecated

### Fixed

### Removed

- `api_key` on `RealtimeSTTConfig` and `RealtimeTTSConfig`. The key now travels on the handshake, and `connect()` never read this field — it resolved the key from its own `api_key` argument or the client. Passing it to the constructor is still accepted and ignored; reading `config.api_key` now raises `AttributeError`.
- `build_payload()` on `RealtimeSTTConfig` and `RealtimeTTSConfig`. It existed only to copy the API key into the config message, which no longer carries it.
- The realtime session and connection classes now take the API key as a required argument after `config` (`RealtimeSTTSession(url, config, api_key, ...)`). This affects you only if you construct them directly instead of through `client.realtime.stt.connect()` / `client.realtime.tts.connect()`.

---

## [2.9.0] - 11 aug 2026

### Added

- `client.usage.summary()` (and async variant) returning daily cost and activity for a project, per model and in total.
- `client.concurrency_limits.history()` (and async variant) returning historical concurrent stream counts per minute, hour, or day, for `stt` or `tts`.
- `reduce_silence` on `CreateTtsConfig` and `RealtimeTTSConfig`, shortening the pauses between words. Supported models report `supports_silence_reduction` in `TtsModel`.

### Changed

- Default TTS model is now `tts-rt-v2` (previously `tts-rt-v1`).

### Deprecated

### Fixed

### Removed

---

## [2.8.0] - 30 jun 2026

### Added

- `speed` field on `CreateTtsConfig` and `RealtimeTTSConfig` (float 0.7–1.3, default 1.0) to control the speaking rate of generated speech. Supported on both REST and realtime.
- `return_timestamps` field on `RealtimeTTSConfig` to request character-to-audio alignment. When enabled, realtime response events carry a `timestamps` object (new `TtsTimestamps` type: parallel `characters` / `character_start_times_seconds` / `character_end_times_seconds` arrays). Realtime only — the REST endpoint streams raw audio and ignores it.
- `supports_endpoint_sensitivity`, `supports_endpoint_latency_adjustment`, and `endpoint_latency_adjustment_max_level` capability fields on the STT `Model` type, surfacing which endpoint-detection options a model accepts.
- Voices (voice-cloning) API at `client.voices` (sync and async): `list`, `list_all`, `count`, `get`, `get_or_none`, `create` (clone from a reference audio clip), `recompute` (prepare a voice for newly released models), `delete`, and `delete_if_exists`. New `Voice`, `VoiceModel`, and `VoiceModelStatus` types.
- `supports_timestamps`, `supports_speed_adjustment`, `speed_min`, and `speed_max` capability fields on the `TtsModel` type, surfacing which models support timestamps and speed adjustment and the supported speed range.

### Changed

- TTS examples and README now demonstrate `speed`, realtime `return_timestamps`, and voice cloning (`client.voices`).

---

## [2.7.0] - 24 jun 2026

### Added

- `endpoint_latency_adjustment_level` field on `RealtimeSTTConfig` (integer 0–3) to fine-tune the latency/accuracy trade-off of realtime endpoint detection.

### Changed

- TTS REST output settings (`audio_format`, `sample_rate`, `bitrate`) now live on `CreateTtsConfig`; `generate()` and `generate_to_file()` take the utterance's `text`, `voice`, `model`, and `language` directly. Each field now has a single home (no more flat-vs-config overlap). Existing flat-keyword calls keep working (see Deprecated).
- During the deprecation overlap, when a deprecated field is set both on the config and as a flat argument, the config value now takes precedence uniformly across STT and TTS (previously `client_reference_id` resolved the other way).

### Deprecated

- Passing `audio_format`, `sample_rate`, or `bitrate` as keyword arguments to TTS `generate()` / `generate_to_file()` is deprecated; set them on `CreateTtsConfig` instead. The keyword arguments still work but emit a `DeprecationWarning` and will be removed in a future major release.
- Setting `model`, `voice`, or `language` on `CreateTtsConfig` is deprecated; pass them directly to `generate()` / `generate_to_file()` (they describe the utterance, not output encoding).
- Relying on the default TTS `language` (`"en"`) is deprecated; pass `language` explicitly to `generate()` / `generate_to_file()`. It will become a required argument in the next major release.
- Setting `model` or `client_reference_id` on `CreateTranscriptionConfig` is deprecated; pass them directly to the transcription `create*` calls.

### Removed

- The internal module constants `DEFAULT_LANGUAGE` and `DEFAULT_AUDIO_FORMAT` in `soniox.api.tts` / `soniox.api.async_tts`. The defaults (`"en"` / `"wav"`) are now applied inside payload construction. Behavior is unchanged.

---

## [2.6.0] - 15 jun 2026

### Added

- `endpoint_sensitivity` field on `RealtimeSTTConfig`: adjusts how likely the model is to emit a speech endpoint. Allowed values are between -1.0 and 1.0; the default is 0.0. Introduced in the Soniox v5 model.

---

## [2.5.0] - 12 jun 2026

### Added

- `LanguageCode` type alias (`Annotated[str, Field(min_length=2, max_length=2)]`) representing an ISO 639-1 two-letter code. Now used by `TranslationConfig.target_language`, `language_a`, `language_b`, and by the `language_hints` lists on `CreateTranscriptionPayload`, `CreateTranscriptionConfig`, and `RealtimeSTTConfig`.
- `SupportedLanguage` model (renamed from `Language`) describing a `{code, name}` language entry returned by `client.models.list()`.
- `translate*` methods on the async and sync STT clients (`translate`, `translate_from_url`, `translate_from_file_id`, `translate_from_file`, `translate_and_wait`, `translate_and_wait_with_tokens`). Pass `to=` for one-way translation (optionally with `source=` as a strict language hint) or `between=("en", "fr")` for two-way; exactly one of `to` or `between` is required.
- `connect_timeout_sec` parameter on the realtime `connect()` and `connect_multi_stream()` methods (STT and TTS, sync and async): maximum seconds to wait for the WebSocket handshake. Defaults to 10 seconds; must be greater than zero. ([#4](https://github.com/soniox/soniox-python/pull/4) by [@imcooder](https://github.com/imcooder))

### Changed

- Reorganized reference docs: `async_client.md` now documents only the async surface (the sync `SonioxClient` is a line-by-line mirror, called out in a preamble); `realtime_client.md` continues to cover both sync and async realtime clients.
- Expanded the `output_file_for_audio_format` docstring with a proper `Args` block.
- `language_hints` fields now validate each entry as a two-letter code; previously any string was accepted client-side.
- Realtime WebSocket connection failures now raise `SonioxRealtimeError` (with message `"Connection timed out"` when the handshake times out) instead of propagating raw `websockets` exceptions. ([#4](https://github.com/soniox/soniox-python/pull/4) by [@imcooder](https://github.com/imcooder))
- Default model for asynchronous transcriptions is now `stt-async-v5` (was `stt-async-v4`).

### Deprecated

- `Language` is a deprecated alias for `SupportedLanguage`. Update imports to `from soniox.types import SupportedLanguage`.

### Fixed

- Removed Sphinx `:meth:` directive leaks from realtime STT client docstrings; they were rendering as raw text in the generated markdown reference.
- `AsyncRealtimeTTSClient.connect_multi_stream()` now validates that an API key is available, matching the sync `RealtimeTTSClient.connect_multi_stream()`; previously it silently constructed a connection with an empty key.

---

## [2.4.0] - 13 may 2026

### Added

- `client.files.count()` and `client.stt.count()` endpoints (and async variants) returning the total count of files and transcriptions.
- `client.usage_logs.list()` and `list_all()` (and async variants) for retrieving per-request usage logs over a time window.
- `client.concurrency_limits.get()` (and async variant) returning current and configured concurrency limits for realtime STT and TTS, scoped to project and organization.
- `TtsVoice.description` and `TtsVoice.gender` (`"male" | "female" | "neutral"`) fields, exposing richer voice metadata from the server. Enables programmatic voice filtering.
- `RealtimeSTTAudioFormat`, `RealtimeSTTHeaderFormat`, `RealtimeSTTRawFormat` literal types covering the 30 audio formats accepted by realtime STT.
- `py.typed` marker (PEP 561): downstream type-checkers now consume the SDK's inline type annotations.
- `StructuredContext.general` and `StructuredContext.translation_terms` now accept a plain dict in addition to the typed item lists.
- `finalize: bool = True` keyword-only parameter on realtime STT `pause()` (sync and async). When `False`, pause without emitting a finalize.
- `TtsModel.languages` field listing the languages supported by the model. Defaults to an empty list for backward compatibility with direct construction.
- `Language` type exported from `soniox.types` (previously only reachable via `soniox.types.api`).
- `ApiError.more_info` field - optional URL pointing to documentation for resolving an error.
- `Model.supports_max_endpoint_delay` flag indicating whether a model supports the `max_endpoint_delay_ms` option.
- Internal test suite (pytest + respx + polyfactory) covering REST, realtime websocket, schema drift, and sync/async parity. Not shipped to users; runnable via `just test`.

### Changed

- `RealtimeSTTConfig.audio_format` is now typed as a Literal union instead of bare `str`. Passing an unrecognized value raises at validation time instead of failing on the wire.
- Raw realtime STT audio formats (`pcm_*`, `mulaw`, `alaw`) now require `sample_rate` and `num_channels` on `RealtimeSTTConfig`. Previously these were silently accepted client-side and rejected by the server.

---

## [2.3.2] - 4 may 2026

### Added

- `single_use` and `max_session_duration_seconds` parameters on `client.auth.create_temporary_api_key()` (and the async variant).
- `tts_rt` value for `TemporaryApiKeyUsageType`, allowing temporary API keys to be scoped to realtime TTS.

---

## [2.3.1] - 29 apr 2026

### Changed

- Default TTS model is now `tts-rt-v1` (previously `tts-rt-v1-preview`).

---

## [2.3.0] - 22 apr 2026

### Added

- Text-to-Speech (TTS) support, available on both `SonioxClient` and `AsyncSonioxClient`.
- REST TTS API via `client.tts`: `generate()` returns audio bytes, `generate_to_file()` writes audio to a path or file-like object. Configurable `voice`, `model`, `language`, `audio_format`, `sample_rate`, and `bitrate`.
- TTS model listing via `client.tts_models.list()`.
- Realtime TTS over websocket via `client.realtime.tts.connect(...)`: stream text in with `send_text_chunk` / `send_text_chunks` / `finish`, receive audio with `receive_audio_chunks` or raw events with `receive_events`, plus `cancel`, `pause`, `resume`, and `keep_alive`.
- Multiplexed realtime TTS via `client.realtime.tts.connect_multi_stream()`: run multiple concurrent TTS streams over a single websocket connection using `open_stream`.
- New TTS examples for sync and async clients (REST, realtime, and multiplexed realtime).
- `tts_api_base_url` and `tts_websocket_base_url` client options for overriding TTS endpoints.

---

## [2.2.0] - 25 feb 2026

### Added

- max_endpoint_delay_ms parameter (v4 model only)
- fin (<fin>) and end (<end>) constants
- validation for TranslationConfig

### Changed

- Improved docs generating script

---

## [2.1.0] - 18 feb 2026

### Added

- pause and resume methods
- destroy_all method (removes all transcriptions and all files)
- send_bytes accepts finish parameter

### Changed

- renamed client.transcriptions to 'client.stt'
- removed send\_ prefix from methods (i.e. send_keep_alive -> keep_alive)

### Removed

- keep alive helpers (use pause, resume, or manually send keepalive message)

---

## [2.0.0] - 3 feb 2026

### Added

- Initial public release of the Python SDK.
- Core client implementation (sync and async).
- Full support for REST API and websocket API

### Removed

- Old Soniox Python SDK (versions 1._._)
