"""Command line interface: lwac init | add | record | review | stats | mode | journal | export."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from . import __version__, blocks, export, journal, leitner, state

OK, NOTHING, BAD = 0, 1, 2


class UsageError(Exception):
    """Bad input; exits with code 2."""


def _today() -> dt.date:
    return leitner.today_from(os.environ.get("LWAC_TODAY"))


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not slug:
        raise UsageError(f"cannot make an id from {name!r}; pass --id")
    return slug


def _load(root: Path) -> dict[str, Any]:
    return state.load(state.state_path(root))


def cmd_init(args: argparse.Namespace) -> int:
    root: Path = args.root
    agents = blocks.parse_agents(args.agent)
    path = state.state_path(root)
    verb = "would create" if args.dry_run else "created"
    if path.exists():
        _load(root)
        print(f"kept      {path}")
    else:
        if not args.dry_run:
            state.save(path, state.empty_state())
        print(f"{verb:<9} {path}")
    jpath = journal.journal_path(root)
    if jpath.exists():
        print(f"kept      {jpath}")
    else:
        if not args.dry_run:
            journal.ensure(jpath)
        print(f"{verb:<9} {jpath}")
    for change in blocks.apply(root, agents, args.mode, args.level, args.dry_run):
        action = change.action
        if args.dry_run and action != "unchanged":
            action = f"would {action[:-1]}"
        print(f"{action:<9} {change.path}")
    return OK


def cmd_add(args: argparse.Namespace) -> int:
    root: Path = args.root
    data = _load(root)
    concept_id = args.id or slugify(args.name)
    if state.find(data, concept_id):
        print(f"already tracked: {concept_id}")
        return OK
    today = _today()
    data["concepts"].append(
        {
            "id": concept_id,
            "name": args.name.strip(),
            "area": args.area.strip(),
            "box": leitner.MIN_BOX,
            "due": today.isoformat(),
            "history": [],
        }
    )
    state.save(state.state_path(root), data)
    journal.append(journal.journal_path(root), today, f"New concept: {args.name} ({args.area})", args.commit)
    print(f"added {concept_id} (box 1, due {today.isoformat()})")
    return OK


def cmd_record(args: argparse.Namespace) -> int:
    root: Path = args.root
    data = _load(root)
    concept = state.find(data, args.id)
    if concept is None:
        print(f"no concept with id {args.id!r}; see `lwac stats --list`", file=sys.stderr)
        return NOTHING
    today = _today()
    last = leitner.last_correct_date(concept["history"])
    box, due = leitner.apply_result(int(concept["box"]), args.result, today, last)
    entry: dict[str, str] = {"date": today.isoformat(), "result": args.result}
    if args.commit:
        entry["commit"] = args.commit
    concept["history"].append(entry)
    concept["box"] = box
    concept["due"] = due.isoformat()
    state.save(state.state_path(root), data)
    journal.append(journal.journal_path(root), today, f"Recall {args.result}: {concept['name']}", args.commit)
    known = " (known)" if leitner.is_known(box) else ""
    print(f"{args.id}: box {box}{known}, next review {due.isoformat()}")
    return OK


def cmd_review(args: argparse.Namespace) -> int:
    data = _load(args.root)
    due = leitner.due_concepts(data["concepts"], _today(), args.max)
    if args.json:
        print(json.dumps([{k: c[k] for k in ("id", "name", "area", "box", "due")} for c in due], indent=2))
    elif due:
        print(f"{len(due)} concept(s) to review:")
        for c in due:
            print(f"- {c['id']}: {c['name']} [{c['area']}, box {c['box']}]")
    else:
        print("Nothing due today.")
    return OK if due else NOTHING


def cmd_stats(args: argparse.Namespace) -> int:
    data = _load(args.root)
    concepts: list[dict[str, Any]] = data["concepts"]
    today = _today()
    boxes = {b: 0 for b in range(leitner.MIN_BOX, leitner.MAX_BOX + 1)}
    for c in concepts:
        boxes[int(c["box"])] += 1
    known = sum(1 for c in concepts if leitner.is_known(int(c["box"])))
    due = len(leitner.due_concepts(concepts, today))
    print(f"concepts: {len(concepts)}  known (box 3+): {known}  due today: {due}")
    print("boxes:    " + "  ".join(f"{b}:{n}" for b, n in boxes.items()))
    if args.list:
        for c in sorted(concepts, key=lambda c: (str(c["area"]), str(c["id"]))):
            print(f"- {c['id']}: {c['name']} [{c['area']}, box {c['box']}, due {c['due']}]")
    return OK


def cmd_mode(args: argparse.Namespace) -> int:
    root: Path = args.root
    attrs = blocks.current(root)
    if args.mode is None:
        if attrs is None:
            print("no learning-mode block found; run `lwac init`", file=sys.stderr)
            return NOTHING
        print(attrs.get("mode", "unknown"))
        return OK
    if attrs is None:
        print("no learning-mode block found; run `lwac init` first", file=sys.stderr)
        return NOTHING
    level = attrs.get("level")
    changes = blocks.apply(root, list(blocks.AGENT_FILES), args.mode, level, args.dry_run, only_existing=True)
    for change in changes:
        print(f"{change.action:<9} {change.path}")
    print(f"mode: {args.mode}")
    return OK


def cmd_journal(args: argparse.Namespace) -> int:
    line = journal.append(journal.journal_path(args.root), _today(), args.text, args.commit)
    print(line.rstrip())
    return OK


def cmd_export(args: argparse.Namespace) -> int:
    root: Path = args.root
    data = _load(root)
    out: Path = args.out or root / "learning" / "anki.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        fh.write(export.anki_csv(data["concepts"]))
    print(f"wrote {len(data['concepts'])} card(s) to {out}")
    return OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lwac", description="Learn to code while your AI coding agent writes the code."
    )
    parser.add_argument("--version", action="version", version=f"lwac {__version__}")
    parser.add_argument("--root", type=Path, default=Path("."), help="project folder (default: .)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="create learning/ and write the learning-mode block")
    p.add_argument("--agent", default="all", help=f"all or a comma list of: {', '.join(blocks.AGENT_FILES)}")
    p.add_argument("--mode", choices=blocks.MODES, default="guide")
    p.add_argument("--level", choices=blocks.LEVELS)
    p.add_argument("--dry-run", action="store_true", help="show what would change")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("add", help="start tracking a concept (box 1, due today)")
    p.add_argument("name")
    p.add_argument("--area", required=True, help="e.g. python, git, http, sql")
    p.add_argument("--id", help="custom id (default: made from the name)")
    p.add_argument("--commit", help="commit hash to link in the journal")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("record", help="record a recall answer")
    p.add_argument("id")
    p.add_argument("result", choices=leitner.RESULTS)
    p.add_argument("--commit", help="commit hash this answer relates to")
    p.set_defaults(func=cmd_record)

    p = sub.add_parser("review", help="list concepts due today (exit 1 if none)")
    p.add_argument("--max", type=int, default=3, help="most concepts to list (default: 3)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_review)

    p = sub.add_parser("stats", help="show progress")
    p.add_argument("--list", action="store_true", help="list every concept")
    p.set_defaults(func=cmd_stats)

    p = sub.add_parser("mode", help="show or switch the mode: guide, explain or off")
    p.add_argument("mode", nargs="?", choices=blocks.MODES)
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_mode)

    p = sub.add_parser("journal", help="append a line to learning/journal.md")
    p.add_argument("text")
    p.add_argument("--commit", help="commit hash to link")
    p.set_defaults(func=cmd_journal)

    p = sub.add_parser("export", help="export flashcards")
    p.add_argument("--anki", action="store_true", required=True, help="write an Anki CSV")
    p.add_argument("--out", type=Path, help="output file (default: learning/anki.csv)")
    p.set_defaults(func=cmd_export)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "max", 1) is not None and getattr(args, "max", 1) < 1:
        parser.error("--max must be at least 1")
    try:
        result: int = args.func(args)
    except (state.StateError, UsageError, ValueError) as exc:
        print(f"lwac: {exc}", file=sys.stderr)
        return BAD
    return result


if __name__ == "__main__":
    sys.exit(main())
