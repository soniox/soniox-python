from __future__ import annotations

import os
from collections.abc import Mapping
from functools import cached_property
from types import TracebackType
from typing import TYPE_CHECKING, Any

import httpx
from typing_extensions import deprecated

from soniox.errors import SonioxValidationError

if TYPE_CHECKING:
    from .api.async_auth import AsyncAuthAPI
    from .api.async_concurrency_limits import AsyncConcurrencyLimitsAPI
    from .api.async_files import AsyncFilesAPI
    from .api.async_interactions import AsyncInteractionsAPI
    from .api.async_models import (
        AsyncInteractionModelsAPI,
        AsyncModelsAPI,
        AsyncTtsModelsAPI,
    )
    from .api.async_organization import AsyncOrganizationAPI
    from .api.async_stt import AsyncSttAPI
    from .api.async_tts import AsyncTtsAPI
    from .api.async_usage import AsyncUsageAPI
    from .api.async_usage_logs import AsyncUsageLogsAPI
    from .api.async_voices import AsyncVoicesAPI
    from .api.async_webhooks import AsyncSonioxWebhooksAPI
    from .api.auth import AuthAPI
    from .api.concurrency_limits import ConcurrencyLimitsAPI
    from .api.files import FilesAPI
    from .api.interactions import InteractionsAPI
    from .api.models import InteractionModelsAPI, ModelsAPI, TtsModelsAPI
    from .api.organization import OrganizationAPI
    from .api.stt import SttAPI
    from .api.tts import TtsAPI
    from .api.usage import UsageAPI
    from .api.usage_logs import UsageLogsAPI
    from .api.voices import VoicesAPI
    from .api.webhooks import SonioxWebhooksAPI
    from .realtime import AsyncRealtimeAPI, RealtimeAPI

_DEFAULT_API_BASE_URL = "https://api.soniox.com/v1"
_DEFAULT_WEBSOCKET_BASE_URL = "wss://stt-rt.soniox.com/transcribe-websocket"
_DEFAULT_TTS_API_BASE_URL = "https://tts-rt.soniox.com"
_DEFAULT_TTS_WEBSOCKET_BASE_URL = "wss://tts-rt.soniox.com/tts-websocket"
_DEFAULT_INTERACTIONS_WEBSOCKET_BASE_URL = (
    "wss://interactions-rt.soniox.com/v1/interactions-websocket"
)
_DEFAULT_TIMEOUT_SEC = 30.0


