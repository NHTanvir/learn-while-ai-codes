from __future__ import annotations

from pathlib import Path

import pytest

from learn_while_ai_codes.cli import main


@pytest.fixture
def run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("LWAC_TODAY", "2026-12-01")

    def _run(*args: str, today: str | None = None) -> int:
        if today:
            monkeypatch.setenv("LWAC_TODAY", today)
        return main(["--root", str(tmp_path), *args])

    return _run
