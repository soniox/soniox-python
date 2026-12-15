"""Tests for type validators and input coercion in soniox.types."""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from soniox.errors import SonioxValidationError
from soniox.types import (
    CreateTtsConfig,
    EventMessage,
    IceRestart,
    PlaybackPosition,
    PositionMessage,
    RealtimeSTTConfig,
    RealtimeTTSConfig,
    RealtimeTTSEvent,
    StateMessage,
    StructuredContext,
    StructuredContextGeneralItem,
    StructuredContextTranslationTerm,
    ToolResultMessage,
    UnknownMessage,
    UserTextMessage,
)
from soniox.types.interactions import (
    MAX_STATE_CONTENT_BYTES,
    MAX_TOOL_RESULT_BYTES,
    MAX_USER_TEXT_BYTES,
    validate_interaction_message,
)

# ---------------------------------------------------------------------------
# StructuredContext dict-input coercion
# ---------------------------------------------------------------------------


def test_structured_context_general_accepts_dict() -> None:
    ctx = StructuredContext(general={"domain": "Healthcare", "topic": "Radiology"})
    assert ctx.general == [
        StructuredContextGeneralItem(key="domain", value="Healthcare"),
        StructuredContextGeneralItem(key="topic", value="Radiology"),
    ]


def test_structured_context_translation_terms_accepts_dict() -> None:
    ctx = StructuredContext(translation_terms={"Mr. Smith": "Sr. Smith"})
    assert ctx.translation_terms == [
        StructuredContextTranslationTerm(source="Mr. Smith", target="Sr. Smith"),
    ]


def test_structured_context_general_keeps_typed_list_unchanged() -> None:
    items = [StructuredContextGeneralItem(key="domain", value="Healthcare")]
    ctx = StructuredContext(general=items)
    assert ctx.general == items


# ---------------------------------------------------------------------------
# RealtimeSTTConfig raw-format validation
# ---------------------------------------------------------------------------


def test_raw_format_requires_sample_rate_and_channels() -> None:
    with pytest.raises(ValueError) as exc:
        RealtimeSTTConfig(model="stt-rt-mock", audio_format="pcm_s16le")
    msg = str(exc.value)
    assert "sample_rate" in msg
    assert "num_channels" in msg


def test_raw_format_requires_sample_rate_only() -> None:
    with pytest.raises(ValueError) as exc:
        RealtimeSTTConfig(model="stt-rt-mock", audio_format="pcm_s16le", num_channels=1)
    assert "sample_rate" in str(exc.value)


def test_raw_format_requires_num_channels_only() -> None:
    with pytest.raises(ValueError) as exc:
        RealtimeSTTConfig(model="stt-rt-mock", audio_format="pcm_s16le", sample_rate=16000)
    assert "num_channels" in str(exc.value)


def test_raw_format_with_both_succeeds() -> None:
    cfg = RealtimeSTTConfig(
        model="stt-rt-mock", audio_format="pcm_s16le", sample_rate=16000, num_channels=1
    )
    assert cfg.audio_format == "pcm_s16le"
    assert cfg.sample_rate == 16000
    assert cfg.num_channels == 1


def test_endpoint_latency_adjustment_level_accepts_0_to_3() -> None:
    for level in (0, 3):
        cfg = RealtimeSTTConfig(model="stt-rt-mock", endpoint_latency_adjustment_level=level)
        assert cfg.endpoint_latency_adjustment_level == level


def test_endpoint_latency_adjustment_level_rejects_out_of_range() -> None:
    with pytest.raises(ValueError):
        RealtimeSTTConfig(model="stt-rt-mock", endpoint_latency_adjustment_level=4)


# ---------------------------------------------------------------------------
# TTS speed bounds (0.7-1.3) and timestamps
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("speed", [0.7, 1.0, 1.3])
def test_tts_speed_accepts_in_range(speed: float) -> None:
    assert CreateTtsConfig(speed=speed).speed == speed
    assert (
        RealtimeTTSConfig(
            stream_id="s",
            model="tts-rt-mock",
            language="en",
            voice="Adrian",
            audio_format="wav",
            speed=speed,
        ).speed
        == speed
    )


@pytest.mark.parametrize("speed", [0.6, 1.4])
def test_tts_speed_rejects_out_of_range(speed: float) -> None:
    with pytest.raises(ValueError):
        CreateTtsConfig(speed=speed)


def test_realtime_tts_event_parses_timestamps() -> None:
    raw = json.dumps(
        {
            "stream_id": "s",
            "audio": "AAAA",
            "timestamps": {
                "characters": ["H", "i"],
                "character_start_times_seconds": [0.0, 0.1],
                "character_end_times_seconds": [0.1, 0.25],
            },
        }
    )
    event = RealtimeTTSEvent.validate_event(raw)
    assert event.timestamps is not None
    assert event.timestamps.characters == ["H", "i"]
    assert event.timestamps.character_end_times_seconds == [0.1, 0.25]


