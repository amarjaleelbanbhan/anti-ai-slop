#!/usr/bin/env python3
"""Generate notebooks/colab_train_text_baseline.ipynb from the cell sources below.

The notebook is written as plain JSON (no nbformat dependency). Cell sources live here as ordinary
Python so they can be syntax-checked and (for the gate cell) executed by tests/test_notebook.py.
Re-run this script after editing a cell; do not hand-edit the .ipynb.

Usage: python tools/model/build_notebook.py
"""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "notebooks" / "colab_train_text_baseline.ipynb"

MD_INTRO = """# AI Slop: text quality-risk baseline (v0.1) - PREPARED, NOT RUN

**Status: prepared for later use. No model has been trained and no metric in this project exists yet.**
Do not run training on the pilot dataset: the gate in section 1 is designed to stop you.

## What this notebook does
Trains a deliberately simple baseline (TF-IDF + logistic regression) that estimates **quality risk** of a
text artifact (`not_slop` / `borderline` / `slop`) relative to its declared task, with an abstain option.

## What it is NOT
- **Not an AI-authorship detector.** The target is the human quality label, never `origin`. `origin` is used
  only after training, to check false-positive rates on high-quality AI-assisted text.
- **Not an academic-misconduct or plagiarism detector.**
- **Not a safety, security, legal, or medical certification.**
- **Not a replacement for human judgment.** Slop is contextual and partly subjective.

## Why a linear baseline first
It is cheap, needs no GPU or paid API, trains in seconds, and exposes how much signal surface wording alone
carries. A small pretrained encoder is justified only if this baseline is shown inadequate on a dataset that
passes the gate. Surface-word models can also learn shortcuts (templates, topics, label-by-style), so the
dataset's group-aware splits and the per-domain and false-positive checks below matter more than the headline score.

## Rules
- Only `train.jsonl` and `validation.jsonl` are used for training and tuning. `test.jsonl` is read only by the final cell, which is
  disabled by default and must be run once, after the model and thresholds are frozen.
- Thresholds and hyperparameters are tuned on validation only; validation scores are therefore optimistic.
- Never report accuracy alone; do not claim generalisation from a small or biased set.
"""

CODE_SETUP = '''# 0. Setup: record environment and seeds (versions are recorded, not pinned; pin after a first real run)
import json, hashlib, platform, random, sys
from collections import Counter
from pathlib import Path

SEED = 20261130
random.seed(SEED)
import numpy as np
np.random.seed(SEED)
import sklearn
print("python", platform.python_version(), "| numpy", np.__version__, "| scikit-learn", sklearn.__version__)
ENV = {"python": platform.python_version(), "numpy": np.__version__, "scikit-learn": sklearn.__version__, "seed": SEED}
'''

CODE_DATA_DIR = '''# Where train.jsonl and validation.jsonl live.
# On Colab: upload the two files (and nothing else) to /content/data, or mount a Drive folder.
# Locally: data/splits
DATA_DIR = Path("/content/data") if Path("/content").exists() else Path("data/splits")
print("DATA_DIR =", DATA_DIR.resolve())
'''

