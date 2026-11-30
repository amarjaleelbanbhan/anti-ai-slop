#!/usr/bin/env python3
"""Turn tools/dataset/pilot_source.py into data/processed/aislop-text-v0.1.jsonl.

Span offsets and evidence quotes are computed from the text, so they cannot drift from
`content`. Raises if a quoted substring is missing instead of silently writing a bad record.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, write_jsonl  # noqa: E402
from pilot_source import DIM_KEYS, FIXES, P  # noqa: E402

COLLECTED_AT = "2026-11-30"
EXTRA_KEYS = {"or_": "originality"}
ALL_DIMS = list(DIM_KEYS.values())


def build_record(n: int, e: dict) -> dict:
    content = e["content"]
    dims: dict = {name: None for name in ALL_DIMS}
    for key, val in e["dims"].items():
        name = DIM_KEYS.get(key) or EXTRA_KEYS.get(key)
        if name is None:
            raise KeyError(f"record {n}: unknown dimension key {key!r}")
        dims[name] = val

    evidence = []
    for kind, text in e["evidence"]:
        if kind == "quote" and text not in content:
            raise ValueError(f"record {n}: evidence quote not found in content: {text!r}")
        evidence.append({"kind": kind, "text": text})

    spans = []
    for text, tag, note in e["spans"]:
        start = content.find(text)
        if start < 0:
            raise ValueError(f"record {n}: span text not found in content: {text!r}")
        spans.append({"start": start, "end": start + len(text), "text": text, "tag": tag, "note": note})

    return {
        "id": f"aislop-text-{n:06d}",
        "schema_version": "0.2.0",
        "modality": "text",
        "domain": e["domain"],
        "subdomain": e["sub"],
        "language": "en",
        "content": content,
        "context": e["context"],
        "task_spec": e["task"],
        "origin": {"label": "verified_ai",
                   "evidence": "Drafted by an LLM (Claude) during dataset construction on 2026-11-30; see data/DATASET_CARD.md."},
        "source": {"type": "llm_generated_example", "url": None, "title": None, "creator": "project (LLM-drafted)",
                   "license": "project_owned",
                   "permission_basis": "Created specifically for this dataset; contains no third-party material. Released under CC BY 4.0 with the rest of the dataset (see LICENSE-DATA.md).",
                   "collected_at": COLLECTED_AT},
        "labels": {"overall": e["overall"], "severity": e["severity"], "dimensions": dims,
                   "issue_tags": e["tags"], "rationale": e["rationale"], "evidence": evidence,
                   "span_annotations": spans,
                   "suggested_fix": FIXES[e["group"]] if e["overall"] in ("slop", "borderline") else None},
        "annotation": {"label_source": "llm_suggested_unreviewed", "annotator_count": 0,
                       "adjudication_status": "provisional", "confidence": e["conf"],
                       "notes": "Label suggested by the drafting LLM; no human has reviewed it. Not gold.",
                       "individual_labels": [], "disagreement": None},
        "dataset": {"split": "unassigned", "synthetic_example": True, "leakage_group": e["group"],
                    "near_duplicate_group": None, "dataset_version": "0.1.0"},
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "processed" / "aislop-text-v0.1.jsonl")
    args = ap.parse_args()
    records = [build_record(i, e) for i, e in enumerate(P, start=1)]
    write_jsonl(args.out, records)
    print(f"wrote {len(records)} records to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
