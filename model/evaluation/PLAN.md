# Evaluation plan

No evaluation has been run. This file describes how it must be done.

## Preconditions
1. The dataset passes `validate_dataset.py` with splits, and `build_splits.py --verify` passes.
2. The notebook's data gate passes, without lowering its thresholds.
3. Each record is labelled by two or more independent annotators, and agreement (Krippendorff's alpha on
   `overall`, with n) is reported in the dataset release notes.

## Development (train and validation only)
- Compare the majority baseline, logistic regression, and linear SVM. Only if both linear models clearly fail,
  try a small pretrained encoder.
- Choose hyperparameters and the abstain threshold on validation, and label validation scores as optimistic.
- Report:
  - macro-F1 and per-class precision, recall, and F1;
  - the confusion matrix;
  - per-domain and per-language results (n ≥ 20 per cell, otherwise "too small");
  - ECE and abstention coverage;
  - false-positive rates on `not_slop` records overall, by domain, by language, and for records with
    `verified_ai` or `hybrid` origin.

## Locked test (once)
1. Freeze and save the model, config, threshold, and hashes of the input files.
2. Set `RUN_LOCKED_TEST_EVALUATION = True` in the final notebook cell and run it once.
3. Record the date, the commit, and the results in `model/evaluation/RESULTS-<date>.md`.
4. Any change afterwards needs a new, unseen test set before new numbers can be called held-out.

## Out-of-source check
Where possible, keep one source or community entirely out of training and report on it separately. A large gap
between in-source and out-of-source scores means the model learned the source, not quality.

## What results may not be used to claim
They may not be used to claim AI-authorship detection, generalisation beyond the represented domains and
languages, or production readiness.
