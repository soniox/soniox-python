---
title: "Realtime Client"
description: "Soniox Python SDK - Realtime Client Reference"
keywords: "RealtimeAPI, AsyncRealtimeAPI, RealtimeSTTClient, AsyncRealtimeSTTClient, RealtimeSTTSession, AsyncRealtimeSTTSession, RealtimeTTSClient, AsyncRealtimeTTSClient, RealtimeTTSConnection, AsyncRealtimeTTSConnection, RealtimeTTSMultiplexedConnection, AsyncRealtimeTTSMultiplexedConnection, RealtimeTTSStream, AsyncRealtimeTTSStream, RealtimeInteractionsClient, AsyncRealtimeInteractionsClient, RealtimeInteractionSession, AsyncRealtimeInteractionSession, RealtimeInteractionWebRTCSession, AsyncRealtimeInteractionWebRTCSession"
---

---

## RealtimeAPI

Entrypoint for realtime helpers on SonioxClient.

<a id="realtimeapi-constructor"></a>

### Constructor

```python
RealtimeAPI(client: SonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `SonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="realtimeapi-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `interactions` | `RealtimeInteractionsClient` | Factory for synchronous interaction sessions, on a connection each. |
| `stt` | `RealtimeSTTClient` | Speech-to-text API namespace. |
| `tts` | `RealtimeTTSClient` | Text-to-Speech API namespace |

---

## AsyncRealtimeAPI

Entrypoint for async realtime helpers on AsyncSonioxClient.

<a id="asyncrealtimeapi-constructor"></a>

### Constructor

```python
AsyncRealtimeAPI(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncrealtimeapi-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `interactions` | `AsyncRealtimeInteractionsClient` | Factory for asynchronous interaction sessions, on a connection each. |
| `stt` | `AsyncRealtimeSTTClient` | Speech-to-text API namespace. |
| `tts` | `AsyncRealtimeTTSClient` | Text-to-Speech API namespace |

---

## RealtimeSTTClient

Factory for creating synchronous realtime speech-to-text sessions.

This class validates credentials and prepares session configuration,
but does not itself manage WebSocket connections.

<a id="realtimesttclient-constructor"></a>

### Constructor

```python
RealtimeSTTClient(client: SonioxClient)
```

Create a realtime STT client bound to an existing API client.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `SonioxClient` | Parent Soniox client providing configuration and credentials. |

**Returns**

`None`

<a id="realtimesttclient-connect"></a>

### connect()

```python
connect(*, config: RealtimeSTTConfig, api_key: str | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC) -> RealtimeSTTSession
```

Create a new realtime STT session.

The returned session is not connected until entered as a
context manager.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeSTTConfig` | Realtime transcription configuration. |
| `api_key` | `str \| None` | Optional API key override. If not provided, the client's default API key is used. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the WebSocket handshake. Defaults to 10 seconds. |

**Returns**

`RealtimeSTTSession`

A new RealtimeSTTSession instance.

**Raises**

- `SonioxValidationError` If no API key is available.

---

## AsyncRealtimeSTTClient

Factory for creating asynchronous realtime speech-to-text sessions.

This class validates credentials and prepares session configuration,
but does not itself manage WebSocket connections.

<a id="asyncrealtimesttclient-constructor"></a>

### Constructor

```python
AsyncRealtimeSTTClient(client: AsyncSonioxClient)
```

Create a realtime STT client bound to an existing API client.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Parent Soniox client providing configuration and credentials. |

**Returns**

`None`

<a id="asyncrealtimesttclient-connect"></a>

### connect()

```python
connect(*, config: RealtimeSTTConfig, api_key: str | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC) -> AsyncRealtimeSTTSession
```

Create a new realtime STT session.

The returned session is not connected until entered as an async
context manager.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeSTTConfig` | Realtime transcription configuration. |
| `api_key` | `str \| None` | Optional API key override. If not provided, the client's default API key is used. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the WebSocket handshake. Defaults to 10 seconds. |

**Returns**

`AsyncRealtimeSTTSession`

A new AsyncRealtimeSTTSession instance.

**Raises**

- `SonioxValidationError` If no API key is available.

---

## RealtimeSTTSession

Synchronous WebSocket session for a single real-time speech-to-text stream.

This class manages the full lifecycle of a real-time transcription session:
connecting to the WebSocket endpoint, streaming audio data, receiving events,
and gracefully closing the stream. A session is stateful and represents
exactly one streaming interaction with the Soniox realtime API.

Instances are designed to be used as context managers.

<a id="realtimesttsession-constructor"></a>

### Constructor

```python
RealtimeSTTSession(url: str, config: RealtimeSTTConfig, api_key: str, *, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC)
```

Create a new realtime STT session.

This does not open a network connection. The WebSocket connection
is established when entering the context manager.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `url` | `str` | WebSocket URL for the realtime transcription endpoint. |
| `config` | `RealtimeSTTConfig` | Configuration describing the audio format and transcription behavior for this session. |
| `api_key` | `str` | API key sent on the WebSocket handshake. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the WebSocket handshake to complete. Defaults to 10 seconds. |

**Returns**

`None`

<a id="realtimesttsession-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeSTTConfig` | Return the configuration used to initialize this session. |
| `paused` | `bool` | Return True if the session is currently paused. |
| `last_message` | `RealtimeEvent \| None` | Return the most recently received realtime event, if any. |

<a id="realtimesttsession-close"></a>

### close()

```python
close() -> None
```

Close the realtime session and release the WebSocket.

Signals end-of-audio to the server and clears the underlying
connection. Subsequent calls are no-ops.

Called automatically when exiting the context manager.

**Returns**

`None`

***

<a id="realtimesttsession-send_byte_chunk"></a>

### send_byte_chunk()

```python
send_byte_chunk(chunk: bytes) -> None
```

Send a single chunk of raw audio bytes to the realtime stream.

The audio data must match the format declared in the session
configuration (sample rate, channels, encoding).

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunk` | `bytes` | Raw audio bytes to send. |

**Returns**

`None`

**Raises**

- `SonioxRealtimeError` If the session is not connected or the send operation fails.

***

<a id="realtimesttsession-send_bytes"></a>

### send_bytes()

```python
send_bytes(chunks: bytes | Iterator[bytes], *, finish: bool = True) -> None
```

Send audio data to the realtime stream.

Accepts either a single bytes object or an iterator yielding byte
chunks (e.g. from `throttle_audio`). If `finish=True` (the default),
an end-of-audio signal is sent after the last chunk, whichever of the
two was passed; pass `finish=False` when you intend to send more
audio later in the same session.

Without that signal the stream runs to its idle timeout, billed on
wall clock and holding a concurrent request slot.
docs: api-reference/stt/websocket-api.mdx#ending-the-stream

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunks` | `bytes \| Iterator[bytes]` | Raw bytes or an iterator of byte chunks. |
| `finish` | `bool` | If True (default), signal end-of-audio after the last chunk. |

**Returns**

`None`

***

<a id="realtimesttsession-send_control_message"></a>

### send_control_message()

```python
send_control_message(control_type: RealtimeControlType) -> None
```

Send a control message to the realtime session.

Control messages modify the state of the stream, such as signaling
end-of-audio or requesting finalization.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `control_type` | `RealtimeControlType` | The type of control message to send. |

**Returns**

`None`

**Raises**

- `SonioxRealtimeError` If the session is not connected or the message cannot be sent.

***

<a id="realtimesttsession-finish"></a>

### finish()

```python
finish() -> None
```

Signal end-of-audio.

The server finalizes any pending tokens and closes the
connection. Continue iterating `receive_events()` to consume
the remaining tokens.

**Returns**

`None`

***

<a id="realtimesttsession-keep_alive"></a>

### keep_alive()

```python
keep_alive() -> None
```

Send a keep-alive message to prevent the session from timing out.

**Returns**

`None`

***

<a id="realtimesttsession-finalize"></a>

### finalize()

```python
finalize() -> None
```

Finalize all outstanding non-final tokens while keeping the session open.

Subsequent tokens will be delivered with `is_final=True`.

**Returns**

`None`

***

<a id="realtimesttsession-send_agent_text"></a>

### send_agent_text()

```python
send_agent_text(text: str, *, end_of_segment: bool = False) -> None
```

Send text your agent is speaking, so Soniox recognizes those words when
the user says them back.

Soniox places the text by its position among the audio frames, so send
each piece a little before the caller hears it - 500ms to 1s ahead of
playback - paced by how much of the reply has actually been played, not
by how fast the model or the Text-to-Speech produced it.

A segment is one agent turn. Close every turn with
`end_of_segment=True`, either on the last piece of text or on its own.
Do the same when the caller interrupts: send whatever was already
played, close the segment, and drop the rest of the reply.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | The next piece of what the agent is saying, spaces included - Soniox joins the pieces exactly as sent. May be empty. |
| `end_of_segment` | `bool` | Whether the agent's turn ends here. |

**Returns**

`None`

**Raises**

- `SonioxValidationError` If the session config left `enable_agent_text_input` unset.
- `SonioxRealtimeError` If the session is not connected or the message cannot be sent.

***

<a id="realtimesttsession-recv_bytes"></a>

### recv_bytes()

```python
recv_bytes() -> bytes
```

Receive a raw message from the WebSocket connection.

Reconnect belongs to `receive_event`, which records the token the
server sends: a session driven through it replaces a lost connection
here, so this only returns empty once the stream itself is over, and a
continued stream returns the server's `reconnected` message. Called alone
this is the plain socket and a drop ends the stream, because nothing
recorded the token. The token message and the pongs come through as
they are; `receive_event` is what keeps those to itself.

**Returns**

`bytes`

