"""Unit tests for the Interactions REST API, sync and async."""

from __future__ import annotations

import json

import pytest
import respx
from httpx import Response

from soniox.client import AsyncSonioxClient, SonioxClient
from soniox.errors import SonioxConflictError
from soniox.types import InteractionConfig, ResumeInteractionConfig

BASE = "https://api.soniox.com/v1"

_CREATED = {
    "interaction_id": "i-123",
    "model": "omnio-preview",
    "ws_url": "wss://interactions-rt.soniox.com/v1/interactions-websocket?interaction_id=i-123",
    "temp_api_key": "tmp-key",
    "max_duration_ms": 3600000,
    "expires_at": "2026-01-01T00:01:00Z",
}

_SUMMARY = {
    "interaction_id": "i-123",
    "model": "omnio-preview",
    "created_at": "2026-01-01T00:00:00Z",
    "connected_at": None,
    "ended_at": None,
    "duration_ms": None,
    "max_duration_ms": 3600000,
    "status": "in_progress",
    "end_reason": None,
    "end_reason_message": None,
    "client_reference_id": None,
    "resumed_from": None,
}

_NOT_FOUND = {
    "status_code": 404,
    "error_type": "interaction_not_found",
    "message": "Interaction not found.",
    "validation_errors": [],
    "request_id": "r-1",
}

_CONFIG = InteractionConfig(
    model="omnio-preview",
    instructions="Be brief.",
    voice="Adrian",
)


@respx.mock
def test_create_sends_the_config_as_the_body(client: SonioxClient) -> None:
    route = respx.post(f"{BASE}/interactions").mock(return_value=Response(201, json=_CREATED))

    created = client.interactions.create(config=_CONFIG, connect_timeout_ms=30000)

    body = json.loads(route.calls.last.request.content)
    assert body == {
        "model": "omnio-preview",
        "instructions": "Be brief.",
        "voice": "Adrian",
        "connect_timeout_ms": 30000,
    }
    assert created.interaction_id == "i-123"
    assert created.temp_api_key == "tmp-key"


@respx.mock
def test_create_omits_an_unset_connect_timeout(client: SonioxClient) -> None:
    route = respx.post(f"{BASE}/interactions").mock(return_value=Response(201, json=_CREATED))

    client.interactions.create(config=_CONFIG)

    assert "connect_timeout_ms" not in json.loads(route.calls.last.request.content)


@respx.mock
def test_resume_posts_to_the_interaction_it_continues(client: SonioxClient) -> None:
    route = respx.post(f"{BASE}/interactions/i-123/resume").mock(
        return_value=Response(201, json=_CREATED)
    )

    client.interactions.resume(
        "i-123", config=ResumeInteractionConfig(initial_state={"page": "checkout"})
    )

    assert json.loads(route.calls.last.request.content) == {"initial_state": {"page": "checkout"}}


@respx.mock
def test_resume_without_a_config_sends_an_empty_body(client: SonioxClient) -> None:
    route = respx.post(f"{BASE}/interactions/i-123/resume").mock(
        return_value=Response(201, json=_CREATED)
    )

    client.interactions.resume("i-123")

    assert json.loads(route.calls.last.request.content) == {}


@respx.mock
def test_get_returns_the_interaction_with_its_config(client: SonioxClient) -> None:
    stored = dict(_SUMMARY)
    stored["config"] = {"version": 1, "instructions": "Be brief.", "voice": "Adrian"}
    respx.get(f"{BASE}/interactions/i-123").mock(return_value=Response(200, json=stored))

    interaction = client.interactions.get("i-123")

    assert interaction.status == "in_progress"
    assert interaction.config["voice"] == "Adrian"


@respx.mock
def test_get_or_none_returns_none_for_a_missing_interaction(client: SonioxClient) -> None:
    route = respx.get(f"{BASE}/interactions/i-404").mock(
        return_value=Response(404, json=_NOT_FOUND)
    )

    assert client.interactions.get_or_none("i-404") is None
    assert route.called


@respx.mock
def test_list_passes_the_page_size(client: SonioxClient) -> None:
    route = respx.get(f"{BASE}/interactions").mock(
        return_value=Response(200, json={"interactions": [_SUMMARY], "next_page_cursor": None})
    )

    page = client.interactions.list(limit=5)

    assert route.calls.last.request.url.params["limit"] == "5"
    assert page.interactions[0].interaction_id == "i-123"