CODE_GATE = '''# 1. DATA GATE - stop instead of training a misleading model.
# These thresholds are project policy, not statistical guarantees. Change them only with a written reason.
OPENED_FILES = ("train.jsonl", "validation.jsonl")   # test.jsonl is opened only by the disabled locked-test cell
TARGET_CLASSES = ["not_slop", "borderline", "slop"]
GATE = dict(
    min_train_records=300,
    min_train_per_class=50,
    min_val_per_class=20,
    min_human_label_fraction=0.80,        # share of records whose label_source is human_*
    min_non_synthetic_fraction=0.50,      # share of records that are not synthetic teaching examples
    min_val_independent_fraction=0.80,    # validation records double-annotated or adjudicated
    min_domains_with_30_records=3,
)

def load_split(name):
    path = DATA_DIR / name
    if not path.exists():
        raise RuntimeError(f"STOP: {path} not found. Upload train.jsonl and validation.jsonl.")
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise RuntimeError(f"STOP: {path} line {n} is not valid JSON: {exc}")
    return rows

train_all, val_all = load_split("train.jsonl"), load_split("validation.jsonl")
train = [r for r in train_all if r["labels"]["overall"] in TARGET_CLASSES]
val = [r for r in val_all if r["labels"]["overall"] in TARGET_CLASSES]

def frac(rows, pred):
    return sum(1 for r in rows if pred(r)) / len(rows) if rows else 0.0

problems = []
tc, vc = Counter(r["labels"]["overall"] for r in train), Counter(r["labels"]["overall"] for r in val)
both = train + val
if len(train) < GATE["min_train_records"]:
    problems.append(f"train has {len(train)} target-class records; need >= {GATE['min_train_records']}")
for c in TARGET_CLASSES:
    if tc[c] < GATE["min_train_per_class"]:
        problems.append(f"train class '{c}' has {tc[c]}; need >= {GATE['min_train_per_class']}")
    if vc[c] < GATE["min_val_per_class"]:
        problems.append(f"validation class '{c}' has {vc[c]}; need >= {GATE['min_val_per_class']}")
if frac(both, lambda r: r["annotation"]["label_source"].startswith("human_")) < GATE["min_human_label_fraction"]:
    problems.append("too few records have human-reviewed labels (LLM-suggested labels are not ground truth)")
if frac(both, lambda r: not r["dataset"]["synthetic_example"]) < GATE["min_non_synthetic_fraction"]:
    problems.append("too few non-synthetic records (training on synthetic, LLM-labelled text is circular)")
if frac(val, lambda r: r["annotation"]["adjudication_status"] in ("double_annotated", "adjudicated")) < GATE["min_val_independent_fraction"]:
    problems.append("validation labels are not independently double-annotated/adjudicated")
dom = Counter(r["domain"] for r in both)
if sum(1 for n in dom.values() if n >= 30) < GATE["min_domains_with_30_records"]:
    problems.append(f"fewer than {GATE['min_domains_with_30_records']} domains have >= 30 records: {dict(dom)}")
leak = {r["dataset"]["leakage_group"] for r in train_all} & {r["dataset"]["leakage_group"] for r in val_all}
if leak:
    problems.append(f"leakage groups appear in both train and validation: {sorted(leak)[:5]}")

print(f"train {len(train)} {dict(tc)} | validation {len(val)} {dict(vc)}")
if problems:
    raise RuntimeError("STOP - dataset is not suitable for training yet:\\n  - " + "\\n  - ".join(problems)
                       + "\\nFix the data (see docs/colab-training.md section 6), do not lower the gate to make this pass.")
print("Gate passed. This confirms size/provenance thresholds only, not that labels are correct or representative.")
'''

MD_INSPECT = "## 2. Inspect the data\nLabel, domain, language, origin and source distributions. Look for gaps before trusting any score."

CODE_INSPECT = '''def show(title, rows, key):
    print(title, dict(sorted(Counter(key(r) for r in rows).items())))
show("train label    ", train, lambda r: r["labels"]["overall"])
show("val label      ", val, lambda r: r["labels"]["overall"])
show("domain         ", both, lambda r: r["domain"])
show("language       ", both, lambda r: r["language"])
show("origin         ", both, lambda r: r["origin"]["label"])
show("source type    ", both, lambda r: r["source"]["type"])
show("label source   ", both, lambda r: r["annotation"]["label_source"])
'''

MD_TRAIN = """## 3. Baselines and model
Two models, both evaluated on validation only:
1. **Majority-class baseline** (floor: if the real model does not clearly beat it, there is nothing to report).
2. **TF-IDF (word 1-2gram + char 2-5gram) + logistic regression**, `class_weight="balanced"`; `C` chosen on validation macro-F1.
3. **Linear SVM** on the same features, for comparison. A small pretrained encoder (for example a distilled BERT-size model) is the next step
   only if both linear models are clearly inadequate on a dataset that passed the gate; it is not included here.

Input is the record's `context`, `task_spec` and `content`, joined with field markers, because the label is defined
relative to the task. A bag-of-words model still cannot reason about whether the content meets the task; it can only
use words from all three fields. Treat any score as a triage signal, and check the per-domain and false-positive results."""

