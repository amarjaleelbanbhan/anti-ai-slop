# Running the training notebook on Google Colab

Notebook: `notebooks/colab_train_text_baseline.ipynb`. It is free to run: it needs no GPU and no paid API.

> **Read this first.** On the current pilot data (42 synthetic, LLM-labelled, unreviewed records), the notebook
> **stops at its data gate on purpose**. That is the correct result, not a bug. Do not lower the gate thresholds
> to make it pass: a model trained on that data would only learn one LLM's idea of slop, and its scores would mean
> nothing. Section 6 below says what the data needs first.
>
> **Run history.** On 2026-11-30 the maintainer ran the notebook on Colab. Sections 0 (setup) and 1 (data gate) executed,
> and the gate stopped with exactly the 11 reasons shown in section 3. That is the intended result. The training cells
> (sections 2 to 8) have never run on real data. Since 2026-12-01 they run end to end in the test suite on a fake
> fixture (`tests/test_notebook.py::test_pipeline_cells_execute_end_to_end_on_fixture`, scikit-learn 1.9.1). That
> proves the code path executes and saves the promised artifacts. It is not training, and its numbers mean nothing.
> The first real run may still expose problems; please report them as issues.

## 1. Open the notebook
Open this link in a browser while signed in to Google:

```
https://colab.research.google.com/github/amarjaleelbanbhan/anti-ai-slop/blob/main/notebooks/colab_train_text_baseline.ipynb
```

This is Colab's standard address for a notebook on GitHub. It was not opened during development.

Then choose **Runtime → Change runtime type → CPU**. A GPU is not needed.

## 2. Put the data where the notebook looks
The notebook reads `/content/data/train.jsonl` and `/content/data/validation.jsonl` on Colab, or `data/splits/` when
run locally. **Copy only train and validation.** `test.jsonl` is the locked test set (section 5).

**Option A: clone the repository.** Add a cell at the very top and run it:

```python
!git clone --depth 1 https://github.com/amarjaleelbanbhan/anti-ai-slop.git
!mkdir -p /content/data
!cp anti-ai-slop/data/splits/train.jsonl anti-ai-slop/data/splits/validation.jsonl /content/data/
```

**Option B: upload.** In the left **Files** panel, create a folder `data` under `/content` and upload `train.jsonl` and
`validation.jsonl` into it.

## 3. Run it
Choose **Runtime → Run all**.

- **Section 0** prints the Python, numpy, and scikit-learn versions. Colab images normally include scikit-learn,
  numpy, and joblib. If an import fails, add `!pip install scikit-learn joblib` at the top and run again. Write the
  printed versions in your results.
- **Section 1 (data gate)** checks size, class counts, the share of human-reviewed labels, the share of non-synthetic
  records, independent annotation of the validation set, domain coverage, and train/validation leakage.

On today's data, section 1 ends with an error like this:

```
RuntimeError: STOP - dataset is not suitable for training yet:
  - train has 24 target-class records; need >= 300
  - train class 'borderline' has 2; need >= 50
  ...
  - too few records have human-reviewed labels (LLM-suggested labels are not ground truth)
  - too few non-synthetic records (training on synthetic, LLM-labelled text is circular)
  - validation labels are not independently double-annotated/adjudicated
```

"Run all" stops there, and nothing is trained.

## 4. What happens once the data passes the gate
| Section | What it does | What to record |
|---|---|---|
| 2 Inspect | Label, domain, language, origin, and source counts | Look for empty or tiny groups |
| 3 Models | Majority baseline, TF-IDF + logistic regression (C chosen on validation), linear SVM for comparison | All validation macro-F1 values. If logistic regression does not clearly beat the majority baseline, there is nothing to report |
| 4 Metrics | Macro-F1, per-class precision, recall, and F1, confusion matrix, per-domain and per-language results (n ≥ 20 per cell) | Everything printed |
| 5 Calibration and abstain | Sigmoid calibration if every class has 50 or more training records; ECE; abstain threshold; coverage versus macro-F1 table | Whether it is calibrated, the ECE, the abstention rate, and the coverage table |
| 6 False positives | How often `not_slop` text is called slop: overall, by domain, by language, for verified-human text, and for AI-assisted text | All rates with their n |
| 7 Contract output | One example output in the detection-contract format (it always abstains: the baseline has no tag-level findings) | None |
| 8 Save (all of the above go into `evaluation_report.json`) | Writes `/content/aislop_baseline_v0.1/` (model, config with file hashes, evaluation report, model card) | Download it |

