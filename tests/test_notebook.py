"""Checks on the prepared Colab notebook. These do NOT train a model.

- every code cell parses as Python
- the notebook never references test.jsonl as a file to open
- the data gate stops on the real pilot data and on small/synthetic/unreviewed fixtures
- the training, evaluation and save cells run end to end on a fake fixture (code-path smoke test, skipped
  without scikit-learn; it is not training and its numbers mean nothing)
- the gate passes only for a fixture that meets every threshold (gate logic test; fixture is fake
  data used purely to exercise the gate, nothing is trained on it)
"""
import ast
import json
import sys
from pathlib import Path

import pytest

from conftest import ROOT, make_record

NB = ROOT / "notebooks" / "colab_train_text_baseline.ipynb"
sys.path.insert(0, str(ROOT / "tools" / "model"))
import build_notebook  # noqa: E402


def cells():
    return json.loads(NB.read_text(encoding="utf-8"))["cells"]


def src(cell):
    return "".join(cell["source"])


def test_notebook_is_current_with_generator():
    assert json.loads(NB.read_text(encoding="utf-8")) == build_notebook.build()


def test_notebook_has_no_outputs_and_was_not_executed():
    for c in cells():
        if c["cell_type"] == "code":
            assert c["outputs"] == [] and c["execution_count"] is None


def test_all_code_cells_parse():
    for c in cells():
        if c["cell_type"] == "code":
            ast.parse(src(c))


def test_test_set_only_read_by_disabled_final_cell():
    named = dict(build_notebook.CELLS)
    for name, cell in named.items():
        if cell["cell_type"] == "code" and name != "locked_test":
            assert 'load_split("test.jsonl")' not in src(cell), name
            assert '/ "test.jsonl"' not in src(cell), name
    locked = src(named["locked_test"])
    assert "RUN_LOCKED_TEST_EVALUATION = False" in locked
    assert 'load_split("test.jsonl")' in locked
    assert list(named)[-1] == "locked_test"
    assert 'OPENED_FILES = ("train.jsonl", "validation.jsonl")' in src(named["gate"])


def test_model_card_warnings_present():
    text = "\n".join(src(c) for c in cells())
    for phrase in ("NOT an AI-authorship detector", "NOT an academic-misconduct", "NOT a safety, security",
                   "NOT a replacement for human judgment"):
        assert phrase in text


def run_gate(data_dir):
    cell = next(c for name, c in build_notebook.CELLS if name == "gate")
    ns = {"DATA_DIR": Path(data_dir), "Path": Path}
    import json as _json
    from collections import Counter
    ns.update(json=_json, Counter=Counter)
    exec(compile(src(cell), "gate", "exec"), ns)  # raises RuntimeError when the gate stops
    return ns


def test_gate_stops_on_real_pilot_data():
    with pytest.raises(RuntimeError) as exc:
        run_gate(ROOT / "data" / "splits")
    msg = str(exc.value)
    assert "STOP" in msg and "human-reviewed" in msg and "synthetic" in msg


def write_split(dirpath, name, recs):
    (dirpath / name).write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")


def fixture_records(n_per_class, prefix, human=True, synthetic=False, independent=True, domains=("general_writing", "marketing_copy", "research_summary")):
    out, i = [], 0
    for label, sev in (("not_slop", 0), ("borderline", 1), ("slop", 2)):
        for _ in range(n_per_class):
            i += 1
            r = make_record(i, domain=domains[i % len(domains)])
            r["id"] = f"aislop-text-{prefix}{i:05d}"[:23]
            r["labels"].update(overall=label, severity=sev)
            r["dataset"].update(synthetic_example=synthetic, leakage_group=f"{prefix}-g{i}")
            if not human:
                r["annotation"].update(label_source="llm_suggested_unreviewed", annotator_count=0)
            if independent:
                r["annotation"].update(label_source="human_double", annotator_count=2, adjudication_status="double_annotated") if human else None
            out.append(r)
    return out


def test_gate_passes_only_when_every_threshold_is_met(tmp_path):
    write_split(tmp_path, "train.jsonl", fixture_records(110, "tr"))
    write_split(tmp_path, "validation.jsonl", fixture_records(25, "va"))
    ns = run_gate(tmp_path)
    assert len(ns["train"]) == 330


@pytest.mark.parametrize("kwargs,fragment", [
    (dict(human=False), "human-reviewed"),
    (dict(synthetic=True), "non-synthetic"),
])
def test_gate_stops_on_unreviewed_or_synthetic(tmp_path, kwargs, fragment):
    write_split(tmp_path, "train.jsonl", fixture_records(110, "tr", **kwargs))
    write_split(tmp_path, "validation.jsonl", fixture_records(25, "va", **kwargs))
    with pytest.raises(RuntimeError) as exc:
        run_gate(tmp_path)
    assert fragment in str(exc.value)


def test_pipeline_cells_execute_end_to_end_on_fixture(tmp_path, monkeypatch):
    """Smoke test of the training code path on FAKE fixture data (not training, no metric means anything).

    Runs every code cell except the locked-test cell, then checks the saved artifacts have the promised fields.
    Skipped where scikit-learn is not installed (it is not a dependency of the tools)."""
    pytest.importorskip("sklearn")
    pytest.importorskip("joblib")
    tr, va = fixture_records(110, "tr"), fixture_records(25, "va")
    for i, r in enumerate(tr + va):  # give each class some distinct words so the code paths have signal to use
        r["content"] = f"{r['labels']['overall']} sample {i} " + r["content"]
    for r in va[:10]:
        r["origin"] = {"label": "verified_human", "evidence": "fixture"}
    write_split(tmp_path, "train.jsonl", tr)
    write_split(tmp_path, "validation.jsonl", va)
    monkeypatch.chdir(tmp_path)
    ns = {}
    for name, cell in build_notebook.CELLS:
        if cell["cell_type"] != "code" or name == "locked_test":
            continue
        if name == "data_dir":
            ns["DATA_DIR"] = tmp_path
            continue
        exec(compile(src(cell), name, "exec"), ns)
    out = tmp_path / "aislop_baseline_v0.1"
    report = json.loads((out / "evaluation_report.json").read_text(encoding="utf-8"))
    config = json.loads((out / "config.json").read_text(encoding="utf-8"))
    for key in ("validation_macro_f1", "majority_baseline_macro_f1", "best_svm_macro_f1", "false_positive_checks",
                "ece_top_label", "abstention_rate", "coverage_curve"):
        assert key in report, key
    assert "origin = verified_human" in report["false_positive_checks"]
    assert config["test_set_used"] is False and set(config["inputs"]) == {"train.jsonl", "validation.jsonl"}
    assert "task context was not used" not in (out / "MODEL_CARD.md").read_text(encoding="utf-8")
    assert (out / "model.joblib").stat().st_size > 0


def test_gate_stops_on_leakage_and_small_size(tmp_path):
    tr, va = fixture_records(110, "tr"), fixture_records(25, "va")
    va[0]["dataset"]["leakage_group"] = tr[0]["dataset"]["leakage_group"]
    write_split(tmp_path, "train.jsonl", tr)
    write_split(tmp_path, "validation.jsonl", va)
    with pytest.raises(RuntimeError) as exc:
        run_gate(tmp_path)
    assert "leakage groups" in str(exc.value)
    write_split(tmp_path, "train.jsonl", fixture_records(5, "tr"))
    write_split(tmp_path, "validation.jsonl", fixture_records(2, "va"))
    with pytest.raises(RuntimeError) as exc:
        run_gate(tmp_path)
    assert "need >=" in str(exc.value)
