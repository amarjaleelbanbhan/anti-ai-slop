# Model

**No model exists.** Nothing in this directory is a trained artifact, and no metric has been produced.

- Training workflow: `notebooks/colab_train_text_baseline.ipynb`. It is generated from
  `tools/model/build_notebook.py`, so do not edit the `.ipynb` by hand.
- The notebook starts with a data gate. On the current pilot data it stops, because the data is too small,
  synthetic, and has no human-reviewed labels. This is intended.
- Output contract: `docs/DETECTION-ENGINE.md`. Validate any output with `tools/model/validate_prediction.py`.
- Evaluation procedure: `evaluation/PLAN.md`.

Any future model card must state that the model is **not** an AI-authorship detector, **not** a misconduct
detector, **not** a safety, security, legal, or medical certification, and **not** a replacement for human
judgement.
