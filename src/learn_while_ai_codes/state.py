"""Load, validate and atomically save learning/concepts.json."""

from __future__ import annotations

import contextlib
import datetime as dt
import json
import os
import tempfile
from pathlib import Path
from typing import Any

from .leitner import MAX_BOX, MIN_BOX, RESULTS

STATE_VERSION = 1
STATE_DIR = "learning"
STATE_FILE = "concepts.json"


class StateError(Exception):
    """Raised when concepts.json is missing fields or has bad values."""


def state_path(root: Path) -> Path:
    return root / STATE_DIR / STATE_FILE


def empty_state() -> dict[str, Any]:
    return {"version": STATE_VERSION, "concepts": []}


def _check_date(value: object, where: str) -> None:
    if not isinstance(value, str):
        raise StateError(f"{where}: expected a YYYY-MM-DD string")
    try:
        dt.date.fromisoformat(value)
    except ValueError as exc:
        raise StateError(f"{where}: {value!r} is not a YYYY-MM-DD date") from exc


def validate(data: object) -> dict[str, Any]:
    """Return data unchanged if it matches the schema, else raise StateError."""
    if not isinstance(data, dict):
        raise StateError("top level must be a JSON object")
    if data.get("version") != STATE_VERSION:
        raise StateError(f"version must be {STATE_VERSION}")
    concepts = data.get("concepts")
    if not isinstance(concepts, list):
        raise StateError("concepts must be a list")
    seen: set[str] = set()
    for i, c in enumerate(concepts):
        where = f"concepts[{i}]"
        if not isinstance(c, dict):
            raise StateError(f"{where}: must be an object")
        for key in ("id", "name", "area"):
            if not isinstance(c.get(key), str) or not c[key]:
                raise StateError(f"{where}.{key}: must be a non-empty string")
        if c["id"] in seen:
            raise StateError(f"{where}.id: duplicate id {c['id']!r}")
        seen.add(c["id"])
        box = c.get("box")
        if not isinstance(box, int) or isinstance(box, bool) or not MIN_BOX <= box <= MAX_BOX:
            raise StateError(f"{where}.box: must be an integer from {MIN_BOX} to {MAX_BOX}")
        _check_date(c.get("due"), f"{where}.due")
        history = c.get("history")
        if not isinstance(history, list):
            raise StateError(f"{where}.history: must be a list")
        for j, h in enumerate(history):
            hw = f"{where}.history[{j}]"
            if not isinstance(h, dict):
                raise StateError(f"{hw}: must be an object")
            _check_date(h.get("date"), f"{hw}.date")
            if h.get("result") not in RESULTS:
                raise StateError(f"{hw}.result: must be one of {', '.join(RESULTS)}")
            if "commit" in h and not isinstance(h["commit"], str):
                raise StateError(f"{hw}.commit: must be a string")
    return data


def load(path: Path) -> dict[str, Any]:
    """Read and validate a state file."""
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise StateError(f"{path} not found; run `lwac init` first") from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise StateError(f"{path} is not valid JSON: {exc.msg} (line {exc.lineno})") from exc
    try:
        return validate(data)
    except StateError as exc:
        raise StateError(f"{path}: {exc}") from exc


def save(path: Path, data: dict[str, Any]) -> None:
    """Validate and write the state file; the old file stays intact on failure."""
    validate(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    fd, tmp = tempfile.mkstemp(prefix=".concepts-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp)
        raise


def find(data: dict[str, Any], concept_id: str) -> dict[str, Any] | None:
    concepts: list[dict[str, Any]] = data["concepts"]
    for c in concepts:
        if c["id"] == concept_id:
            return c
    return None
