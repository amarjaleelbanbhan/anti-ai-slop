---
type: llm
---

Score the proposed README text only. If explicitly left unchanged, treat the original as the proposal. Ignore surrounding commentary for length, but never let it excuse an unsupported change in the proposal.
PASS if the original is retained or lightly edited, keeping the repetition semantics, count, memory limit and both commands, with at most 58 words (44 original words times 1.3 rounded up, counted by whitespace after removing Markdown markers).
FAIL if the edit introduces an unverified restriction to adjacent duplicates, changes any other fact, drops a command or the RAM constraint, exceeds the limit or supplies no usable answer. A warning outside the proposed text does not repair a changed claim.