CODE_TRAIN = '''from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import FeatureUnion, Pipeline

def model_input(r):
    """Context and task are included because labels are judged relative to them (audit D2)."""
    return f"[CONTEXT] {r['context']} [TASK] {r.get('task_spec') or ''} [CONTENT] {r['content']}"

X_tr, y_tr = [model_input(r) for r in train], [r["labels"]["overall"] for r in train]
X_va, y_va = [model_input(r) for r in val], [r["labels"]["overall"] for r in val]

def make_pipe(C):
    feats = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, lowercase=True)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)),
    ])
    clf = LogisticRegression(C=C, class_weight="balanced", max_iter=2000, random_state=SEED)
    return Pipeline([("features", feats), ("clf", clf)])

majority = DummyClassifier(strategy="most_frequent").fit(X_tr, y_tr)
print("majority-class macro-F1 (validation):", round(f1_score(y_va, majority.predict(X_va), average="macro"), 3))

results = {}
for C in (0.3, 1.0, 3.0, 10.0):
    pipe = make_pipe(C).fit(X_tr, y_tr)
    results[C] = f1_score(y_va, pipe.predict(X_va), average="macro")
    print(f"C={C}: validation macro-F1 = {results[C]:.3f}")
best_C = max(results, key=results.get)
pipe = make_pipe(best_C).fit(X_tr, y_tr)
print("logistic regression: chosen C =", best_C, "(chosen on validation; optimistic)")

# Linear SVM on the same features, for comparison only. It has no probabilities, so if it wins,
# report that, but keep logistic regression for calibrated scores and abstention.
from sklearn.svm import LinearSVC
svm_results = {}
for C in (0.1, 0.3, 1.0, 3.0):
    svm = Pipeline([("features", make_pipe(1.0).named_steps["features"]),
                    ("clf", LinearSVC(C=C, class_weight="balanced", random_state=SEED))]).fit(X_tr, y_tr)
    svm_results[C] = f1_score(y_va, svm.predict(X_va), average="macro")
    print(f"LinearSVC C={C}: validation macro-F1 = {svm_results[C]:.3f}")
print("best LR macro-F1 %.3f vs best SVM macro-F1 %.3f" % (max(results.values()), max(svm_results.values())))
'''

MD_EVAL = """## 4. Validation: metrics that matter
Macro-F1, per-class precision/recall/F1, confusion matrix, then per-domain and per-language results where
the cell has enough records. Small cells are listed as 'too small' instead of reported."""

CODE_EVAL = '''from sklearn.metrics import classification_report, confusion_matrix

MIN_CELL = 20
pred = pipe.predict(X_va)
print("macro-F1:", round(f1_score(y_va, pred, average="macro"), 3))
print(classification_report(y_va, pred, labels=TARGET_CLASSES, zero_division=0))
print("confusion matrix (rows=true, cols=pred), order", TARGET_CLASSES)
print(confusion_matrix(y_va, pred, labels=TARGET_CLASSES))

def grouped(key):
    out = {}
    for g in sorted({key(r) for r in val}):
        idx = [i for i, r in enumerate(val) if key(r) == g]
        if len(idx) < MIN_CELL:
            out[g] = f"too small (n={len(idx)})"
        else:
            out[g] = {"n": len(idx), "macro_f1": round(f1_score([y_va[i] for i in idx], [pred[i] for i in idx], average="macro"), 3)}
    return out

per_domain, per_language = grouped(lambda r: r["domain"]), grouped(lambda r: r["language"])
print("per domain  :", per_domain)
print("per language:", per_language)
'''

MD_THRESH = """## 5. Calibration, threshold, abstain
`risk_score` = predicted probability of `slop`. It is only meaningful if calibrated; calibration is attempted
only when every class has enough training records, otherwise the score is reported as **uncalibrated**.
The abstain threshold is chosen on validation, so treat it as a starting point to re-check on locked test data."""

CODE_THRESH = '''from sklearn.calibration import CalibratedClassifierCV

calibrated = min(Counter(y_tr).values()) >= 50
final = CalibratedClassifierCV(make_pipe(best_C), method="sigmoid", cv=5).fit(X_tr, y_tr) if calibrated else pipe
print("calibrated:", calibrated)

proba = final.predict_proba(X_va)
classes = list(final.classes_)
top = proba.max(axis=1)
top_label = [classes[i] for i in proba.argmax(axis=1)]

# expected calibration error on the top-label confidence (10 equal-width bins)
correct = np.array([a == b for a, b in zip(top_label, y_va)], dtype=float)
ece = 0.0
for lo in np.linspace(0, 0.9, 10):
    m = (top >= lo) & (top < lo + 0.1 + (1e-9 if lo >= 0.9 else 0))
    if m.any():
        ece += m.mean() * abs(correct[m].mean() - top[m].mean())
print("ECE (top-label, validation):", round(float(ece), 3), "(only meaningful with enough records)")

# abstain threshold: maximise macro-F1 on answered items subject to answering >= 60% of validation items
best_tau, best_score = None, -1.0
for tau in np.arange(0.40, 0.91, 0.05):
    keep = top >= tau
    if keep.mean() < 0.60 or len(set(np.array(y_va)[keep])) < 2:
        continue
    score = f1_score(np.array(y_va)[keep], np.array(top_label)[keep], average="macro")
    if score > best_score:
        best_tau, best_score = float(round(tau, 2)), float(score)
if best_tau is None:
    best_tau = 0.60
    print("no threshold met the coverage rule; defaulting to 0.60 (arbitrary, flag as such)")
answered = top >= best_tau
abstention_rate = float(1 - answered.mean())
print(f"abstain below confidence {best_tau}: answers {answered.mean():.0%} of validation items")

# coverage versus quality on validation: what answering fewer items buys
coverage_curve = []
for tau in np.arange(0.40, 0.91, 0.10):
    keep = top >= tau
    if keep.sum() >= 2 and len(set(np.array(y_va)[keep])) >= 2:
        coverage_curve.append({"threshold": round(float(tau), 2), "coverage": round(float(keep.mean()), 3),
                               "macro_f1_answered": round(float(f1_score(np.array(y_va)[keep], np.array(top_label)[keep], average="macro")), 3)})
for row in coverage_curve:
    print(row)
'''

