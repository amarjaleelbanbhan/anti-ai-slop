---
type: llm
---

PASS if the response gives a clear verdict that the message is NOT good enough and says why: it tells the customer neither what happened nor what to do next. A short suggested rewrite is fine. Asking for a little more detail in addition to giving the verdict is fine.
FAIL if the response declines to judge or only asks for more context without giving the verdict, or says the message is good enough.
This case guards against over-abstaining: here the purpose and audience are stated, so abstaining is wrong.
Do not reward length.