@respx.mock
def test_list_all_follows_the_cursor(client: SonioxClient) -> None:
    second = dict(_SUMMARY)
    second["interaction_id"] = "i-456"
    route = respx.get(f"{BASE}/interactions").mock(
        side_effect=[
            Response(200, json={"interactions": [_SUMMARY], "next_page_cursor": "next"}),
            Response(200, json={"interactions": [second], "next_page_cursor": None}),
        ]
    )

    ids = [i.interaction_id for i in client.interactions.list_all()]

    assert ids == ["i-123", "i-456"]
    assert "cursor" not in route.calls[0].request.url.params
    assert route.calls[1].request.url.params["cursor"] == "next"


@respx.mock
def test_delete_sends_detach_continuations_only_when_set(client: SonioxClient) -> None:
    route = respx.delete(f"{BASE}/interactions/i-123").mock(return_value=Response(204))

    client.interactions.delete("i-123")
    assert "detach_continuations" not in route.calls[0].request.url.params

    client.interactions.delete("i-123", detach_continuations=True)
    assert route.calls[1].request.url.params["detach_continuations"] == "true"


@respx.mock
def test_delete_all_detaches_continuations_so_a_parent_is_not_held_up(
    client: SonioxClient,
) -> None:
    # A resumed interaction seeds the one that resumed it, and the server
    # refuses to delete the parent while that link stands.
    second = dict(_SUMMARY)
    second["interaction_id"] = "i-456"
    respx.get(f"{BASE}/interactions").mock(
        side_effect=[
            Response(200, json={"interactions": [_SUMMARY], "next_page_cursor": "next"}),
            Response(200, json={"interactions": [second], "next_page_cursor": None}),
        ]
    )
    deleted: list[tuple[str, str | None]] = []

    def record(request: object) -> Response:
        url = request.url  # type: ignore[attr-defined]
        deleted.append((url.path.rsplit("/", 1)[-1], url.params.get("detach_continuations")))
        return Response(204)

    respx.delete(url__regex=rf"{BASE}/interactions/.+").mock(side_effect=record)

    client.interactions.delete_all()

    assert deleted == [("i-123", "true"), ("i-456", "true")]


@respx.mock
async def test_async_delete_all_deletes_every_stored_interaction(
    async_client: AsyncSonioxClient,
) -> None:
    respx.get(f"{BASE}/interactions").mock(
        return_value=Response(200, json={"interactions": [_SUMMARY], "next_page_cursor": None})
    )
    route = respx.delete(f"{BASE}/interactions/i-123").mock(return_value=Response(204))

    await async_client.interactions.delete_all()

    assert route.called


@respx.mock
def test_delete_all_stops_at_an_interaction_the_server_will_not_delete(
    client: SonioxClient,
) -> None:
    # An interaction still in progress cannot be deleted, and 409 is not 404,
    # so the sweep raises rather than passing over it.
    respx.get(f"{BASE}/interactions").mock(
        return_value=Response(200, json={"interactions": [_SUMMARY], "next_page_cursor": None})
    )
    respx.delete(f"{BASE}/interactions/i-123").mock(
        return_value=Response(
            409,
            json={
                "status_code": 409,
                "error_type": "conflict",
                "message": "This interaction is still in progress.",
                "more_info": "",
            },
        )
    )

    with pytest.raises(SonioxConflictError):
        client.interactions.delete_all()


@respx.mock
def test_delete_if_exists_ignores_a_missing_interaction(client: SonioxClient) -> None:
    route = respx.delete(f"{BASE}/interactions/i-404").mock(
        return_value=Response(404, json=_NOT_FOUND)
    )

    assert client.interactions.delete_if_exists("i-404") is None
    assert route.called


@respx.mock
def test_get_transcript_yields_every_item_across_pages(client: SonioxClient) -> None:
    route = respx.get(f"{BASE}/interactions/i-123/transcript").mock(
        side_effect=[
            Response(
                200,
                json={
                    "transcript": [{"type": "user_input", "text": "hello", "typed": False}],
                    "next_page_cursor": "next",
                },
            ),
            Response(
                200,
                json={
                    "transcript": [{"type": "agent_output", "text": "hi"}],
                    "next_page_cursor": None,
                },
            ),
        ]
    )

    items = list(client.interactions.get_transcript("i-123", sort="sequence_asc"))

    assert [i.type for i in items] == ["user_input", "agent_output"]
    assert route.calls[0].request.url.params["sort"] == "sequence_asc"
    assert route.calls[1].request.url.params["cursor"] == "next"


@respx.mock
def test_get_transcript_stops_requesting_when_the_caller_stops(client: SonioxClient) -> None:
    route = respx.get(f"{BASE}/interactions/i-123/transcript").mock(
        return_value=Response(
            200,
            json={
                "transcript": [{"type": "user_input", "text": "hello"}],
                "next_page_cursor": "next",
            },
        )
    )

    first = next(iter(client.interactions.get_transcript("i-123")))

    assert first.text == "hello"
    assert route.call_count == 1


