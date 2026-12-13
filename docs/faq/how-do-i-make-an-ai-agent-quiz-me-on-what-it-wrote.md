# How do I make an AI agent quiz me on what it wrote?

Add the learning-mode block to your agent's instruction file with `lwac init`. After each implemented step the block tells the agent to:

1. Explain the change in at most 5 bullets.
2. Track any new concept with `lwac add "<name>" --area <area>`.
3. Ask you 1 or 2 recall questions: "why", "what happens if" or "what would you change to", never yes/no.
4. Record your answer with `lwac record <id> correct|wrong|explained`.

The agent marks an answer `correct` only when you explain the idea in your own words, and `explained` if it had to give you a hint. It never answers its own questions or records a result you did not give.

There is no second model grading you: the agent asks, you answer, `lwac` records.
