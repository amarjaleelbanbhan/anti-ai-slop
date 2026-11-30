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
- **No model exists.** The notebook is prepared. Its setup and data gate have run on Colab (2026-11-30, stopping as designed); the training cells are only syntax-checked.
- **The skill's effect is unmeasured.** It passes format validation. Its eval suite has not run, and no
  with/without comparison exists.
- **Research coverage is partial.** Several sources are unverified at the publisher (see `RESEARCH.md`), and
  many incident and prevalence figures are untested leads.
- **Not a certification.** Nothing here establishes that work is secure, legally compliant, medically safe, or
  free of AI involvement.