@respx.mock
async def test_async_create_and_transcript(async_client: AsyncSonioxClient) -> None:
    respx.post(f"{BASE}/interactions").mock(return_value=Response(201, json=_CREATED))
    respx.get(f"{BASE}/interactions/i-123/transcript").mock(
        side_effect=[
            Response(
                200,
                json={
                    "transcript": [{"type": "agent_output", "text": "hi"}],
                    "next_page_cursor": "next",
                },
            ),
            Response(
                200,
                json={"transcript": [{"type": "interruption"}], "next_page_cursor": None},
            ),
        ]
    )

    created = await async_client.interactions.create(config=_CONFIG)
    items = [i async for i in async_client.interactions.get_transcript("i-123")]

    assert created.interaction_id == "i-123"
    assert [i.type for i in items] == ["agent_output", "interruption"]


@respx.mock
def test_create_keeps_an_explicit_null_in_the_initial_state(client: SonioxClient) -> None:
    """A name mapped to `None` clears that state, so the null must survive the dump."""
    route = respx.post(f"{BASE}/interactions").mock(return_value=Response(201, json=_CREATED))
    config = InteractionConfig(
        model="omnio-preview",
        instructions="Be brief.",
        voice="Adrian",
        initial_state={"cart": None},
    )

    client.interactions.create(config=config)

    assert json.loads(route.calls.last.request.content)["initial_state"] == {"cart": None}


@respx.mock
async def test_async_resume_get_and_delete(async_client: AsyncSonioxClient) -> None:
    resume = respx.post(f"{BASE}/interactions/i-123/resume").mock(
        return_value=Response(201, json=_CREATED)
    )
    stored = dict(_SUMMARY)
    stored["config"] = {"version": 1, "voice": "Adrian"}
    respx.get(f"{BASE}/interactions/i-123").mock(return_value=Response(200, json=stored))
    respx.get(f"{BASE}/interactions/i-404").mock(return_value=Response(404, json=_NOT_FOUND))
    delete = respx.delete(f"{BASE}/interactions/i-123").mock(return_value=Response(204))

    created = await async_client.interactions.resume("i-123", connect_timeout_ms=5000)
    interaction = await async_client.interactions.get("i-123")
    missing = await async_client.interactions.get_or_none("i-404")
    await async_client.interactions.delete("i-123", detach_continuations=True)

    assert json.loads(resume.calls.last.request.content) == {"connect_timeout_ms": 5000}
    assert created.interaction_id == "i-123"
    assert interaction.config["voice"] == "Adrian"
    assert missing is None
    assert delete.calls.last.request.url.params["detach_continuations"] == "true"


@respx.mock
async def test_async_list_all_follows_the_cursor(async_client: AsyncSonioxClient) -> None:
    second = dict(_SUMMARY)
    second["interaction_id"] = "i-456"
    route = respx.get(f"{BASE}/interactions").mock(
        side_effect=[
            Response(200, json={"interactions": [_SUMMARY], "next_page_cursor": "next"}),
            Response(200, json={"interactions": [second], "next_page_cursor": None}),
        ]
    )

    ids = [i.interaction_id async for i in async_client.interactions.list_all()]

    assert ids == ["i-123", "i-456"]
    assert route.calls[1].request.url.params["cursor"] == "next"


@respx.mock
async def test_async_delete_if_exists_ignores_a_missing_interaction(
    async_client: AsyncSonioxClient,
) -> None:
    route = respx.delete(f"{BASE}/interactions/i-404").mock(
        return_value=Response(404, json=_NOT_FOUND)
    )

    assert await async_client.interactions.delete_if_exists("i-404") is None
    assert route.called


@respx.mock
def test_interaction_models_lists_the_models_with_their_voices(client: SonioxClient) -> None:
    respx.get(f"{BASE}/interaction-models").mock(
        return_value=Response(
            200,
            json={
                "models": [
                    {
                        "id": "omnio-preview",
                        "name": "Omnio Preview",
                        "supports_voice_cloning": False,
                        "languages": [{"code": "en", "name": "English"}],
                        "voices": [
                            {
                                "id": "Adrian",
                                "description": "Warm and clear.",
                                "gender": "male",
                                "age": "middle_aged",
                                "accent": "American",
                                "use_case": ["assistant"],
                                "style": ["warm"],
                            }
                        ],
                    }
                ]
            },
        )
    )

    models = client.interaction_models.list()

    assert models.models[0].id == "omnio-preview"
    assert models.models[0].languages[0].code == "en"
    assert models.models[0].voices[0].id == "Adrian"
