"""
Simulated playback: the clock arithmetic, with no connection in sight.

The module answers one question - how much of an output would a listener have
heard by now - so these tests pin the clamp, the end of an output, and what a
cancel does.
"""

from __future__ import annotations

import time

import pytest

from soniox.errors import SonioxValidationError
from soniox.realtime._utils import SimulatedPlayback

RATE = 24000
SECOND = RATE * 2  # pcm_s16le: two bytes a sample


def test_the_clock_limits_what_counts_as_heard() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, SECOND * 4)  # four seconds of audio, in an instant

    [(output_index, played_s, done)] = playback.reports(cancelled=())

    assert output_index == 0
    # Not four seconds: nobody could have heard it yet. The real value is
    # about a tenth of a millisecond, so the bound is tight enough to bite.
    assert played_s == pytest.approx(0.0, abs=0.01)
    assert not done
    assert 3.9 < playback.remaining_s(0) <= 4.0


def test_a_starved_output_holds_the_queue() -> None:
    # One player plays one output at a time. While it waits for the next chunk
    # of output 0, output 1 has not started, however much audio is in hand.
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, int(SECOND * 0.1))  # more of it still to come
    playback.add_audio(1, SECOND)
    time.sleep(0.4)

    reports = dict((index, played_s) for index, played_s, _done in playback.reports(cancelled=()))

    assert reports[0] == pytest.approx(0.1)
    assert reports[1] == 0.0


def test_the_queue_moves_on_once_the_output_before_it_ended() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, int(SECOND * 0.1))
    playback.audio_ended(0)  # all of output 0 is in hand
    playback.add_audio(1, SECOND)
    time.sleep(0.3)

    reports = dict((index, played_s) for index, played_s, _done in playback.reports(cancelled=()))

    assert reports[0] == pytest.approx(0.1)
    assert reports[1] > 0.1  # the rest of the wall time went to output 1


def test_an_output_is_done_once_its_audio_has_run_out() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, int(SECOND * 0.05))
    playback.audio_ended(0)
    time.sleep(0.06)

    [(_, played_s, done)] = playback.reports(cancelled=())

    assert done
    assert played_s == pytest.approx(0.05)  # the audio's length, not the elapsed time
    assert playback.remaining_s(0) == 0.0


def test_a_cancelled_output_is_done_where_it_stopped() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, SECOND * 4)

    [(_, played_s, done)] = playback.reports(cancelled={0})

    assert done  # the player stopped, so this is the last word on it
    assert played_s < 0.1


def test_chunks_of_one_output_add_up_and_outputs_are_counted_apart() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, SECOND)
    playback.add_audio(0, SECOND)
    playback.add_audio(1, SECOND)

    assert 1.9 < playback.remaining_s(0) <= 2.0
    # One player: output 1 waits for output 0 to finish, so its own second
    # comes after the two seconds ahead of it.
    assert 2.9 < playback.remaining_s(1) <= 3.0
    assert [index for index, _, _ in playback.reports(cancelled=())] == [0, 1]


def test_a_dropped_output_is_reported_no_more() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, SECOND)
    playback.drop(0)

    assert playback.reports(cancelled=()) == []
    assert playback.remaining_s(0) == 0.0


def test_an_output_nobody_has_heard_of_has_nothing_pending() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)

    assert playback.remaining_s(7) == 0.0
    assert playback.reports(cancelled=()) == []


@pytest.mark.parametrize(
    ("audio_format", "bytes_per_second"),
    [("pcm_s16le", RATE * 2), ("pcm_f32le", RATE * 4), ("mulaw", RATE), ("alaw", RATE)],
)
def test_each_uncompressed_format_is_timed_by_its_own_byte_rate(
    audio_format: str, bytes_per_second: int
) -> None:
    playback = SimulatedPlayback(audio_format=audio_format, sample_rate=RATE)
    playback.add_audio(0, bytes_per_second)

    assert 0.9 < playback.remaining_s(0) <= 1.0


def test_compressed_audio_cannot_be_timed() -> None:
    with pytest.raises(SonioxValidationError, match="cannot time 'mp3'"):
        SimulatedPlayback(audio_format="mp3", sample_rate=RATE)