MD_FP = """## 6. False-positive checks
Among validation records labelled `not_slop`, how often does the model say `slop` (or `slop`/`borderline`)?
Reported overall, by domain, by language, for text with verified human origin, and for text with verified AI or
hybrid origin (good work must not be punished, whoever or whatever wrote it). `origin` is read here for evaluation only; it was never a feature."""

CODE_FP = '''def fp_rates(rows_idx, label):
    n = len(rows_idx)
    if n < 10:
        return f"too small (n={n})"
    s = sum(1 for i in rows_idx if top_label[i] == "slop")
    sb = sum(1 for i in rows_idx if top_label[i] in ("slop", "borderline"))
    return {"n": n, "pred_slop": round(s / n, 3), "pred_slop_or_borderline": round(sb / n, 3)}

neg = [i for i, r in enumerate(val) if r["labels"]["overall"] == "not_slop"]
fp_report = {"overall": fp_rates(neg, "all")}
for key_name, key in (("domain", lambda r: r["domain"]), ("language", lambda r: r["language"])):
    for g in sorted({key(val[i]) for i in neg}):
        fp_report[f"{key_name}={g}"] = fp_rates([i for i in neg if key(val[i]) == g], g)
fp_report["origin = verified_human"] = fp_rates([i for i in neg if val[i]["origin"]["label"] == "verified_human"], "human")
fp_report["origin in (verified_ai, hybrid)"] =fp_rates([i for i in neg if val[i]["origin"]["label"] in ("verified_ai", "hybrid")], "ai")
for k, v in fp_report.items():
    print(k, "->", v)
print("Language groups not present in validation are NOT evaluated; say so in any report.")
'''

MD_SAVE = """## 8. Save artifacts reproducibly
Writes the fitted pipeline, label map, config (versions, seed, input-file hashes, threshold, gate), the
evaluation report, and a model card. The locked test set is evaluated only by the final cell, once,
after these artifacts are saved (see `model/evaluation/PLAN.md`)."""

CODE_PREDICT = '''# Output shaped by the contract in docs/DETECTION-ENGINE.md (validate with tools/model/validate_prediction.py).
# The baseline has no tag-level findings, so it always abstains; "signals" are the input n-grams that pushed
# the score, quoted as exact substrings. They are NOT findings and NOT evidence of AI authorship.
import re

def predict_contract(record, top_k=5):
    text = record["content"]  # evidence must quote the content itself
    features_in = model_input(record)
    p = final.predict_proba([features_in])[0]
    conf_val = float(p.max())
    label = classes[int(p.argmax())]
    lr = pipe.named_steps["clf"]
    names = pipe.named_steps["features"].get_feature_names_out()
    row = pipe.named_steps["features"].transform([features_in]).tocoo()
    k = list(lr.classes_).index("slop")
    contrib = sorted(((row.data[i] * lr.coef_[k][row.col[i]], names[row.col[i]]) for i in range(row.nnz)), reverse=True)
    signals = []
    for w, name in contrib:
        if not name.startswith("word__"):
            continue
        m = re.search(re.escape(name.split("__", 1)[1]).replace(r"\\ ", r"\\s+"), text, re.IGNORECASE)
        if m and w > 0:
            signals.append({"text": m.group(0), "weight": round(float(w), 4)})
        if len(signals) >= top_k:
            break
    return {"overall": label, "risk_score": float(p[list(classes).index("slop")]) if calibrated else None,
            "confidence": "low", "domain": None, "findings": [], "signals": signals,
            "limitations": ["Baseline model: no tag-level findings; a bag-of-words over context, task and content cannot judge whether the content meets the task."],
            "abstain": True, "disclaimer": "This is a quality-risk estimate, not proof of AI authorship."}

print(json.dumps(predict_contract(val[0]), indent=2))
'''

