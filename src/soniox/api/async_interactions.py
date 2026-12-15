from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING

from ..errors import SonioxNotFoundError
from ..types.interactions import (
    CreateInteractionResponse,
    DeleteInteractionPayload,
    GetInteractionsPayload,
    GetInteractionTranscriptPayload,
    GetInteractionTranscriptResponse,
    InteractionConfig,
    InteractionResponse,
    InteractionSummary,
    InteractionTranscriptSort,
    ListInteractionsResponse,
    ResumeInteractionConfig,
    TranscriptItem,
)
from ._utils import (
    build_interaction_payload,
    build_resume_payload,
    ensure_success,
    parse_async_response,
)

if TYPE_CHECKING:
    from ..client import AsyncSonioxClient


class AsyncInteractionsAPI:
    def __init__(self, client: AsyncSonioxClient) -> None:
        self._client = client

    async def create(
        self,
        *,
        config: InteractionConfig,
        connect_timeout_ms: int | None = None,
    ) -> CreateInteractionResponse:
        """
        Create an interaction for a client to connect to.

        Performs a POST request to `/interactions`.

        The interaction waits for one connection, which must arrive within
        `connect_timeout_ms`, 60 seconds by default and an hour at most.
        Nobody connecting leaves the interaction rejected, unbilled and not
        resumable.

        Args:
            config:
                What the interaction is: the model, the instructions, the
                voice, the tools, the audio formats.
            connect_timeout_ms:
                How long the temporary key admits a connection.

        Returns:
            The id of the interaction, and the URL and key a client connects with.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        payload = build_interaction_payload(config=config, connect_timeout_ms=connect_timeout_ms)
        response = await self._client.request(
            "POST", "/interactions", json=payload.model_dump(exclude_none=True)
        )
        return await parse_async_response(response, CreateInteractionResponse)

    async def resume(
        self,
        interaction_id: str,
        *,
        config: ResumeInteractionConfig | None = None,
        connect_timeout_ms: int | None = None,
    ) -> CreateInteractionResponse:
        """
        Continue an ended interaction in a new one.

        Performs a POST request to `/interactions/{interaction_id}/resume`.

        Omnio reads the earlier conversation and carries on. The new
        interaction inherits the model, instructions, voice, tools, languages
        and audio formats of the one it resumes.

        Args:
            interaction_id:
                The ended interaction to continue. Soniox resumes only an
                interaction that ended and that a client connected to.
            config:
                The fields that describe the new connection, such as the
                opening and the state of the application now.
            connect_timeout_ms:
                How long the temporary key admits a connection.

        Returns:
            A new interaction that continues the one named.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        payload = build_resume_payload(config=config, connect_timeout_ms=connect_timeout_ms)
        response = await self._client.request(
            "POST",
            f"/interactions/{interaction_id}/resume",
            json=payload.model_dump(exclude_none=True),
        )
        return await parse_async_response(response, CreateInteractionResponse)

    async def get(self, interaction_id: str) -> InteractionResponse:
        """
        Read a stored interaction, with the configuration it ran with.

        Performs a GET request to `/interactions/{interaction_id}`.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        response = await self._client.request("GET", f"/interactions/{interaction_id}")
        return await parse_async_response(response, InteractionResponse)

    async def get_or_none(self, interaction_id: str) -> InteractionResponse | None:
        """
        Read a stored interaction, or None when it does not exist.

        Performs a GET request to `/interactions/{interaction_id}`.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        try:
            return await self.get(interaction_id)
        except SonioxNotFoundError:
            return None

    async def list(self, limit: int = 100, cursor: str | None = None) -> ListInteractionsResponse:
        """
        List stored interactions, one page at a time.

        Performs a GET request to `/interactions`.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        payload = GetInteractionsPayload(limit=limit, cursor=cursor)
        params = payload.model_dump(exclude_none=True)
        response = await self._client.request("GET", "/interactions", params=params)
        return await parse_async_response(response, ListInteractionsResponse)

    async def list_all(self, limit: int = 100) -> AsyncGenerator[InteractionSummary, None]:
        """
        Yield every stored interaction, following the pages.

        Performs a GET request to `/interactions`.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        cursor = None
        while True:
            response = await self.list(limit=limit, cursor=cursor)

            for interaction in response.interactions:
                yield interaction

            cursor = response.next_page_cursor
            if not cursor:
                break

    async def delete(
        self, interaction_id: str, *, detach_continuations: bool | None = None
    ) -> None:
        """
        Delete a stored interaction, with its transcript.

        Performs a DELETE request to `/interactions/{interaction_id}`.

        Args:
            interaction_id:
                The interaction to delete.
            detach_continuations:
                Keep the interactions that continue this one, with their
                `resumed_from` cleared.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        payload = DeleteInteractionPayload(detach_continuations=detach_continuations)
        params = payload.model_dump(exclude_none=True)
        response = await self._client.request(
            "DELETE", f"/interactions/{interaction_id}", params=params
        )
        ensure_success(response)

    async def delete_if_exists(
        self,
        interaction_id: str,
        *,
        detach_continuations: bool | None = None,
    ) -> None:
        """
        Delete a stored interaction, and do nothing when it does not exist.

        Performs a DELETE request to `/interactions/{interaction_id}`.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        try:
            await self.delete(interaction_id, detach_continuations=detach_continuations)
        except SonioxNotFoundError:
            return

    async def delete_all(self, limit: int = 100) -> None:
        """
        Delete every stored interaction, with their transcripts.

        Follows the pages and deletes each one, continuations detached, so a
        resumed interaction does not hold up the one it resumed. Stops and
        raises on the first deletion the server refuses: an interaction still
        in progress cannot be deleted, and this stops there.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        async for interaction in self.list_all(limit=limit):
            await self.delete_if_exists(interaction.interaction_id, detach_continuations=True)

    async def get_transcript(
        self,
        interaction_id: str,
        *,
        limit: int = 100,
        sort: InteractionTranscriptSort | None = None,
    ) -> AsyncGenerator[TranscriptItem, None]:
        """
        Yield every item of an interaction's transcript.

        Performs a GET request to `/interactions/{interaction_id}/transcript`
        for each page, and stops where the caller stops reading.

        The items are that interaction's own. For the whole conversation,
        follow `resumed_from` back through the chain and read each transcript.

        Args:
            interaction_id:
                The interaction whose transcript to read.
            limit:
                How many items the server returns per request.
            sort:
                The order of the items, oldest or newest first.

        Raises:
            SonioxAPIError: When the API returns an error.
        """
        cursor = None
        while True:
            payload = GetInteractionTranscriptPayload(limit=limit, cursor=cursor, sort=sort)
            params = payload.model_dump(exclude_none=True)
            response = await self._client.request(
                "GET", f"/interactions/{interaction_id}/transcript", params=params
            )
            page = await parse_async_response(response, GetInteractionTranscriptResponse)

            for item in page.transcript:
                yield item

            cursor = page.next_page_cursor
            if not cursor:
                break
