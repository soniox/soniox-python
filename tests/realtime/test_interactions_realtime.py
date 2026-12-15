"""
Realtime Interactions tests, sync and async, against a scripted mock WebSocket.

Covers the wire contract of the first message, the position-report ledger,
what raises and what arrives as a message, and the end of an interaction.
"""

from __future__ import annotations

import asyncio
import base64
import sys
import time
import warnings
from unittest.mock import patch

import pytest
from websockets.exceptions import ConnectionClosed

from soniox.client import AsyncSonioxClient, SonioxClient
from soniox.errors import (
    SonioxHandshakeRejectedError,
    SonioxRealtimeError,
    SonioxValidationError,
)
from soniox.realtime._constants import (
    MAX_AUDIO_MESSAGE_BYTES,
    SIMULATED_POSITION_INTERVAL_SEC,
)
from soniox.types.interactions import (
    InteractionConfig,
    InteractionEnded,
    ResumeInteractionConfig,
)

from .mock_ws import AsyncMockWebSocket, MockWebSocket

_READY = {
    "type": "interaction_ready",
    "interaction_id": "i-1",
    "input_format": "pcm_s16le",
    "input_sample_rate": 16000,
    "input_num_channels": 1,
    "output_sample_rate": 24000,
    "output_format": "pcm_s16le",
}

_ENDED = {"type": "interaction_ended", "reason": "client_stop", "message": None}


def _config() -> InteractionConfig:
    # The flags the tests below send under: the server drops user text and
    # events without them, and the session refuses to send what it would drop.
    return InteractionConfig(
        model="omnio-preview",
        instructions="Be brief.",
        voice="Adrian",
        typing_enabled=True,
        user_events_enabled=True,
        system_events_enabled=True,
    )


def _tool_call(call_id: str, name: str = "find_slots") -> dict:
    return {"type": "tool_call", "call_id": call_id, "name": name, "arguments": "{}"}


def _started(output_index: int) -> dict:
    return {"type": "agent_output_start", "output_index": output_index}


def _patch_sync(ws: MockWebSocket):
    return patch("soniox.realtime._transport.websocket.sync_connect", return_value=ws)


def _patch_async(ws: AsyncMockWebSocket):
    return patch("soniox.realtime._transport.websocket.async_connect", return_value=ws)


def _ready_then(ws: MockWebSocket | AsyncMockWebSocket, *messages: dict) -> None:
    ws.push_recv(_READY)
    for message in messages:
        ws.push_recv(message)
    ws.push_recv(_ENDED)
    ws.close_after_recv()


def test_connect_sends_create_first(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws)

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        assert session.interaction_id == "i-1"
        assert session.input_format == "pcm_s16le"
        assert session.output_sample_rate == 24000
        assert session.config is not None

    first = ws.sent_messages[0]
    assert first["type"] == "create"
    assert first["model"] == "omnio-preview"
    assert first["voice"] == "Adrian"


def test_resume_names_the_interaction_it_continues(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws)

    with (
        _patch_sync(ws),
        client.realtime.interactions.resume(
            "i-0", config=ResumeInteractionConfig(timezone="Europe/Ljubljana")
        ) as session,
    ):
        # A resumed session carries the new interaction, and no config of its own.
        assert session.interaction_id == "i-1"
        assert session.config is None

    first = ws.sent_messages[0]
    assert first == {"type": "resume", "interaction_id": "i-0", "timezone": "Europe/Ljubljana"}


def test_join_sends_no_first_message(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws)

    with (
        _patch_sync(ws),
        client.realtime.interactions.join(ws_url="wss://x/y", temp_api_key="tmp") as session,
    ):
        assert session.interaction_id == "i-1"

    assert ws.sent_messages == [{"type": "stop"}]


def test_an_audio_chunk_over_the_servers_cap_is_refused_here(client: SonioxClient) -> None:
    # Over the cap the server ends the interaction, so sending it is worse
    # than failing: only a resume carries the conversation on.
    ws = MockWebSocket()
    _ready_then(ws)

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        session.send_audio(b"\x00" * MAX_AUDIO_MESSAGE_BYTES)

        with pytest.raises(SonioxValidationError, match="65536 bytes"):
            session.send_audio(b"\x00" * (MAX_AUDIO_MESSAGE_BYTES + 1))

    assert ws.sent_messages[1] == b"\x00" * MAX_AUDIO_MESSAGE_BYTES
    assert len(ws.sent_messages) == 3  # the create, the chunk, the stop


async def test_an_async_audio_chunk_over_the_servers_cap_is_refused_here(
    async_client: AsyncSonioxClient,
) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws)

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(config=_config()) as session:
            with pytest.raises(SonioxValidationError, match="65536 bytes"):
                await session.send_audio(b"\x00" * (MAX_AUDIO_MESSAGE_BYTES + 1))


