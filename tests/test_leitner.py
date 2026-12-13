from __future__ import annotations

import datetime as dt

import pytest

from learn_while_ai_codes import leitner

D = dt.date(2026, 12, 1)


@pytest.mark.parametrize(
    ("box", "result", "last", "want_box", "want_days"),
    [
        (1, "correct", None, 2, 2),
        (2, "correct", None, 3, 4),
        (3, "correct", None, 4, 8),
        (4, "correct", None, 5, 16),
        (5, "correct", None, 5, 16),
        (2, "correct", D, 2, 2),
        (4, "wrong", None, 1, 1),
        (1, "wrong", None, 1, 1),
        (3, "explained", None, 3, 1),
    ],
)
def test_apply_result_table(box, result, last, want_box, want_days):
    new_box, due = leitner.apply_result(box, result, D, last)
    assert new_box == want_box
    assert due == D + dt.timedelta(days=want_days)


def test_correct_promotes_and_schedules_next_due():
    box, due = leitner.apply_result(1, "correct", D)
    assert (box, due) == (2, dt.date(2026, 12, 3))


def test_wrong_resets_to_box1():
    box, due = leitner.apply_result(4, "wrong", D)
    assert (box, due) == (1, dt.date(2026, 12, 2))


def test_same_day_correct_does_not_promote_twice():
    box, _ = leitner.apply_result(2, "correct", D, last_correct=D)
    assert box == 2


def test_unknown_result_raises():
    with pytest.raises(ValueError):
        leitner.apply_result(1, "maybe", D)


def test_known_means_box_3_or_higher():
    assert [leitner.is_known(b) for b in range(1, 6)] == [False, False, True, True, True]


def test_review_lists_only_due_sorted_max_n():
    concepts = [
        {"id": "c", "box": 2, "due": "2026-11-30"},
        {"id": "future", "box": 1, "due": "2026-12-02"},
        {"id": "a", "box": 1, "due": "2026-12-01"},
        {"id": "b", "box": 1, "due": "2026-11-30"},
        {"id": "d", "box": 3, "due": "2026-11-01"},
    ]
    due = leitner.due_concepts(concepts, D, limit=3)
    assert [c["id"] for c in due] == ["d", "b", "c"]
    assert "future" not in [c["id"] for c in leitner.due_concepts(concepts, D)]


def test_last_correct_date():
    history = [
        {"date": "2026-11-01", "result": "correct"},
        {"date": "2026-11-05", "result": "wrong"},
    ]
    assert leitner.last_correct_date(history) == dt.date(2026, 11, 1)
    assert leitner.last_correct_date([]) is None