The received message as bytes. An empty bytes object indicates
that the connection has been closed.

**Raises**

- `SonioxRealtimeError` If the session is not connected, or if the connection dropped
and the stream could not be continued.

***

<a id="realtimesttsession-parse_event"></a>

### parse_event()

```python
parse_event(raw: str | bytes) -> RealtimeEvent
```

Parse a raw WebSocket message into a structured realtime event.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `raw` | `str \| bytes` | Raw message payload received from the server. |

**Returns**

`RealtimeEvent`

A validated RealtimeEvent instance.

***

<a id="realtimesttsession-receive_event"></a>

### receive_event()

```python
receive_event() -> RealtimeEvent | None
```

Receive and parse the next realtime event from the server.

**Returns**

`RealtimeEvent | None`

The next RealtimeEvent, or None if the connection has closed.

**Raises**

- `SonioxRealtimeError` If the session was never connected.

***

<a id="realtimesttsession-receive_events"></a>

### receive_events()

```python
receive_events() -> Iterator[RealtimeEvent]
```

Yield realtime events as they are received from the server.

Iteration stops automatically when the connection is closed.

**Returns**

`Iterator[RealtimeEvent]`

***

<a id="realtimesttsession-handle_events"></a>

### handle_events()

```python
handle_events(handler: Callable[[RealtimeEvent], None]) -> None
```

Receive realtime events and dispatch them to a handler callback.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `handler` | `Callable[[RealtimeEvent], None]` | Callable invoked for each received RealtimeEvent. |

**Returns**

`None`

***

<a id="realtimesttsession-pause"></a>

### pause()

```python
pause(*, finalize: bool = True) -> None
```

Pause the session, suppressing outgoing audio and starting a
background keepalive thread.

While paused, calls to `send_byte_chunk` are silently dropped.
A background thread sends a keepalive message every
``KEEP_ALIVE_INTERVAL_SEC`` seconds to prevent the server from
timing out the session.

Calling `pause` on an already-paused session is a no-op.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `finalize` | `bool` | If True (default), call `finalize()` before pausing. |

**Returns**

`None`

**Raises**

- `SonioxRealtimeError` If the session is not connected.

***

<a id="realtimesttsession-resume"></a>

### resume()

```python
resume() -> None
```

Resume a paused session, stopping the keepalive thread and
allowing audio to be sent again.

Calling `resume` on a session that is not paused is a no-op.

**Returns**

`None`

**Raises**

- `SonioxRealtimeError` If the session is not connected.

---

## AsyncRealtimeSTTSession

Asynchronous WebSocket session for a single real-time speech-to-text stream.

This class manages the full lifecycle of a real-time transcription session:
connecting to the WebSocket endpoint, streaming audio data, receiving events,
and gracefully closing the stream. A session is stateful and represents
exactly one streaming interaction with the Soniox realtime API.

Instances are designed to be used as async context managers.

<a id="asyncrealtimesttsession-constructor"></a>

### Constructor

```python
AsyncRealtimeSTTSession(url: str, config: RealtimeSTTConfig, api_key: str, *, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC)
```

Create a new realtime STT session.

This does not open a network connection. The WebSocket connection
is established when entering the async context manager.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `url` | `str` | WebSocket URL for the realtime transcription endpoint. |
| `config` | `RealtimeSTTConfig` | Configuration describing the audio format and transcription behavior for this session. |
| `api_key` | `str` | API key sent on the WebSocket handshake. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the WebSocket handshake to complete. Defaults to 10 seconds. |

**Returns**

`None`

<a id="asyncrealtimesttsession-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeSTTConfig` | Return the configuration used to initialize this session. |
| `paused` | `bool` | Return True if the session is currently paused. |
| `last_message` | `RealtimeEvent \| None` | Return the most recently received realtime event, if any. |

<a id="asyncrealtimesttsession-close"></a>

### close()

```python
close() -> None
```

Close the realtime session and release the WebSocket.

Signals end-of-audio to the server and clears the underlying
connection. Subsequent calls are no-ops.

Called automatically when exiting the async context manager.

**Returns**

`None`

***

<a id="asyncrealtimesttsession-send_byte_chunk"></a>

### send_byte_chunk()

```python
send_byte_chunk(chunk: bytes) -> None
```

Send a single chunk of raw audio bytes to the realtime stream.

The audio data must match the format declared in the session
configuration (sample rate, channels, encoding).

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunk` | `bytes` | Raw audio bytes to send. |

**Returns**

`None`

**Raises**

- `SonioxRealtimeError` If the session is not connected or the send operation fails.

***

<a id="asyncrealtimesttsession-send_bytes"></a>

### send_bytes()

```python
send_bytes(chunks: bytes | AsyncIterator[bytes], *, finish: bool = True) -> None
```

Send audio data to the realtime stream.

Accepts either a single bytes object or an async iterator yielding
byte chunks (e.g. from `throttle_audio_async`). If `finish=True`
(the default), an end-of-audio signal is sent after the last chunk,
whichever of the two was passed; pass `finish=False` when you intend
to send more audio later in the same session.

Without that signal the stream runs to its idle timeout, billed on
wall clock and holding a concurrent request slot.
docs: api-reference/stt/websocket-api.mdx#ending-the-stream

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunks` | `bytes \| AsyncIterator[bytes]` | Raw bytes or an async iterator of byte chunks. |
| `finish` | `bool` | If True (default), signal end-of-audio after the last chunk. |

**Returns**

`None`

***

<a id="asyncrealtimesttsession-send_control_message"></a>

### send_control_message()

```python
send_control_message(control_type: RealtimeControlType) -> None
```

Send a control message to the realtime session.

Control messages modify the state of the stream, such as signaling
end-of-audio or requesting finalization.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `control_type` | `RealtimeControlType` | The type of control message to send. |

**Returns**

`None`

**Raises**

- `SonioxRealtimeError` If the session is not connected or the message cannot be sent.

***

<a id="asyncrealtimesttsession-finish"></a>

### finish()

```python
finish() -> None
```

Signal end-of-audio.

The server finalizes any pending tokens and closes the
connection. Continue iterating `receive_events()` to consume
the remaining tokens.

**Returns**

`None`

***

<a id="asyncrealtimesttsession-keep_alive"></a>

### keep_alive()

```python
keep_alive() -> None
```

Send a keep-alive message to prevent the session from timing out.

**Returns**

`None`

***

<a id="asyncrealtimesttsession-finalize"></a>

### finalize()

```python
finalize() -> None
```

Finalize all outstanding non-final tokens while keeping the session open.

Subsequent tokens will be delivered with `is_final=True`.

**Returns**

`None`

***

<a id="asyncrealtimesttsession-send_agent_text"></a>

### send_agent_text()

```python
send_agent_text(text: str, *, end_of_segment: bool = False) -> None
```

Send text your agent is speaking, so Soniox recognizes those words when
the user says them back.

Soniox places the text by its position among the audio frames, so send
each piece a little before the caller hears it - 500ms to 1s ahead of
playback - paced by how much of the reply has actually been played, not
by how fast the model or the Text-to-Speech produced it.

A segment is one agent turn. Close every turn with
`end_of_segment=True`, either on the last piece of text or on its own.
Do the same when the caller interrupts: send whatever was already
played, close the segment, and drop the rest of the reply.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | The next piece of what the agent is saying, spaces included - Soniox joins the pieces exactly as sent. May be empty. |
| `end_of_segment` | `bool` | Whether the agent's turn ends here. |

**Returns**

`None`

**Raises**

- `SonioxValidationError` If the session config left `enable_agent_text_input` unset.
- `SonioxRealtimeError` If the session is not connected or the message cannot be sent.

***

<a id="asyncrealtimesttsession-recv_bytes"></a>

### recv_bytes()

```python
recv_bytes() -> bytes
```

Receive a raw message from the WebSocket connection.

Reconnect belongs to `receive_event`, which records the token the
server sends: a session driven through it replaces a lost connection
here, so this only returns empty once the stream itself is over, and a
continued stream returns the server's `reconnected` message. Called alone
this is the plain socket and a drop ends the stream, because nothing
recorded the token. The token message and the pongs come through as
they are; `receive_event` is what keeps those to itself.

**Returns**

`bytes`

The received message as bytes. An empty bytes object indicates
that the connection has been closed.

**Raises**

- `SonioxRealtimeError` If the session is not connected, or if the connection dropped
and the stream could not be continued.

***

<a id="asyncrealtimesttsession-parse_event"></a>

### parse_event()

```python
parse_event(raw: str | bytes) -> RealtimeEvent
```

Parse a raw WebSocket message into a structured realtime event.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `raw` | `str \| bytes` | Raw message payload received from the server. |

**Returns**

`RealtimeEvent`

A validated RealtimeEvent instance.

***

<a id="asyncrealtimesttsession-receive_event"></a>

### receive_event()

```python
receive_event() -> RealtimeEvent | None
```

Receive and parse the next realtime event from the server.

**Returns**

`RealtimeEvent | None`

The next RealtimeEvent, or None if the connection has closed.

**Raises**

- `SonioxRealtimeError` If the session was never connected.

***

<a id="asyncrealtimesttsession-receive_events"></a>

### receive_events()

```python
receive_events() -> AsyncIterator[RealtimeEvent]
```

Yield realtime events as they are received from the server.

Iteration stops automatically when the connection is closed.

**Returns**

`AsyncIterator[RealtimeEvent]`

***

<a id="asyncrealtimesttsession-handle_events"></a>

### handle_events()

```python
handle_events(handler: Callable[[RealtimeEvent], Awaitable[None]]) -> None
```

