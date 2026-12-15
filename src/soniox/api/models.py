from __future__ import annotations

from typing import TYPE_CHECKING

from ..types import GetInteractionModelsResponse, GetModelsResponse, GetTtsModelsResponse
from ._utils import parse_response

if TYPE_CHECKING:
    from ..client import SonioxClient


class ModelsAPI:
    def __init__(self, client: SonioxClient) -> None:
        self._client = client

    def list(self) -> GetModelsResponse:
        """
        List available speech-to-text models.

        Performs a GET request to `/models`.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        response = self._client.request("GET", "/models")
        return parse_response(response, GetModelsResponse)


class TtsModelsAPI:
    def __init__(self, client: SonioxClient) -> None:
        self._client = client

    def list(self) -> GetTtsModelsResponse:
        """
        List available Text-to-Speech models.

        Performs a GET request to `/tts-models`.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        response = self._client.request("GET", "/tts-models")
        return parse_response(response, GetTtsModelsResponse)


class InteractionModelsAPI:
    def __init__(self, client: SonioxClient) -> None:
        self._client = client

    def list(self) -> GetInteractionModelsResponse:
        """
        List available interaction models, with the voices and languages of each.

        Performs a GET request to `/interaction-models`.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        response = self._client.request("GET", "/interaction-models")
        return parse_response(response, GetInteractionModelsResponse)
