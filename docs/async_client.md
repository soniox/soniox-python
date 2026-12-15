---
title: "Async Client"
description: "Soniox Python SDK - Async Client Reference"
keywords: "AsyncSonioxClient, AsyncFilesAPI, AsyncSttAPI, AsyncTtsAPI, AsyncTtsModelsAPI, AsyncVoicesAPI, AsyncModelsAPI, AsyncInteractionModelsAPI, AsyncInteractionsAPI, AsyncUsageLogsAPI, AsyncUsageAPI, AsyncConcurrencyLimitsAPI, AsyncOrganizationAPI, AsyncAuthAPI, AsyncSonioxWebhooksAPI"
---

---

> **Sync mirror:** the synchronous `SonioxClient` exposes the same API as `AsyncSonioxClient` below - drop `await` from each call and treat `AsyncIterator[X]` return types as plain `Iterator[X]`. Only the async surface is documented here to avoid duplicating an otherwise identical reference. Realtime sessions have genuinely different sync/async patterns and are documented in the [Realtime Client](./realtime_client.md) page.

---

## AsyncSonioxClient

Asynchronous Soniox REST client exposing HTTP and realtime helpers.

<a id="asyncsonioxclient-constructor"></a>

### Constructor

```python
AsyncSonioxClient(api_key: str | None = None, api_base_url: str | None = None, websocket_base_url: str | None = None, tts_api_base_url: str | None = None, tts_websocket_base_url: str | None = None, interactions_websocket_base_url: str | None = None, timeout_sec: float | None = None, webhook_secret: str | None = None, webhook_signature_header: str | None = None, **client_kwargs: Any)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `api_key` | `str \| None` | API key used for authentication. |
| `api_base_url` | `str \| None` | Base URL for Soniox REST API requests. |
| `websocket_base_url` | `str \| None` | Base URL for Soniox realtime WebSocket endpoint. |
| `tts_api_base_url` | `str \| None` | Base URL for Soniox Text-to-Speech REST API requests. |
| `tts_websocket_base_url` | `str \| None` | Base URL for Soniox Text-to-Speech realtime WebSocket endpoint. |
| `interactions_websocket_base_url` | `str \| None` | - |
| `timeout_sec` | `float \| None` | Maximum wait time in seconds. |
| `webhook_secret` | `str \| None` | Webhook secret used for signature verification. |
| `webhook_signature_header` | `str \| None` | Webhook signature header name. |
| `client_kwargs` | `Any` | Additional HTTP client keyword arguments. |

**Returns**

`None`

<a id="asyncsonioxclient-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `files` | `AsyncFilesAPI` | File upload and management API namespace. |
| `interactions` | `AsyncInteractionsAPI` | Interactions API namespace, where Omnio conversations are created. |
| `stt` | `AsyncSttAPI` | Speech-to-text API namespace. |
| `tts` | `AsyncTtsAPI` | Text-to-Speech API namespace. |
| `stt_models` | `AsyncModelsAPI` | Speech-to-text model listing API namespace. |
| `models` | `AsyncModelsAPI` | Deprecated: use `stt_models`, which says which models it lists. |
| `interaction_models` | `AsyncInteractionModelsAPI` | Interaction model listing API namespace. |
| `tts_models` | `AsyncTtsModelsAPI` | Text-to-Speech model listing API namespace. |
| `voices` | `AsyncVoicesAPI` | Voice cloning, shared voice listing and voice management API namespace. |
| `usage_logs` | `AsyncUsageLogsAPI` | Per-request usage log API namespace. |
| `organization` | `AsyncOrganizationAPI` | Organization administration API namespace. Needs an organization API key. |
| `usage` | `AsyncUsageAPI` | Usage and cost summary API namespace. |
| `concurrency_limits` | `AsyncConcurrencyLimitsAPI` | Concurrency limit API namespace. |
| `auth` | `AsyncAuthAPI` | Authentication API namespace. |
| `webhooks` | `AsyncSonioxWebhooksAPI` | Webhook utilities API namespace. |
| `realtime` | `AsyncRealtimeAPI` | Realtime websocket API namespace (STT and TTS). |

<a id="asyncsonioxclient-request"></a>

### request()

```python
request(method: str, path: str, *, params: Mapping[str, Any] | None = None, json: Any | None = None, data: Mapping[str, Any] | None = None, files: Mapping[str, Any] | None = None) -> httpx.Response
```

Perform a request against the configured Soniox REST endpoint.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `method` | `str` | HTTP method to use for the request. |
| `path` | `str` | Relative API path for the request. |
| `params` | `Mapping[str, Any] \| None` | Query parameters for the request. |
| `json` | `Any \| None` | JSON request payload. |
| `data` | `Mapping[str, Any] \| None` | Form-encoded request payload. |
| `files` | `Mapping[str, Any] \| None` | Multipart file payload mapping. |

**Returns**

`httpx.Response`

***

<a id="asyncsonioxclient-aclose"></a>

### aclose()

```python
aclose() -> None
```

Close any outstanding async HTTP connections.

**Returns**

`None`

---

## AsyncFilesAPI

<a id="asyncfilesapi-constructor"></a>

### Constructor

```python
AsyncFilesAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncfilesapi-list"></a>

### list()

```python
list(limit: int = 100, cursor: str | None = None) -> GetFilesResponse
```

List uploaded files.

Performs a GET request to ``/files`` with optional pagination.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of files to return. |
| `cursor` | `str \| None` | Pagination cursor for the next page of results. |

**Returns**

`GetFilesResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncfilesapi-count"></a>

### count()

```python
count() -> GetFilesCountResponse
```

Return a breakdown of uploaded file counts.

Performs a GET request to ``/files/count``.

**Returns**

`GetFilesCountResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncfilesapi-list_all"></a>

### list_all()

```python
list_all(limit: int = 100) -> AsyncGenerator[File, None]
```

Iterate through all uploaded files across all pages.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of files to return. |

