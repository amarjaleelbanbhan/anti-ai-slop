import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "dataset"))
sys.path.insert(0, str(ROOT / "tools" / "skill"))


def make_record(n: int = 1, **over):
    """A minimal valid record. Tests mutate copies of it to check that each rule fires."""
    rec = {
        "id": f"aislop-text-{n:06d}", "schema_version": "0.2.0", "modality": "text",
        "domain": "general_writing", "subdomain": None, "language": "en",
        "content": f"Sample number {n}: the kettle boiled after four minutes on the small hob.",
        "context": "Test fixture.", "task_spec": None,
        "origin": {"label": "unknown", "evidence": None},
        "source": {"type": "original_example", "url": None, "title": None, "creator": None,
                   "license": "project_owned", "permission_basis": "test fixture", "collected_at": "2026-11-30"},
        "labels": {"overall": "not_slop", "severity": 0,
                   "dimensions": {k: None for k in ["factuality", "relevance", "information_density", "coherence",
                                                    "specificity", "task_fulfilment", "tone_fit", "originality",
                                                    "evidence_quality"]},
                   "issue_tags": [], "rationale": "The text states a concrete fact that fits its stated purpose.",
                   "evidence": [], "span_annotations": [], "suggested_fix": None},
        "annotation": {"label_source": "human_single", "annotator_count": 1, "adjudication_status": "provisional",
                       "confidence": "medium", "notes": None,
                       "individual_labels": [], "disagreement": None},
        "dataset": {"split": "unassigned", "synthetic_example": False, "leakage_group": f"g{n}",
                    "near_duplicate_group": None, "dataset_version": "0.1.0"},
    }
    for k, v in over.items():
        rec[k] = v
    return copy.deepcopy(rec)


@pytest.fixture
def rec():
    return make_record


@pytest.fixture
def write_jsonl_file(tmp_path):
    def _w(records, name="d.jsonl"):
        p = tmp_path / name
        p.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
        return p
    return _w
