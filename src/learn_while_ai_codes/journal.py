"""Append dated lines to learning/journal.md."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

JOURNAL_FILE = "journal.md"
HEADER = "# Learning journal\n\nOne line per step: date, what happened, and the commit it belongs to.\n\n"


def journal_path(root: Path) -> Path:
    return root / "learning" / JOURNAL_FILE


def format_line(today: dt.date, text: str, commit: str | None = None) -> str:
    clean = " ".join(text.split())
    suffix = f" ({commit[:12]})" if commit else ""
    return f"- {today.isoformat()} {clean}{suffix}\n"


def ensure(path: Path) -> bool:
    """Create the journal with a header if missing; returns True if created."""
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(HEADER)
    return True


def append(path: Path, today: dt.date, text: str, commit: str | None = None) -> str:
    ensure(path)
    line = format_line(today, text, commit)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(line)
    return line