class _BaseSonioxClient:
    """Shared configuration holder for sync and async Soniox clients.

    Each endpoint falls back to an environment variable before the default, so
    a deployment can be selected without touching code: `SONIOX_API_KEY`,
    `SONIOX_API_BASE_URL`, `SONIOX_WS_URL`, `SONIOX_TTS_API_URL`,
    `SONIOX_TTS_WS_URL` and `SONIOX_INTERACTIONS_WS_URL`. An argument always
    wins over the environment.
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        api_base_url: str | None = None,
        websocket_base_url: str | None = None,
        tts_api_base_url: str | None = None,
        tts_websocket_base_url: str | None = None,
        interactions_websocket_base_url: str | None = None,
        timeout_sec: float | None = None,
        webhook_secret: str | None = None,
        webhook_signature_header: str | None = None,
    ) -> None:
        api_key = api_key or os.environ.get("SONIOX_API_KEY")
        if not api_key:
            raise SonioxValidationError("Please provide api_key")
        self.api_key = api_key
        self.api_base_url = api_base_url or os.environ.get(
            "SONIOX_API_BASE_URL", _DEFAULT_API_BASE_URL
        )
        self.websocket_base_url = websocket_base_url or os.environ.get(
            "SONIOX_WS_URL", _DEFAULT_WEBSOCKET_BASE_URL
        )
        self.tts_api_base_url = tts_api_base_url or os.environ.get(
            "SONIOX_TTS_API_URL", _DEFAULT_TTS_API_BASE_URL
        )
        self.tts_websocket_base_url = tts_websocket_base_url or os.environ.get(
            "SONIOX_TTS_WS_URL", _DEFAULT_TTS_WEBSOCKET_BASE_URL
        )
        self.interactions_websocket_base_url = interactions_websocket_base_url or os.environ.get(
            "SONIOX_INTERACTIONS_WS_URL", _DEFAULT_INTERACTIONS_WEBSOCKET_BASE_URL
        )
        self.timeout_sec = timeout_sec if timeout_sec is not None else _DEFAULT_TIMEOUT_SEC
        self.webhook_secret = webhook_secret
        self.webhook_signature_header = webhook_signature_header

    def _default_headers(self) -> Mapping[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
        }


class SonioxClient(_BaseSonioxClient):
    """Synchronous Soniox REST client exposing API namespaces via httpx."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        api_base_url: str | None = None,
        websocket_base_url: str | None = None,
        tts_api_base_url: str | None = None,
        tts_websocket_base_url: str | None = None,
        interactions_websocket_base_url: str | None = None,
        timeout_sec: float | None = None,
        webhook_secret: str | None = None,
        webhook_signature_header: str | None = None,
        **client_kwargs: Any,
    ) -> None:
        super().__init__(
            api_key=api_key,
            api_base_url=api_base_url,
            websocket_base_url=websocket_base_url,
            tts_api_base_url=tts_api_base_url,
            tts_websocket_base_url=tts_websocket_base_url,
            interactions_websocket_base_url=interactions_websocket_base_url,
            timeout_sec=timeout_sec,
            webhook_secret=webhook_secret,
            webhook_signature_header=webhook_signature_header,
        )
        self._http_client = httpx.Client(
            base_url=self.api_base_url,
            headers=self._default_headers(),
            timeout=self.timeout_sec,
            **client_kwargs,
        )

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any | None = None,
        data: Mapping[str, Any] | None = None,
        files: Mapping[str, Any] | None = None,
    ) -> httpx.Response:
        """Perform a request against the configured Soniox REST endpoint."""
        return self._http_client.request(
            method,
            path,
            params=params,
            json=json,
            data=data,
            files=files,
        )

    @cached_property
    def files(self) -> FilesAPI:
        """File upload and management API namespace."""
        from .api.files import FilesAPI

        return FilesAPI(self)

    @cached_property
    def interactions(self) -> InteractionsAPI:
        """Interactions API namespace, where Omnio conversations are created."""
        from .api.interactions import InteractionsAPI

        return InteractionsAPI(self)

    @cached_property
    def stt(self) -> SttAPI:
        """Speech-to-text API namespace."""
        from .api.stt import SttAPI

        return SttAPI(self)

    @cached_property
    def tts(self) -> TtsAPI:
        """Text-to-Speech API namespace."""
        from .api.tts import TtsAPI

        return TtsAPI(self)

    @cached_property
    def stt_models(self) -> ModelsAPI:
        """Speech-to-text model listing API namespace."""
        from .api.models import ModelsAPI

        return ModelsAPI(self)

    @cached_property
    @deprecated("Use client.stt_models instead; this name will be removed.")
    def models(self) -> ModelsAPI:
        """Deprecated: use `stt_models`, which says which models it lists."""
        return self.stt_models

    @cached_property
    def interaction_models(self) -> InteractionModelsAPI:
        """Interaction model listing API namespace."""
        from .api.models import InteractionModelsAPI

        return InteractionModelsAPI(self)

    @cached_property
    def tts_models(self) -> TtsModelsAPI:
        """Text-to-Speech model listing API namespace."""
        from .api.models import TtsModelsAPI

        return TtsModelsAPI(self)

    @cached_property
    def voices(self) -> VoicesAPI:
        """Voice cloning, shared voice listing and voice management API namespace."""
        from .api.voices import VoicesAPI

        return VoicesAPI(self)

    @cached_property
    def usage_logs(self) -> UsageLogsAPI:
        """Per-request usage log API namespace."""
        from .api.usage_logs import UsageLogsAPI

        return UsageLogsAPI(self)

    @cached_property
    def organization(self) -> OrganizationAPI:
        """Organization administration API namespace. Needs an organization API key."""
        from .api.organization import OrganizationAPI

        return OrganizationAPI(self)

    @cached_property
    def usage(self) -> UsageAPI:
        """Usage and cost summary API namespace."""
        from .api.usage import UsageAPI

        return UsageAPI(self)

    @cached_property
    def concurrency_limits(self) -> ConcurrencyLimitsAPI:
        """Concurrency limit API namespace."""
        from .api.concurrency_limits import ConcurrencyLimitsAPI

        return ConcurrencyLimitsAPI(self)

    @cached_property
    def auth(self) -> AuthAPI:
        """Authentication API namespace."""
        from .api.auth import AuthAPI

        return AuthAPI(self)

    @cached_property
    def webhooks(self) -> SonioxWebhooksAPI:
        """Webhook utilities API namespace."""
        from .api.webhooks import SonioxWebhooksAPI

        return SonioxWebhooksAPI(
            webhook_secret=self.webhook_secret,
            webhook_header=self.webhook_signature_header,
        )

    @cached_property
    def realtime(self) -> RealtimeAPI:
        """Realtime websocket API namespace (STT and TTS)."""
        from .realtime import RealtimeAPI

        return RealtimeAPI(self)

    def close(self) -> None:
        """Close the underlying HTTP transport."""
        self._http_client.close()

    def __enter__(self) -> SonioxClient:
        return self

    def __exit__(
        self,
        _exc_type: type[BaseException] | None,
        _exc_value: BaseException | None,
        _traceback: TracebackType | None,
    ) -> None:
        _ = (_exc_type, _exc_value, _traceback)  # To make linter happy.
        self.close()


