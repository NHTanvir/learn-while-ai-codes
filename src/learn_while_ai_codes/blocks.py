"""Render the learning-mode block and insert, replace or remove it in agent files."""

from __future__ import annotations

import re
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

MODES = ("guide", "explain", "off")
LEVELS = ("beginner", "intermediate", "advanced")
AGENT_FILES: dict[str, str] = {
    "agents": "AGENTS.md",
    "claude": "CLAUDE.md",
    "gemini": "GEMINI.md",
    "cursor": ".cursor/rules/learn-while-ai-codes.mdc",
    "copilot": ".github/copilot-instructions.md",
}
CURSOR_HEADER = "---\ndescription: Learning mode from learn-while-ai-codes\nalwaysApply: true\n---\n\n"
END_MARKER = "<!-- lwac:end -->"
BLOCK_RE = re.compile(r"<!-- lwac:start(?P<attrs>[^>]*)-->.*?<!-- lwac:end -->", re.DOTALL)
OFF_TEXT = (
    "## Learning mode (learn-while-ai-codes)\n\n"
    "Learning mode is off. Work normally and do not run `lwac`. "
    "The user can turn it back on with `lwac mode guide` or `lwac mode explain`.\n"
)


@dataclass
class Change:
    path: Path
    action: str


def parse_agents(value: str) -> list[str]:
    """Turn 'all' or a comma list into agent keys, rejecting unknown names."""
    if value == "all":
        return list(AGENT_FILES)
    names = [n.strip() for n in value.split(",") if n.strip()]
    unknown = [n for n in names if n not in AGENT_FILES]
    if unknown or not names:
        raise ValueError(
            f"unknown agent {', '.join(unknown) or value!r}; use all or {', '.join(AGENT_FILES)}"
        )
    return names


def template() -> str:
    return resources.files(__package__).joinpath("block.md").read_text(encoding="utf-8")


def render(mode: str, level: str | None = None) -> str:
    """Return the full marked block for a mode."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {', '.join(MODES)}")
    if mode == "off":
        body = OFF_TEXT
    else:
        body = template().replace("{mode}", mode).replace("{level}", level or "not set")
    attrs = f" mode={mode}" + (f" level={level}" if level else "")
    return f"<!-- lwac:start{attrs} -->\n{body.rstrip()}\n{END_MARKER}"


def read_attrs(text: str) -> dict[str, str] | None:
    """Return the marker attributes of the block in text, or None if absent."""
    match = BLOCK_RE.search(text)
    if not match:
        return None
    return dict(part.split("=", 1) for part in match.group("attrs").split() if "=" in part)


def upsert(text: str, block: str) -> str:
    """Replace the existing block, or append the block after the user's text."""
    if BLOCK_RE.search(text):
        return BLOCK_RE.sub(lambda _: block, text, count=1)
    if not text.strip():
        return block + "\n"
    return text.rstrip("\n") + "\n\n" + block + "\n"


def remove(text: str) -> str:
    return BLOCK_RE.sub("", text, count=1).rstrip("\n") + "\n"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def apply(
    root: Path,
    agents: list[str],
    mode: str,
    level: str | None = None,
    dry_run: bool = False,
    only_existing: bool = False,
) -> list[Change]:
    """Write the block into each agent file; returns what changed or would change."""
    block = render(mode, level)
    changes: list[Change] = []
    for agent in agents:
        path = root / AGENT_FILES[agent]
        old = _read(path)
        if only_existing and read_attrs(old) is None:
            continue
        base = old if old or agent != "cursor" else CURSOR_HEADER
        new = upsert(base, block)
        if new == old:
            changes.append(Change(path, "unchanged"))
            continue
        changes.append(Change(path, "updated" if old else "created"))
        if not dry_run:
            _write(path, new)
    return changes


def current(root: Path) -> dict[str, str] | None:
    """Return the marker attributes from the first agent file that has a block."""
    for rel in AGENT_FILES.values():
        attrs = read_attrs(_read(root / rel))
        if attrs is not None:
            return attrs
    return None