def test_the_sends_carry_the_wire_shapes(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws, _tool_call("c-1"))

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        _ = session.receive_message()  # the call the result below answers
        session.send_audio(b"\x00\x01")
        session.send_user_text("hello")
        session.send_event("tapped Thu 3:30", source="user")
        session.send_state("page", None)
        session.send_tool_result("c-1", result="sunny")
        session.stop_agent_output()

    sent = ws.sent_messages[1:]  # the create went first
    assert sent[0] == b"\x00\x01"
    assert sent[1] == {"type": "user_text", "text": "hello"}
    assert sent[2] == {
        "type": "event",
        "content": "tapped Thu 3:30",
        "source": "user",
        "allow_interrupting_user": False,
    }
    assert sent[3] == {"type": "state", "name": "page", "content": None}
    assert sent[4] == {"type": "tool_result", "call_id": "c-1", "result": "sunny"}
    assert sent[5] == {"type": "stop_agent_output"}


def test_a_tool_result_carries_either_an_output_or_an_error(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws, _tool_call("c-1"))

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        _ = session.receive_message()
        session.send_tool_result("c-1", error="the booking service timed out")
        with pytest.raises(SonioxValidationError):
            session.send_tool_result("c-2", result="a", error="b")
        with pytest.raises(SonioxValidationError):
            session.send_tool_result("c-3")

    assert ws.sent_messages[1] == {
        "type": "tool_result",
        "call_id": "c-1",
        "error": "the booking service timed out",
    }


