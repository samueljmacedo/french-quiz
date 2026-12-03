from datetime import datetime, timedelta

import pytest

from app.srs import MIN_EASE, SrsState, next_due, review


def test_first_correct_answers_follow_sm2_intervals():
    s1 = review(SrsState(), 5)
    s2 = review(s1, 5)
    s3 = review(s2, 5)
    assert (s1.interval_days, s2.interval_days) == (1, 6)
    assert s3.interval_days == round(6 * s2.ease)


def test_wrong_answer_resets_and_relearns_soon():
    state = review(SrsState(ease=2.5, interval_days=15, repetitions=4), 1)
    assert state.repetitions == 0 and state.interval_days == 0
    now = datetime(2026, 1, 1)
    assert next_due(now, state) - now == timedelta(minutes=1)


def test_ease_never_below_minimum():
    state = SrsState(ease=1.3)
    for _ in range(5):
        state = review(state, 0)
    assert state.ease == MIN_EASE


def test_invalid_quality():
    with pytest.raises(ValueError):
        review(SrsState(), 6)