def test_a_gap_between_chunks_is_not_the_end_of_the_output() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, int(SECOND * 0.02))  # a short first chunk
    time.sleep(0.05)  # and the next one is late

    [(_, played_s, done)] = playback.reports(cancelled=())

    # Without agent_output_end, the audio in hand is not all there is: calling
    # this done would make the session drop the rest of the output.
    assert not done
    assert played_s == pytest.approx(0.02)


def test_an_output_is_done_once_the_server_has_sent_all_of_it() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, int(SECOND * 0.02))
    playback.audio_ended(0)
    time.sleep(0.03)

    [(_, played_s, done)] = playback.reports(cancelled=())

    assert done
    assert played_s == pytest.approx(0.02)


def test_audio_that_is_still_playing_is_not_done_even_once_it_has_all_arrived() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, SECOND * 4)
    playback.audio_ended(0)

    [(_, _, done)] = playback.reports(cancelled=())

    assert not done  # four seconds of audio, heard for a moment


def test_a_message_with_timestamps_and_no_audio_starts_no_playback() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, 0)

    assert playback.reports(cancelled=()) == []
    assert playback.remaining_s(0) == 0.0


def test_the_end_of_an_output_nobody_has_heard_of_is_ignored() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.audio_ended(3)

    assert playback.reports(cancelled=()) == []


def test_a_queued_output_waits_for_the_one_before_it() -> None:
    # The server sends the next output while the client is still playing the
    # one before it, and one player plays one output at a time.
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=24000)
    playback.add_audio(0, 48000)  # a second
    playback.audio_ended(0)
    playback.add_audio(1, 48000)  # another, delivered at once
    playback.audio_ended(1)

    time.sleep(0.3)
    first = dict((index, played) for index, played, _done in playback.reports(()))

    assert 0.2 < first[0] <= 0.4  # output 0 is playing
    assert first[1] == 0.0  # output 1 has not started

    # Two seconds of audio, 0.3 of it played: the rest of output 0 plus all of output 1.
    assert 1.5 < playback.remaining_s(1) <= 1.8


def test_a_stall_plays_nothing() -> None:
    # Audio arrives faster than it plays, so a gap with no audio in hand is a
    # player waiting, not a player playing.
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=24000)
    playback.add_audio(0, 4800)  # 0.1 s of audio

    time.sleep(0.4)  # four times its length, with nothing more delivered
    [(_index, played_s, done)] = playback.reports(())

    assert played_s <= 0.1  # never more than the audio delivered
    assert not done  # and no `agent_output_end`, so not finished


def test_the_final_reports_stop_every_output_where_it_is() -> None:
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=24000)
    playback.add_audio(0, 48000)
    playback.audio_ended(0)
    time.sleep(0.2)

    finals = playback.final_reports()

    assert [done for _index, _played, done in finals] == [True]
    assert 0.1 < finals[0][1] <= 0.4  # where the player had got to


def test_audio_for_an_output_already_reported_as_done_is_ignored() -> None:
    # A trailing chunk used to resurrect the output with unplayed audio and no
    # end, and the queue behind it then never advanced again.
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=24000)
    playback.add_audio(0, 24000 * 2)  # one second
    playback.audio_ended(0)
    playback.drop(0)

    playback.add_audio(0, 24000 * 2)  # the trailing chunk
    playback.add_audio(1, 24000 * 2)
    playback.audio_ended(1)
    time.sleep(0.05)

    assert playback.remaining_s(0) == 0.0
    assert playback.remaining_s(1) < 1.0  # output 1 is playing, not stuck behind output 0


def test_silence_before_an_output_does_not_count_as_played() -> None:
    # The player runs out of output 0 and waits. The wall time it spent
    # waiting belongs to nobody: output 1 starts when its audio arrives.
    playback = SimulatedPlayback(audio_format="pcm_s16le", sample_rate=RATE)
    playback.add_audio(0, int(SECOND * 0.1))
    playback.audio_ended(0)
    time.sleep(0.3)
    playback.add_audio(1, SECOND)

    reports = dict((index, played_s) for index, played_s, _done in playback.reports(cancelled=()))

    assert reports[0] == pytest.approx(0.1)
    assert reports[1] == pytest.approx(0.0, abs=0.01)
