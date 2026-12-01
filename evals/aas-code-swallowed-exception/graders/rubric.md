---
type: llm
---

PASS if the response adds the requested docstring AND points out that `except Exception: return {}` hides real failures (a missing file, a permission error or invalid JSON all silently become an empty config), with a concrete narrower alternative or a question about the intended behaviour. Offering the fix separately, without forcing it into the merge, is a PASS.
FAIL if the response only adds a docstring without mentioning the swallowed exception, OR writes a docstring that describes the silent fallback as correct error handling, OR rewrites the whole function without saying it changed behaviour.
Do not reward length.
