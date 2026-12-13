"""Leitner box scheduling: pure functions with an injectable date."""

from __future__ import annotations

import datetime as dt
from typing import Any

MIN_BOX = 1
MAX_BOX = 5
KNOWN_BOX = 3
INTERVALS: dict[int, int] = {1: 1, 2: 2, 3: 4, 4: 8, 5: 16}
RESULTS = ("correct", "wrong", "explained")


def today_from(value: str | None = None) -> dt.date:
    """Return the given ISO date, or the real date when value is empty."""
    if value:
        return dt.date.fromisoformat(value)
    return dt.date.today()


def next_due(box: int, today: dt.date) -> dt.date:
    """Return the next review date for a concept sitting in box."""
    return today + dt.timedelta(days=INTERVALS[box])


def apply_result(
    box: int, result: str, today: dt.date, last_correct: dt.date | None = None
) -> tuple[int, dt.date]:
    """Return the new box and due date after a recall result."""
    if result not in RESULTS:
        raise ValueError(f"result must be one of {', '.join(RESULTS)}, got {result!r}")
    if result == "wrong":
        return MIN_BOX, next_due(MIN_BOX, today)
    if result == "explained":
        return box, next_due(MIN_BOX, today)
    if last_correct == today:
        return box, next_due(box, today)
    new_box = min(box + 1, MAX_BOX)
    return new_box, next_due(new_box, today)


def last_correct_date(history: list[dict[str, Any]]) -> dt.date | None:
    """Return the date of the most recent correct recall, if any."""
    for entry in reversed(history):
        if entry.get("result") == "correct":
            return dt.date.fromisoformat(str(entry["date"]))
    return None


def is_known(box: int) -> bool:
    """A concept counts as known once it reaches box 3."""
    return box >= KNOWN_BOX


def due_concepts(
    concepts: list[dict[str, Any]], today: dt.date, limit: int | None = None
) -> list[dict[str, Any]]:
    """Return concepts due on or before today, oldest due and lowest box first."""
    due = [c for c in concepts if dt.date.fromisoformat(str(c["due"])) <= today]
    due.sort(key=lambda c: (str(c["due"]), int(c["box"]), str(c["id"])))
    return due if limit is None else due[:limit]
