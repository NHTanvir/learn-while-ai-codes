from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from learn_while_ai_codes import blocks, export


def concepts(root: Path) -> list[dict]:
    return json.loads((root / "learning" / "concepts.json").read_text(encoding="utf-8"))["concepts"]


def test_init_creates_state_and_blocks(run, tmp_path: Path):
    assert run("init", "--agent", "all", "--mode", "guide") == 0
    assert concepts(tmp_path) == []
    assert (tmp_path / "learning" / "journal.md").exists()
    for rel in blocks.AGENT_FILES.values():
        assert "<!-- lwac:start mode=guide -->" in (tmp_path / rel).read_text(encoding="utf-8")


def test_init_is_idempotent_and_keeps_user_text(run, tmp_path: Path):
    (tmp_path / "AGENTS.md").write_text("# Project rules\n\nRun make test.\n", encoding="utf-8")
    assert run("init", "--agent", "agents") == 0
    assert run("add", "Closures", "--area", "python") == 0
    first = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert run("init", "--agent", "agents") == 0
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8") == first
    assert first.startswith("# Project rules\n\nRun make test.\n")
    assert first.count("lwac:start") == 1
    assert [c["id"] for c in concepts(tmp_path)] == ["closures"]


def test_init_rejects_unknown_agent(run):
    assert run("init", "--agent", "vim") == 2


def test_add_starts_in_box1_due_today(run, tmp_path: Path):
    run("init", "--agent", "agents")
    assert run("add", "HTTP status codes", "--area", "http") == 0
    (c,) = concepts(tmp_path)
    assert (c["id"], c["box"], c["due"], c["history"]) == ("http-status-codes", 1, "2026-12-01", [])
    assert run("add", "HTTP status codes", "--area", "http") == 0
    assert len(concepts(tmp_path)) == 1


def test_record_flow_and_journal(run, tmp_path: Path, capsys):
    run("init", "--agent", "agents")
    run("add", "Git rebase", "--area", "git")
    assert run("record", "git-rebase", "correct", "--commit", "abc1234") == 0
    (c,) = concepts(tmp_path)
    assert (c["box"], c["due"]) == (2, "2026-12-03")
    assert c["history"] == [{"date": "2026-12-01", "result": "correct", "commit": "abc1234"}]
    assert run("record", "git-rebase", "correct", today="2026-12-03") == 0
    assert concepts(tmp_path)[0]["box"] == 3
    capsys.readouterr()
    run("stats")
    assert "known (box 3+): 1" in capsys.readouterr().out
    journal = (tmp_path / "learning" / "journal.md").read_text(encoding="utf-8")
    assert "- 2026-12-01 Recall correct: Git rebase (abc1234)" in journal


def test_record_unknown_id_exits_1(run):
    run("init", "--agent", "agents")
    assert run("record", "nope", "correct") == 1


def test_review_exit_codes(run, capsys):
    run("init", "--agent", "agents")
    assert run("review") == 1
    for name in ("A one", "B two", "C three", "D four"):
        run("add", name, "--area", "python")
    capsys.readouterr()
    assert run("review", "--json") == 0
    assert len(json.loads(capsys.readouterr().out)) == 3


def test_mode_switch_changes_only_marker_block(run, tmp_path: Path, capsys):
    (tmp_path / "CLAUDE.md").write_text("# Mine\n\nKeep this.\n", encoding="utf-8")
    run("init", "--agent", "claude,agents", "--level", "beginner")
    assert run("mode", "explain") == 0
    text = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert text.startswith("# Mine\n\nKeep this.\n\n<!-- lwac:start mode=explain level=beginner -->")
    assert not (tmp_path / "GEMINI.md").exists()
    capsys.readouterr()
    assert run("mode") == 0
    assert capsys.readouterr().out.strip() == "explain"
    assert run("mode", "off") == 0
    assert "Learning mode is off" in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")


def test_mode_without_init_exits_1(run):
    assert run("mode", "guide") == 1


def test_invalid_state_file_exits_2(run, tmp_path: Path, capsys):
    run("init", "--agent", "agents")
    (tmp_path / "learning" / "concepts.json").write_text('{"version": 1, "concepts": [{"id": 3}]}')
    assert run("review") == 2
    assert "concepts[0].id" in capsys.readouterr().err
    (tmp_path / "learning" / "concepts.json").write_text("{not json")
    assert run("stats") == 2
    assert run("init") == 2


def test_anki_export_quoting(run, tmp_path: Path):
    run("init", "--agent", "agents")
    run("add", 'Quotes "and", commas', "--area", "python strings", "--id", "q")
    assert run("export", "--anki") == 0
    text = (tmp_path / "learning" / "anki.csv").read_text(encoding="utf-8")
    assert text.startswith(export.ANKI_HEADER)
    rows = list(csv.reader(io.StringIO(text.split("\n", 4)[4])))
    assert rows[0][0] == 'Explain in your own words: Quotes "and", commas'
    assert rows[0][2] == "lwac python_strings"
