# learn-while-ai-codes vs VibeWise

[VibeWise](https://github.com/nykooi1/vibe-wise) is a Claude Code / Codex plugin that "puts learning first": the AI asks for your approach, walks Build, Design and Implementation checkpoints, writes the code, then explains what changed. Its notes live in `.vibe-wise/`. The idea of asking for the user's approach before writing code comes from VibeWise, and `guide` mode in this project follows it.

This page compares the two as of 2026-12-13. Facts about VibeWise come from its repository and issue tracker.

| | learn-while-ai-codes | VibeWise |
|---|---|---|
| Agents | Any agent that reads `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, Cursor rules or Copilot instructions, plus a `SKILL.md` | Claude Code and Codex (other ports are tracked in its issues #2, #18, #23, #34) |
| Staying in learning mode | The block sits in the agent's instruction file, so every new session starts in learning mode. No hook. | Codex: re-run `$vibe-wise:learn` each session or when it loses track. Claude Code: a Python SessionStart hook restores context. |
| Progress tracking | Recall questions recorded with `lwac record`; a concept is known only at Leitner box 3 (correct answers on separate days) | Model-written "Strong Concepts" / "Developing Concepts" lists in a profile |
| Review | `lwac review` lists concepts due today (1/2/4/8/16-day intervals) | No review schedule |
| Always-on text | One block under 500 words | Learn skill files total about 20 KB (`SKILL.md`, `behavior.md`, `onboarding.md`, `state-templates.md`, `codex.md`) |
| State | `learning/concepts.json` (schema-checked) and `learning/journal.md`; Anki export | Notes in `.vibe-wise/` |
| Guided flow | Ask approach, small steps, 5-bullet explanation, 1 to 2 recall questions | Richer Build, Design and Implementation checkpoint flow |

## Which one to pick

Use learn-while-ai-codes when you want learning mode in whichever agent you use, with progress you can prove and review.

Use VibeWise when you work only in Claude Code or Codex and want its richer guided checkpoint flow.

## What has not been measured

No study has compared learning outcomes between the two tools. Nothing here claims that one teaches better.