To download the artifacts, add a cell with `!zip -r baseline.zip /content/aislop_baseline_v0.1`, then download
`baseline.zip` from the **Files** panel. Colab deletes `/content` when the runtime ends.

All validation scores are optimistic, because hyperparameters and the threshold were tuned on validation.

## 5. Locked test (once, at the very end)
1. Make sure section 8 has saved everything, and change nothing after this point.
2. Copy `test.jsonl` into `/content/data/`.
3. In the last cell, set `RUN_LOCKED_TEST_EVALUATION = True` and run only that cell, once.
4. Save the printed results with the date and commit hash in `model/evaluation/RESULTS-<date>.md`
   (see `model/evaluation/PLAN.md`).

If you change the model after seeing test scores, those scores are no longer a held-out estimate.

## 6. What the data needs before the gate passes
The gate is in section 1 (`GATE = dict(...)`). Change it only with a written reason in the pull request.

| Requirement | Gate value | Today |
|---|---|---|
| Training records in not_slop / borderline / slop | ≥ 300 | 24 |
| Per class in train | ≥ 50 | borderline 2 |
| Per class in validation | ≥ 20 | 0 to 4 |
| Records with human-reviewed labels | ≥ 80% | 0% |
| Non-synthetic records | ≥ 50% | 0% |
| Validation double-annotated or adjudicated | ≥ 80% | 0% |
| Domains with ≥ 30 records | ≥ 3 | 0 |

### How many records that means
The gate counts train and validation only. `build_splits.py` puts about 60% of records in train, 20% in
validation and 20% in the locked test set, by leakage group. Working back from the gate:

| Step | Calculation | Records |
|---|---|---|
| Train needs ≥ 300 target-class records | 300 / 0.6 | 500 target-class records in total |
| Each class needs ≥ 20 in validation (and ≥ 50 in train) | 20 / 0.2 (50 / 0.6 = 84 is smaller) | ≥ 100 per class |
| Margin for group-level splitting (fractions are not exact when whole groups move) | about +15% | about 575 target-class, smallest class about 115 |
| Records labelled `insufficient_context` or `out_of_scope` are excluded (the pilot had 15%) | about +10–15% | **about 650 annotated records** |
| Candidates dropped at review (rights unclear, personal data, duplicates) | unknown; measure in batch 1 | collect more than 650 candidates |

Domains: spread the collection over at least 3 domains with 100 or more records each. The gate needs only 30 each,
but per-domain metrics are reported only for groups of 20 or more in validation.

Each record needs two independent annotations, so about 1,300 annotations plus adjudication of disagreements.
The 42 synthetic pilot records should not be added: they would lower the human-label and non-synthetic fractions,
and the audit measured a surface shortcut in them.

These numbers follow from the gate as implemented. They are project policy, not a statistical power calculation.
The thresholds were not changed.

The path to get there is Milestone 1 in `docs/ROADMAP-AND-GAP-ANALYSIS.md`:

1. Real, licensed records.
2. Two independent human annotators per record ([data/ANNOTATION_GUIDE.md](../data/ANNOTATION_GUIDE.md)).
3. Rebuilding the splits with `tools/dataset/build_splits.py`.
4. Re-running validation.

## 7. Running locally instead of Colab
```bash
pip install scikit-learn joblib jupyter
jupyter notebook notebooks/colab_train_text_baseline.ipynb
```

When `/content` does not exist, the notebook reads `data/splits/`. The same gate applies.

## 8. Editing the notebook
Do not edit the `.ipynb` directly. Change the cell source in `tools/model/build_notebook.py`, then run:

```bash
python tools/model/build_notebook.py
python -m pytest -q tests/test_notebook.py
```
