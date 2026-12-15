from __future__ import annotations

import asyncio
import json
from typing import TYPE_CHECKING

from websockets import connect as async_ws_connect
from websockets.exceptions import ConnectionClosed, InvalidStatus
from websockets.sync.client import connect as sync_ws_connect

from ...errors import SonioxHandshakeRejectedError, SonioxRealtimeError

if TYPE_CHECKING:
    from websockets.asyncio.client import ClientConnection as AsyncClientConnection
    from websockets.sync.client import ClientConnection as SyncClientConnection


HandshakeRejectedError = SonioxHandshakeRejectedError
"""The public class, under the name this module's callers already use."""


def auth_headers(api_key: str) -> dict[str, str]:
    """
    The key goes on the handshake. The start request still takes an `api_key`
    field, but that field is deprecated: from 15 January 2027 the server
    refuses a connection that sends the key only there.
    docs: api-reference/stt/websocket-api.mdx#authentication
    """
    return {"Authorization": f"Bearer {api_key}"}


def as_bytes(message: str | bytes) -> bytes:
    """websockets hands back a text frame as `str`, a binary frame as `bytes`."""
    return message.encode("utf-8") if isinstance(message, str) else message


def sync_connect(url: str, api_key: str, timeout_sec: float) -> SyncClientConnection:
    try:
        return sync_ws_connect(
            url,
            open_timeout=timeout_sec,
            additional_headers=auth_headers(api_key),
        )
    except InvalidStatus as exc:
        if exc.response.status_code < 500:
            # The server refused this request; a 5xx is the server failing,
            # and reaches the caller as the library raised it.
            raise HandshakeRejectedError(exc.response.status_code, str(exc)) from exc
        raise


async def async_connect(url: str, api_key: str, timeout_sec: float) -> AsyncClientConnection:
    try:
        return await async_ws_connect(
            url,
            open_timeout=timeout_sec,
            additional_headers=auth_headers(api_key),
        )
    except InvalidStatus as exc:
        if exc.response.status_code < 500:
            # The server refused this request; a 5xx is the server failing,
            # and reaches the caller as the library raised it.
            raise HandshakeRejectedError(exc.response.status_code, str(exc)) from exc
        raise


def sync_recv(ws: SyncClientConnection, timeout_sec: float | None = None) -> bytes:
    """Empty bytes mean the connection is closed, the signal `recv_bytes` passes on."""
    try:
        return as_bytes(ws.recv(timeout=timeout_sec))
    except ConnectionClosed:
        return b""


async def async_recv(ws: AsyncClientConnection, timeout_sec: float | None = None) -> bytes:
    """
    Empty bytes mean the connection is closed, the signal `recv_bytes` passes
    on. `wait_for` bounds the read because the asyncio `recv` takes no timeout
    argument; the sync one does.
    """
    try:
        return as_bytes(await asyncio.wait_for(ws.recv(), timeout_sec))
    except ConnectionClosed:
        return b""


class WebSocketConnection:
    """
    One WebSocket, as a session speaks through it.

    The session hands over JSON messages and audio and takes frames back; the
    socket, the library and the end of the connection stay here. A session
    opens and closes it, and nothing else does: no reopening of its own.
    """

    def __init__(self, url: str, api_key: str) -> None:
        self._url = url
        self._api_key = api_key
        self._ws: SyncClientConnection | None = None

    @property
    def url(self) -> str:
        """Where this connection dials. Names the host in a failure to open."""
        return self._url

    @property
    def is_open(self) -> bool:
        """The connection has been opened and not closed."""
        return self._ws is not None

    def open(self, timeout_sec: float) -> None:
        """Connect and complete the handshake, or raise as `sync_connect` does."""
        self._ws = sync_connect(self._url, self._api_key, timeout_sec)

    def send_json(self, message: dict[str, object]) -> None:
        self._opened().send(json.dumps(message))

    def send_audio(self, chunk: bytes) -> None:
        """Send audio, which this transport carries as one binary frame."""
        self._opened().send(chunk)

    def recv(self, timeout_sec: float | None) -> bytes | None:
        """The next frame, and None once the connection is closed."""
        return sync_recv(self._opened(), timeout_sec) or None

    def close(self) -> None:
        """Close the socket, as often as the caller likes."""
        ws, self._ws = self._ws, None
        if ws is None:
            return
        try:
            ws.close()
        except Exception:
            pass

    def _opened(self) -> SyncClientConnection:
        if self._ws is None:
            raise SonioxRealtimeError("The connection is not open")
        return self._ws


class AsyncWebSocketConnection:
    """One WebSocket, as an async session speaks through it. The sync twin's twin."""

    def __init__(self, url: str, api_key: str) -> None:
        self._url = url
        self._api_key = api_key
        self._ws: AsyncClientConnection | None = None

    @property
    def url(self) -> str:
        """Where this connection dials. Names the host in a failure to open."""
        return self._url

    @property
    def is_open(self) -> bool:
        """The connection has been opened and not closed."""
        return self._ws is not None

    async def open(self, timeout_sec: float) -> None:
        """Connect and complete the handshake, or raise as `async_connect` does."""
        self._ws = await async_connect(self._url, self._api_key, timeout_sec)

    async def send_json(self, message: dict[str, object]) -> None:
        await self._opened().send(json.dumps(message))

    async def send_audio(self, chunk: bytes) -> None:
        """Send audio, which this transport carries as one binary frame."""
        await self._opened().send(chunk)

    async def recv(self, timeout_sec: float | None) -> bytes | None:
        """The next frame, and None once the connection is closed."""
        return await async_recv(self._opened(), timeout_sec) or None

    async def close(self) -> None:
        """Close the socket, as often as the caller likes."""
        ws, self._ws = self._ws, None
        if ws is None:
            return
        try:
            await ws.close()
        except Exception:
            pass

    def _opened(self) -> AsyncClientConnection:
        if self._ws is None:
            raise SonioxRealtimeError("The connection is not open")
        return self._ws
