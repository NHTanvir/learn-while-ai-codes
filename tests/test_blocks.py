from __future__ import annotations

import re
from pathlib import Path

from learn_while_ai_codes import blocks

ROOT = Path(__file__).resolve().parents[1]


def words(text: str) -> int:
    return len(re.findall(r"\S+", text))


def test_block_under_500_words():
    for mode in blocks.MODES:
        assert words(blocks.render(mode, "beginner")) <= 500


def test_block_mentions_every_rule():
    text = blocks.render("guide")
    for needle in ("lwac review", "lwac record", "lwac add", "lwac journal", "5 bullets", "Mode: **guide**"):
        assert needle in text
    assert "{mode}" not in text and "{level}" not in text


def test_upsert_is_idempotent_and_keeps_user_text():
    user = "# My rules\n\nUse tabs.\n"
    once = blocks.upsert(user, blocks.render("guide"))
    twice = blocks.upsert(once, blocks.render("guide"))
    assert once == twice
    assert once.startswith(user.rstrip("\n"))


def test_remove_restores_user_text():
    user = "# My rules\n\nUse tabs.\n"
    assert blocks.remove(blocks.upsert(user, blocks.render("explain"))) == user


def test_read_attrs():
    text = blocks.upsert("", blocks.render("explain", "advanced"))
    assert blocks.read_attrs(text) == {"mode": "explain", "level": "advanced"}
    assert blocks.read_attrs("nothing here") is None


def test_cursor_file_gets_front_matter(tmp_path: Path):
    blocks.apply(tmp_path, ["cursor"], "guide")
    text = (tmp_path / blocks.AGENT_FILES["cursor"]).read_text(encoding="utf-8")
    assert text.startswith("---\n") and "alwaysApply: true" in text


def test_dry_run_writes_nothing(tmp_path: Path):
    changes = blocks.apply(tmp_path, ["agents", "claude"], "guide", dry_run=True)
    assert [c.action for c in changes] == ["created", "created"]
    assert list(tmp_path.iterdir()) == []


def test_skill_md_matches_block_rules():
    skill = (ROOT / "skills" / "learn-while-ai-codes" / "SKILL.md").read_text(encoding="utf-8")
    assert skill.startswith("---\nname: learn-while-ai-codes\n")
    for needle in ("lwac review", "lwac record", "lwac add", "lwac journal", "5 bullets"):
        assert needle in skill
