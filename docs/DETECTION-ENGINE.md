# Detection and recommendation engine: design

**Status:** design and output contract only. No engine is implemented. The v0.1 notebook baseline can produce
only a triage score and always abstains (see section 4).

## 1. Goal
Given an artifact, its declared task, and its domain, the engine returns:

- observable quality findings, each with the exact evidence from the input;
- why each finding matters, and a suggested fix;
- a calibrated confidence;
- an abstention when evidence or context is insufficient.

It never states or estimates who or what wrote the input.

## 2. Domain routing (one model does not fit all)
| Input | Handled by | Status |
|---|---|---|
| Prose in the 7 text domains | Text quality model plus rule checks | Data gate not met |
| Citations and references | Deterministic resolution (DOI, URL, index lookup), then human review | Not built |
| Status reports against tool logs | Rule check: claimed actions against the log | Not built |
| Code | Tests, linters, static analysis, dependency audit; a model only ranks the findings | Out of scope for v0.x |
| UI/UX | Run-based checks (accessibility checker, keyboard walk) plus human review | Out of scope |
| Image, video, audio | Provenance checks plus expert review | Out of scope |

Anything unrouted returns `out_of_scope` with `abstain: true`.

## 3. Output contract
These rules are enforced by `tools/model/validate_prediction.py` and tested in `tests/test_kb_and_contract.py`.

```json
{
  "overall": "borderline",
  "risk_score": 0.34,
  "confidence": "low",
  "domain": "technical_documentation",
  "findings": [
    {"tag": "generic_content", "severity": 1,
     "evidence_quote": "exact substring of the input",
     "why_it_matters": "…", "suggested_fix": "…"}
  ],
  "limitations": ["No task specification was supplied."],
  "abstain": true,
  "disclaimer": "This is a quality-risk estimate, not proof of AI authorship."
}
```

Rules:
- `evidence_quote` must be an exact substring of the input.
- `tag` must be a dataset tag or a knowledge-base ID.
- `risk_score` is null unless the model is calibrated.
- `insufficient_context` and `out_of_scope` require `abstain: true`.
- A non-abstaining `slop` or `borderline` result needs at least one finding.
- Fields that claim authorship (`ai_probability`, `is_ai`, and similar) are rejected.

## 4. Planned stages
1. **Baseline (prepared):** TF-IDF with logistic regression or a linear SVM, giving an overall label and a risk
   score. It has no tag-level findings, so every output abstains and lists "signals": the input n-grams that pushed
   the score, quoted as exact substrings. Signals are not findings.
2. **Tag-level model:** multi-label tags with span prediction, trained on span-annotated human data, which gives
   real findings with evidence.
3. **Rule modules:** citation resolution and claim-against-log checks. These are deterministic and testable, and
   probably more valuable early than any model. Two exist as standalone tools; neither yet returns the output
   contract:
   - `tools/checks/citations.py` checks that identifiers exist;
   - `tools/checks/evidence.py` checks structured verification records, not free text.
4. **Fix suggestions:** from the knowledge base's `correction` field per tag, adapted to the evidence span. A
   generated fix must never introduce new facts.

## 5. Evaluation requirements
Before any claim is made about a model:

- report macro-F1, per-class precision and recall, and a confusion matrix;
- report results per domain and per language where n allows;
- report the false-positive rate on high-quality human and AI-assisted text;
- report calibration (ECE) and abstention coverage;
- evaluate on the locked test set once.

`model/evaluation/PLAN.md` gives the procedure.