Receive realtime events and dispatch them to a handler callback.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `handler` | `Callable[[RealtimeEvent], Awaitable[None]]` | Callable invoked for each received RealtimeEvent. |

**Returns**

`None`

***

<a id="asyncrealtimesttsession-pause"></a>

### pause()

```python
pause(*, finalize: bool = True) -> None
```

Pause the session, suppressing outgoing audio and starting a
background keepalive task.

While paused, calls to `send_byte_chunk` are silently dropped.
A background task sends a keepalive message every
``KEEP_ALIVE_INTERVAL_SEC`` seconds to prevent the server from
timing out the session.

Calling `pause` on an already-paused session is a no-op.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `finalize` | `bool` | If True (default), call `finalize()` before pausing. |

**Returns**

`None`

**Raises**

- `SonioxRealtimeError` If the session is not connected.

***

<a id="asyncrealtimesttsession-resume"></a>

### resume()

```python
resume() -> None
```

Resume a paused session, stopping the keepalive task and
allowing audio to be sent again.

Calling `resume` on a session that is not paused is a no-op.

**Returns**

`None`

**Raises**

- `SonioxRealtimeError` If the session is not connected.

---

## RealtimeTTSClient

Factory for synchronous realtime Text-to-Speech connections and streams.

<a id="realtimettsclient-constructor"></a>

### Constructor

```python
RealtimeTTSClient(client: SonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `SonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="realtimettsclient-connect"></a>

### connect()

```python
connect(*, config: RealtimeTTSConfig, api_key: str | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC) -> RealtimeTTSConnection
```

