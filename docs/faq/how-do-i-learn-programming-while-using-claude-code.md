# How do I learn programming while using Claude Code?

Let Claude Code keep writing the code, but change what it does around the code:

1. Install the CLI and turn on learning mode in your project:

   ```
   uv tool install learn-while-ai-codes
   lwac init --agent claude --mode guide
   ```

   This adds a short learning-mode block to `CLAUDE.md` and creates `learning/`.

2. Start a session as usual. Claude now asks how you would approach the task before it writes code, works in small steps, explains each step in 5 bullets or fewer, and asks you 1 or 2 questions about what it just did.

3. Your answers are recorded with `lwac record`. Concepts you get right on separate days move up the Leitner boxes; concepts you miss come back sooner.

4. Next session, Claude runs `lwac review` first and asks up to 3 concepts that are due.

Run `lwac stats` to see how many concepts you know (box 3 or higher). Use `lwac mode explain` when you would rather see code first, and `lwac mode off` when you just need to ship.