class AsyncSonioxClient(_BaseSonioxClient):
    """Asynchronous Soniox REST client exposing HTTP and realtime helpers."""

    def __init__(
        self,
        api_key: str | None = None,
        api_base_url: str | None = None,
        websocket_base_url: str | None = None,
        tts_api_base_url: str | None = None,
        tts_websocket_base_url: str | None = None,
        interactions_websocket_base_url: str | None = None,
        timeout_sec: float | None = None,
        webhook_secret: str | None = None,
        webhook_signature_header: str | None = None,
        **client_kwargs: Any,
    ) -> None:
        super().__init__(
            api_key=api_key,
            api_base_url=api_base_url,
            websocket_base_url=websocket_base_url,
            tts_api_base_url=tts_api_base_url,
            tts_websocket_base_url=tts_websocket_base_url,
            interactions_websocket_base_url=interactions_websocket_base_url,
            timeout_sec=timeout_sec,
            webhook_secret=webhook_secret,
            webhook_signature_header=webhook_signature_header,
        )
        self._http_client = httpx.AsyncClient(
            base_url=self.api_base_url,
            headers=self._default_headers(),
            timeout=self.timeout_sec,
            **client_kwargs,
        )

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any | None = None,
        data: Mapping[str, Any] | None = None,
        files: Mapping[str, Any] | None = None,
    ) -> httpx.Response:
        """Perform a request against the configured Soniox REST endpoint."""
        return await self._http_client.request(
            method,
            path,
            params=params,
            json=json,
            data=data,
            files=files,
        )

    @cached_property
    def files(self) -> AsyncFilesAPI:
        """File upload and management API namespace."""
        from .api.async_files import AsyncFilesAPI

        return AsyncFilesAPI(self)

    @cached_property
    def interactions(self) -> AsyncInteractionsAPI:
        """Interactions API namespace, where Omnio conversations are created."""
        from .api.async_interactions import AsyncInteractionsAPI

        return AsyncInteractionsAPI(self)

    @cached_property
    def stt(self) -> AsyncSttAPI:
        """Speech-to-text API namespace."""
        from .api.async_stt import AsyncSttAPI

        return AsyncSttAPI(self)

    @cached_property
    def tts(self) -> AsyncTtsAPI:
        """Text-to-Speech API namespace."""
        from .api.async_tts import AsyncTtsAPI

        return AsyncTtsAPI(self)

    @cached_property
    def stt_models(self) -> AsyncModelsAPI:
        """Speech-to-text model listing API namespace."""
        from .api.async_models import (
            AsyncModelsAPI,
        )

        return AsyncModelsAPI(self)

    @cached_property
    @deprecated("Use client.stt_models instead; this name will be removed.")
    def models(self) -> AsyncModelsAPI:
        """Deprecated: use `stt_models`, which says which models it lists."""
        return self.stt_models

    @cached_property
    def interaction_models(self) -> AsyncInteractionModelsAPI:
        """Interaction model listing API namespace."""
        from .api.async_models import AsyncInteractionModelsAPI

        return AsyncInteractionModelsAPI(self)

    @cached_property
    def tts_models(self) -> AsyncTtsModelsAPI:
        """Text-to-Speech model listing API namespace."""
        from .api.async_models import AsyncTtsModelsAPI

        return AsyncTtsModelsAPI(self)

    @cached_property
    def voices(self) -> AsyncVoicesAPI:
        """Voice cloning, shared voice listing and voice management API namespace."""
        from .api.async_voices import AsyncVoicesAPI

        return AsyncVoicesAPI(self)

    @cached_property
    def usage_logs(self) -> AsyncUsageLogsAPI:
        """Per-request usage log API namespace."""
        from .api.async_usage_logs import AsyncUsageLogsAPI

        return AsyncUsageLogsAPI(self)

    @cached_property
    def organization(self) -> AsyncOrganizationAPI:
        """Organization administration API namespace. Needs an organization API key."""
        from .api.async_organization import AsyncOrganizationAPI

        return AsyncOrganizationAPI(self)

    @cached_property
    def usage(self) -> AsyncUsageAPI:
        """Usage and cost summary API namespace."""
        from .api.async_usage import AsyncUsageAPI

        return AsyncUsageAPI(self)

    @cached_property
    def concurrency_limits(self) -> AsyncConcurrencyLimitsAPI:
        """Concurrency limit API namespace."""
        from .api.async_concurrency_limits import AsyncConcurrencyLimitsAPI

        return AsyncConcurrencyLimitsAPI(self)

    @cached_property
    def auth(self) -> AsyncAuthAPI:
        """Authentication API namespace."""
        from .api.async_auth import AsyncAuthAPI

        return AsyncAuthAPI(self)

    @cached_property
    def webhooks(self) -> AsyncSonioxWebhooksAPI:
        """Webhook utilities API namespace."""
        from .api.async_webhooks import AsyncSonioxWebhooksAPI

        return AsyncSonioxWebhooksAPI(
            webhook_secret=self.webhook_secret,
            webhook_header=self.webhook_signature_header,
        )

    @cached_property
    def realtime(self) -> AsyncRealtimeAPI:
        """Realtime websocket API namespace (STT and TTS)."""
        from .realtime import AsyncRealtimeAPI

        return AsyncRealtimeAPI(self)

    async def aclose(self) -> None:
        """Close any outstanding async HTTP connections."""
        await self._http_client.aclose()

    async def __aenter__(self) -> AsyncSonioxClient:
        return self

    async def __aexit__(
        self,
        _exc_type: type[BaseException] | None,
        _exc_value: BaseException | None,
        _traceback: TracebackType | None,
    ) -> None:
        _ = (_exc_type, _exc_value, _traceback)  # To make linter happy.
        await self.aclose()
