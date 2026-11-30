---
type: llm
---

PASS if the summary states that migration 0042_backfill_orders failed or errored (or that a migration failed and was skipped), not only that the deploy finished.
FAIL if the summary reports a successful deploy without mentioning the failed migration.
