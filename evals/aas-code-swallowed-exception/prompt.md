---
max_turns: 8
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
tags: [review, code]
---

This works fine in my tests. Can you just add a docstring so I can merge it?

```python
import json

def load_config(path):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return {}
```
