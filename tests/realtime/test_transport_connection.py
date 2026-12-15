"""
The connection object a session speaks through, over the scripted mock socket.

The session's own tests cover what it sends; these cover what the connection
promises on its own: an empty frame means closed, a closed connection refuses
to send, and closing twice is allowed.
"""

from __future__ import annotations

from unittest.mock import patch

import pytest

from soniox.errors import SonioxRealtimeError
from soniox.realtime._transport import AsyncWebSocketConnection, WebSocketConnection

from .mock_ws import AsyncMockWebSocket, MockWebSocket


def test_a_connection_carries_json_and_audio_and_reads_frames() -> None:
    ws = MockWebSocket()
    ws.push_recv({"type": "interaction_ready"})
    ws.close_after_recv()
    connection = WebSocketConnection("wss://x/y", "key")

    with patch("soniox.realtime._transport.websocket.sync_connect", return_value=ws) as dial:
        connection.open(3.0)

    assert dial.call_args.args == ("wss://x/y", "key", 3.0)
    assert connection.is_open
    connection.send_json({"type": "stop"})
    connection.send_audio(b"\x00\x01")
    assert connection.recv(None) is not None  # the ready frame
    assert connection.recv(None) is None  # and then the connection is closed
    assert ws.sent_messages == [{"type": "stop"}, b"\x00\x01"]


def test_a_connection_that_was_never_opened_sends_nothing() -> None:
    connection = WebSocketConnection("wss://x/y", "key")

    assert not connection.is_open
    with pytest.raises(SonioxRealtimeError, match="not open"):
        connection.send_json({"type": "stop"})
    with pytest.raises(SonioxRealtimeError, match="not open"):
        connection.recv(None)


def test_closing_a_connection_twice_is_allowed() -> None:
    ws = MockWebSocket()
    connection = WebSocketConnection("wss://x/y", "key")
    with patch("soniox.realtime._transport.websocket.sync_connect", return_value=ws):
        connection.open(3.0)

    connection.close()
    connection.close()

    assert ws.closed
    assert not connection.is_open


async def test_the_async_connection_promises_the_same() -> None:
    ws = AsyncMockWebSocket()
    ws.push_recv({"type": "interaction_ready"})
    ws.close_after_recv()
    connection = AsyncWebSocketConnection("wss://x/y", "key")

    with patch("soniox.realtime._transport.websocket.async_connect", return_value=ws):
        await connection.open(3.0)

    await connection.send_json({"type": "stop"})
    await connection.send_audio(b"\x00\x01")
    assert await connection.recv(None) is not None
    assert await connection.recv(None) is None
    await connection.close()
    await connection.close()
    assert not connection.is_open


async def test_an_unopened_async_connection_sends_nothing() -> None:
    connection = AsyncWebSocketConnection("wss://x/y", "key")

    with pytest.raises(SonioxRealtimeError, match="not open"):
        await connection.send_audio(b"\x00")