def test_realtime_tts_event_without_timestamps_is_none() -> None:
    event = RealtimeTTSEvent.validate_event(json.dumps({"stream_id": "s", "audio": "AAAA"}))
    assert event.timestamps is None


def test_endpoints_come_from_the_environment_when_not_passed(monkeypatch):
    """A deployment can be selected without touching code."""
    from soniox.client import SonioxClient

    monkeypatch.setenv("SONIOX_API_KEY", "env-key")
    monkeypatch.setenv("SONIOX_API_BASE_URL", "https://api.example.com/v1")
    monkeypatch.setenv("SONIOX_WS_URL", "wss://stt.example.com/transcribe-websocket")
    monkeypatch.setenv("SONIOX_TTS_API_URL", "https://tts.example.com")
    monkeypatch.setenv("SONIOX_TTS_WS_URL", "wss://tts.example.com/tts-websocket")
    monkeypatch.setenv("SONIOX_INTERACTIONS_WS_URL", "wss://omnio.example.com/v1/interactions")

    client = SonioxClient()

    assert client.api_key == "env-key"
    assert client.api_base_url == "https://api.example.com/v1"
    assert client.websocket_base_url == "wss://stt.example.com/transcribe-websocket"
    assert client.tts_api_base_url == "https://tts.example.com"
    assert client.tts_websocket_base_url == "wss://tts.example.com/tts-websocket"
    assert client.interactions_websocket_base_url == "wss://omnio.example.com/v1/interactions"