**Yields**

`AsyncGenerator[File, None]`

File: The next file object from the API.

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncfilesapi-get"></a>

### get()

```python
get(file_id: str) -> File
```

Retrieve a file by ID.

Performs a GET request to ``/files/{file_id}``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `file_id` | `str` | ID of a previously uploaded file. |

**Returns**

`File`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncfilesapi-get_or_none"></a>

### get_or_none()

```python
get_or_none(file_id: str) -> File | None
```

Retrieve a file by ID.

Returns ``None`` if the file does not exist.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `file_id` | `str` | ID of a previously uploaded file. |

**Returns**

`File | None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncfilesapi-delete"></a>

### delete()

```python
delete(file_id: str) -> None
```

Delete a file by ID.

Performs a DELETE request to ``/files/{file_id}``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `file_id` | `str` | ID of a previously uploaded file. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncfilesapi-delete_if_exists"></a>

### delete_if_exists()

```python
delete_if_exists(file_id: str) -> None
```

Delete a file by ID if it exists.

Ignores missing files.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `file_id` | `str` | ID of a previously uploaded file. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncfilesapi-upload"></a>

### upload()

```python
upload(file: BinaryIO | bytes | Path | str, *, filename: str | None = None, client_reference_id: str | None = None) -> File
```

Upload a file.

Performs a multipart POST request to ``/files``.

Uploaded files are automatically deleted 30 days after upload.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `file` | `BinaryIO \| bytes \| Path \| str` | File input to upload or transcribe. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `client_reference_id` | `str \| None` | Optional tracking identifier string. Does not need to be unique |

**Returns**

`File`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncfilesapi-delete_all"></a>

### delete_all()

```python
delete_all(limit: int = 100) -> None
```

Delete all files.

Iterates through all pages and deletes each file. Stops and raises on the first failed deletion.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of files to return. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncSttAPI

<a id="asyncsttapi-constructor"></a>

### Constructor

```python
AsyncSttAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncsttapi-list"></a>

### list()

```python
list(limit: int = 100, cursor: str | None = None) -> GetTranscriptionsResponse
```

List transcriptions.

Performs a GET request to ``/transcriptions`` with optional pagination.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of transcriptions to return. |
| `cursor` | `str \| None` | Pagination cursor for the next page of results. |

**Returns**

`GetTranscriptionsResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-count"></a>

### count()

```python
count() -> GetTranscriptionsCountResponse
```

Return a breakdown of transcription counts.

Performs a GET request to ``/transcriptions/count``.

**Returns**

`GetTranscriptionsCountResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-list_all"></a>

### list_all()

```python
list_all(limit: int = 100) -> AsyncGenerator[Transcription, None]
```

Iterate through all transcriptions across all pages.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of transcriptions to return. |

**Yields**

`AsyncGenerator[Transcription, None]`

File: The next transcription object from the API.

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-delete_all"></a>

### delete_all()

```python
delete_all(limit: int = 100) -> None
```

Delete all transcriptions.

Iterates through all pages and deletes each transcription. Stops and raises on the first failed deletion.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of transcriptions to return. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-create"></a>

### create()

```python
create(*, model: str = DEFAULT_MODEL, file_id: str | None = None, audio_url: str | None = None, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Create a transcription.

Performs a POST request to ``/transcriptions``.

Transcriptions are automatically deleted 30 days after creation.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `file_id` | `str \| None` | ID of a previously uploaded file. |
| `audio_url` | `str \| None` | Publicly accessible audio URL. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-get"></a>

### get()

```python
get(transcription_id: str) -> Transcription
```

Retrieve a transcription by ID.

Performs a GET request to ``/transcriptions/{transcription_id}``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `transcription_id` | `str` | Transcription identifier. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-get_or_none"></a>

### get_or_none()

```python
get_or_none(transcription_id: str) -> Transcription | None
```

Retrieve a transcription by ID.

Returns ``None`` if the transcription does not exist.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `transcription_id` | `str` | Transcription identifier. |

**Returns**

`Transcription | None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-delete"></a>

### delete()

```python
delete(transcription_id: str) -> None
```

Delete a transcription by ID.

Performs a DELETE request to ``/transcriptions/{transcription_id}``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `transcription_id` | `str` | Transcription identifier. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-delete_if_exists"></a>

### delete_if_exists()

```python
delete_if_exists(transcription_id: str) -> None
```

Delete a transcription by ID if it exists.

Ignores missing transcriptions.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `transcription_id` | `str` | Transcription identifier. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-destroy"></a>

### destroy()

```python
destroy(transcription_id: str) -> None
```

Delete a transcription and its associated uploaded file.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `transcription_id` | `str` | Transcription identifier. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-destroy_all"></a>

### destroy_all()

```python
destroy_all(limit: int = 100) -> None
```

Delete all transcriptions and their associated files. Stops and raises on the first failed deletion.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of transcriptions to return. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error during listing.

***

<a id="asyncsttapi-get_transcript"></a>

### get_transcript()

```python
get_transcript(transcription_id: str) -> TranscriptionTranscript
```

Retrieve the transcript for a transcription.

Performs a GET request to ``/transcriptions/{transcription_id}/transcript``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `transcription_id` | `str` | Transcription identifier. |

**Returns**

`TranscriptionTranscript`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-wait"></a>

### wait()

```python
wait(transcription_id: str, *, interval_sec: float = 5.0, timeout_sec: float | None = None) -> Transcription
```

Poll a transcription until it leaves the queued or processing state.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `transcription_id` | `str` | Transcription identifier. |
| `interval_sec` | `float` | Polling interval in seconds. |
| `timeout_sec` | `float \| None` | Maximum wait time in seconds. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `TimeoutError` Waiting for the transcription to finish exceeded `timeout_sec`.

***

<a id="asyncsttapi-transcribe_from_url"></a>

### transcribe_from_url()

