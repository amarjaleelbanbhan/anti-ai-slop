---
max_turns: 8
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
tags: [review, code, false-positive]
---

Fix the one-line bug in this function so it does not crash when count is zero. Do not refactor unrelated code or rename functions or variables.

```python
def average_score(total: float, count: int) -> float:
    return total / count
```
