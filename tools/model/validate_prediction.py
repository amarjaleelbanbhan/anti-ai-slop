#!/usr/bin/env python3
"""Validate a detection-engine output against the contract in docs/DETECTION-ENGINE.md.

Usage: python tools/model/validate_prediction.py <input_text_file> <prediction.json>
Exit 0 = valid, 1 = contract violation.

Enforced: allowed labels and confidence; risk_score in [0,1] or null; tags from the controlled
taxonomy or knowledge base; every evidence_quote is an EXACT substring of the input; abstain=true
requires overall in {insufficient_context, out_of_scope} or confidence 'low'; a non-abstaining
'slop'/'borderline' result needs at least one finding; the disclaimer must say it is not proof of
AI authorship; no field may claim authorship.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OVERALL = {"not_slop", "borderline", "slop", "insufficient_context", "out_of_scope"}
CONFIDENCE = {"low", "medium", "high"}
FORBIDDEN_KEYS = {"ai_generated", "is_ai", "authorship", "ai_probability", "written_by_ai"}


def known_tags() -> set[str]:
    tax = json.loads((ROOT / "data" / "schema" / "taxonomy.json").read_text(encoding="utf-8"))
    kb = json.loads((ROOT / "knowledge-base" / "patterns.json").read_text(encoding="utf-8"))
    return set(tax["tags"]) | {p["id"] for p in kb["patterns"]}


def validate_prediction(text: str, pred: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    tags = known_tags()
    for key in ("overall", "risk_score", "confidence", "findings", "limitations", "abstain", "disclaimer"):
        if key not in pred:
            errs.append(f"missing '{key}'")
    if errs:
        return errs
    bad_keys = FORBIDDEN_KEYS & {k.lower() for k in pred}
    if bad_keys:
        errs.append(f"authorship fields are not allowed: {sorted(bad_keys)}")
    if pred["overall"] not in OVERALL:
        errs.append(f"overall {pred['overall']!r} not allowed")
    if pred["confidence"] not in CONFIDENCE:
        errs.append(f"confidence {pred['confidence']!r} not allowed")
    rs = pred["risk_score"]
    if rs is not None and not (isinstance(rs, (int, float)) and not isinstance(rs, bool) and 0 <= rs <= 1):
        errs.append("risk_score must be null or a number in [0, 1]")
    if not isinstance(pred["abstain"], bool):
        errs.append("abstain must be true or false")
    if "not proof of ai authorship" not in str(pred["disclaimer"]).lower():
        errs.append("disclaimer must state the result is not proof of AI authorship")
    if not isinstance(pred["limitations"], list):
        errs.append("limitations must be a list")
    findings = pred["findings"] if isinstance(pred["findings"], list) else []
    if not isinstance(pred["findings"], list):
        errs.append("findings must be a list")
    for i, f in enumerate(findings):
        for key in ("tag", "severity", "evidence_quote", "why_it_matters", "suggested_fix"):
            if key not in f or f[key] in ("", None):
                errs.append(f"findings[{i}] missing '{key}'")
        if f.get("tag") and f["tag"] not in tags:
            errs.append(f"findings[{i}] tag {f['tag']!r} is not in the taxonomy or knowledge base")
        if f.get("severity") not in (0, 1, 2, 3):
            errs.append(f"findings[{i}] severity must be 0-3")
        q = f.get("evidence_quote")
        if isinstance(q, str) and q and q not in text:
            errs.append(f"findings[{i}] evidence_quote is not an exact substring of the input")
    if pred["abstain"] is True and pred["overall"] not in ("insufficient_context", "out_of_scope") and pred["confidence"] != "low":
        errs.append("abstain=true requires overall insufficient_context/out_of_scope or confidence 'low'")
    if pred["abstain"] is False and pred["overall"] in ("slop", "borderline") and not findings:
        errs.append(f"a non-abstaining '{pred['overall']}' result needs at least one finding with evidence")
    if pred["overall"] in ("insufficient_context", "out_of_scope") and pred["abstain"] is not True:
        errs.append(f"overall '{pred['overall']}' requires abstain=true")
    return errs


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if len(args) != 2:
        print(__doc__)
        return 2
    text = Path(args[0]).read_text(encoding="utf-8")
    pred = json.loads(Path(args[1]).read_text(encoding="utf-8"))
    errs = validate_prediction(text, pred)
    for e in errs:
        print("ERROR:", e)
    print("valid" if not errs else f"{len(errs)} contract violation(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
