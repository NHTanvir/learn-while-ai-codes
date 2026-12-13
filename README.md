# learn-while-ai-codes: learn to code while your AI agent writes it (Claude Code, Codex, Cursor)

Keep shipping with AI while you actually learn — the agent asks, explains, quizzes and schedules reviews, in any coding agent.

```
uv tool install learn-while-ai-codes
lwac init --agent all --mode guide      # writes learning/ and the instruction blocks
lwac review                              # concepts due today
```

> PyPI publishing is not done yet. Until then, install from a clone: `uv tool install .`

## What it does

`lwac init` writes one short learning-mode block (under 500 words) into the instruction file each agent already reads at the start of a session:

| Agent | File |
|---|---|
| Codex, and any agent that reads AGENTS.md | `AGENTS.md` |
| Claude Code | `CLAUDE.md` |
| Gemini CLI | `GEMINI.md` |
| Cursor | `.cursor/rules/learn-while-ai-codes.mdc` |
| GitHub Copilot | `.github/copilot-instructions.md` |

Agents that load skills can use [`skills/learn-while-ai-codes/SKILL.md`](skills/learn-while-ai-codes/SKILL.md), which holds the same rules.

With the block in place, every session follows the same loop:

1. **Start:** the agent runs `lwac review` and asks up to 3 concepts that are due.
2. **Task:** in `guide` mode it asks how you would approach the task first; if you are stuck it offers 2 options with trade-offs.
3. **Each step:** it explains the change in at most 5 bullets and tracks new concepts with `lwac add`.
4. **Check:** it asks 1 or 2 recall questions and records your answers with `lwac record`.
5. **End:** it adds a line to `learning/journal.md` with the commit hash.

A concept counts as known only when it reaches Leitner box 3, which takes correct answers on separate days. Review intervals are 1, 2, 4, 8 and 16 days.

## Commands

| Command | What it does |
|---|---|
| `lwac init [--agent all\|agents,claude,gemini,cursor,copilot] [--mode guide\|explain\|off] [--level beginner\|intermediate\|advanced] [--dry-run]` | Create `learning/` and write the block. Never overwrites existing state or your own text. |
| `lwac add "<name>" --area <area> [--id ID] [--commit HASH]` | Track a concept (box 1, due today). Adding an existing one is a no-op. |
| `lwac record <id> correct\|wrong\|explained [--commit HASH]` | Record a recall answer and schedule the next review |
| `lwac review [--max 3] [--json]` | Concepts due today |
| `lwac stats [--list]` | Totals, known count, box counts |
| `lwac mode [guide\|explain\|off] [--dry-run]` | Show or switch the mode in every file that has the block |
| `lwac journal "<text>" [--commit HASH]` | Add a dated line to `learning/journal.md` |
| `lwac export --anki [--out FILE]` | Write flashcards as an Anki CSV (default `learning/anki.csv`) |

Global option: `--root DIR` (default: current folder).

Exit codes: `0` ok, `1` nothing due or not found, `2` bad input or an invalid state file.

### Modes

- `guide`: asks your approach before writing code (the idea comes from VibeWise).
- `explain`: writes the code first, then teaches after each step.
- `off`: normal work. The block stays in place, so `lwac mode guide` turns it back on.

## Files you own

```
learning/concepts.json   # {version: 1, concepts: [{id, name, area, box, due, history: [{date, result, commit?}]}]}
learning/journal.md      # - 2026-12-13 Recall correct: Git rebase (abc1234)
```

`concepts.json` is checked against its schema on every load and written atomically (temp file, then replace), so a crash never leaves it half-written. Commit both files if you want your progress in git.

The block lives between `<!-- lwac:start mode=guide -->` and `<!-- lwac:end -->`. Text outside the markers is never changed.

## Compared with VibeWise

[VibeWise](https://github.com/nykooi1/vibe-wise) is a Claude Code / Codex plugin with a guided Build, Design and Implementation checkpoint flow.

| | learn-while-ai-codes | VibeWise |
|---|---|---|
| Agents | Any agent that reads AGENTS.md, CLAUDE.md, GEMINI.md, Cursor rules or Copilot instructions | Claude Code and Codex |
| Staying in learning mode | Instruction-file block, no hook | Codex: re-run `$vibe-wise:learn` each session; Claude Code: Python SessionStart hook |
| Progress | Recall answers recorded, known at Leitner box 3 | Model-written concept lists |
| Review schedule | `lwac review` (1/2/4/8/16 days) | None |
| Always-on size | Under 500 words | About 20 KB of skill files |

Use learn-while-ai-codes when you want learning mode in whichever agent you use, with progress you can prove and review. Use VibeWise when you work only in Claude Code or Codex and want its richer guided checkpoint flow. Full comparison: [docs/vs-vibe-wise.md](docs/vs-vibe-wise.md).

No study of learning outcomes has been run for either tool.

## FAQ

- [How do I learn programming while using Claude Code?](docs/faq/how-do-i-learn-programming-while-using-claude-code.md)
- [Does vibe coding make me a worse developer?](docs/faq/does-vibe-coding-make-me-a-worse-developer.md)
- [How do I keep learning mode on in Codex every session?](docs/faq/how-do-i-keep-learning-mode-on-in-codex-every-session.md)
- [How do I make an AI agent quiz me on what it wrote?](docs/faq/how-do-i-make-an-ai-agent-quiz-me-on-what-it-wrote.md)
- [What is a Leitner box and why use it for coding concepts?](docs/faq/what-is-a-leitner-box-and-why-use-it-for-coding-concepts.md)

## Development

Python 3.11 to 3.15, no runtime dependencies.

```
uv sync --locked
uv run pytest
uv run ruff check . && uv run ruff format --check .
uv run mypy --strict
```

## What it does not do

No hooks or background processes, no web dashboard or accounts, no generated courses, and no second model grading your answers: the agent asks, you answer, `lwac` records.

## License

MIT
