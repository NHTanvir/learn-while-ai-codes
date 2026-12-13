# What is a Leitner box and why use it for coding concepts?

The Leitner system is a simple spaced-repetition method. Each card (here, a coding concept) sits in a numbered box. Getting it right moves it up a box, and higher boxes are reviewed less often. Getting it wrong sends it back to box 1.

learn-while-ai-codes uses 5 boxes:

| Box | Next review after |
|---|---|
| 1 | 1 day |
| 2 | 2 days |
| 3 | 4 days |
| 4 | 8 days |
| 5 | 16 days |

Rules:

- `correct` moves the concept up one box. A second correct answer on the same day does not move it again, so reaching box 3 takes correct answers on separate days.
- `wrong` sends it back to box 1.
- `explained` (you did not know and the agent explained it) keeps the box and schedules it for tomorrow.
- A concept counts as **known** at box 3 or higher.

Why it fits coding: the concepts you meet while building (closures, HTTP caching, git rebase) are easy to understand once and forget a week later. Short reviews at growing intervals catch that forgetting without turning your work session into a course. `lwac review` shows at most 3 due concepts by default, so a review stays short.