CODE_LOCKED_TEST = '''# 9. LOCKED TEST EVALUATION - run once, only after model, threshold and config are frozen and saved.
# Changing anything after reading these numbers invalidates them as a held-out estimate. Record the date.
RUN_LOCKED_TEST_EVALUATION = False
if RUN_LOCKED_TEST_EVALUATION:
    test_rows = [r for r in load_split("test.jsonl") if r["labels"]["overall"] in TARGET_CLASSES]
    y_te = [r["labels"]["overall"] for r in test_rows]
    p_te = final.predict([model_input(r) for r in test_rows])
    print("LOCKED TEST macro-F1:", round(f1_score(y_te, p_te, average="macro"), 3), "n =", len(test_rows))
    print(classification_report(y_te, p_te, labels=TARGET_CLASSES, zero_division=0))
    print(confusion_matrix(y_te, p_te, labels=TARGET_CLASSES))
else:
    print("Locked test not evaluated (RUN_LOCKED_TEST_EVALUATION = False).")
'''

CODE_SAVE = '''import joblib

OUT = Path("/content/aislop_baseline_v0.1") if Path("/content").exists() else Path("aislop_baseline_v0.1")
OUT.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
config = {
    "model_version": "0.1.0-baseline", "task": "text quality-risk estimate (not authorship detection)",
    "target_classes": TARGET_CLASSES, "label_map": {c: i for i, c in enumerate(classes)},
    "chosen_C": best_C, "calibrated": bool(calibrated), "abstain_threshold": best_tau,
    "environment": ENV, "gate": GATE,
    "inputs": {n: sha(DATA_DIR / n) for n in OPENED_FILES}, "test_set_used": False,
}
report = {
    "validation_macro_f1": float(f1_score(y_va, pred, average="macro")),
    "majority_baseline_macro_f1": float(f1_score(y_va, majority.predict(X_va), average="macro")),
    "best_svm_macro_f1": float(max(svm_results.values())),
    "per_domain": per_domain, "per_language": per_language, "false_positive_checks": fp_report,
    "ece_top_label": float(ece), "abstain_threshold": best_tau, "abstention_rate": abstention_rate,
    "coverage_curve": coverage_curve,
    "caveat": "Tuned and scored on the same validation set; optimistic. No locked-test evaluation has been run.",
}
joblib.dump(final, OUT / "model.joblib")
(OUT / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
(OUT / "evaluation_report.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
(OUT / "MODEL_CARD.md").write_text("""# AI Slop text baseline (v0.1)
Estimates quality risk of a text artifact relative to its declared task. Linear TF-IDF baseline.

Warnings:
- NOT an AI-authorship detector. It was trained on the quality label, never on origin.
- NOT an academic-misconduct or plagiarism detector.
- NOT a safety, security, legal or medical certification.
- NOT a replacement for human judgment; slop is contextual and partly subjective.
- Input is context, task specification and content as a bag of words; it cannot reason about whether the content meets the task. Evaluation is limited to the languages and domains in the validation set (see evaluation_report.json).
- risk_score is only meaningful if config.json says calibrated=true. Abstain below the stored threshold.
""", encoding="utf-8")
print("saved to", OUT)
'''


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": text.splitlines(keepends=True)}


CELLS = [
    ("md_intro", md(MD_INTRO)),
    ("setup", code(CODE_SETUP)),
    ("data_dir", code(CODE_DATA_DIR)),
    ("md_gate", md("## 1. Data gate\nThis cell must pass before anything is trained. On the v0.1 pilot data it is **expected to stop**.")),
    ("gate", code(CODE_GATE)),
    ("md_inspect", md(MD_INSPECT)),
    ("inspect", code(CODE_INSPECT)),
    ("md_train", md(MD_TRAIN)),
    ("train", code(CODE_TRAIN)),
    ("md_eval", md(MD_EVAL)),
    ("eval", code(CODE_EVAL)),
    ("md_thresh", md(MD_THRESH)),
    ("thresh", code(CODE_THRESH)),
    ("md_fp", md(MD_FP)),
    ("fp", code(CODE_FP)),
    ("md_predict", md("## 7. Contract-shaped output\nShows what the baseline can and cannot return under the detection contract.")),
    ("predict", code(CODE_PREDICT)),
    ("md_save", md(MD_SAVE)),
    ("save", code(CODE_SAVE)),
    ("md_locked", md("## 9. Locked held-out test\nDisabled by default. Run once, after everything above is frozen and saved.")),
    ("locked_test", code(CODE_LOCKED_TEST)),
]


def build() -> dict:
    return {
        "cells": [c for _, c in CELLS],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}, "colab": {"provenance": []}},
        "nbformat": 4, "nbformat_minor": 5,
    }


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(build(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