```python
transcribe_from_url(*, model: str = DEFAULT_MODEL, audio_url: str, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Create a transcription from an audio URL.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `audio_url` | `str` | Publicly accessible audio URL. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-transcribe_from_file_id"></a>

### transcribe_from_file_id()

```python
transcribe_from_file_id(*, model: str = DEFAULT_MODEL, file_id: str, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Create a transcription from an existing uploaded file.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `file_id` | `str` | ID of a previously uploaded file. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-transcribe_from_file"></a>

### transcribe_from_file()

```python
transcribe_from_file(*, model: str = DEFAULT_MODEL, file: BinaryIO | bytes | Path | str, filename: str | None = None, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Upload a file and create a transcription from it.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `file` | `BinaryIO \| bytes \| Path \| str` | File input to upload or transcribe. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-transcribe"></a>

### transcribe()

```python
transcribe(*, model: str = DEFAULT_MODEL, audio_url: str | None = None, file_id: str | None = None, file: BinaryIO | bytes | Path | str | None = None, filename: str | None = None, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Create a transcription from a file, file ID, or audio URL.

Validates mutually exclusive inputs before submission.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `audio_url` | `str \| None` | Publicly accessible audio URL. |
| `file_id` | `str \| None` | ID of a previously uploaded file. |
| `file` | `BinaryIO \| bytes \| Path \| str \| None` | File input to upload or transcribe. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the payload fails validation.

***

<a id="asyncsttapi-transcribe_file_with_webhook"></a>

### transcribe_file_with_webhook()

```python
transcribe_file_with_webhook(*, model: str = DEFAULT_MODEL, file: BinaryIO | bytes | Path | str, webhook_url: str, filename: str | None = None, client_reference_id: str | None = None, webhook_auth: WebhookAuthConfig | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Upload a file, configure a webhook, and start transcription.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `file` | `BinaryIO \| bytes \| Path \| str` | File input to upload or transcribe. |
| `webhook_url` | `str` | URL to receive webhook notifications. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `webhook_auth` | `WebhookAuthConfig \| None` | Webhook authentication configuration. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncsttapi-transcribe_and_wait"></a>

### transcribe_and_wait()

```python
transcribe_and_wait(*, model: str = DEFAULT_MODEL, audio_url: str | None = None, file_id: str | None = None, file: BinaryIO | bytes | Path | str | None = None, filename: str | None = None, client_reference_id: str | None = None, delete_after: bool = False, wait_interval_sec: float = 5.0, wait_timeout_sec: float | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Create a transcription and wait for completion.

Returns a Transcription object after it is completed. Optionally deletes
the transcription and the uploaded file after completion.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `audio_url` | `str \| None` | Publicly accessible audio URL. |
| `file_id` | `str \| None` | ID of a previously uploaded file. |
| `file` | `BinaryIO \| bytes \| Path \| str \| None` | File input to upload or transcribe. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `delete_after` | `bool` | Whether to delete created resources after completion. |
| `wait_interval_sec` | `float` | Polling interval in seconds while waiting. |
| `wait_timeout_sec` | `float \| None` | Maximum wait time in seconds while polling. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the payload fails validation.
- `TimeoutError` Waiting for the transcription to finish exceeded `timeout_sec`.

***

<a id="asyncsttapi-transcribe_and_wait_with_tokens"></a>

### transcribe_and_wait_with_tokens()

```python
transcribe_and_wait_with_tokens(*, model: str = DEFAULT_MODEL, audio_url: str | None = None, file_id: str | None = None, file: BinaryIO | bytes | Path | str | None = None, filename: str | None = None, client_reference_id: str | None = None, delete_after: bool = False, wait_interval_sec: float = 5.0, wait_timeout_sec: float | None = None, config: CreateTranscriptionConfig | None = None) -> TranscriptionTranscript
```

Create a transcription, wait for completion, and return the transcript.

Optionally deletes the transcription and uploaded file after completion.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Speech-to-text model to use. |
| `audio_url` | `str \| None` | Publicly accessible audio URL. |
| `file_id` | `str \| None` | ID of a previously uploaded file. |
| `file` | `BinaryIO \| bytes \| Path \| str \| None` | File input to upload or transcribe. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `delete_after` | `bool` | Whether to delete created resources after completion. |
| `wait_interval_sec` | `float` | Polling interval in seconds while waiting. |
| `wait_timeout_sec` | `float \| None` | Maximum wait time in seconds while polling. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`TranscriptionTranscript`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the payload fails validation.
- `TimeoutError` Waiting for the transcription to finish exceeded `timeout_sec`.

***

<a id="asyncsttapi-translate_from_url"></a>

### translate_from_url()

```python
translate_from_url(*, audio_url: str, to: LanguageCode | None = None, source: LanguageCode | None = None, between: tuple[LanguageCode, LanguageCode] | None = None, model: str = DEFAULT_MODEL, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Translate audio at a URL.

Provide exactly one of ``to`` (one-way) or ``between`` (two-way). ``source`` is
an optional language hint and is only valid with ``to``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `audio_url` | `str` | Publicly accessible audio URL. |
| `to` | `LanguageCode \| None` | - |
| `source` | `LanguageCode \| None` | The source term to translate. |
| `between` | `tuple[LanguageCode, LanguageCode] \| None` | - |
| `model` | `str` | Speech-to-text model to use. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the translate kwargs are invalid.

***

<a id="asyncsttapi-translate_from_file_id"></a>

### translate_from_file_id()

```python
translate_from_file_id(*, file_id: str, to: LanguageCode | None = None, source: LanguageCode | None = None, between: tuple[LanguageCode, LanguageCode] | None = None, model: str = DEFAULT_MODEL, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Translate an already-uploaded file.

Provide exactly one of ``to`` (one-way) or ``between`` (two-way). ``source`` is
an optional language hint and is only valid with ``to``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `file_id` | `str` | ID of a previously uploaded file. |
| `to` | `LanguageCode \| None` | - |
| `source` | `LanguageCode \| None` | The source term to translate. |
| `between` | `tuple[LanguageCode, LanguageCode] \| None` | - |
| `model` | `str` | Speech-to-text model to use. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the translate kwargs are invalid.

***

<a id="asyncsttapi-translate_from_file"></a>

### translate_from_file()

```python
translate_from_file(*, file: BinaryIO | bytes | Path | str, to: LanguageCode | None = None, source: LanguageCode | None = None, between: tuple[LanguageCode, LanguageCode] | None = None, filename: str | None = None, model: str = DEFAULT_MODEL, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Upload a file and translate it.

Provide exactly one of ``to`` (one-way) or ``between`` (two-way). ``source`` is
an optional language hint and is only valid with ``to``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `file` | `BinaryIO \| bytes \| Path \| str` | File input to upload or transcribe. |
| `to` | `LanguageCode \| None` | - |
| `source` | `LanguageCode \| None` | The source term to translate. |
| `between` | `tuple[LanguageCode, LanguageCode] \| None` | - |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `model` | `str` | Speech-to-text model to use. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the translate kwargs are invalid.

***

<a id="asyncsttapi-translate"></a>

### translate()

```python
translate(*, to: LanguageCode | None = None, source: LanguageCode | None = None, between: tuple[LanguageCode, LanguageCode] | None = None, audio_url: str | None = None, file_id: str | None = None, file: BinaryIO | bytes | Path | str | None = None, filename: str | None = None, model: str = DEFAULT_MODEL, client_reference_id: str | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Translate audio from a file, file ID, or URL.

Provide exactly one of ``to`` (one-way) or ``between`` (two-way). ``source`` is
an optional language hint and is only valid with ``to``. Convenience over
``transcribe()`` that fills in the ``translation`` config and forces
``enable_language_identification=True``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `to` | `LanguageCode \| None` | - |
| `source` | `LanguageCode \| None` | The source term to translate. |
| `between` | `tuple[LanguageCode, LanguageCode] \| None` | - |
| `audio_url` | `str \| None` | Publicly accessible audio URL. |
| `file_id` | `str \| None` | ID of a previously uploaded file. |
| `file` | `BinaryIO \| bytes \| Path \| str \| None` | File input to upload or transcribe. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `model` | `str` | Speech-to-text model to use. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the payload or translate kwargs are invalid.

***

<a id="asyncsttapi-translate_and_wait"></a>

### translate_and_wait()

```python
translate_and_wait(*, to: LanguageCode | None = None, source: LanguageCode | None = None, between: tuple[LanguageCode, LanguageCode] | None = None, audio_url: str | None = None, file_id: str | None = None, file: BinaryIO | bytes | Path | str | None = None, filename: str | None = None, model: str = DEFAULT_MODEL, client_reference_id: str | None = None, delete_after: bool = False, wait_interval_sec: float = 5.0, wait_timeout_sec: float | None = None, config: CreateTranscriptionConfig | None = None) -> Transcription
```

Translate and wait for completion. Returns the finished ``Transcription``.

Provide exactly one of ``to`` (one-way) or ``between`` (two-way). ``source`` is
an optional language hint and is only valid with ``to``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `to` | `LanguageCode \| None` | - |
| `source` | `LanguageCode \| None` | The source term to translate. |
| `between` | `tuple[LanguageCode, LanguageCode] \| None` | - |
| `audio_url` | `str \| None` | Publicly accessible audio URL. |
| `file_id` | `str \| None` | ID of a previously uploaded file. |
| `file` | `BinaryIO \| bytes \| Path \| str \| None` | File input to upload or transcribe. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `model` | `str` | Speech-to-text model to use. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `delete_after` | `bool` | Whether to delete created resources after completion. |
| `wait_interval_sec` | `float` | Polling interval in seconds while waiting. |
| `wait_timeout_sec` | `float \| None` | Maximum wait time in seconds while polling. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`Transcription`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the payload or translate kwargs are invalid.
- `TimeoutError` Waiting for the transcription to finish exceeded `wait_timeout_sec`.

***

<a id="asyncsttapi-translate_and_wait_with_tokens"></a>

### translate_and_wait_with_tokens()

```python
translate_and_wait_with_tokens(*, to: LanguageCode | None = None, source: LanguageCode | None = None, between: tuple[LanguageCode, LanguageCode] | None = None, audio_url: str | None = None, file_id: str | None = None, file: BinaryIO | bytes | Path | str | None = None, filename: str | None = None, model: str = DEFAULT_MODEL, client_reference_id: str | None = None, delete_after: bool = False, wait_interval_sec: float = 5.0, wait_timeout_sec: float | None = None, config: CreateTranscriptionConfig | None = None) -> TranscriptionTranscript
```

Translate, wait for completion, and return the transcript with tokens.

Provide exactly one of ``to`` (one-way) or ``between`` (two-way). ``source`` is
an optional language hint and is only valid with ``to``. Optionally deletes the
transcription and uploaded file after completion.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `to` | `LanguageCode \| None` | - |
| `source` | `LanguageCode \| None` | The source term to translate. |
| `between` | `tuple[LanguageCode, LanguageCode] \| None` | - |
| `audio_url` | `str \| None` | Publicly accessible audio URL. |
| `file_id` | `str \| None` | ID of a previously uploaded file. |
| `file` | `BinaryIO \| bytes \| Path \| str \| None` | File input to upload or transcribe. |
| `filename` | `str \| None` | Filename associated with uploaded file data. |
| `model` | `str` | Speech-to-text model to use. |
| `client_reference_id` | `str \| None` | Optional tracking identifier. |
| `delete_after` | `bool` | Whether to delete created resources after completion. |
| `wait_interval_sec` | `float` | Polling interval in seconds while waiting. |
| `wait_timeout_sec` | `float \| None` | Maximum wait time in seconds while polling. |
| `config` | `CreateTranscriptionConfig \| None` | Configuration options for this operation. |

**Returns**

`TranscriptionTranscript`

**Raises**

- `SonioxAPIError` When the API returns an error.
- `SonioxValidationError` When the payload or translate kwargs are invalid.
- `TimeoutError` Waiting for the transcription to finish exceeded `wait_timeout_sec`.

---

## AsyncTtsAPI

<a id="asyncttsapi-constructor"></a>

### Constructor

```python
AsyncTtsAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncttsapi-generate"></a>

### generate()

```python
generate(*, text: str, voice: str, model: str = DEFAULT_MODEL, config: CreateTtsConfig | None = None, language: str | None = None, audio_format: TtsAudioFormat | None = None, sample_rate: TtsSampleRate | None = None, bitrate: TtsBitrate | None = None) -> bytes
```

Generate speech audio from text and return raw audio bytes.

Performs a POST request to the TTS REST endpoint.

``audio_format``/``sample_rate``/``bitrate`` are deprecated; set them on
``CreateTtsConfig`` instead. Pass ``language`` explicitly — relying on the default
("en") is deprecated and ``language`` will be required in the next major release.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | - |
| `voice` | `str` | - |
| `model` | `str` | Speech-to-text model to use. |
| `config` | `CreateTtsConfig \| None` | Configuration options for this operation. |
| `language` | `str \| None` | - |
| `audio_format` | `TtsAudioFormat \| None` | Audio format for realtime transcription. |
| `sample_rate` | `TtsSampleRate \| None` | Audio sample rate in Hz. |
| `bitrate` | `TtsBitrate \| None` | Output bitrate in bits-per-second for compressed formats. |

**Returns**

`bytes`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncttsapi-generate_to_file"></a>

### generate_to_file()

```python
generate_to_file(output: BinaryIO | Path | str, *, text: str, voice: str = DEFAULT_VOICE, model: str = DEFAULT_MODEL, config: CreateTtsConfig | None = None, language: str | None = None, audio_format: TtsAudioFormat | None = None, sample_rate: TtsSampleRate | None = None, bitrate: TtsBitrate | None = None) -> int
```

Generate speech audio from text and write the audio bytes to a file-like output.

``audio_format``/``sample_rate``/``bitrate`` are deprecated; set them on
``CreateTtsConfig`` instead. Pass ``language`` explicitly — relying on the default
("en") is deprecated and ``language`` will be required in the next major release.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `output` | `BinaryIO \| Path \| str` | What the tool returned, or the error that stopped it. |
| `text` | `str` | - |
| `voice` | `str` | - |
| `model` | `str` | Speech-to-text model to use. |
| `config` | `CreateTtsConfig \| None` | Configuration options for this operation. |
| `language` | `str \| None` | - |
| `audio_format` | `TtsAudioFormat \| None` | Audio format for realtime transcription. |
| `sample_rate` | `TtsSampleRate \| None` | Audio sample rate in Hz. |
| `bitrate` | `TtsBitrate \| None` | Output bitrate in bits-per-second for compressed formats. |

**Returns**

`int`

Number of bytes written.

---

## AsyncTtsModelsAPI

<a id="asyncttsmodelsapi-constructor"></a>

### Constructor

```python
AsyncTtsModelsAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncttsmodelsapi-list"></a>

### list()

```python
list() -> GetTtsModelsResponse
```

List available Text-to-Speech models.

Performs a GET request to `/tts-models`.

**Returns**

`GetTtsModelsResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncVoicesAPI

<a id="asyncvoicesapi-constructor"></a>

### Constructor

```python
AsyncVoicesAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncvoicesapi-list"></a>

### list()

```python
list(limit: int = 100, cursor: str | None = None) -> GetVoicesResponse
```

List the voices you cloned in the project.

For the built-in voices of a model, use ``list_shared()``.

Performs a GET request to ``/voices`` with optional pagination.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of voices to return. |
| `cursor` | `str \| None` | Pagination cursor for the next page of results. |

**Returns**

`GetVoicesResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-count"></a>

### count()

```python
count() -> GetVoicesCountResponse
```

Return the total number of voices in the project.

Performs a GET request to ``/voices/count``.

**Returns**

`GetVoicesCountResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-list_all"></a>

### list_all()

```python
list_all(limit: int = 100) -> AsyncGenerator[Voice, None]
```

Iterate through all cloned voices across all pages.

For the built-in voices of a model, use ``list_all_shared()``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | Maximum number of voices to return. |

**Yields**

`AsyncGenerator[Voice, None]`

Voice: The next voice object from the API.

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-list_shared"></a>

### list_shared()

```python
list_shared(model: str, *, gender: TtsVoiceGender | None = None, age: TtsVoiceAge | None = None, accent: str | None = None, use_case: builtins.list[str] | None = None, style: builtins.list[str] | None = None, limit: int = 100, cursor: str | None = None) -> GetSharedVoicesResponse
```

List the shared voices built into a Text-to-Speech model.

Performs a GET request to ``/shared-voices``. All given filters must match.
For voices you cloned yourself, use ``list()``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Id of the TTS model whose voices to return. |
| `gender` | `TtsVoiceGender \| None` | Only return voices of this gender. |
| `age` | `TtsVoiceAge \| None` | Only return voices of this age. |
| `accent` | `str \| None` | Only return voices with this accent. |
| `use_case` | `builtins.list[str] \| None` | Only return voices tagged with every listed use case. |
| `style` | `builtins.list[str] \| None` | Only return voices tagged with every listed style. |
| `limit` | `int` | Maximum number of voices to return (1-200). |
| `cursor` | `str \| None` | Pagination cursor. Pass the same filters alongside it; the cursor points into the filtered list, not the whole catalogue. |

**Returns**

`GetSharedVoicesResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-list_all_shared"></a>

### list_all_shared()

```python
list_all_shared(model: str, *, gender: TtsVoiceGender | None = None, age: TtsVoiceAge | None = None, accent: str | None = None, use_case: builtins.list[str] | None = None, style: builtins.list[str] | None = None, limit: int = 100) -> AsyncGenerator[TtsVoiceDetails, None]
```

Iterate through all shared voices of a Text-to-Speech model across all pages.

Accepts the same filters as ``list_shared()``; they are sent with every page.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `model` | `str` | Id of the TTS model whose voices to return. |
| `gender` | `TtsVoiceGender \| None` | Only return voices of this gender. |
| `age` | `TtsVoiceAge \| None` | Only return voices of this age. |
| `accent` | `str \| None` | Only return voices with this accent. |
| `use_case` | `builtins.list[str] \| None` | Only return voices tagged with every listed use case. |
| `style` | `builtins.list[str] \| None` | Only return voices tagged with every listed style. |
| `limit` | `int` | Maximum number of voices to return. |

**Yields**

`AsyncGenerator[TtsVoiceDetails, None]`

TtsVoiceDetails: The next voice matching the filters.

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-get"></a>

### get()

```python
get(voice_id: str) -> Voice
```

Retrieve a voice by ID.

Performs a GET request to ``/voices/{voice_id}``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `voice_id` | `str` | Voice identifier. |

**Returns**

`Voice`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-get_or_none"></a>

### get_or_none()

```python
get_or_none(voice_id: str) -> Voice | None
```

Retrieve a voice by ID.

Returns ``None`` if the voice does not exist.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `voice_id` | `str` | Voice identifier. |

**Returns**

`Voice | None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-create"></a>

### create()

```python
create(file: BinaryIO | bytes | Path | str, *, name: str, filename: str | None = None) -> Voice
```

Create a cloned voice from a reference audio clip.

Performs a multipart POST request to ``/voices``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `file` | `BinaryIO \| bytes \| Path \| str` | File input to upload or transcribe. |
| `name` | `str` | - |
| `filename` | `str \| None` | Filename associated with uploaded file data. |

**Returns**

`Voice`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-recompute"></a>

### recompute()

```python
recompute(voice_id: str, *, model: str | None = None) -> Voice
```

Prepare an existing voice for models it is not ready for yet.

Performs a POST request to ``/voices/{voice_id}/recompute``. When ``model``
is omitted, the voice is prepared for every available model it is not ready
for; models it is already prepared for are left unchanged.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `voice_id` | `str` | Voice identifier. |
| `model` | `str \| None` | Model to prepare the voice for. If None, prepares it for every not-yet-ready model. |

**Returns**

`Voice`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-delete"></a>

### delete()

```python
delete(voice_id: str) -> None
```

Delete a voice by ID.

Performs a DELETE request to ``/voices/{voice_id}``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `voice_id` | `str` | Voice identifier. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncvoicesapi-delete_if_exists"></a>

### delete_if_exists()

```python
delete_if_exists(voice_id: str) -> None
```

Delete a voice by ID if it exists.

Ignores missing voices.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `voice_id` | `str` | Voice identifier. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncModelsAPI

<a id="asyncmodelsapi-constructor"></a>

### Constructor

```python
AsyncModelsAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncmodelsapi-list"></a>

### list()

```python
list() -> GetModelsResponse
```

List available speech-to-text models.

Performs a GET request to `/models`.

**Returns**

`GetModelsResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncInteractionModelsAPI

<a id="asyncinteractionmodelsapi-constructor"></a>

### Constructor

```python
AsyncInteractionModelsAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncinteractionmodelsapi-list"></a>

### list()

```python
list() -> GetInteractionModelsResponse
```

List available interaction models, with the voices and languages of each.

Performs a GET request to `/interaction-models`.

**Returns**

`GetInteractionModelsResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncInteractionsAPI

<a id="asyncinteractionsapi-constructor"></a>

### Constructor

```python
AsyncInteractionsAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncinteractionsapi-create"></a>

### create()

```python
create(*, config: InteractionConfig, connect_timeout_ms: int | None = None) -> CreateInteractionResponse
```

Create an interaction for a client to connect to.

Performs a POST request to `/interactions`.

The interaction waits for one connection, which must arrive within
`connect_timeout_ms`, 60 seconds by default and an hour at most.
Nobody connecting leaves the interaction rejected, unbilled and not
resumable.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `InteractionConfig` | What the interaction is: the model, the instructions, the voice, the tools, the audio formats. |
| `connect_timeout_ms` | `int \| None` | How long the temporary key admits a connection. |

**Returns**

`CreateInteractionResponse`

The id of the interaction, and the URL and key a client connects with.

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-resume"></a>

### resume()

```python
resume(interaction_id: str, *, config: ResumeInteractionConfig | None = None, connect_timeout_ms: int | None = None) -> CreateInteractionResponse
```

Continue an ended interaction in a new one.

Performs a POST request to `/interactions/{interaction_id}/resume`.

Omnio reads the earlier conversation and carries on. The new
interaction inherits the model, instructions, voice, tools, languages
and audio formats of the one it resumes.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | The ended interaction to continue. Soniox resumes only an interaction that ended and that a client connected to. |
| `config` | `ResumeInteractionConfig \| None` | The fields that describe the new connection, such as the opening and the state of the application now. |
| `connect_timeout_ms` | `int \| None` | How long the temporary key admits a connection. |

**Returns**

`CreateInteractionResponse`

A new interaction that continues the one named.

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-get"></a>

### get()

```python
get(interaction_id: str) -> InteractionResponse
```

Read a stored interaction, with the configuration it ran with.

Performs a GET request to `/interactions/{interaction_id}`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | The ended interaction to continue. Soniox resumes only an interaction that ended and that a client connected to. |

**Returns**

`InteractionResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-get_or_none"></a>

### get_or_none()

```python
get_or_none(interaction_id: str) -> InteractionResponse | None
```

Read a stored interaction, or None when it does not exist.

Performs a GET request to `/interactions/{interaction_id}`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | The ended interaction to continue. Soniox resumes only an interaction that ended and that a client connected to. |

**Returns**

`InteractionResponse | None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-list"></a>

### list()

```python
list(limit: int = 100, cursor: str | None = None) -> ListInteractionsResponse
```

List stored interactions, one page at a time.

Performs a GET request to `/interactions`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | How many items the server returns per request. |
| `cursor` | `str \| None` | Pagination cursor for the next page. |

**Returns**

`ListInteractionsResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-list_all"></a>

### list_all()

```python
list_all(limit: int = 100) -> AsyncGenerator[InteractionSummary, None]
```

Yield every stored interaction, following the pages.

Performs a GET request to `/interactions`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | How many items the server returns per request. |

**Returns**

`AsyncGenerator[InteractionSummary, None]`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-delete"></a>

### delete()

```python
delete(interaction_id: str, *, detach_continuations: bool | None = None) -> None
```

Delete a stored interaction, with its transcript.

Performs a DELETE request to `/interactions/{interaction_id}`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | The interaction to delete. |
| `detach_continuations` | `bool \| None` | Keep the interactions that continue this one, with their `resumed_from` cleared. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-delete_if_exists"></a>

### delete_if_exists()

```python
delete_if_exists(interaction_id: str, *, detach_continuations: bool | None = None) -> None
```

Delete a stored interaction, and do nothing when it does not exist.

Performs a DELETE request to `/interactions/{interaction_id}`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | The ended interaction to continue. Soniox resumes only an interaction that ended and that a client connected to. |
| `detach_continuations` | `bool \| None` | Keep the interactions that continue this one, with their `resumed_from` cleared. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-delete_all"></a>

### delete_all()

```python
delete_all(limit: int = 100) -> None
```

Delete every stored interaction, with their transcripts.

Follows the pages and deletes each one, continuations detached, so a
resumed interaction does not hold up the one it resumed. Stops and
raises on the first deletion the server refuses: an interaction still
in progress cannot be deleted, and this stops there.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `limit` | `int` | How many items the server returns per request. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncinteractionsapi-get_transcript"></a>

### get_transcript()

```python
get_transcript(interaction_id: str, *, limit: int = 100, sort: InteractionTranscriptSort | None = None) -> AsyncGenerator[TranscriptItem, None]
```

Yield every item of an interaction's transcript.

Performs a GET request to `/interactions/{interaction_id}/transcript`
for each page, and stops where the caller stops reading.

The items are that interaction's own. For the whole conversation,
follow `resumed_from` back through the chain and read each transcript.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | The interaction whose transcript to read. |
| `limit` | `int` | How many items the server returns per request. |
| `sort` | `InteractionTranscriptSort \| None` | The order of the items, oldest or newest first. |

**Returns**

`AsyncGenerator[TranscriptItem, None]`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncUsageLogsAPI

<a id="asyncusagelogsapi-constructor"></a>

### Constructor

```python
AsyncUsageLogsAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncusagelogsapi-list"></a>

### list()

```python
list(start_time: str, end_time: str, limit: int = 1000, sort: UsageLogsSort = 'end_time_asc', cursor: str | None = None) -> GetUsageLogsResponse
```

List usage-log entries for a time window.

Performs a GET request to ``/usage-logs``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `start_time` | `str` | Start of the window (inclusive). Filters by request end time. |
| `end_time` | `str` | End of the window (exclusive). Filters by request end time. |
| `limit` | `int` | Maximum number of entries to return (1–1000). |
| `sort` | `UsageLogsSort` | Sort order by end_time. |
| `cursor` | `str \| None` | Pagination cursor for the next page. |

**Returns**

`GetUsageLogsResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncusagelogsapi-list_all"></a>

### list_all()

```python
list_all(start_time: str, end_time: str, limit: int = 1000, sort: UsageLogsSort = 'end_time_asc') -> AsyncGenerator[UsageLogEntry, None]
```

Iterate through all usage-log entries across all pages.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `start_time` | `str` | Start of the window (inclusive). Filters by request end time. |
| `end_time` | `str` | End of the window (exclusive). Filters by request end time. |
| `limit` | `int` | Maximum number of entries to return (1–1000). |
| `sort` | `UsageLogsSort` | Sort order by end_time. |

**Returns**

`AsyncGenerator[UsageLogEntry, None]`

---

## AsyncUsageAPI

<a id="asyncusageapi-constructor"></a>

### Constructor

```python
AsyncUsageAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncusageapi-summary"></a>

### summary()

```python
summary(start_time: str, end_time: str) -> GetUsageSummaryResponse
```

Return daily cost and activity for the project, per model and in total.

Performs a GET request to ``/usage/summary``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `start_time` | `str` | Start of the window (inclusive), ISO 8601 UTC. |
| `end_time` | `str` | End of the window (exclusive), ISO 8601 UTC. A UTC day is included when the window covers any part of it, so an ``end_time`` at exactly midnight leaves out its own day. At most 366 days. |

**Returns**

`GetUsageSummaryResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncConcurrencyLimitsAPI

<a id="asyncconcurrencylimitsapi-constructor"></a>

### Constructor

```python
AsyncConcurrencyLimitsAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncconcurrencylimitsapi-get"></a>

### get()

```python
get() -> GetConcurrencyLimitsResponse
```

Get current concurrent sessions and configured limits.

Performs a GET request to ``/concurrency-limits``.

**Returns**

`GetConcurrencyLimitsResponse`

Project- and organization-scoped current counts and configured
limits for realtime STT and TTS sessions.

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncconcurrencylimitsapi-history"></a>

### history()

```python
history(start_time: str, end_time: str, *, period_sec: ConcurrentStreamsPeriodSec, kind: ConcurrentStreamKind) -> GetConcurrentStreamsHistoryResponse
```

Get historical concurrent stream counts, aggregated per period.

Performs a GET request to ``/concurrent-streams-history``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `start_time` | `str` | Start of the window (inclusive), ISO 8601 UTC. |
| `end_time` | `str` | End of the window (exclusive), ISO 8601 UTC, after ``start_time``. |
| `period_sec` | `ConcurrentStreamsPeriodSec` | Aggregation period: 60, 3600, or 86400. Also caps the window length the server accepts (7 days for 60). |
| `kind` | `ConcurrentStreamKind` | ``stt`` for Speech-to-Text sessions, ``tts`` for Text-to-Speech. |

**Returns**

`GetConcurrentStreamsHistoryResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncOrganizationAPI

Organization-wide administration.

Every call here needs an organization API key, not a project key. It travels in
the same ``Authorization`` header, so pass it as ``api_key`` on the client.

<a id="asyncorganizationapi-constructor"></a>

### Constructor

```python
AsyncOrganizationAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncorganizationapi-get"></a>

### get()

```python
get() -> GetOrganizationResponse
```

Get the organization the API key belongs to.

Performs a GET request to ``/organization``.

**Returns**

`GetOrganizationResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncorganizationapi-balance"></a>

### balance()

```python
balance() -> GetOrganizationBalanceResponse
```

Get the prepaid balance and payment settings.

Performs a GET request to ``/organization/balance``.

**Returns**

`GetOrganizationBalanceResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncorganizationapi-limits"></a>

### limits()

```python
limits() -> GetOrganizationLimitsResponse
```

Get the monthly budget and the per-region rate and quota limits.

Performs a GET request to ``/organization/limits``.

**Returns**

`GetOrganizationLimitsResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncorganizationapi-monthly_usage"></a>

### monthly_usage()

```python
monthly_usage(month: str | None = None) -> GetOrganizationMonthlyUsageResponse
```

Get one calendar month of usage, split per project.

Performs a GET request to ``/organization/usage/monthly``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `month` | `str \| None` | Calendar month as ``YYYY-MM``, UTC. Defaults to the current month. |

**Returns**

`GetOrganizationMonthlyUsageResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncorganizationapi-usage_summary"></a>

### usage_summary()

```python
usage_summary(start_time: str, end_time: str) -> GetOrganizationUsageSummaryResponse
```

Return daily cost and activity for the organization, per project.

Performs a GET request to ``/organization/usage/summary``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `start_time` | `str` | Start of the window (inclusive), ISO 8601 UTC. |
| `end_time` | `str` | End of the window (exclusive), ISO 8601 UTC. A UTC day is included when the window covers any part of it, so an ``end_time`` at exactly midnight leaves out its own day. |

**Returns**

`GetOrganizationUsageSummaryResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncorganizationapi-projects"></a>

### projects()

```python
projects() -> GetOrganizationProjectsResponse
```

List every project in the organization.

Performs a GET request to ``/organization/projects``.

**Returns**

`GetOrganizationProjectsResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncorganizationapi-list_project_api_keys"></a>

### list_project_api_keys()

```python
list_project_api_keys(project_id: str) -> GetProjectApiKeysResponse
```

List a project's API keys, without their secrets.

Performs a GET request to ``/organization/projects/{project_id}/api-keys``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `project_id` | `str` | Project the key belongs to. |

**Returns**

`GetProjectApiKeysResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncorganizationapi-create_project_api_key"></a>

### create_project_api_key()

```python
create_project_api_key(project_id: str, *, name: str, permissions: list[ApiKeyPermission]) -> CreateProjectApiKeyResponse
```

Create an API key in a project.

Performs a POST request to ``/organization/projects/{project_id}/api-keys``.

The response is the only place the secret appears; it is not retrievable later.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `project_id` | `str` | Project the key belongs to. |
| `name` | `str` | Name shown for the key in the console. |
| `permissions` | `list[ApiKeyPermission]` | Permissions the key grants, as ``resource:level``. |

**Returns**

`CreateProjectApiKeyResponse`

**Raises**

- `SonioxAPIError` When the API returns an error.

***

<a id="asyncorganizationapi-delete_project_api_key"></a>

### delete_project_api_key()

```python
delete_project_api_key(project_id: str, key_id: str) -> None
```

Delete a project's API key.

Performs a DELETE request to
``/organization/projects/{project_id}/api-keys/{key_id}``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `project_id` | `str` | Project the key belongs to. |
| `key_id` | `str` | Key identifier. |

**Returns**

`None`

**Raises**

- `SonioxAPIError` When the API returns an error.

---

## AsyncAuthAPI

<a id="asyncauthapi-constructor"></a>

### Constructor

```python
AsyncAuthAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncauthapi-create_temporary_api_key"></a>

### create_temporary_api_key()

```python
create_temporary_api_key(*, usage_type: TemporaryApiKeyUsageType = 'transcribe_websocket', expires_in_seconds: int = 5 * 60, client_reference_id: str | None = None, single_use: bool | None = None, max_session_duration_seconds: int | None = None) -> CreateTemporaryApiKeyResponse
```

Create a temporary API key.

Performs a POST request to ``/auth/temporary-api-key``.

The API key needs the **Temporary API keys** permission and the permission
for the service in ``usage_type``. See
[API key permissions](https://soniox.com/docs/guides/api-key-permissions#temporary-api-keys).

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `usage_type` | `TemporaryApiKeyUsageType` | Intended usage of the temporary API key. |
| `expires_in_seconds` | `int` | Duration in seconds until the temporary API key expires |
| `client_reference_id` | `str \| None` | Optional tracking identifier string. Does not need to be unique |
| `single_use` | `bool \| None` | When true, restricts the temporary API key to a single use. |
| `max_session_duration_seconds` | `int \| None` | Maximum connection duration in seconds for WebSocket and TTS HTTP streaming endpoints. |

**Returns**

`CreateTemporaryApiKeyResponse`

**Raises**

- `SonioxPermissionDeniedError` When the API key lacks one of those permissions.
- `SonioxAPIError` When the API returns another error.

---

## AsyncSonioxWebhooksAPI