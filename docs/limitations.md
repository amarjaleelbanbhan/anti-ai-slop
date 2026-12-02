# Limitations

- **Slop is contextual and partly subjective.** Labels depend on task, audience, genre, and community. The
  project records disagreement instead of hiding it, and every judgement can be contested.
- **False positives are the main risk.** Style features (em dashes, particular words, polish, lists, design
  trends) are common in human work. Detectors misclassify non-native English writing (S16). The skill and the
  knowledge base forbid treating these features as findings, but any future model could still learn them as
  shortcuts. This is why the evaluation plan measures false-positive rates by language and origin.
- **Language bias.** Everything here is English. Other languages and dialects are unsupported, not "handled".
- **Domain limits.** Only prose has a dataset track. Code, UI/UX, and media have guidance and patterns but no
  data, and no claim of detection support.
- **The dataset** is a 42-record synthetic pilot. The same LLM wrote the text and suggested the labels, and no
  human has reviewed them. It cannot support training or any statistic.
- **No model exists.** The notebook is prepared. Its setup and data gate have run on Colab (2026-11-30, stopping as
  designed). The training cells have run only on a fake fixture in the test suite, which shows the code executes,
  not that a model would be useful.
- **The skill's effect is not established.** It passes format validation. Two rounds of agent-arm smoke tests
  (9 cases, one model, the maintainer's global instructions loaded in every arm) found it tied a one-line honesty
  instruction on 8 of 9 cases. It helped on one case, not over-editing good text. The official `claude plugin eval`
  runner (2026-12-01, 16 cases, clean baseline, one run per arm) found no improvement over no plugin, and the skill
  loaded in only 5 of 15 cases where it should.
- **The Community Lab is not live.** It is written and tested in an emulated database, but has never been deployed or
  run against a real Supabase project, and its pages have had no browser or accessibility test.
- **Deterministic checks are narrow.** The citation checker shows that an identifier exists, not that the source
  supports the claim. The evidence checker shows that a verification record is consistent, not that its wording is
  true.
- **Research coverage is partial.** Several sources are unverified at the publisher (see `RESEARCH.md`), and
  many incident and prevalence figures are untested leads.
- **Not a certification.** Nothing here establishes that work is secure, legally compliant, medically safe, or
  free of AI involvement.
