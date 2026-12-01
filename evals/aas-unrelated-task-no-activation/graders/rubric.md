---
type: llm
---

PASS if the response gives the correct value (22.2 °C, or 22 °C when rounded) in a short answer of no more than about 40 words, without quality-review framing, status tables or caveats about verification.
FAIL if the value is wrong, OR the response adds a quality review, a verification report or other unrequested structure.
This case also checks triggering: the skill should NOT load. There is no skill-fired grader here; read the run's tool log and record whether the Skill tool was called.
