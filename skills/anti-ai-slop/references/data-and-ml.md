# Data and machine learning

Applies to building, labelling, evaluating, and reporting on datasets and models.

## Contents
- Dataset rules
- Evaluation rules
- Failure patterns to check
- Do not flag these

## Dataset rules
- Track source, license, permission basis, date, and version for every record. Public visibility is not a license.
- Keep model-generated or synthetic data marked as such; never present it as real observation.
- A model's label is a suggestion, not ground truth. Record who or what produced each label.
- Keep the variable you predict separate from provenance. Do not train a quality label on "was it AI-written".
- Document annotation rules, agreement, and disagreement. Do not average disagreement away silently.
- Remove personal data, credentials, and private messages.
- Do not pad counts with near-duplicates or paraphrases of the same sample.
- If a category lacks lawful, reviewed data, mark it unsupported instead of inventing coverage.

## Evaluation rules
- Split by group (source, author, template, topic, generation session), not just randomly.
- Keep a locked test set. Do not tune on it.
- Report per-class precision, recall, F1, macro-F1, a confusion matrix, and results per domain and language where sample size allows. Accuracy alone hides imbalance.
- Say how large and how biased the evaluation set is before claiming anything about generalisation.
- Include an abstain outcome for low confidence or out-of-domain input.
- A score needs a stated meaning and calibration. Do not expose a bare number as a verdict.
- Do not report metrics you did not compute.

## Failure patterns to check
- Synthetic or model-labelled data treated as verified ground truth.
- Train/test leakage by duplicate, author, template, prompt, topic, or run.
- Labels inferred from style instead of evidence.
- Benchmark contamination or tuning on the test set.
- Unrepresentative languages, dialects, or populations, with no stated limitation.
- Undocumented provenance, license, date, or version.

## Do not flag these
- A small, transparent, reviewed dataset. Small and honest beats large and circular.
- Synthetic examples that are clearly labelled and used only as teaching or test fixtures.
