from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from learn_while_ai_codes import state


def good() -> dict:
    return {
        "version": 1,
        "concepts": [
            {
                "id": "list-comprehension",
                "name": "List comprehension",
                "area": "python",
                "box": 2,
                "due": "2026-12-03",
                "history": [{"date": "2026-12-01", "result": "correct", "commit": "abc1234"}],
            }
        ],
    }


def test_valid_state_round_trips(tmp_path: Path):
    path = tmp_path / "learning" / "concepts.json"
    state.save(path, good())
    assert state.load(path) == good()


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda d: d.update(version=2), "version"),
        (lambda d: d["concepts"][0].update(box=6), "box"),
        (lambda d: d["concepts"][0].update(due="tomorrow"), "due"),
        (lambda d: d["concepts"][0].pop("name"), "name"),
        (lambda d: d["concepts"][0]["history"][0].update(result="ok"), "result"),
        (lambda d: d["concepts"].append(dict(d["concepts"][0])), "duplicate"),
    ],
)
def test_validate_reports_the_bad_field(mutate, message):
    data = good()
    mutate(data)
    with pytest.raises(state.StateError, match=message):
        state.validate(data)


def test_atomic_save_survives_interrupted_write(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    path = tmp_path / "concepts.json"
    state.save(path, good())
    before = path.read_text(encoding="utf-8")

    def boom(src: str, dst: str) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", boom)
    changed = good()
    changed["concepts"][0]["box"] = 5
    with pytest.raises(OSError):
        state.save(path, changed)
    assert path.read_text(encoding="utf-8") == before
    assert json.loads(before)["concepts"][0]["box"] == 2
    assert [p.name for p in tmp_path.iterdir()] == ["concepts.json"]


def test_save_refuses_invalid_data(tmp_path: Path):
    data = good()
    data["concepts"][0]["box"] = 0
    with pytest.raises(state.StateError):
        state.save(tmp_path / "concepts.json", data)
    assert not (tmp_path / "concepts.json").exists()
