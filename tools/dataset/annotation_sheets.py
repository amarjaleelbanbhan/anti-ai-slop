#!/usr/bin/env python3
"""Spreadsheet-based human annotation: free tools only (Excel, LibreOffice, Google Sheets). Standard library only.

  make-sheet  candidates.jsonl --annotator ann-k3 --out sheets/ann-k3.csv
      Writes a CSV labelling sheet for one annotator. Each annotator gets their own copy and works independently.

  merge  candidates.jsonl sheets/ann-k3.csv sheets/ann-m7.csv [--adjudication sheets/adj.csv]
         --out data/interim/merged.jsonl --pending data/interim/needs_adjudication.jsonl --report data/interim/agreement.json
      Validates every filled row, builds schema-0.2.0 records with `annotation.individual_labels` and
      `disagreement`, reports agreement (percent, Krippendorff's alpha, Cohen's kappa for two annotators), and:
        - full agreement on the overall label, severity and tags  -> record written, label_source=human_double;
        - any disagreement + an adjudication row for that id       -> record written, label_source=human_adjudicated;
        - any disagreement and no adjudication row                -> written to --pending, never to --out.
      Every written record is checked with tools/dataset/validate_dataset.py; a failing record stops the merge.

A candidate is a dataset record without labels: id, domain, subdomain, language, content, context, task_spec,
origin, source, dataset{synthetic_example, leakage_group, dataset_version}. See docs/ANNOTATION-WORKFLOW.md.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agreement import cohen_kappa, krippendorff_alpha_nominal, percent_agreement  # noqa: E402
from common import load_jsonl, write_jsonl  # noqa: E402
from validate_dataset import expected_disagreement, load_schema_and_taxonomy, validate_record  # noqa: E402

READ_COLUMNS = ["id", "domain", "context", "task_spec", "content"]
FILL_COLUMNS = ["overall", "severity", "issue_tags", "dimensions", "rationale", "evidence_quotes", "suggested_fix", "confidence", "notes"]
DIMENSIONS = ["factuality", "relevance", "information_density", "coherence", "specificity",
              "task_fulfilment", "tone_fit", "originality", "evidence_quality"]
CANDIDATE_REQUIRED = ["id", "domain", "language", "content", "context", "origin", "source", "dataset"]
QUOTE_SEP = "||"
OVERALL = {"not_slop", "slop", "borderline", "insufficient_context", "out_of_scope"}
CONFIDENCE_ORDER = ["low", "medium", "high"]


class SheetError(ValueError):
    pass


# ---------------------------------------------------------------- candidates and sheets
def load_candidates(path: Path) -> dict[str, dict[str, Any]]:
    loaded = load_jsonl(path)
    if loaded.issues:
        raise SheetError("; ".join(str(i) for i in loaded.issues))
    out: dict[str, dict[str, Any]] = {}
    for c in loaded.records:
        missing = [k for k in CANDIDATE_REQUIRED if k not in c]
        if missing:
            raise SheetError(f"candidate {c.get('id', '?')}: missing {missing}")
        if c["id"] in out:
            raise SheetError(f"candidate {c['id']}: duplicate id")
        out[c["id"]] = c
    return out


def make_sheet(candidates: dict[str, dict[str, Any]], annotator: str, out: Path) -> int:
    if not annotator.startswith("ann-"):
        raise SheetError("annotator must be a pseudonym like ann-k3 (never a real name)")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as fh:  # utf-8-sig so Excel opens it correctly
        w = csv.writer(fh)
        w.writerow(["annotator"] + READ_COLUMNS + FILL_COLUMNS)
        for c in candidates.values():
            w.writerow([annotator, c["id"], c["domain"], c["context"], c.get("task_spec") or "", c["content"]] + [""] * len(FILL_COLUMNS))
    return len(candidates)


def read_sheet(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    missing = [c for c in ["annotator", "id"] + FILL_COLUMNS if rows and c not in rows[0]]
    if missing:
        raise SheetError(f"{path}: missing columns {missing}")
    return rows


# ---------------------------------------------------------------- one filled row -> labels
def _int_or_none(value: str, field: str, row_id: str) -> int | None:
    value = value.strip()
    if value == "":
        return None
    if value not in {"0", "1", "2", "3"}:
        raise SheetError(f"{row_id}: {field} must be 0-3 or empty, got {value!r}")
    return int(value)


def row_confidence(row: dict[str, str]) -> str:
    value = row["confidence"].strip().lower()
    if value not in CONFIDENCE_ORDER:
        raise SheetError(f"{row['id']}: confidence must be low, medium or high, got {value!r}")
    return value


def row_to_labels(row: dict[str, str], content: str) -> dict[str, Any]:
    rid = row["id"]
    if row["overall"].strip() not in OVERALL:
        raise SheetError(f"{rid}: overall must be one of {sorted(OVERALL)}, got {row['overall'].strip()!r}")
    dims: dict[str, int | None] = {d: None for d in DIMENSIONS}
    for part in filter(None, (p.strip() for p in row["dimensions"].split(";"))):
        if "=" not in part:
            raise SheetError(f"{rid}: dimensions entry {part!r} must look like specificity=2")
        name, val = (s.strip() for s in part.split("=", 1))
        if name not in dims:
            raise SheetError(f"{rid}: unknown dimension {name!r}")
        dims[name] = _int_or_none(val, name, rid)
    quotes = [q.strip() for q in row["evidence_quotes"].split(QUOTE_SEP) if q.strip()]
    for q in quotes:
        if q not in content:
            raise SheetError(f"{rid}: evidence quote is not an exact substring of the content: {q[:60]!r}")
    fix = row["suggested_fix"].strip() or None
    return {"overall": row["overall"].strip(), "severity": _int_or_none(row["severity"], "severity", rid),
            "dimensions": dims, "issue_tags": [t.strip() for t in row["issue_tags"].split(";") if t.strip()],
            "rationale": row["rationale"].strip(), "evidence": [{"kind": "quote", "text": q} for q in quotes],
            "span_annotations": [], "suggested_fix": fix}


def individual(annotator: str, labels: dict[str, Any], notes: str) -> dict[str, Any]:
    return {"annotator": annotator, "overall": labels["overall"], "severity": labels["severity"],
            "issue_tags": sorted(labels["issue_tags"]), "notes": notes.strip() or None}


# ---------------------------------------------------------------- merge
def merge(candidates: dict[str, dict[str, Any]], sheets: list[Path], adjudication: Path | None) -> dict[str, Any]:
    if len(sheets) < 2:
        raise SheetError("merge needs at least two independent annotator sheets")
    by_id: dict[str, list[tuple[str, dict[str, Any], str]]] = {cid: [] for cid in candidates}
    for sheet in sheets:
        seen_in_sheet: set[str] = set()
        for row in read_sheet(sheet):
            rid = row["id"]
            if rid not in candidates:
                raise SheetError(f"{sheet}: id {rid} is not in the candidates file")
            if rid in seen_in_sheet:
                raise SheetError(f"{sheet}: id {rid} appears twice")
            seen_in_sheet.add(rid)
            if not row["overall"].strip():
                continue  # annotator skipped this item
            labels = row_to_labels(row, candidates[rid]["content"])
            if any(a == row["annotator"] for a, _, _ in by_id[rid]):
                raise SheetError(f"{rid}: annotator {row['annotator']} appears in two sheets")
            labels["_confidence"] = row_confidence(row)
            by_id[rid].append((row["annotator"].strip(), labels, row.get("notes", "")))
    adj_rows = {r["id"]: r for r in read_sheet(adjudication)} if adjudication else {}

    schema, tax = load_schema_and_taxonomy()
    merged, pending = [], []
    for cid, entries in by_id.items():
        if len(entries) < 2:
            pending.append({"id": cid, "reason": f"only {len(entries)} annotation(s)"})
            continue
        indiv = [individual(a, lab, note) for a, lab, note in entries]
        dis = expected_disagreement(indiv)
        if dis == "none":
            final, source, status = dict(entries[0][1]), "human_double", "double_annotated"
            confidence = min((lab["_confidence"] for _, lab, _ in entries), key=CONFIDENCE_ORDER.index)
        elif cid in adj_rows and adj_rows[cid]["overall"].strip():
            final, source, status = row_to_labels(adj_rows[cid], candidates[cid]["content"]), "human_adjudicated", "adjudicated"
            confidence = row_confidence(adj_rows[cid])
        else:
            pending.append({"id": cid, "reason": f"disagreement: {dis}", "individual_labels": indiv})
            continue
        final.pop("_confidence", None)
        rec = build_record(candidates[cid], final, indiv, dis, source, status, confidence)
        errs = [i for i in validate_record(rec, schema, tax, None) if i.level == "critical"]
        if errs:
            raise SheetError(f"{cid}: merged record fails validation: " + "; ".join(i.message for i in errs))
        merged.append(rec)

    units = [[lab["overall"] for _, lab, _ in e] for e in by_id.values()]
    report: dict[str, Any] = {
        "items": len(candidates), "merged": len(merged), "pending": len(pending),
        "percent_agreement_overall": percent_agreement(units),
        "krippendorff_alpha_overall": krippendorff_alpha_nominal(units),
        "cohen_kappa_overall": None,
    }
    annotators = sorted({a for e in by_id.values() for a, _, _ in e})
    # Quality-control signals for a human to review; they never block or change the merge.
    # Identical rationales from different annotators suggest copying (annotators must work independently).
    report["identical_rationale_items"] = sorted(
        cid for cid, e in by_id.items()
        if len({" ".join(lab["rationale"].lower().split()) for _, lab, _ in e if lab["rationale"]}) < len(e))
    # A label distribution very different from the others (for example everything not_slop) suggests careless work.
    report["label_counts_by_annotator"] = {
        a: dict(sorted(Counter(lab["overall"] for e in by_id.values() for b, lab, _ in e if b == a).items()))
        for a in annotators}
    if len(annotators) == 2:
        pairs = [(dict((a, lab["overall"]) for a, lab, _ in e)) for e in by_id.values()]
        both = [p for p in pairs if len(p) == 2]
        if both:
            report["cohen_kappa_overall"] = cohen_kappa([p[annotators[0]] for p in both], [p[annotators[1]] for p in both])
    return {"merged": merged, "pending": pending, "report": report}


def build_record(c: dict[str, Any], labels: dict[str, Any], indiv: list[dict[str, Any]], dis: str,
                 source: str, status: str, confidence: str) -> dict[str, Any]:
    return {
        "id": c["id"], "schema_version": "0.2.0", "modality": "text", "domain": c["domain"],
        "subdomain": c.get("subdomain"), "language": c["language"], "content": c["content"],
        "context": c["context"], "task_spec": c.get("task_spec"), "origin": c["origin"], "source": c["source"],
        "labels": labels,
        "annotation": {"label_source": source, "annotator_count": len(indiv), "adjudication_status": status,
                       "confidence": confidence, "notes": None, "individual_labels": indiv, "disagreement": dis},
        "dataset": {"split": "unassigned", "synthetic_example": c["dataset"]["synthetic_example"],
                    "leakage_group": c["dataset"]["leakage_group"], "near_duplicate_group": None,
                    "dataset_version": c["dataset"]["dataset_version"]},
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make-sheet")
    m.add_argument("candidates", type=Path)
    m.add_argument("--annotator", required=True)
    m.add_argument("--out", type=Path, required=True)
    g = sub.add_parser("merge")
    g.add_argument("candidates", type=Path)
    g.add_argument("sheets", type=Path, nargs="+")
    g.add_argument("--adjudication", type=Path)
    g.add_argument("--out", type=Path, required=True)
    g.add_argument("--pending", type=Path, required=True)
    g.add_argument("--report", type=Path, required=True)
    args = ap.parse_args(argv)
    try:
        candidates = load_candidates(args.candidates)
        if args.cmd == "make-sheet":
            n = make_sheet(candidates, args.annotator, args.out)
            print(f"wrote {n} rows to {args.out}")
            return 0
        result = merge(candidates, args.sheets, args.adjudication)
    except SheetError as exc:
        print("ERROR:", exc)
        return 1
    write_jsonl(args.out, result["merged"])
    write_jsonl(args.pending, result["pending"])
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result["report"], indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["report"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