def test_every_endpoint_argument_reaches_the_client(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each endpoint argument must reach the client, whatever the environment says."""
    from soniox.client import AsyncSonioxClient, SonioxClient

    for name in (
        "SONIOX_API_BASE_URL",
        "SONIOX_WS_URL",
        "SONIOX_TTS_API_URL",
        "SONIOX_TTS_WS_URL",
        "SONIOX_INTERACTIONS_WS_URL",
    ):
        monkeypatch.setenv(name, "https://from-the-environment")

    for cls in (SonioxClient, AsyncSonioxClient):
        client = cls(
            api_key="k",
            api_base_url="https://api.example.com/v1",
            websocket_base_url="wss://stt.example.com/transcribe-websocket",
            tts_api_base_url="https://tts.example.com",
            tts_websocket_base_url="wss://tts.example.com/tts-websocket",
            interactions_websocket_base_url="wss://omnio.example.com/v1/interactions",
        )

        assert client.api_base_url == "https://api.example.com/v1"
        assert client.websocket_base_url == "wss://stt.example.com/transcribe-websocket"
        assert client.tts_api_base_url == "https://tts.example.com"
        assert client.tts_websocket_base_url == "wss://tts.example.com/tts-websocket"
        assert client.interactions_websocket_base_url == "wss://omnio.example.com/v1/interactions"


def test_endpoint_arguments_win_over_the_environment(monkeypatch):
    from soniox.client import SonioxClient

    monkeypatch.setenv("SONIOX_API_BASE_URL", "https://env.example.com/v1")

    client = SonioxClient(api_key="k", api_base_url="https://arg.example.com/v1")

    assert client.api_base_url == "https://arg.example.com/v1"


def test_a_tts_stream_carries_the_callers_reference_id() -> None:
    """
    The server records it against the stream in the usage logs, and refuses a
    field it does not know - probed live, where an unknown field answered 400
    `invalid_request` and this one generated audio.
    docs: api-reference/tts/websocket-api.mdx#parameters
    """
    config = RealtimeTTSConfig(
        stream_id="s1",
        model="tts-rt-v2",
        language="en",
        voice="Adrian",
        audio_format="mp3",
        client_reference_id="user-42",
    )

    assert config.model_dump(exclude_none=True)["client_reference_id"] == "user-42"
    assert "client_reference_id" not in RealtimeTTSConfig(
        stream_id="s1", model="tts-rt-v2", language="en", voice="Adrian", audio_format="mp3"
    ).model_dump(exclude_none=True)


def test_a_tts_reference_id_is_bounded_like_the_stt_one() -> None:
    with pytest.raises(ValidationError):
        RealtimeTTSConfig(
            stream_id="s1",
            model="tts-rt-v2",
            language="en",
            voice="Adrian",
            audio_format="mp3",
            client_reference_id="x" * 257,
        )


# The messages a client sends, and the rules the server states for them.
def test_each_frame_dumps_to_what_the_wire_carries() -> None:
    assert UserTextMessage(text="hello").model_dump() == {
        "type": "user_text",
        "text": "hello",
    }
    assert EventMessage(content="tapped Thu 3:30", source="user").model_dump() == {
        "type": "event",
        "content": "tapped Thu 3:30",
        "source": "user",
        "allow_interrupting_user": False,
    }
    assert PositionMessage(output_index=2, played_s=1.5, done=True).model_dump() == {
        "type": "position",
        "output_index": 2,
        "played_s": 1.5,
        "done": True,
    }


def test_a_state_name_clears_with_null_content() -> None:
    # None is the clear, so it stays on the wire.
    assert StateMessage(name="page", content=None).model_dump() == {
        "type": "state",
        "name": "page",
        "content": None,
    }


@pytest.mark.parametrize("name", ["", "a b", "page!", "x" * 65])
def test_a_state_name_the_server_would_refuse_fails_here(name: str) -> None:
    with pytest.raises(SonioxValidationError, match="state name"):
        StateMessage(name=name, content="x")


@pytest.mark.parametrize("name", ["page", "cart.items", "a_b-c", "x" * 64])
def test_the_names_the_server_takes_pass(name: str) -> None:
    assert StateMessage(name=name, content="x").name == name


def test_a_tool_result_carries_one_outcome() -> None:
    assert ToolResultMessage(call_id="c-1", result="sunny").model_dump(exclude_none=True) == {
        "type": "tool_result",
        "call_id": "c-1",
        "result": "sunny",
    }
    assert ToolResultMessage(call_id="c-1", error="no network").model_dump(exclude_none=True) == {
        "type": "tool_result",
        "call_id": "c-1",
        "error": "no network",
    }

    with pytest.raises(SonioxValidationError, match="either result or error, not both"):
        ToolResultMessage(call_id="c-1", result="a", error="b")
    # Neither one is the other mistake, and it used to read "not both".
    with pytest.raises(SonioxValidationError, match="Provide a result or an error"):
        ToolResultMessage(call_id="c-1")


def test_an_events_content_carries_the_same_cap_as_user_text() -> None:
    # docs: omnio/limits-and-quotas#max-user-text-length covers both.
    assert EventMessage(content="a" * MAX_USER_TEXT_BYTES, source="user")

    with pytest.raises(SonioxValidationError, match="4000 bytes"):
        EventMessage(content="a" * (MAX_USER_TEXT_BYTES + 1), source="user")


def test_state_content_is_capped_and_never_blank() -> None:
    assert StateMessage(name="page", content="a" * MAX_STATE_CONTENT_BYTES)
    assert StateMessage(name="page", content=None)  # None clears the name

    with pytest.raises(SonioxValidationError, match="4000 bytes"):
        StateMessage(name="page", content="a" * (MAX_STATE_CONTENT_BYTES + 1))
    with pytest.raises(SonioxValidationError, match="must not be blank"):
        StateMessage(name="page", content="   ")


def test_user_text_over_the_servers_cap_fails_here() -> None:
    assert UserTextMessage(text="a" * MAX_USER_TEXT_BYTES)

    with pytest.raises(SonioxValidationError, match="4000 bytes"):
        UserTextMessage(text="a" * (MAX_USER_TEXT_BYTES + 1))
    with pytest.raises(SonioxValidationError, match="4000 bytes"):
        # The cap counts UTF-8 bytes, not characters: the server refuses 2,100
        # of these, which is 4,200 bytes.
        UserTextMessage(text="ž" * 2100)


def test_a_tool_result_over_the_servers_cap_fails_here() -> None:
    assert ToolResultMessage(call_id="c-1", result="a" * MAX_TOOL_RESULT_BYTES)

    with pytest.raises(SonioxValidationError, match="65536 bytes"):
        ToolResultMessage(call_id="c-1", result="a" * (MAX_TOOL_RESULT_BYTES + 1))
    with pytest.raises(SonioxValidationError, match="65536 bytes"):
        # The cap counts UTF-8 bytes, not characters.
        ToolResultMessage(call_id="c-1", result="€" * (MAX_TOOL_RESULT_BYTES // 2))


@pytest.mark.parametrize(("output_index", "played_s"), [(-1, 0.0), (0, -0.5)])
def test_a_position_is_not_negative(output_index: int, played_s: float) -> None:
    with pytest.raises(SonioxValidationError, match="not negative"):
        PositionMessage(output_index=output_index, played_s=played_s)


def test_the_webrtc_messages_arrive_as_their_own_types() -> None:
    # The only playback signal the WebRTC transport gives, and the only way it
    # asks for an ICE restart.
    position = validate_interaction_message(
        '{"type":"playback_position","output_index":4,"played_s":1.75,"done":false}'
    )
    assert isinstance(position, PlaybackPosition)
    assert (position.output_index, position.played_s, position.done) == (4, 1.75, False)

    restart = validate_interaction_message('{"type":"ice_restart","reason":"turn_draining"}')
    assert isinstance(restart, IceRestart)
    assert restart.reason == "turn_draining"


def test_a_known_message_missing_a_field_raises_rather_than_degrading() -> None:
    # A changed field must not turn a message the caller acts on into one it skips.
    for raw in (
        '{"type":"playback_position"}',
        '{"type":"interaction_ended"}',
        '{"type":"error","error_code":1}',
    ):
        with pytest.raises(ValidationError):
            validate_interaction_message(raw)


def test_a_message_type_this_release_does_not_know_arrives_whole() -> None:
    message = validate_interaction_message('{"type":"agent_thinking","depth":3}')

    assert isinstance(message, UnknownMessage)
    assert message.type == "agent_thinking"
    assert message.model_extra == {"depth": 3}