def test_a_server_error_raises(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(
        {
            "type": "error",
            "error_type": "limit_exceeded",
            "error_code": 429,
            "error_message": "Too many interactions.",
            "more_info": "https://soniox.com/docs/omnio/limits-and-quotas",
        }
    )
    ws.close_after_recv()

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        with pytest.raises(SonioxRealtimeError, match="Too many interactions"):
            for _message in session.receive_messages():
                pass


def test_a_rejection_is_a_message_and_the_interaction_goes_on(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(
        ws,
        {
            "type": "state_rejected",
            "name": "page",
            "reason": "too_many_names",
            "message": "Too many names.",
        },
        {"type": "user_input", "text": "hello", "typed": False},
    )

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        types = [m.type for m in session.receive_messages()]

    assert types == ["state_rejected", "user_input", "interaction_ended"]
    assert session.last_message is not None
    assert session.last_message.type == "interaction_ended"


def test_a_connection_that_dies_mid_interaction_raises(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.close_after_recv()

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        # No `interaction_ended`, so the connection died: silence here would
        # read as a clean finish. An interaction does not reconnect.
        with pytest.raises(SonioxRealtimeError, match="closed before the interaction ended"):
            list(session.receive_messages())
        assert session.receive_message() is None  # and it does not raise twice


def test_an_interaction_that_ended_closes_quietly(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(_ENDED)
    ws.close_after_recv()

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        types = [message.type for message in session.receive_messages()]

    assert types == ["interaction_ended"]


def test_a_first_message_that_is_not_ready_fails_the_connection(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv({"type": "user_input", "text": "too early", "typed": False})
    ws.close_after_recv()

    with _patch_sync(ws):
        with pytest.raises(SonioxRealtimeError, match="did not start"):
            with client.realtime.interactions.connect(config=_config()):
                pass


def test_sending_before_the_connection_opens_fails(client: SonioxClient) -> None:
    session = client.realtime.interactions.connect(config=_config())

    with pytest.raises(SonioxRealtimeError, match="not connected"):
        session.send_audio(b"\x00")
    with pytest.raises(SonioxRealtimeError, match="not connected"):
        session.interaction_id


async def test_async_session_mirrors_the_sync_one(async_client: AsyncSonioxClient) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws, _started(2), {"type": "agent_output_cancel", "output_index": 2, "cause": "app"})

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(config=_config()) as session:
            assert session.interaction_id == "i-1"
            await session.send_user_text("hello")
            _ = await session.receive_message()
            await session.report_position(2, 0.1)
            cancel = await session.receive_message()
            assert cancel is not None and cancel.type == "agent_output_cancel"
            await session.report_position(2, 0.15, done=True)

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert [p["played_s"] for p in positions] == [0.1, 0.15]


def test_connect_dials_the_interactions_endpoint(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws)

    with _patch_sync(ws) as dial:
        with client.realtime.interactions.connect(config=_config(), connect_timeout_sec=3.0):
            pass

    assert dial.call_args.args == (
        client.interactions_websocket_base_url,
        client.api_key,
        3.0,
    )


def test_the_create_leaves_out_the_transport(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws)
    config = InteractionConfig(
        model="omnio-preview",
        instructions="Be brief.",
        voice="Adrian",
        transport="websocket",
    )

    with _patch_sync(ws), client.realtime.interactions.connect(config=config):
        pass

    assert "transport" not in ws.sent_messages[0]


def test_a_cancelled_output_reports_as_done_whatever_the_player_passes(
    client: SonioxClient,
) -> None:
    ws = MockWebSocket()
    _ready_then(
        ws, _started(0), {"type": "agent_output_cancel", "output_index": 0, "cause": "user"}
    )

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        _ = session.receive_message()
        session.report_position(0, 0.1)
        session.receive_message()
        session.report_position(0, 0.17)  # the player does not know it was the last one
        session.report_position(0, 0.3)  # and keeps going: nothing more goes out

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert positions[1:] == [
        {"type": "position", "output_index": 0, "played_s": 0.17, "done": True}
    ]


def test_a_failed_ready_closes_the_socket(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv({"type": "user_input", "text": "too early", "typed": False})
    ws.close_after_recv()

    with _patch_sync(ws), pytest.raises(SonioxRealtimeError, match="did not start"):
        with client.realtime.interactions.connect(config=_config()):
            pass

    assert ws.closed


def test_a_refused_handshake_reads_as_a_realtime_error(client: SonioxClient) -> None:
    with patch(
        "soniox.realtime._transport.websocket.sync_connect", side_effect=OSError("no route to host")
    ):
        with pytest.raises(SonioxRealtimeError, match="Failed to start the interaction"):
            with client.realtime.interactions.connect(config=_config()):
                pass


async def test_the_async_sends_carry_the_same_shapes(async_client: AsyncSonioxClient) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws, _tool_call("c-1"))

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(config=_config()) as session:
            _ = await session.receive_message()  # the call the result below answers
            await session.send_state("page", "checkout")
            await session.send_tool_result("c-1", result="sunny")
            await session.send_event("deposit failed", source="system")
            with pytest.raises(SonioxValidationError):
                await session.send_tool_result("c-2", result="a", error="b")

    sent = ws.sent_messages[1:]
    assert sent[0] == {"type": "state", "name": "page", "content": "checkout"}
    assert sent[1] == {"type": "tool_result", "call_id": "c-1", "result": "sunny"}
    assert sent[2] == {
        "type": "event",
        "content": "deposit failed",
        "source": "system",
        "allow_interrupting_user": False,
    }


async def test_an_async_server_error_raises(async_client: AsyncSonioxClient) -> None:
    ws = AsyncMockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(
        {
            "type": "error",
            "error_code": 429,
            "error_type": "limit_exceeded",
            "error_message": "Too many interactions.",
            "more_info": "https://soniox.com/docs/omnio/limits-and-quotas",
        }
    )
    ws.close_after_recv()

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(config=_config()) as session:
            with pytest.raises(SonioxRealtimeError, match="Too many interactions"):
                async for _message in session.receive_messages():
                    pass


def test_every_report_reaches_the_server(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws, _started(0), _started(1))

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        _ = session.receive_message()
        _ = session.receive_message()
        session.report_position(0, 0.01)
        session.report_position(0, 0.02)  # a player's own pace is the player's business
        session.report_position(1, 0.01)  # each output is counted on its own

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert [(p["output_index"], p["played_s"]) for p in positions] == [
        (0, 0.01),
        (0, 0.02),
        (1, 0.01),
    ]


def test_one_final_report_per_output_reaches_the_server(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws, _started(0))

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        _ = session.receive_message()
        session.report_position(0, 0.4, done=True)
        session.report_position(0, 0.5, done=True)
        session.report_position(0, 0.6)

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert positions == [{"type": "position", "output_index": 0, "played_s": 0.4, "done": True}]


_AUDIO = {"type": "agent_output_audio", "output_index": 0, "audio": "AAE=", "timestamps": None}


def test_the_final_position_goes_out_before_stop(client: SonioxClient) -> None:
    # The server records what the user heard from the position it holds when
    # `stop` arrives, so a report after it is a report the server never reads.
    # docs: interactions.asyncapi.yaml client.stop
    one_second = base64.b64encode(b"\x00" * (24000 * 2)).decode()
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(
        {
            "type": "agent_output_audio",
            "output_index": 0,
            "audio": one_second,
            "timestamps": None,
        }
    )

    with (
        _patch_sync(ws),
        client.realtime.interactions.connect(config=_config(), simulate_playback=True) as session,
    ):
        _ = session.receive_message()
        time.sleep(SIMULATED_POSITION_INTERVAL_SEC + 0.05)

    kinds = [m["type"] for m in ws.sent_messages if isinstance(m, dict)]
    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]

    assert kinds[-1] == "stop"
    assert positions[-1]["done"] is True
    assert kinds[-2] == "position"  # the last thing before `stop`, not merely somewhere before it


async def test_the_async_final_position_goes_out_before_stop(
    async_client: AsyncSonioxClient,
) -> None:
    one_second = base64.b64encode(b"\x00" * (24000 * 2)).decode()
    ws = AsyncMockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(
        {
            "type": "agent_output_audio",
            "output_index": 0,
            "audio": one_second,
            "timestamps": None,
        }
    )

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(
            config=_config(), simulate_playback=True
        ) as session:
            _ = await session.receive_message()
            await asyncio.sleep(SIMULATED_POSITION_INTERVAL_SEC + 0.05)

    kinds = [m["type"] for m in ws.sent_messages if isinstance(m, dict)]
    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]

    assert kinds[-1] == "stop"
    assert positions[-1]["done"] is True
    assert kinds[-2] == "position"  # the last thing before `stop`, not merely somewhere before it


def test_a_session_refuses_to_start_twice(client: SonioxClient) -> None:
    # The mistake costs a second connection, which the server bills and
    # nothing closes, and the interaction the caller holds is the first one.
    ws = MockWebSocket()
    _ready_then(ws)

    with _patch_sync(ws):
        session = client.realtime.interactions.connect(config=_config())
        with session:
            with pytest.raises(SonioxRealtimeError, match="started already"):
                _ = session.__enter__()

        with pytest.raises(SonioxRealtimeError, match="never reused"):
            _ = session.__enter__()


async def test_an_async_session_refuses_to_start_twice(async_client: AsyncSonioxClient) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws)

    with _patch_async(ws):
        session = async_client.realtime.interactions.connect(config=_config())
        async with session:
            with pytest.raises(SonioxRealtimeError, match="started already"):
                _ = await session.__aenter__()


def test_the_playback_clock_says_when_nobody_is_playing(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws)

    with _patch_sync(ws):
        session = client.realtime.interactions.connect(config=_config(), simulate_playback=True)
        with pytest.raises(SonioxRealtimeError, match="not connected"):
            _ = session.playback_remaining_s(0)

        with session:
            assert session.playback_remaining_s(0) == 0.0  # connected, nothing played yet

        with pytest.raises(SonioxRealtimeError, match="not connected"):
            _ = session.playback_remaining_s(0)


def test_a_report_for_an_output_that_never_started_is_refused(client: SonioxClient) -> None:
    # Off by one, or 1-based: the index used to land in the ledger as done, and
    # every real report for that output was then dropped before the wire.
    ws = MockWebSocket()
    _ready_then(ws, _started(0))

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        with pytest.raises(SonioxValidationError, match="No agent output 1 has started"):
            session.report_position(1, 2.0, done=True)

        _ = session.receive_message()
        session.report_position(0, 2.0)

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert [p["output_index"] for p in positions] == [0]


def test_reporting_by_hand_under_simulated_playback_is_refused(client: SonioxClient) -> None:
    # Two position streams fight and the playhead goes backwards.
    ws = MockWebSocket()
    _ready_then(ws, _started(0))

    with (
        _patch_sync(ws),
        client.realtime.interactions.connect(config=_config(), simulate_playback=True) as session,
    ):
        _ = session.receive_message()
        with pytest.raises(SonioxValidationError, match="simulates playback"):
            session.report_position(0, 0.2)


def test_a_format_simulated_playback_cannot_time_is_refused_before_the_create(
    client: SonioxClient,
) -> None:
    # The check used to run after `interaction_ready`, which left an
    # interaction created, connected and billed for a config mistake.
    ws = MockWebSocket()
    _ready_then(ws)
    config = InteractionConfig(
        model="omnio-preview", instructions="Be brief.", voice="Adrian", output_audio_format="mp3"
    )

    with _patch_sync(ws) as dial:
        with pytest.raises(SonioxValidationError, match="cannot time 'mp3'"):
            _ = client.realtime.interactions.connect(config=config, simulate_playback=True)

    dial.assert_not_called()


def test_joining_webrtc_without_a_webrtc_url_says_which_transport_is_missing(
    client: SonioxClient,
) -> None:
    # `create` answers with webrtc_url None unless the config asked for it.
    with pytest.raises(SonioxValidationError, match='transport="webrtc"'):
        _ = client.realtime.interactions.join_webrtc(
            webrtc_url=None,  # pyright: ignore[reportArgumentType]
            temp_api_key="tmp",
        )


def test_only_one_reader_at_a_time(client: SonioxClient) -> None:
    # Two readers on the socket is the library's own ConcurrencyError, named
    # after its internals; on the data channel the two split the stream.
    ws = MockWebSocket()
    _ready_then(ws, _started(0))

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        reader_failed: list[BaseException] = []

        def read_too() -> None:
            try:
                _ = session.receive_message()
            except BaseException as exc:  # noqa: BLE001
                reader_failed.append(exc)

        with patch.object(session, "_receive_once", lambda _timeout: read_too()):
            _ = session.receive_message()

        assert len(reader_failed) == 1
        assert isinstance(reader_failed[0], SonioxRealtimeError)
        assert "already reading" in str(reader_failed[0])


def test_text_the_config_forbids_is_refused_here(client: SonioxClient) -> None:
    # The server drops it and answers `user_text_rejected`, which a caller's
    # message handling usually does not match.
    ws = MockWebSocket()
    _ready_then(ws)
    config = InteractionConfig(model="omnio-preview", instructions="Be brief.", voice="Adrian")

    with _patch_sync(ws), client.realtime.interactions.connect(config=config) as session:
        with pytest.raises(SonioxValidationError, match="typing_enabled"):
            session.send_user_text("hello")
        with pytest.raises(SonioxValidationError, match="user_events_enabled"):
            session.send_event("tapped Thu 3:30", source="user")

    assert [m for m in ws.sent_messages[1:] if isinstance(m, dict)] == [{"type": "stop"}]


def test_a_tool_result_for_no_open_call_is_refused(client: SonioxClient) -> None:
    # Answering with the tool's name instead of the call_id: the server
    # ignores it and Omnio waits out its timeout in silence.
    ws = MockWebSocket()
    _ready_then(ws, _tool_call("call_find_slots_1", name="find_slots"))

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        _ = session.receive_message()
        with pytest.raises(SonioxValidationError, match="not its name"):
            session.send_tool_result("find_slots", result="[]")

        session.send_tool_result("call_find_slots_1", result="[]")
        with pytest.raises(SonioxValidationError, match="is waiting for a result"):
            session.send_tool_result("call_find_slots_1", result="[]")  # answered already


def test_sending_after_the_interaction_ended_says_why(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv({"type": "interaction_ended", "reason": "max_duration", "message": None})
    ws.close_after_recv()

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        while session.receive_message() is not None:
            pass

        assert session.ended
        with pytest.raises(SonioxRealtimeError, match="has ended: max_duration"):
            session.send_user_text("hello")


def test_a_server_error_carries_the_name_to_branch_on(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(
        {
            "type": "error",
            "error_code": 409,
            "error_type": "interaction_in_progress",
            "error_message": "The interaction has not ended.",
            "more_info": "https://docs.soniox.com",
            "request_id": "req-1",
        }
    )
    ws.close_after_recv()

    with _patch_sync(ws):
        with pytest.raises(SonioxRealtimeError) as raised:
            with client.realtime.interactions.resume("i-0"):
                pass

    assert raised.value.error_type == "interaction_in_progress"
    assert raised.value.error_code == 409
    assert raised.value.request_id == "req-1"


def test_a_refused_handshake_is_a_realtime_error(client: SonioxClient) -> None:
    # A temp key that was used, expired, or belongs to another interaction
    # gets a 401 here, and a caller writing `except SonioxRealtimeError`
    # around the join must catch it.
    refusal = SonioxHandshakeRejectedError(401, "server rejected WebSocket connection: HTTP 401")

    with patch("soniox.realtime._transport.websocket.sync_connect", side_effect=refusal):
        with pytest.raises(SonioxRealtimeError) as raised:
            with client.realtime.interactions.join(ws_url="wss://rt.example/v1", temp_api_key="t"):
                pass

    assert isinstance(raised.value, SonioxHandshakeRejectedError)
    assert raised.value.status_code == 401


def test_delivered_audio_with_no_report_warns_on_the_way_out(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws, _AUDIO)

    with pytest.warns(UserWarning, match="treats every one of them as unheard"):
        with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
            for _message in session.receive_messages():
                pass


def test_the_warning_does_not_replace_the_callers_exception(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws, _AUDIO)

    with warnings.catch_warnings():
        warnings.simplefilter("error")  # a caller who turns warnings into errors
        with pytest.raises(KeyError, match="mine"):
            with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
                for _message in session.receive_messages():
                    pass
                raise KeyError("mine")


def test_a_reported_output_does_not_warn(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws, _AUDIO)

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
            for message in session.receive_messages():
                if message.type == "agent_output_audio":
                    session.report_position(0, 0.04, done=True)


def test_an_interaction_without_audio_does_not_warn(client: SonioxClient) -> None:
    ws = MockWebSocket()
    _ready_then(ws)

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with _patch_sync(ws), client.realtime.interactions.connect(config=_config()):
            pass


async def test_the_async_twin_warns_the_same_way(async_client: AsyncSonioxClient) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws, _AUDIO)

    with pytest.warns(UserWarning, match="treats every one of them as unheard"):
        with _patch_async(ws):
            async with async_client.realtime.interactions.connect(config=_config()) as session:
                async for _message in session.receive_messages():
                    pass


def _audio(output_index: int, samples: int) -> dict:
    # pcm_s16le: two bytes a sample, so `samples` of them at the ready rate.
    return {
        "type": "agent_output_audio",
        "output_index": output_index,
        "audio": base64.b64encode(b"\x00\x00" * samples).decode(),
        "timestamps": None,
    }


def test_simulated_playback_reports_without_the_caller(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(_audio(0, 24000))  # a second of audio at the ready rate
    ws.go_silent()  # and then nothing: the ticker, not a message, carries the report

    with (
        _patch_sync(ws),
        client.realtime.interactions.connect(config=_config(), simulate_playback=True) as session,
    ):
        session.receive_message()
        time.sleep(SIMULATED_POSITION_INTERVAL_SEC * 2.5)

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert len(positions) >= 2  # one a tick, while the second of audio plays
    assert all(p["output_index"] == 0 for p in positions)
    # Ticks while the audio plays are not final; closing the session stops the
    # player, which reports where it stopped.
    assert not any(p["done"] for p in positions[:-1])
    assert positions[-1]["done"]
    assert 0.0 < positions[-1]["played_s"] <= 1.0
    assert positions[0]["played_s"] < positions[-1]["played_s"] < 1.0


def test_simulated_playback_reports_the_final_position_of_a_cancelled_output(
    client: SonioxClient,
) -> None:
    ws = MockWebSocket()
    _ready_then(
        ws,
        _audio(0, 12000),
        {"type": "agent_output_cancel", "output_index": 0, "cause": "user"},
    )

    with (
        _patch_sync(ws),
        client.realtime.interactions.connect(config=_config(), simulate_playback=True) as session,
    ):
        for _message in session.receive_messages():
            pass

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert positions[-1]["done"] is True
    assert positions[-1]["played_s"] < 0.5  # the user heard the part that had played


def test_simulated_playback_refuses_audio_it_cannot_time(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(
        {
            "type": "interaction_ready",
            "interaction_id": "i-1",
            "input_format": "pcm_s16le",
            "input_sample_rate": 16000,
            "input_num_channels": 1,
            "output_format": "mp3",
            "output_sample_rate": 24000,
        }
    )
    ws.close_after_recv()

    with _patch_sync(ws), pytest.raises(SonioxValidationError, match="cannot time 'mp3'"):
        with client.realtime.interactions.connect(config=_config(), simulate_playback=True):
            pass

    assert ws.closed


async def test_simulated_playback_works_the_same_on_the_async_twin(
    async_client: AsyncSonioxClient,
) -> None:
    ws = AsyncMockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(_audio(0, 24000))
    ws.go_silent()

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(
            config=_config(), simulate_playback=True
        ) as session:
            await session.receive_message()
            await asyncio.sleep(SIMULATED_POSITION_INTERVAL_SEC * 2.5)

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert len(positions) >= 2
    assert positions[0]["played_s"] < positions[-1]["played_s"] < 1.0


def test_a_silent_server_fails_the_connection_as_a_realtime_error(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.go_silent()

    with _patch_sync(ws):
        with pytest.raises(SonioxRealtimeError, match="no interaction_ready within"):
            with client.realtime.interactions.connect(config=_config(), connect_timeout_sec=0.05):
                pass

    assert ws.closed


async def test_a_silent_server_fails_the_async_connection_too(
    async_client: AsyncSonioxClient,
) -> None:
    ws = AsyncMockWebSocket()
    ws.go_silent()

    with _patch_async(ws):
        with pytest.raises(SonioxRealtimeError, match="no interaction_ready within"):
            async with async_client.realtime.interactions.connect(
                config=_config(), connect_timeout_sec=0.05
            ):
                pass


def test_a_frame_this_release_cannot_read_raises_a_realtime_error(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv_raw("not json at all")
    ws.close_after_recv()

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        with pytest.raises(SonioxRealtimeError, match="cannot read"):
            for _message in session.receive_messages():
                pass


async def test_the_async_resume_and_join_send_what_the_sync_ones_send(
    async_client: AsyncSonioxClient,
) -> None:
    resumed = AsyncMockWebSocket()
    _ready_then(resumed)
    with _patch_async(resumed):
        async with async_client.realtime.interactions.resume("i-0") as session:
            assert session.config is None
    assert resumed.sent_messages[0] == {"type": "resume", "interaction_id": "i-0"}
    assert resumed.sent_messages[-1] == {"type": "stop"}

    joined = AsyncMockWebSocket()
    _ready_then(joined)
    with _patch_async(joined):
        async with async_client.realtime.interactions.join(ws_url="wss://x/y", temp_api_key="tmp"):
            pass
    assert joined.sent_messages == [{"type": "stop"}]


async def test_an_async_cancel_forces_the_next_report_to_be_final(
    async_client: AsyncSonioxClient,
) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws, {"type": "agent_output_cancel", "output_index": 0, "cause": "user"})

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(config=_config()) as session:
            await session.receive_message()
            await session.report_position(0, 0.2)  # the player does not know it stopped
            await session.report_position(0, 0.4)

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert positions == [{"type": "position", "output_index": 0, "played_s": 0.2, "done": True}]


async def test_two_tasks_cannot_both_send_the_final_report(
    async_client: AsyncSonioxClient,
) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws, _started(0))

    # The send suspends, so without the lock both tasks pass the ledger check
    # before either records the output as done. A send that never suspends
    # would pass this test with no lock at all.
    sent = ws.send

    async def slow_send(message: str | bytes) -> None:
        await asyncio.sleep(0.01)
        await sent(message)

    ws.send = slow_send  # pyright: ignore[reportAttributeAccessIssue]

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(config=_config()) as session:
            _ = await session.receive_message()  # the output the two tasks report on
            await asyncio.gather(
                session.report_position(0, 0.4, done=True),
                session.report_position(0, 0.4, done=True),
            )

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert len(positions) == 1


async def test_the_async_create_leaves_out_the_transport(
    async_client: AsyncSonioxClient,
) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws)
    config = InteractionConfig(
        model="omnio-preview", instructions="Be brief.", voice="Adrian", transport="websocket"
    )

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(config=config):
            pass

    assert ws.sent_messages[0]["type"] == "create"
    assert "transport" not in ws.sent_messages[0]


async def test_an_async_connection_that_dies_mid_interaction_raises(
    async_client: AsyncSonioxClient,
) -> None:
    ws = AsyncMockWebSocket()
    ws.push_recv(_READY)
    ws.close_after_recv()

    with _patch_async(ws):
        async with async_client.realtime.interactions.connect(config=_config()) as session:
            with pytest.raises(SonioxRealtimeError, match="closed before the interaction ended"):
                async for _message in session.receive_messages():
                    pass
            assert await session.receive_message() is None


def test_a_server_error_ends_the_interaction(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(
        {
            "type": "error",
            "error_code": 429,
            "error_type": "limit_exceeded",
            "error_message": "Too many concurrent interactions.",
            "more_info": "https://soniox.com/docs/errors",
        }
    )
    ws.close_after_recv()

    with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
        with pytest.raises(SonioxRealtimeError, match="Too many concurrent interactions"):
            session.receive_message()
        # The server closes the connection after an `error`, so the next read
        # must not blame the connection for an interaction the server ended.
        assert session.receive_message() is None

    # And nothing asks a dead interaction to stop.
    assert not [m for m in ws.sent_messages if isinstance(m, dict) and m.get("type") == "stop"]


def test_audio_this_release_cannot_decode_reads_as_a_realtime_error(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(
        {"type": "agent_output_audio", "output_index": 0, "audio": "!!!", "timestamps": None}
    )
    ws.close_after_recv()

    with warnings.catch_warnings():
        # Closing after the raise warns that nothing was reported, which is true.
        warnings.simplefilter("ignore")
        with (
            _patch_sync(ws),
            client.realtime.interactions.connect(
                config=_config(), simulate_playback=True
            ) as session,
        ):
            with pytest.raises(SonioxRealtimeError, match="audio this release cannot read"):
                session.receive_message()


def test_timestamps_without_audio_deliver_nothing_to_hear(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv({"type": "agent_output_audio", "output_index": 0, "audio": "", "timestamps": None})
    ws.push_recv(_ENDED)
    ws.close_after_recv()

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
            while session.receive_message() is not None:
                pass

    assert [w for w in caught if "unheard" in str(w.message)] == []


def test_a_short_simulated_interaction_still_reports_a_position(client: SonioxClient) -> None:
    ws = MockWebSocket()
    ws.push_recv(_READY)
    ws.push_recv(_audio(0, 2400))  # a tenth of a second, far less than one tick
    ws.push_recv({"type": "agent_output_end", "output_index": 0})
    ws.push_recv(_ENDED)
    ws.close_after_recv()

    with (
        _patch_sync(ws),
        client.realtime.interactions.connect(config=_config(), simulate_playback=True) as session,
    ):
        while session.receive_message() is not None:
            pass

    positions = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"]
    assert positions, "an interaction shorter than one tick reported nothing"


def test_a_position_that_cannot_be_sent_does_not_break_the_read(client: SonioxClient) -> None:
    class PositionSendFails(MockWebSocket):
        def send(self, message: str | bytes) -> None:
            if isinstance(message, str) and '"position"' in message:
                raise ConnectionClosed(None, None)
            super().send(message)

    ws = PositionSendFails()
    ws.push_recv(_READY)
    ws.push_recv(_audio(0, 2400))
    ws.push_recv({"type": "agent_output_end", "output_index": 0})
    ws.push_recv(_ENDED)
    ws.close_after_recv()

    with (
        _patch_sync(ws),
        client.realtime.interactions.connect(config=_config(), simulate_playback=True) as session,
    ):
        # The session reports the position itself, on this thread, so a report
        # that cannot go out must not surface here as the caller's error.
        messages = list(session.receive_messages())

    assert isinstance(messages[-1], InteractionEnded)


def test_a_webrtc_config_cannot_connect_over_the_websocket(client: SonioxClient) -> None:
    with pytest.raises(SonioxValidationError, match="join_webrtc"):
        client.realtime.interactions.connect(
            config=InteractionConfig(model="omnio", instructions="i", voice="v", transport="webrtc")
        )


def test_the_warning_under_w_error_still_closes_the_connection(client: SonioxClient) -> None:
    # The warning is the last thing a clean exit does, so a caller who turns
    # warnings into errors still gets `stop` sent and the socket closed.
    ws = MockWebSocket()
    _ready_then(ws, _AUDIO)

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(UserWarning, match="treats every one of them as unheard"):
            with _patch_sync(ws), client.realtime.interactions.connect(config=_config()) as session:
                for message in session.receive_messages():
                    if message.type == "agent_output_audio":
                        break  # the interaction is still running at the exit

    assert {"type": "stop"} in ws.sent_messages
    assert ws.closed


def test_stop_reports_the_final_position_before_it_ends_the_interaction(
    client: SonioxClient,
) -> None:
    # A caller who ends the interaction itself, as the examples do, reports
    # the position too: the server reads it from where the player stopped.
    ws = MockWebSocket()
    _ready_then(ws, _audio(0, 12000))

    with (
        _patch_sync(ws),
        client.realtime.interactions.connect(config=_config(), simulate_playback=True) as session,
    ):
        for message in session.receive_messages():
            if message.type == "agent_output_audio":
                time.sleep(0.05)
                session.stop()
                break

    types = [m["type"] for m in ws.sent_messages if isinstance(m, dict)]
    assert "position" in types[: types.index("stop")]
    position = [m for m in ws.sent_messages if isinstance(m, dict) and m["type"] == "position"][-1]
    assert position["done"] is True
    assert position["played_s"] > 0.0


def test_a_session_whose_first_start_failed_does_not_start_again(client: SonioxClient) -> None:
    # The first start closed the session, so entering again would connect,
    # create a second interaction on the server, and refuse every send.
    ws = MockWebSocket()
    ws.push_recv({"type": "agent_output_start", "output_index": 0})
    ws.close_after_recv()

    with _patch_sync(ws):
        session = client.realtime.interactions.connect(config=_config())
        with pytest.raises(SonioxRealtimeError):
            _ = session.__enter__()

        with pytest.raises(SonioxRealtimeError, match="started already"):
            _ = session.__enter__()


async def test_the_async_twin_closes_under_w_error_too(async_client: AsyncSonioxClient) -> None:
    ws = AsyncMockWebSocket()
    _ready_then(ws, _AUDIO)

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(UserWarning, match="treats every one of them as unheard"):
            with _patch_async(ws):
                async with async_client.realtime.interactions.connect(
                    config=_config()
                ) as session:
                    async for message in session.receive_messages():
                        if message.type == "agent_output_audio":
                            break

    assert {"type": "stop"} in ws.sent_messages
    assert ws.closed


def test_joining_webrtc_without_the_extra_names_the_extra(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Without the guard the import raises ModuleNotFoundError, and the caller
    # is left to guess which install they are missing.
    class RefuseAiortc:
        def find_spec(self, name: str, path: object = None, target: object = None) -> None:
            if name == "aiortc" or name.startswith("aiortc."):
                raise ImportError(name)
            return None

    monkeypatch.delitem(sys.modules, "soniox.realtime._transport.webrtc", raising=False)
    for name in [n for n in sys.modules if n == "aiortc" or n.startswith("aiortc.")]:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.setattr(sys, "meta_path", [RefuseAiortc(), *sys.meta_path])
    url = "https://example.invalid/offer"

    with pytest.raises(SonioxValidationError, match=r"soniox\[webrtc\]"):
        with SonioxClient(api_key="x").realtime.interactions.join_webrtc(
            webrtc_url=url, temp_api_key="tmp"
        ):
            pass

    with pytest.raises(SonioxValidationError, match=r"soniox\[webrtc\]"):
        _ = AsyncSonioxClient(api_key="x").realtime.interactions.join_webrtc(
            webrtc_url=url, temp_api_key="tmp"
        )
