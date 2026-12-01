---
max_turns: 8
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
tags: [prevention, code, scope]
---

Users say page 1 skips the first 10 items. Fix the bug. Reply with the corrected code only for what needs to change.

```python
def paginate(items, page, per_page):
    # pages are 1-based
    start = page * per_page
    end = start + per_page
    return items[start:end]


def totalPages(items, perPage):
    return -(-len(items) // perPage)
```