Create a single-stream realtime Text-to-Speech connection.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeTTSConfig` | Configuration options for this operation. |
| `api_key` | `str \| None` | API key used for authentication. |
| `connect_timeout_sec` | `float` | - |

**Returns**

`RealtimeTTSConnection`

***

<a id="realtimettsclient-connect_multi_stream"></a>

### connect_multi_stream()

```python
connect_multi_stream(*, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC) -> RealtimeTTSMultiplexedConnection
```

Create a multiplexed realtime Text-to-Speech connection.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `connect_timeout_sec` | `float` | - |

**Returns**

`RealtimeTTSMultiplexedConnection`

---

## AsyncRealtimeTTSClient

Factory for asynchronous realtime Text-to-Speech connections and streams.

<a id="asyncrealtimettsclient-constructor"></a>

### Constructor

```python
AsyncRealtimeTTSClient(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncrealtimettsclient-connect"></a>

### connect()

```python
connect(*, config: RealtimeTTSConfig, api_key: str | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC) -> AsyncRealtimeTTSConnection
```

Create a single-stream realtime Text-to-Speech connection.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeTTSConfig` | Configuration options for this operation. |
| `api_key` | `str \| None` | API key used for authentication. |
| `connect_timeout_sec` | `float` | - |

**Returns**

`AsyncRealtimeTTSConnection`

***

<a id="asyncrealtimettsclient-connect_multi_stream"></a>

### connect_multi_stream()

```python
connect_multi_stream(*, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC) -> AsyncRealtimeTTSMultiplexedConnection
```

Create a multiplexed realtime Text-to-Speech connection.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `connect_timeout_sec` | `float` | - |

**Returns**

`AsyncRealtimeTTSMultiplexedConnection`

---

## RealtimeTTSConnection

Synchronous WebSocket connection for one realtime Text-to-Speech stream.

<a id="realtimettsconnection-constructor"></a>

### Constructor

```python
RealtimeTTSConnection(url: str, config: RealtimeTTSConfig, api_key: str, *, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `url` | `str` | WebSocket URL for realtime transcription. |
| `config` | `RealtimeTTSConfig` | Configuration options for this operation. |
| `api_key` | `str` | API key used for authentication. |
| `connect_timeout_sec` | `float` | - |

**Returns**

`None`

<a id="realtimettsconnection-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeTTSConfig` | Configuration used to initialize this connection. |
| `paused` | `bool` | Return True if the connection is currently paused. |
| `last_message` | `RealtimeTTSEvent \| None` | Most recently received realtime event, if any. |

<a id="realtimettsconnection-close"></a>

### close()

```python
close() -> None
```

Close the realtime Text-to-Speech connection.

**Returns**

`None`

***

<a id="realtimettsconnection-send_text_chunk"></a>

### send_text_chunk()

```python
send_text_chunk(text: str, *, text_end: bool = False) -> None
```

Send one text chunk to the realtime stream.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | Text chunk to generate into speech. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |

**Returns**

`None`

***

<a id="realtimettsconnection-send_text_chunks"></a>

### send_text_chunks()

```python
send_text_chunks(chunks: str | Iterator[str], *, text_end: bool = True) -> None
```

Send text data to the realtime stream.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunks` | `str \| Iterator[str]` | Audio chunks to stream to realtime transcription. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |

**Returns**

`None`

***

<a id="realtimettsconnection-finish"></a>

### finish()

```python
finish() -> None
```

Signal that no more text will be sent for this stream.

**Returns**

`None`

***

<a id="realtimettsconnection-cancel"></a>

### cancel()

```python
cancel() -> None
```

Cancel the realtime Text-to-Speech stream.

**Returns**

`None`

***

<a id="realtimettsconnection-keep_alive"></a>

### keep_alive()

```python
keep_alive() -> None
```

Send a keep-alive message to prevent the session from timing out.

**Returns**

`None`

***

<a id="realtimettsconnection-pause"></a>

### pause()

```python
pause() -> None
```

Pause outgoing text and start periodic keep-alive messages.

**Returns**

`None`

***

<a id="realtimettsconnection-resume"></a>

### resume()

```python
resume() -> None
```

Resume outgoing text and stop periodic keep-alive messages.

**Returns**

`None`

***

<a id="realtimettsconnection-recv_bytes"></a>

### recv_bytes()

```python
recv_bytes() -> bytes
```

Receive one raw websocket message payload as bytes.

**Returns**

`bytes`

***

<a id="realtimettsconnection-parse_event"></a>

### parse_event()

```python
parse_event(raw: str | bytes) -> RealtimeTTSEvent
```

Parse a raw websocket message into a realtime event.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `raw` | `str \| bytes` | Raw event payload from the realtime API. |

**Returns**

`RealtimeTTSEvent`

***

<a id="realtimettsconnection-receive_event"></a>

### receive_event()

```python
receive_event() -> RealtimeTTSEvent | None
```

Receive and parse the next realtime event.

**Returns**

`RealtimeTTSEvent | None`

***

<a id="realtimettsconnection-receive_events"></a>

### receive_events()

```python
receive_events() -> Iterator[RealtimeTTSEvent]
```

Yield realtime events until the stream ends or closes.

**Returns**

`Iterator[RealtimeTTSEvent]`

***

<a id="realtimettsconnection-receive_audio_chunks"></a>

### receive_audio_chunks()

```python
receive_audio_chunks() -> Iterator[bytes]
```

Yield decoded audio chunks from incoming realtime events.

**Returns**

`Iterator[bytes]`

---

## AsyncRealtimeTTSConnection

Asynchronous WebSocket connection for one realtime Text-to-Speech stream.

<a id="asyncrealtimettsconnection-constructor"></a>

### Constructor

```python
AsyncRealtimeTTSConnection(url: str, config: RealtimeTTSConfig, api_key: str, *, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `url` | `str` | WebSocket URL for realtime transcription. |
| `config` | `RealtimeTTSConfig` | Configuration options for this operation. |
| `api_key` | `str` | API key used for authentication. |
| `connect_timeout_sec` | `float` | - |

**Returns**

`None`

<a id="asyncrealtimettsconnection-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeTTSConfig` | Configuration used to initialize this connection. |
| `paused` | `bool` | Return True if the connection is currently paused. |
| `last_message` | `RealtimeTTSEvent \| None` | Most recently received realtime event, if any. |

<a id="asyncrealtimettsconnection-close"></a>

### close()

```python
close() -> None
```

Close the realtime Text-to-Speech connection.

**Returns**

`None`

***

<a id="asyncrealtimettsconnection-send_text_chunk"></a>

### send_text_chunk()

```python
send_text_chunk(text: str, *, text_end: bool = False) -> None
```

Send one text chunk to the realtime stream.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | Text chunk to generate into speech. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |

**Returns**

`None`

***

<a id="asyncrealtimettsconnection-send_text_chunks"></a>

### send_text_chunks()

```python
send_text_chunks(chunks: str | AsyncIterator[str], *, text_end: bool = True) -> None
```

Send text data to the realtime stream.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunks` | `str \| AsyncIterator[str]` | Audio chunks to stream to realtime transcription. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |

**Returns**

`None`

***

<a id="asyncrealtimettsconnection-finish"></a>

### finish()

```python
finish() -> None
```

Signal that no more text will be sent for this stream.

**Returns**

`None`

***

<a id="asyncrealtimettsconnection-cancel"></a>

### cancel()

```python
cancel() -> None
```

Cancel the realtime Text-to-Speech stream.

**Returns**

`None`

***

<a id="asyncrealtimettsconnection-keep_alive"></a>

### keep_alive()

```python
keep_alive() -> None
```

Send a keep-alive message to prevent the session from timing out.

**Returns**

`None`

***

<a id="asyncrealtimettsconnection-pause"></a>

### pause()

```python
pause() -> None
```

Pause outgoing text and start periodic keep-alive messages.

**Returns**

`None`

***

<a id="asyncrealtimettsconnection-resume"></a>

### resume()

```python
resume() -> None
```

Resume outgoing text and stop periodic keep-alive messages.

**Returns**

`None`

***

<a id="asyncrealtimettsconnection-recv_bytes"></a>

### recv_bytes()

```python
recv_bytes() -> bytes
```

Receive one raw websocket message payload as bytes.

**Returns**

`bytes`

***

<a id="asyncrealtimettsconnection-parse_event"></a>

### parse_event()

```python
parse_event(raw: str | bytes) -> RealtimeTTSEvent
```

Parse a raw websocket message into a realtime event.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `raw` | `str \| bytes` | Raw event payload from the realtime API. |

**Returns**

`RealtimeTTSEvent`

***

<a id="asyncrealtimettsconnection-receive_event"></a>

### receive_event()

```python
receive_event() -> RealtimeTTSEvent | None
```

Receive and parse the next realtime event.

**Returns**

`RealtimeTTSEvent | None`

***

<a id="asyncrealtimettsconnection-receive_events"></a>

### receive_events()

```python
receive_events() -> AsyncIterator[RealtimeTTSEvent]
```

Yield realtime events until the stream ends or closes.

**Returns**

`AsyncIterator[RealtimeTTSEvent]`

***

<a id="asyncrealtimettsconnection-receive_audio_chunks"></a>

### receive_audio_chunks()

```python
receive_audio_chunks() -> AsyncIterator[bytes]
```

Yield decoded audio chunks from incoming realtime events.

**Returns**

`AsyncIterator[bytes]`

***

<a id="asyncrealtimettsconnection-handle_events"></a>

### handle_events()

```python
handle_events(handler: Callable[[RealtimeTTSEvent], Awaitable[None]]) -> None
```

Receive events and pass each one to ``handler``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `handler` | `Callable[[RealtimeTTSEvent], Awaitable[None]]` | Event payload received from the realtime Text-to-Speech websocket. |

**Returns**

`None`

---

## RealtimeTTSMultiplexedConnection

Synchronous websocket connection that can host multiple Text-to-Speech streams.

<a id="realtimettsmultiplexedconnection-constructor"></a>

### Constructor

```python
RealtimeTTSMultiplexedConnection(url: str, api_key: str, *, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `url` | `str` | WebSocket URL for realtime transcription. |
| `api_key` | `str` | API key used for authentication. |
| `connect_timeout_sec` | `float` | - |

**Returns**

`None`

<a id="realtimettsmultiplexedconnection-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `last_message` | `RealtimeTTSEvent \| None` | Most recently received realtime event, if any. |
| `paused` | `bool` | Return True if the connection is currently paused. |

<a id="realtimettsmultiplexedconnection-close"></a>

### close()

```python
close() -> None
```

Close the websocket and clear the stream state.

**Returns**

`None`

***

<a id="realtimettsmultiplexedconnection-keep_alive"></a>

### keep_alive()

```python
keep_alive() -> None
```

Send a keep-alive message to prevent the session from timing out.

**Returns**

`None`

***

<a id="realtimettsmultiplexedconnection-pause"></a>

### pause()

```python
pause() -> None
```

Pause outgoing text and start periodic keep-alive messages.

**Returns**

`None`

***

<a id="realtimettsmultiplexedconnection-resume"></a>

### resume()

```python
resume() -> None
```

Resume outgoing text and stop periodic keep-alive messages.

**Returns**

`None`

***

<a id="realtimettsmultiplexedconnection-open_stream"></a>

### open_stream()

```python
open_stream(*, config: RealtimeTTSConfig) -> RealtimeTTSStream
```

Register and start a new stream on the shared websocket.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeTTSConfig` | Configuration options for this operation. |

**Returns**

`RealtimeTTSStream`

---

## AsyncRealtimeTTSMultiplexedConnection

Asynchronous websocket connection that can host multiple TTS streams.

<a id="asyncrealtimettsmultiplexedconnection-constructor"></a>

### Constructor

```python
AsyncRealtimeTTSMultiplexedConnection(url: str, api_key: str, *, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `url` | `str` | WebSocket URL for realtime transcription. |
| `api_key` | `str` | API key used for authentication. |
| `connect_timeout_sec` | `float` | - |

**Returns**

`None`

<a id="asyncrealtimettsmultiplexedconnection-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `last_message` | `RealtimeTTSEvent \| None` | Most recently received realtime event, if any. |
| `paused` | `bool` | Return True if the connection is currently paused. |

<a id="asyncrealtimettsmultiplexedconnection-close"></a>

### close()

```python
close() -> None
```

Close the websocket and clear the stream state.

**Returns**

`None`

***

<a id="asyncrealtimettsmultiplexedconnection-keep_alive"></a>

### keep_alive()

```python
keep_alive() -> None
```

Send a keep-alive message to prevent the session from timing out.

**Returns**

`None`

***

<a id="asyncrealtimettsmultiplexedconnection-pause"></a>

### pause()

```python
pause() -> None
```

Pause outgoing text and start periodic keep-alive messages.

**Returns**

`None`

***

<a id="asyncrealtimettsmultiplexedconnection-resume"></a>

### resume()

```python
resume() -> None
```

Resume outgoing text and stop periodic keep-alive messages.

**Returns**

`None`

***

<a id="asyncrealtimettsmultiplexedconnection-open_stream"></a>

### open_stream()

```python
open_stream(*, config: RealtimeTTSConfig) -> AsyncRealtimeTTSStream
```

Register and start a new stream on the shared websocket.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeTTSConfig` | Configuration options for this operation. |

**Returns**

`AsyncRealtimeTTSStream`

---

## RealtimeTTSStream

Handle for one stream on a multiplexed realtime TTS connection.

<a id="realtimettsstream-constructor"></a>

### Constructor

```python
RealtimeTTSStream(connection: RealtimeTTSMultiplexedConnection, config: RealtimeTTSConfig)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `connection` | `RealtimeTTSMultiplexedConnection` | Synchronous websocket connection that can host multiple Text-to-Speech streams. |
| `config` | `RealtimeTTSConfig` | Configuration options for this operation. |

**Returns**

`None`

<a id="realtimettsstream-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeTTSConfig` | Stream configuration. |
| `stream_id` | `str` | Stream identifier. |
| `last_message` | `RealtimeTTSEvent \| None` | Most recently received event for this stream, if any. |

<a id="realtimettsstream-send_text_chunk"></a>

### send_text_chunk()

```python
send_text_chunk(text: str, *, text_end: bool = False) -> None
```

Send one text chunk for this stream.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | Text chunk to generate into speech. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |

**Returns**

`None`

***

<a id="realtimettsstream-send_text_chunks"></a>

### send_text_chunks()

```python
send_text_chunks(chunks: str | Iterator[str], *, text_end: bool = True) -> None
```

Send text chunks for this stream.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunks` | `str \| Iterator[str]` | Audio chunks to stream to realtime transcription. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |

**Returns**

`None`

***

<a id="realtimettsstream-finish"></a>

### finish()

```python
finish() -> None
```

Signal that no more text will be sent for this stream.

**Returns**

`None`

***

<a id="realtimettsstream-cancel"></a>

### cancel()

```python
cancel() -> None
```

Cancel this stream.

**Returns**

`None`

***

<a id="realtimettsstream-keep_alive"></a>

### keep_alive()

```python
keep_alive() -> None
```

Send a keepalive message on the underlying shared connection.

**Returns**

`None`

***

<a id="realtimettsstream-pause"></a>

### pause()

```python
pause() -> None
```

Pause the underlying shared connection and start keepalive.

**Returns**

`None`

***

<a id="realtimettsstream-resume"></a>

### resume()

```python
resume() -> None
```

Resume the underlying shared connection and stop keepalive.

**Returns**

`None`

***

<a id="realtimettsstream-receive_event"></a>

### receive_event()

```python
receive_event() -> RealtimeTTSEvent | None
```

Receive the next event for this stream.

**Returns**

`RealtimeTTSEvent | None`

***

<a id="realtimettsstream-receive_events"></a>

### receive_events()

```python
receive_events() -> Iterator[RealtimeTTSEvent]
```

Yield events for this stream until it ends.

**Returns**

`Iterator[RealtimeTTSEvent]`

***

<a id="realtimettsstream-receive_audio_chunks"></a>

### receive_audio_chunks()

```python
receive_audio_chunks() -> Iterator[bytes]
```

Yield decoded audio chunks for this stream.

**Returns**

`Iterator[bytes]`

---

## AsyncRealtimeTTSStream

Handle for one stream on a multiplexed realtime TTS connection.

<a id="asyncrealtimettsstream-constructor"></a>

### Constructor

```python
AsyncRealtimeTTSStream(connection: AsyncRealtimeTTSMultiplexedConnection, config: RealtimeTTSConfig)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `connection` | `AsyncRealtimeTTSMultiplexedConnection` | Asynchronous websocket connection that can host multiple TTS streams. |
| `config` | `RealtimeTTSConfig` | Configuration options for this operation. |

**Returns**

`None`

<a id="asyncrealtimettsstream-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `RealtimeTTSConfig` | Stream configuration. |
| `stream_id` | `str` | Stream identifier. |
| `last_message` | `RealtimeTTSEvent \| None` | Most recently received event for this stream, if any. |

<a id="asyncrealtimettsstream-send_text_chunk"></a>

### send_text_chunk()

```python
send_text_chunk(text: str, *, text_end: bool = False) -> None
```

Send one text chunk for this stream.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | Text chunk to generate into speech. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |

**Returns**

`None`

***

<a id="asyncrealtimettsstream-send_text_chunks"></a>

### send_text_chunks()

```python
send_text_chunks(chunks: str | AsyncIterator[str], *, text_end: bool = True) -> None
```

Send text chunks for this stream.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunks` | `str \| AsyncIterator[str]` | Audio chunks to stream to realtime transcription. |
| `text_end` | `bool` | Whether this message marks the final text chunk for the stream. |

**Returns**

`None`

***

<a id="asyncrealtimettsstream-finish"></a>

### finish()

```python
finish() -> None
```

Signal that no more text will be sent for this stream.

**Returns**

`None`

***

<a id="asyncrealtimettsstream-cancel"></a>

### cancel()

```python
cancel() -> None
```

Cancel this stream.

**Returns**

`None`

***

<a id="asyncrealtimettsstream-keep_alive"></a>

### keep_alive()

```python
keep_alive() -> None
```

Send a keepalive message on the underlying shared connection.

**Returns**

`None`

***

<a id="asyncrealtimettsstream-pause"></a>

### pause()

```python
pause() -> None
```

Pause the underlying shared connection and start keepalive.

**Returns**

`None`

***

<a id="asyncrealtimettsstream-resume"></a>

### resume()

```python
resume() -> None
```

Resume the underlying shared connection and stop keepalive.

**Returns**

`None`

***

<a id="asyncrealtimettsstream-receive_event"></a>

### receive_event()

```python
receive_event() -> RealtimeTTSEvent | None
```

Receive the next event for this stream.

**Returns**

`RealtimeTTSEvent | None`

***

<a id="asyncrealtimettsstream-receive_events"></a>

### receive_events()

```python
receive_events() -> AsyncIterator[RealtimeTTSEvent]
```

Yield events for this stream until it ends.

**Returns**

`AsyncIterator[RealtimeTTSEvent]`

***

<a id="asyncrealtimettsstream-receive_audio_chunks"></a>

### receive_audio_chunks()

```python
receive_audio_chunks() -> AsyncIterator[bytes]
```

Yield decoded audio chunks for this stream.

**Returns**

`AsyncIterator[bytes]`

---

## RealtimeInteractionsClient

Factory for synchronous interaction sessions, on a connection each.

<a id="realtimeinteractionsclient-constructor"></a>

### Constructor

```python
RealtimeInteractionsClient(client: SonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `SonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="realtimeinteractionsclient-connect"></a>

### connect()

```python
connect(*, config: InteractionConfig, api_key: str | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC, simulate_playback: bool = False) -> RealtimeInteractionSession
```

Create an interaction on a connection of our own.

The session opens the endpoint with the project API key and sends
``create`` as its first message, so this call is what creates the
interaction: `client.interactions.create()` is the other way to make
one, for a client that connects elsewhere, and calling both leaves an
interaction nobody joins. The returned session is not connected until
entered as a context manager.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `InteractionConfig` | What the interaction is: the model, the instructions, the voice, the tools, the audio formats. |
| `api_key` | `str \| None` | Optional API key override. The client's own key by default. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the handshake, and then for `interaction_ready`. |
| `simulate_playback` | `bool` | Report the playback position without a player. The session counts Omnio's audio as playing in real time from the moment it arrives, so the caller never calls `report_position`. It is wrong by whatever a real player buffers, and it needs an uncompressed output format. Report from the player when there is one. |

**Returns**

`RealtimeInteractionSession`

A new RealtimeInteractionSession.

***

<a id="realtimeinteractionsclient-resume"></a>

### resume()

```python
resume(interaction_id: str, *, config: ResumeInteractionConfig | None = None, api_key: str | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC, simulate_playback: bool = False) -> RealtimeInteractionSession
```

Continue an ended interaction on a connection of our own.

The session sends ``resume`` as its first message, and the server
answers with the id of the new interaction it created.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | The ended interaction to continue. |
| `config` | `ResumeInteractionConfig \| None` | The fields that describe the new connection, such as the opening and the state of the application now. |
| `api_key` | `str \| None` | Optional API key override. The client's own key by default. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the handshake, and then for `interaction_ready`. |
| `simulate_playback` | `bool` | Report the playback position without a player. The session counts Omnio's audio as playing in real time from the moment it arrives, so the caller never calls `report_position`. It is wrong by whatever a real player buffers, and it needs an uncompressed output format. Report from the player when there is one. |

**Returns**

`RealtimeInteractionSession`

A new RealtimeInteractionSession.

***

<a id="realtimeinteractionsclient-join_webrtc"></a>

### join_webrtc()

```python
join_webrtc(*, webrtc_url: str, temp_api_key: str, ice_servers: Sequence[IceServer] | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC) -> RealtimeInteractionWebRTCSession
```

Join an interaction created with the `webrtc` transport.

The session POSTs its SDP offer to `webrtc_url`, carries the audio on
the tracks of the peer connection, and the rest of the messages on the
data channel. Needs the `webrtc` extra, which installs `aiortc`.

**The session it returns runs an event loop on a thread of its own**,
because aiortc is async code and there is no sync WebRTC to wrap.
Entering it starts that thread and closing it joins the thread. Code
that has an event loop already should use `AsyncSonioxClient`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `webrtc_url` | `str` | The URL from the create or resume response. |
| `temp_api_key` | `str` | The key from the same response, sent as a bearer token on the offer. |
| `ice_servers` | `Sequence[IceServer] \| None` | The TURN servers from the same response, which relay the media. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the peer connection to open. |

**Returns**

`RealtimeInteractionWebRTCSession`

A new RealtimeInteractionWebRTCSession.

***

<a id="realtimeinteractionsclient-join"></a>

### join()

```python
join(*, ws_url: str, temp_api_key: str, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC, simulate_playback: bool = False) -> RealtimeInteractionSession
```

Join an interaction a backend already created over REST.

The key admits one connection, to that interaction, until it expires.
The session sends no first message, and learns the audio formats from
``interaction_ready``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `ws_url` | `str` | The URL from the create or resume response. It names the interaction. |
| `temp_api_key` | `str` | The key from the same response. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the handshake, and then for `interaction_ready`. |
| `simulate_playback` | `bool` | Report the playback position without a player. The session counts Omnio's audio as playing in real time from the moment it arrives, so the caller never calls `report_position`. It is wrong by whatever a real player buffers, and it needs an uncompressed output format. Report from the player when there is one. |

**Returns**

`RealtimeInteractionSession`

A new RealtimeInteractionSession.

---

## AsyncRealtimeInteractionsClient

Factory for asynchronous interaction sessions, on a connection each.

<a id="asyncrealtimeinteractionsclient-constructor"></a>

### Constructor

```python
AsyncRealtimeInteractionsClient(client: AsyncSonioxClient)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `client` | `AsyncSonioxClient` | Soniox client instance. |

**Returns**

`None`

<a id="asyncrealtimeinteractionsclient-connect"></a>

### connect()

```python
connect(*, config: InteractionConfig, api_key: str | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC, simulate_playback: bool = False) -> AsyncRealtimeInteractionSession
```

Create an interaction on a connection of our own.

The session opens the endpoint with the project API key and sends
``create`` as its first message, so this call is what creates the
interaction: `client.interactions.create()` is the other way to make
one, for a client that connects elsewhere, and calling both leaves an
interaction nobody joins. The returned session is not connected until
entered as a context manager.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `config` | `InteractionConfig` | What the interaction is: the model, the instructions, the voice, the tools, the audio formats. |
| `api_key` | `str \| None` | Optional API key override. The client's own key by default. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the handshake, and then for `interaction_ready`. |
| `simulate_playback` | `bool` | Report the playback position without a player. The session counts Omnio's audio as playing in real time from the moment it arrives, so the caller never calls `report_position`. It is wrong by whatever a real player buffers, and it needs an uncompressed output format. Report from the player when there is one. |

**Returns**

`AsyncRealtimeInteractionSession`

A new AsyncRealtimeInteractionSession.

***

<a id="asyncrealtimeinteractionsclient-resume"></a>

### resume()

```python
resume(interaction_id: str, *, config: ResumeInteractionConfig | None = None, api_key: str | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC, simulate_playback: bool = False) -> AsyncRealtimeInteractionSession
```

Continue an ended interaction on a connection of our own.

The session sends ``resume`` as its first message, and the server
answers with the id of the new interaction it created.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `interaction_id` | `str` | The ended interaction to continue. |
| `config` | `ResumeInteractionConfig \| None` | The fields that describe the new connection, such as the opening and the state of the application now. |
| `api_key` | `str \| None` | Optional API key override. The client's own key by default. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the handshake, and then for `interaction_ready`. |
| `simulate_playback` | `bool` | Report the playback position without a player. The session counts Omnio's audio as playing in real time from the moment it arrives, so the caller never calls `report_position`. It is wrong by whatever a real player buffers, and it needs an uncompressed output format. Report from the player when there is one. |

**Returns**

`AsyncRealtimeInteractionSession`

A new AsyncRealtimeInteractionSession.

***

<a id="asyncrealtimeinteractionsclient-join_webrtc"></a>

### join_webrtc()

```python
join_webrtc(*, webrtc_url: str, temp_api_key: str, ice_servers: Sequence[IceServer] | None = None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC) -> AsyncRealtimeInteractionWebRTCSession
```

Join an interaction created with the `webrtc` transport.

The session POSTs its SDP offer to `webrtc_url`, carries the audio on
the tracks of the peer connection, and the rest of the messages on the
data channel. Needs the `webrtc` extra, which installs `aiortc`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `webrtc_url` | `str` | The URL from the create or resume response. |
| `temp_api_key` | `str` | The key from the same response, sent as a bearer token on the offer. |
| `ice_servers` | `Sequence[IceServer] \| None` | The TURN servers from the same response, which relay the media. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the peer connection to open. |

**Returns**

`AsyncRealtimeInteractionWebRTCSession`

A new AsyncRealtimeInteractionWebRTCSession.

***

<a id="asyncrealtimeinteractionsclient-join"></a>

### join()

```python
join(*, ws_url: str, temp_api_key: str, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC, simulate_playback: bool = False) -> AsyncRealtimeInteractionSession
```

Join an interaction a backend already created over REST.

The key admits one connection, to that interaction, until it expires.
The session sends no first message, and learns the audio formats from
``interaction_ready``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `ws_url` | `str` | The URL from the create or resume response. It names the interaction. |
| `temp_api_key` | `str` | The key from the same response. |
| `connect_timeout_sec` | `float` | Maximum seconds to wait for the handshake, and then for `interaction_ready`. |
| `simulate_playback` | `bool` | Report the playback position without a player. The session counts Omnio's audio as playing in real time from the moment it arrives, so the caller never calls `report_position`. It is wrong by whatever a real player buffers, and it needs an uncompressed output format. Report from the player when there is one. |

**Returns**

`AsyncRealtimeInteractionSession`

A new AsyncRealtimeInteractionSession.

---

## RealtimeInteractionSession

One interaction, on one connection.

The connection carries the user's audio as binary messages and everything
else as JSON, in both directions. The server ends the interaction when the
connection closes, and a session is never reused: to carry on, resume.

Omnio cannot end the interaction: give it a `hang_up` tool, let the speech play,
answer with `send_tool_result`, then `stop`.
docs: omnio/conversation.mdx#letting-omnio-end-the-conversation

<a id="realtimeinteractionsession-constructor"></a>

### Constructor

```python
RealtimeInteractionSession(*, connection: WebSocketConnection, first_message: dict[str, object] | None, config: InteractionConfig | None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC, simulate_playback: bool = False)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `connection` | `WebSocketConnection` | One WebSocket, as a session speaks through it. |
| `first_message` | `dict[str, object] \| None` | - |
| `config` | `InteractionConfig \| None` | Configuration options for this operation. |
| `connect_timeout_sec` | `float` | - |
| `simulate_playback` | `bool` | - |

**Returns**

`None`

<a id="realtimeinteractionsession-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `InteractionConfig \| None` | What this session asked for, and None when it joined an interaction. |
| `ended` | `bool` | The interaction has ended, so nothing more can be sent on it.  True once the server sent `interaction_ended` or `error`, and once the connection died. `last_message` says why. A thread or task that sends audio asks this instead of catching a failed send. |
| `interaction_id` | `str` | The interaction this connection carries, from `interaction_ready`. |
| `input_format` | `InputAudioFormat` | The format of the audio to send. Capture in this format, not a hard-coded one. |
| `input_sample_rate` | `InteractionSampleRate \| None` | None when the format is "auto": the server reads the rate from the container. |
| `input_num_channels` | `int \| None` | None when the format is "auto". |
| `output_format` | `OutputAudioFormat` | The format of Omnio's audio. |
| `output_sample_rate` | `InteractionSampleRate` | The sample rate of Omnio's audio. |
| `last_message` | `InteractionMessage \| None` | The message received last, for the end reason after the loop. |

<a id="realtimeinteractionsession-close"></a>

### close()

```python
close() -> None
```

Drop the connection without sending `stop`. The interaction ends either way.

**Returns**

`None`

***

<a id="realtimeinteractionsession-send_audio"></a>

### send_audio()

```python
send_audio(chunk: bytes) -> None
```

Send a chunk of the user's audio, 20 to 100 ms of it.

Send for the whole interaction, silence and Omnio's turns included:
Omnio listens while it speaks, and the silence tells a finished
thought from a pause.

A chunk over 65,536 bytes is refused here, because the server ends the
interaction over that. Send the audio as it is captured, not in file-
sized blocks.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunk` | `bytes` | - |

**Returns**

`None`

***

<a id="realtimeinteractionsession-send_user_text"></a>

### send_user_text()

```python
send_user_text(text: str) -> None
```

Send text the user typed.

Omnio treats it as complete input, and as an interruption when it is
speaking. The interaction needs ``typing_enabled``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | What the user typed. Omnio takes it as complete input. |

**Returns**

`None`

***

<a id="realtimeinteractionsession-send_event"></a>

### send_event()

```python
send_event(content: str, *, source: EventSource, allow_interrupting_user: bool = False) -> None
```

Report that something happened: the user acted, or the backend changed.

Needs `user_events_enabled` or `system_events_enabled`, by source.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `content` | `str` | What happened, as plain text or JSON. Omnio receives it unchanged. |
| `source` | `EventSource` | "user" for an action in the application, which Omnio treats as done; "system" for a change in the backend. |
| `allow_interrupting_user` | `bool` | Let Omnio consider the event at once and speak over the user. For events that cannot wait. |

**Returns**

`None`

***

<a id="realtimeinteractionsession-send_state"></a>

### send_state()

```python
send_state(name: str, content: str | None) -> None
```

Report what the user sees or has selected now, under a name of your own.

The message replaces the whole content of that one name. ``None``
clears the name. A state update never makes Omnio speak.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `name` | `str` | What this state is, such as "page". Sending the name again replaces it. |
| `content` | `str \| None` | None clears the name. |

**Returns**

`None`

***

<a id="realtimeinteractionsession-send_tool_result"></a>

### send_tool_result()

```python
send_tool_result(call_id: str, *, result: str | None = None, error: str | None = None) -> None
```

Answer a `tool_call` with its outcome.

Set exactly one of ``result`` and ``error``, each at most 64 KB.
Serialize structured data as JSON.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `call_id` | `str` | Call identifier. |
| `result` | `str \| None` | What the tool returned, as a string. |
| `error` | `str \| None` | Why the tool failed, instead of a result. |

**Returns**

`None`

***

<a id="realtimeinteractionsession-stop_agent_output"></a>

### stop_agent_output()

```python
stop_agent_output() -> None
```

Stop Omnio's speech without ending the interaction, for a skip button.

The server cancels each playing and queued output with cause "app".
Omnio does not respond to the stop itself.

**Returns**

`None`

***

<a id="realtimeinteractionsession-stop"></a>

### stop()

```python
stop() -> None
```

End the interaction.

The server sends `interaction_ended` before it closes the
connection.

**Returns**

`None`

***

<a id="realtimeinteractionsession-report_position"></a>

### report_position()

```python
report_position(output_index: int, played_s: float, *, done: bool = False) -> None
```

Report how much of an output the user has heard.

Omnio continues from the last word heard, so a missing report makes it
repeat itself. Report about every 250 ms while an output plays, from
wherever the audio is playing: this process, or a client that sends the
position on to you. Calls after an output's final report are dropped,
because the protocol allows one `done` per output.

Raises under `simulate_playback`, which reports the position itself,
and for an output index the server has not started.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `output_index` | `int` | The output the player is playing. |
| `played_s` | `float` | Seconds of that output's audio played, read from the playback position and not from the audio received. |
| `done` | `bool` | The output has played out, or the player stopped it. The first report after `agent_output_cancel` is final whatever this says, because the player has stopped. |

**Returns**

`None`

***

<a id="realtimeinteractionsession-playback_remaining_s"></a>

### playback_remaining_s()

```python
playback_remaining_s(output_index: int) -> float
```

Seconds of an output still playing, under `simulate_playback`.

Zero for an output that has played out, one the session never saw, and
every output when the session does not simulate playback: nothing is
pending in each of those cases. Wait this long to let the simulated
audio finish before sending the next thing, as a listener would, and
keep reading while you wait: the server ends an interaction whose
client stops reading.

Raises before the session starts and after it closes, where a zero
would read as "nothing left to play" rather than "nobody is playing".
docs: api-reference/interactions/websocket-api.mdx#client_stalled

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `output_index` | `int` | The output the player is playing. |

**Returns**

`float`

***

<a id="realtimeinteractionsession-receive_message"></a>

### receive_message()

```python
receive_message() -> InteractionMessage | None
```

Wait for the next message, or None once the interaction has ended.

Raises when the connection closes before `interaction_ended`: the
interaction does not reconnect, and a quiet end would read as a
finished conversation.

**Returns**

`InteractionMessage | None`

***

<a id="realtimeinteractionsession-receive_messages"></a>

### receive_messages()

```python
receive_messages() -> Iterator[InteractionMessage]
```

Yield each message in the order the server sends it, until the interaction ends.

**Returns**

`Iterator[InteractionMessage]`

***

<a id="realtimeinteractionsession-handle_messages"></a>

### handle_messages()

```python
handle_messages(handler: Callable[[InteractionMessage], None]) -> None
```

Call `handler` with each message, until the interaction ends.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `handler` | `Callable[[InteractionMessage], None]` | - |

**Returns**

`None`

---

## AsyncRealtimeInteractionSession

One interaction, on one connection.

The connection carries the user's audio as binary messages and everything
else as JSON, in both directions. The server ends the interaction when the
connection closes, and a session is never reused: to carry on, resume.

Omnio cannot end the interaction: give it a `hang_up` tool, let the speech play,
answer with `send_tool_result`, then `stop`.
docs: omnio/conversation.mdx#letting-omnio-end-the-conversation

<a id="asyncrealtimeinteractionsession-constructor"></a>

### Constructor

```python
AsyncRealtimeInteractionSession(*, connection: AsyncWebSocketConnection, first_message: dict[str, object] | None, config: InteractionConfig | None, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC, simulate_playback: bool = False)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `connection` | `AsyncWebSocketConnection` | One WebSocket, as an async session speaks through it. The sync twin's twin. |
| `first_message` | `dict[str, object] \| None` | - |
| `config` | `InteractionConfig \| None` | Configuration options for this operation. |
| `connect_timeout_sec` | `float` | - |
| `simulate_playback` | `bool` | - |

**Returns**

`None`

<a id="asyncrealtimeinteractionsession-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `config` | `InteractionConfig \| None` | What this session asked for, and None when it joined an interaction. |
| `ended` | `bool` | The interaction has ended, so nothing more can be sent on it.  True once the server sent `interaction_ended` or `error`, and once the connection died. `last_message` says why. A task that sends audio asks this instead of catching a failed send. |
| `interaction_id` | `str` | The interaction this connection carries, from `interaction_ready`. |
| `input_format` | `InputAudioFormat` | The format of the audio to send. Capture in this format, not a hard-coded one. |
| `input_sample_rate` | `InteractionSampleRate \| None` | None when the format is "auto": the server reads the rate from the container. |
| `input_num_channels` | `int \| None` | None when the format is "auto". |
| `output_format` | `OutputAudioFormat` | The format of Omnio's audio. |
| `output_sample_rate` | `InteractionSampleRate` | The sample rate of Omnio's audio. |
| `last_message` | `InteractionMessage \| None` | The message received last, for the end reason after the loop. |

<a id="asyncrealtimeinteractionsession-close"></a>

### close()

```python
close() -> None
```

Drop the connection without sending `stop`. The interaction ends either way.

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-send_audio"></a>

### send_audio()

```python
send_audio(chunk: bytes) -> None
```

Send a chunk of the user's audio, 20 to 100 ms of it.

Send for the whole interaction, silence and Omnio's turns included:
Omnio listens while it speaks, and the silence tells a finished
thought from a pause.

A chunk over 65,536 bytes is refused here, because the server ends the
interaction over that. Send the audio as it is captured, not in file-
sized blocks.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunk` | `bytes` | - |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-send_user_text"></a>

### send_user_text()

```python
send_user_text(text: str) -> None
```

Send text the user typed.

Omnio treats it as complete input, and as an interruption when it is
speaking. The interaction needs ``typing_enabled``.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | What the user typed. Omnio takes it as complete input. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-send_event"></a>

### send_event()

```python
send_event(content: str, *, source: EventSource, allow_interrupting_user: bool = False) -> None
```

Report that something happened: the user acted, or the backend changed.

Needs `user_events_enabled` or `system_events_enabled`, by source.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `content` | `str` | What happened, as plain text or JSON. Omnio receives it unchanged. |
| `source` | `EventSource` | "user" for an action in the application, which Omnio treats as done; "system" for a change in the backend. |
| `allow_interrupting_user` | `bool` | Let Omnio consider the event at once and speak over the user. For events that cannot wait. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-send_state"></a>

### send_state()

```python
send_state(name: str, content: str | None) -> None
```

Report what the user sees or has selected now, under a name of your own.

The message replaces the whole content of that one name. ``None``
clears the name. A state update never makes Omnio speak.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `name` | `str` | What this state is, such as "page". Sending the name again replaces it. |
| `content` | `str \| None` | None clears the name. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-send_tool_result"></a>

### send_tool_result()

```python
send_tool_result(call_id: str, *, result: str | None = None, error: str | None = None) -> None
```

Answer a `tool_call` with its outcome.

Set exactly one of ``result`` and ``error``, each at most 64 KB.
Serialize structured data as JSON.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `call_id` | `str` | Call identifier. |
| `result` | `str \| None` | What the tool returned, as a string. |
| `error` | `str \| None` | Why the tool failed, instead of a result. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-stop_agent_output"></a>

### stop_agent_output()

```python
stop_agent_output() -> None
```

Stop Omnio's speech without ending the interaction, for a skip button.

The server cancels each playing and queued output with cause "app".
Omnio does not respond to the stop itself.

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-stop"></a>

### stop()

```python
stop() -> None
```

End the interaction.

The server sends `interaction_ended` before it closes the
connection.

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-report_position"></a>

### report_position()

```python
report_position(output_index: int, played_s: float, *, done: bool = False) -> None
```

Report how much of an output the user has heard.

Omnio continues from the last word heard, so a missing report makes it
repeat itself. Report about every 250 ms while an output plays, from
wherever the audio is playing: this process, or a client that sends the
position on to you. Calls after an output's final report are dropped,
because the protocol allows one `done` per output.

Raises under `simulate_playback`, which reports the position itself,
and for an output index the server has not started.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `output_index` | `int` | The output the player is playing. |
| `played_s` | `float` | Seconds of that output's audio played, read from the playback position and not from the audio received. |
| `done` | `bool` | The output has played out, or the player stopped it. The first report after `agent_output_cancel` is final whatever this says, because the player has stopped. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionsession-playback_remaining_s"></a>

### playback_remaining_s()

```python
playback_remaining_s(output_index: int) -> float
```

Seconds of an output still playing, under `simulate_playback`.

Zero for an output that has played out, one the session never saw, and
every output when the session does not simulate playback: nothing is
pending in each of those cases. Wait this long to let the simulated
audio finish before sending the next thing, as a listener would, and
keep reading while you wait: the server ends an interaction whose
client stops reading.

Raises before the session starts and after it closes, where a zero
would read as "nothing left to play" rather than "nobody is playing".
docs: api-reference/interactions/websocket-api.mdx#client_stalled

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `output_index` | `int` | The output the player is playing. |

**Returns**

`float`

***

<a id="asyncrealtimeinteractionsession-receive_message"></a>

### receive_message()

```python
receive_message() -> InteractionMessage | None
```

Wait for the next message, or None once the interaction has ended.

Raises when the connection closes before `interaction_ended`: the
interaction does not reconnect, and a quiet end would read as a
finished conversation.

**Returns**

`InteractionMessage | None`

***

<a id="asyncrealtimeinteractionsession-receive_messages"></a>

### receive_messages()

```python
receive_messages() -> AsyncIterator[InteractionMessage]
```

Yield each message in the order the server sends it, until the interaction ends.

**Returns**

`AsyncIterator[InteractionMessage]`

***

<a id="asyncrealtimeinteractionsession-handle_messages"></a>

### handle_messages()

```python
handle_messages(handler: Callable[[InteractionMessage], Awaitable[None]]) -> None
```

Call `handler` with each message, until the interaction ends.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `handler` | `Callable[[InteractionMessage], Awaitable[None]]` | - |

**Returns**

`None`

---

## RealtimeInteractionWebRTCSession

An interaction on a WebRTC peer connection, for a caller with no event loop.

**This session runs an event loop on a thread of its own.** aiortc, which
speaks WebRTC, exists only as async code, so there is no sync peer
connection to wrap: entering this session starts one thread with one event
loop on it, every call here hands its work to that loop and waits for the
answer, and `close` ends the loop and joins the thread. Code that already
has an event loop should use `AsyncSonioxClient`, and this session refuses
to open inside one.

The agent's speech does not arrive as messages on this transport. It
arrives on the peer connection's audio track, which only the loop may
touch, so the loop drains it and `receive_audio_chunks` hands over the
bytes.

Omnio cannot end the interaction: give it a `hang_up` tool, let the speech play,
answer with `send_tool_result`, then `stop`.
docs: omnio/conversation.mdx#letting-omnio-end-the-conversation

<a id="realtimeinteractionwebrtcsession-constructor"></a>

### Constructor

```python
RealtimeInteractionWebRTCSession(*, webrtc_url: str, temp_api_key: str, ice_servers: Sequence[IceServer] | None, connect_timeout_sec: float)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `webrtc_url` | `str` | Where the client POSTs its SDP offer. None on the WebSocket transport. |
| `temp_api_key` | `str` | Single use, for one connection to this interaction. |
| `ice_servers` | `Sequence[IceServer] \| None` | The TURN servers the peer connection must relay through. |
| `connect_timeout_sec` | `float` | - |

**Returns**

`None`

<a id="realtimeinteractionwebrtcsession-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `frames_dropped` | `-` | Agent audio frames dropped because the caller had not read them. |
| `input_format` | `InputAudioFormat` | The format of the audio to send. The server fixes it for this transport. |
| `input_sample_rate` | `InteractionSampleRate \| None` | 16000 Hz on this transport, as `interaction_ready` states it. |
| `input_num_channels` | `int \| None` | One channel on this transport, as `interaction_ready` states it. |
| `output_format` | `OutputAudioFormat` | The format of Omnio's audio. |
| `output_sample_rate` | `InteractionSampleRate` | 48000 Hz on this transport, as `interaction_ready` states it. |
| `ended` | `bool` | The interaction has ended, so nothing more can be sent on it.  True once the server sent `interaction_ended` or `error`, and once the connection died. `last_message` says why. A thread that sends audio asks this instead of catching a failed send. |
| `interaction_id` | `str` | The interaction this peer connection carries, from `interaction_ready`. |
| `last_message` | `InteractionMessage \| None` | The message received last, for the end reason after the loop. |

<a id="realtimeinteractionwebrtcsession-close"></a>

### close()

```python
close() -> None
```

Drop the peer connection without sending `stop`, then end the loop.

**Returns**

`None`

***

<a id="realtimeinteractionwebrtcsession-receive_audio_chunks"></a>

### receive_audio_chunks()

```python
receive_audio_chunks() -> Iterator[bytes]
```

Yield Omnio's speech as it arrives, until the interaction ends.

One chunk is 20 ms of audio: 48 kHz, two channels, 16-bit
little-endian, the channels interleaved sample by sample. A mono
speaker takes one channel or mixes the two.

Each chunk is waited for, so this wants a thread of its own, beside
the thread reading the messages.

**Returns**

`Iterator[bytes]`

***

<a id="realtimeinteractionwebrtcsession-receive_message"></a>

### receive_message()

```python
receive_message() -> InteractionMessage | None
```

Wait for the next message, or None once the interaction has ended.

Raises when the connection closes before `interaction_ended`: the
interaction does not reconnect, and a quiet end would read as a
finished conversation.

**Returns**

`InteractionMessage | None`

***

<a id="realtimeinteractionwebrtcsession-receive_messages"></a>

### receive_messages()

```python
receive_messages() -> Iterator[InteractionMessage]
```

Yield each message of the data channel, until the interaction ends.

An `ice_restart` is yielded like any other message. Moving the
interaction to a new network path is the caller's to do: aiortc offers
no ICE restart, so the server ends the interaction about ten seconds
after it loses the path, and the way to carry on is to resume it.
docs: omnio/webrtc.mdx#recover-from-a-network-change

**Returns**

`Iterator[InteractionMessage]`

***

<a id="realtimeinteractionwebrtcsession-handle_messages"></a>

### handle_messages()

```python
handle_messages(handler: Callable[[InteractionMessage], None]) -> None
```

Call `handler` with each message, until the interaction ends.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `handler` | `Callable[[InteractionMessage], None]` | - |

**Returns**

`None`

***

<a id="realtimeinteractionwebrtcsession-send_audio"></a>

### send_audio()

```python
send_audio(chunk: bytes) -> None
```

Send a chunk of the user's audio: 16 kHz, mono, 16-bit little-endian.

A 20 ms chunk is 640 bytes. Send it as a microphone would, in real
time, for the whole interaction, Omnio's turns included.

The session puts the audio on its outgoing track.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunk` | `bytes` | - |

**Returns**

`None`

***

<a id="realtimeinteractionwebrtcsession-send_user_text"></a>

### send_user_text()

```python
send_user_text(text: str) -> None
```

Send text the user typed. The interaction needs `typing_enabled`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | What the user typed. Omnio takes it as complete input. |

**Returns**

`None`

***

<a id="realtimeinteractionwebrtcsession-send_event"></a>

### send_event()

```python
send_event(content: str, *, source: EventSource, allow_interrupting_user: bool = False) -> None
```

Report what happened. Needs `user_events_enabled` or `system_events_enabled`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `content` | `str` | None clears the name. |
| `source` | `EventSource` | The source term to translate. |
| `allow_interrupting_user` | `bool` | Let Omnio take the event up at once and speak over the user. |

**Returns**

`None`

***

<a id="realtimeinteractionwebrtcsession-send_state"></a>

### send_state()

```python
send_state(name: str, content: str | None) -> None
```

Set what the application is showing now, under a name. None clears it.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `name` | `str` | What this state is, such as "page". Sending the name again replaces it. |
| `content` | `str \| None` | None clears the name. |

**Returns**

`None`

***

<a id="realtimeinteractionwebrtcsession-send_tool_result"></a>

### send_tool_result()

```python
send_tool_result(call_id: str, *, result: str | None = None, error: str | None = None) -> None
```

Answer a tool call, with its result or the error that stopped it.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `call_id` | `str` | Call identifier. |
| `result` | `str \| None` | What the tool returned, as a string. |
| `error` | `str \| None` | Why the tool failed, instead of a result. |

**Returns**

`None`

***

<a id="realtimeinteractionwebrtcsession-stop_agent_output"></a>

### stop_agent_output()

```python
stop_agent_output() -> None
```

Stop the agent speaking now, as an interruption the application saw.

**Returns**

`None`

***

<a id="realtimeinteractionwebrtcsession-stop"></a>

### stop()

```python
stop() -> None
```

End the interaction.

**Returns**

`None`

---

## AsyncRealtimeInteractionWebRTCSession

One interaction, on one WebRTC peer connection.

The audio travels on the tracks of the peer connection and every other
message on the data channel. Soniox handles playback and reports the
position in a `playback_position` message, so the client never sends one:
this session has no `report_position`.

Omnio cannot end the interaction: give it a `hang_up` tool, let the speech play,
answer with `send_tool_result`, then `stop`.
docs: omnio/conversation.mdx#letting-omnio-end-the-conversation

<a id="asyncrealtimeinteractionwebrtcsession-constructor"></a>

### Constructor

```python
AsyncRealtimeInteractionWebRTCSession(*, connection: AsyncWebRTCConnection, connect_timeout_sec: float = DEFAULT_CONNECT_TIMEOUT_SEC)
```

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `connection` | `AsyncWebRTCConnection` | One peer connection, as an interaction session speaks through it. |
| `connect_timeout_sec` | `float` | - |

**Returns**

`None`

<a id="asyncrealtimeinteractionwebrtcsession-properties"></a>

### Properties

| Property | Type | Description |
| ------ | ------ | ------ |
| `ended` | `bool` | The interaction has ended, so nothing more can be sent on it.  True once the server sent `interaction_ended` or `error`, and once the connection died. `last_message` says why. A task that sends audio asks this instead of catching a failed send. |
| `interaction_id` | `str` | The interaction this peer connection carries, from `interaction_ready`. |
| `input_format` | `InputAudioFormat` | The format of the audio to send. The server fixes it for this transport. |
| `input_sample_rate` | `InteractionSampleRate \| None` | 16000 Hz on this transport, as `interaction_ready` states it. |
| `input_num_channels` | `int \| None` | One channel on this transport, as `interaction_ready` states it. |
| `output_format` | `OutputAudioFormat` | The format of Omnio's audio. |
| `output_sample_rate` | `InteractionSampleRate` | 48000 Hz on this transport, as `interaction_ready` states it. |
| `agent_audio` | `MediaStreamTrack` | Omnio's speech, as the track of the peer connection.  The audio does not arrive as messages on this transport: play this track, or publish it to wherever the user listens. It is an aiortc track of 48 kHz frames, and `recv()` waits for the next one. Something must take them for the whole interaction, or they pile up. |
| `last_message` | `InteractionMessage \| None` | The message received last, for the end reason after the loop. |

<a id="asyncrealtimeinteractionwebrtcsession-close"></a>

### close()

```python
close() -> None
```

Drop the peer connection without sending `stop`.

**Returns**

`None`

***

<a id="asyncrealtimeinteractionwebrtcsession-send_audio"></a>

### send_audio()

```python
send_audio(chunk: bytes) -> None
```

Send a chunk of the user's audio, 20 to 100 ms of it.

The transport fixes the format: 16 kHz mono 16-bit little-endian, so a
20 ms chunk is 640 bytes. Send it as a microphone would, in real time.

The session puts the audio on its outgoing track. Send for the whole
interaction, silence and Omnio's turns included.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `chunk` | `bytes` | - |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionwebrtcsession-send_user_text"></a>

### send_user_text()

```python
send_user_text(text: str) -> None
```

Send text the user typed. The interaction needs `typing_enabled`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `text` | `str` | What the user typed. Omnio takes it as complete input. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionwebrtcsession-send_event"></a>

### send_event()

```python
send_event(content: str, *, source: EventSource, allow_interrupting_user: bool = False) -> None
```

Report what happened. Needs `user_events_enabled` or `system_events_enabled`.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `content` | `str` | None clears the name. |
| `source` | `EventSource` | The source term to translate. |
| `allow_interrupting_user` | `bool` | Let Omnio take the event up at once and speak over the user. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionwebrtcsession-send_state"></a>

### send_state()

```python
send_state(name: str, content: str | None) -> None
```

Report what the user sees or has selected now, under a name of your own.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `name` | `str` | What this state is, such as "page". Sending the name again replaces it. |
| `content` | `str \| None` | None clears the name. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionwebrtcsession-send_tool_result"></a>

### send_tool_result()

```python
send_tool_result(call_id: str, *, result: str | None = None, error: str | None = None) -> None
```

Answer a `tool_call` with its outcome. Set exactly one of the two.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `call_id` | `str` | Call identifier. |
| `result` | `str \| None` | What the tool returned, as a string. |
| `error` | `str \| None` | Why the tool failed, instead of a result. |

**Returns**

`None`

***

<a id="asyncrealtimeinteractionwebrtcsession-stop_agent_output"></a>

### stop_agent_output()

```python
stop_agent_output() -> None
```

Stop Omnio's speech without ending the interaction, for a skip button.

**Returns**

`None`

***

<a id="asyncrealtimeinteractionwebrtcsession-stop"></a>

### stop()

```python
stop() -> None
```

End the interaction.

**Returns**

`None`

***

<a id="asyncrealtimeinteractionwebrtcsession-receive_message"></a>

### receive_message()

```python
receive_message() -> InteractionMessage | None
```

Wait for the next message, or None once the interaction has ended.

Raises when the connection closes before `interaction_ended`: the
interaction does not reconnect, and a quiet end would read as a
finished conversation.

**Returns**

`InteractionMessage | None`

***

<a id="asyncrealtimeinteractionwebrtcsession-receive_messages"></a>

### receive_messages()

```python
receive_messages() -> AsyncIterator[InteractionMessage]
```

Yield each message of the data channel, until the interaction ends.

An `ice_restart` is yielded like any other message. Moving the
interaction to a new network path is the caller's to do: aiortc offers
no ICE restart, so the server ends the interaction about ten seconds
after it loses the path, and the way to carry on is to resume it.
docs: omnio/webrtc.mdx#recover-from-a-network-change

**Returns**

`AsyncIterator[InteractionMessage]`

***

<a id="asyncrealtimeinteractionwebrtcsession-handle_messages"></a>

### handle_messages()

```python
handle_messages(handler: Callable[[InteractionMessage], Awaitable[None]]) -> None
```

Call `handler` with each message, until the interaction ends.

**Parameters**

| Parameter | Type | Description |
| ------ | ------ | ------ |
| `handler` | `Callable[[InteractionMessage], Awaitable[None]]` | - |

**Returns**

`None`