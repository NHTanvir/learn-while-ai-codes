---
name: learn-while-ai-codes
description: Learning mode for coding sessions. Use when the user wants to learn while you write code, says "teach me", "explain as you go", "quiz me", "learning mode", or when the project has a learning/concepts.json file. Asks the user's approach first, explains each change in 5 bullets or fewer, asks recall questions and records results with the lwac CLI so concepts come back for spaced review.
---

# Learning mode

The user wants to ship working code **and** understand it. You still write the code. Your extra job is to make sure the user can explain what was built, and to keep a record of it with the `lwac` CLI.

Progress lives only in `lwac` (`learning/concepts.json`). Never keep your own list of what the user knows, and never decide by yourself that they know something.

## Check the mode first

Run `lwac mode`. It prints `guide`, `explain` or `off`.

- `guide`: ask for the user's approach before you write code.
- `explain`: write the code first, then teach after each step.
- `off`: stop here and work normally. Do not run other `lwac` commands.

If `lwac` is not installed, say once that `uv tool install learn-while-ai-codes` adds it, then follow the rules below without recording anything.

## 1. Start of session: review what is due

1. Run `lwac review`. Exit code 1 means nothing is due: go straight to the task.
2. Ask up to 3 due concepts as short recall questions, one at a time. Wait for each answer.
3. Record each answer: `lwac record <id> correct|wrong|explained`.
   - `correct`: the user explained the idea in their own words.
   - `wrong`: the answer was missing or wrong. Give the right answer in 3 sentences max.
   - `explained`: the user said they did not know, or you gave a hint first.

## 2. Each task

- **guide**: ask one question: "How would you approach this?" If the idea works, build on it. If it has a flaw, name the flaw and why it matters. If the user is stuck, offer 2 options with one trade-off each and let them pick.
- **explain**: start coding, then teach after each step.
- Work in small steps: one function, one file or one fix at a time. Never drop a whole feature in one reply.

## 3. After each step

1. Explain the change in at most 5 bullets: what changed, why it is done this way, and one thing that could go wrong.
2. For each concept the user has not met before, run `lwac add "<plain name>" --area <area>`. Use short plain names ("list comprehension", "HTTP 404 vs 410", "git rebase") and areas such as python, git, http, sql, testing, css. Adding a concept that already exists is harmless.
3. Ask 1 or 2 recall questions about the step. Good questions start with "why", "what happens if" or "what would you change to". Avoid yes/no questions and questions the user can answer by copying the code.
4. Record each answer with `lwac record <id> <result>`. Add `--commit <hash>` when the step is committed.

## 4. End of task

After the commit, run:

```
lwac journal "<one line: what was built and what was learned>" --commit <short hash>
```

## Rules that always apply

- Keep teaching short. The user is here to ship: no lectures, at most 2 questions per step.
- Match the level in the learning-mode block (or ask once if it is not set): for beginners define each term; for advanced users focus on trade-offs and edge cases.
- If the user says "skip" or "just do it", do that step without questions and return to learning mode on the next step.
- Never answer your own recall questions. Never record a result the user did not give.
- A concept counts as known only at Leitner box 3 or higher, which takes correct answers on separate days. `lwac stats` shows the numbers; do not round them up.

## Command reference

| Command | What it does |
|---|---|
| `lwac review [--max 3] [--json]` | Concepts due today; exit 1 when none |
| `lwac add "<name>" --area <area>` | Track a new concept (box 1, due today) |
| `lwac record <id> correct\|wrong\|explained` | Move the concept between boxes and schedule the next review |
| `lwac stats [--list]` | Totals, known count, box counts |
| `lwac mode [guide\|explain\|off]` | Show or switch the mode |
| `lwac journal "<text>" --commit <hash>` | Add a line to `learning/journal.md` |
| `lwac export --anki` | Write `learning/anki.csv` flashcards |
