from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from websockets import connect as async_ws_connect
from websockets.exceptions import ConnectionClosed, InvalidStatus
from websockets.sync.client import connect as sync_ws_connect

from ..errors import SonioxError

if TYPE_CHECKING:
    from websockets.asyncio.client import ClientConnection as AsyncClientConnection
    from websockets.sync.client import ClientConnection as SyncClientConnection


class HandshakeRejectedError(SonioxError):
    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code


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
