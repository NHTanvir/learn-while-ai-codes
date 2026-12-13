# Changelog

## [Unreleased]

## [0.1.0]

### Added
- `lwac` CLI with `init`, `add`, `record`, `review`, `stats`, `mode`, `journal` and `export` commands.
- Learning-mode block (under 500 words) written into `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/learn-while-ai-codes.mdc` and `.github/copilot-instructions.md`, between `lwac:start` / `lwac:end` markers so your own text is never touched.
- Three modes: `guide` (asks your approach first), `explain` (codes first, then teaches) and `off`.
- Leitner boxes 1 to 5 with review intervals of 1, 2, 4, 8 and 16 days; a concept counts as known at box 3.
- Schema-checked `learning/concepts.json` with atomic saves, and a dated `learning/journal.md` that links steps to commits.
- Anki CSV export with `lwac export --anki`.
- `skills/learn-while-ai-codes/SKILL.md` for agents that load skills.
