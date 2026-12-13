# How do I keep learning mode on in Codex every session?

Codex reads `AGENTS.md` at the start of every session. Put the learning-mode rules there and there is nothing to re-run:

```
lwac init --agent agents --mode guide
```

The block is written between `<!-- lwac:start mode=guide -->` and `<!-- lwac:end -->`. Anything else in `AGENTS.md` stays as you wrote it, and running `lwac init` again changes nothing.

To switch modes for every agent file that has the block:

```
lwac mode explain   # code first, then teach
lwac mode off       # normal work
lwac mode guide     # ask my approach first
lwac mode           # print the current mode
```

No hook, daemon or session-start script is involved; the instruction file does the work.
