#!/usr/bin/env python3
"""Export approved Community Lab records into a dataset release folder, through the existing dataset tools.

Usage (maintainer only; needs the service-role key, so run it on your own machine, never in CI or the app):
  set SUPABASE_URL=https://<project>.supabase.co
  set SUPABASE_SERVICE_ROLE_KEY=...        # bypasses every access rule: environment only, never a command-line argument
  set EXPORT_PSEUDONYM_SALT=...            # secret; keep the same value for every release so annotators keep one pseudonym
  python tools/lab/export_release.py --version 0.2.0
  python tools/lab/export_release.py --version 0.2.0 --from-json rows.json     # offline: rows saved from the API

What is exported (docs/COMMUNITY-LAB-ARCHITECTURE.md section 6):
  - only submissions staff approved, with the final labels the adjudicator recorded;
  - only with two or more independent annotators (never the submitter), so label_source is human_adjudicated;
  - not insufficient_context or out_of_scope records (feedback only, never training records);
  - not text shared 'with permission' (the submitter cannot relicense it) or under a licence outside the dataset's list;
  - annotators appear only as pseudonyms, ann-<12 hex chars of HMAC-SHA256(salt, user id)>; no usernames, emails or ids.
Every skipped submission is listed with a reason in export-report.json.

The release is built in a .partial folder, passed through deduplicate, build_splits, validate_dataset and
report_dataset, and renamed only if all of them succeed. An existing release folder is never modified.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "dataset"))
from common import load_json, TAXONOMY_PATH  # noqa: E402
from validate_dataset import expected_disagreement  # noqa: E402

DIMENSIONS = ["factuality", "relevance", "information_density", "coherence", "specificity",
              "task_fulfilment", "tone_fit", "originality", "evidence_quality"]
CONFIDENCE_ORDER = ["low", "medium", "high"]
PAGE = 500
SELECT = "id,created_at,created_by,content,domain,purpose,task_context,source_url,source_license,rights,permission_basis," \
         "language,status,adjudications(*),annotations(*)"


class ExportError(Exception):
    """A problem the maintainer can act on. Messages never contain keys or salts."""


def pseudonym(user_id: str, salt: str) -> str:
    return "ann-" + hmac.new(salt.encode(), user_id.encode(), hashlib.sha256).hexdigest()[:12]


def exportable_licences() -> set[str]:
    tax = load_json(TAXONOMY_PATH)
    return set(tax["licenses"]) - {"project_owned", "pointer_only_no_redistribution"}


def source_for(row: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    """Map the submitter's rights basis to the dataset's source block, or say why it cannot be exported."""
    rights = row["rights"]
    base = {"url": row.get("source_url"), "title": None, "creator": None,
            "permission_basis": row["permission_basis"], "collected_at": row["created_at"][:10]}
    if rights == "owns_content":
        # The submitter agreed to a CC BY 4.0 release when they ticked the dataset consent box.
        return {**base, "type": "community_submission", "license": "CC-BY-4.0"}, None
    if rights == "public_domain":
        return {**base, "type": "public_domain_text", "license": "public_domain"}, None
    if rights == "cc_licensed":
        licence = (row.get("source_license") or "").strip()
        if licence not in exportable_licences():
            return None, "licence_not_exportable"
        return {**base, "type": "licensed_dataset", "license": licence}, None
    return None, "rights_not_exportable"  # quoted_with_permission: needs a manual rights review


def approval(row: dict[str, Any]) -> dict[str, Any] | None:
    approvals = [a for a in row.get("adjudications") or [] if a["decision"] == "approve"]
    return max(approvals, key=lambda a: a["decided_at"]) if approvals else None


def independent_annotations(row: dict[str, Any]) -> list[dict[str, Any]]:
    return sorted((a for a in row.get("annotations") or [] if a["annotator"] != row["created_by"]),
                  key=lambda a: a["annotator"])


def skip_reason(row: dict[str, Any]) -> str | None:
    adj = approval(row)
    if row["status"] != "approved" or adj is None:
        return "not_approved"
    if row.get("language", "en") != "en":
        return "language_not_english"
    if adj["final_label"] in ("insufficient_context", "out_of_scope"):
        return "final_label_not_publishable"
    if len(independent_annotations(row)) < 2:
        return "fewer_than_two_independent_annotations"
    return source_for(row)[1]


def build_record(row: dict[str, Any], record_id: str, version: str, salt: str) -> dict[str, Any]:
    adj = approval(row)
    assert adj is not None
    source, reason = source_for(row)
    assert source is not None, reason
    # The validator requires every community source to be traceable by a url or a title. Most Lab submissions have no
    # url, so the title points back to the Lab through data/releases/id-map.json (record id -> submission id).
    source["title"] = source["title"] or f"Community Lab submission {record_id}"
    annotations = independent_annotations(row)
    indiv = [{"annotator": pseudonym(a["annotator"], salt), "overall": a["overall"], "severity": a["severity"],
              "issue_tags": sorted(a["issue_tags"]), "notes": None} for a in annotations]
    dims = {d: None for d in DIMENSIONS}
    dims.update(adj.get("final_dimensions") or {})
    confidence = min((a["confidence"] for a in annotations), key=CONFIDENCE_ORDER.index)
    return {
        "id": record_id, "schema_version": "0.2.0", "modality": "text", "domain": row["domain"], "subdomain": None,
        "language": "en", "content": row["content"], "context": row["purpose"], "task_spec": row.get("task_context"),
        "origin": {"label": "unknown", "evidence": None},
        "source": source,
        "labels": {
            "overall": adj["final_label"], "severity": adj["final_severity"], "dimensions": dims,
            "issue_tags": sorted(adj["final_tags"]), "rationale": adj["final_rationale"],
            "evidence": [{"kind": "quote", "text": q} for q in adj["final_evidence"]],
            "span_annotations": [], "suggested_fix": adj.get("final_fix") or None,
        },
        "annotation": {"label_source": "human_adjudicated", "annotator_count": len(indiv), "adjudication_status": "adjudicated",
                       "confidence": confidence, "notes": adj["notes"], "individual_labels": indiv,
                       "disagreement": expected_disagreement(indiv)},
        "dataset": {"split": "unassigned", "synthetic_example": False, "leakage_group": "lab-" + pseudonym(row["created_by"], salt),
                    "near_duplicate_group": None, "dataset_version": version},
    }


def highest_existing_number(root: Path) -> int:
    best = 0
    for path in (root / "data").rglob("*.jsonl"):
        for m in re.finditer(r"aislop-text-(\d{6})", path.read_text(encoding="utf-8", errors="replace")):
            best = max(best, int(m.group(1)))
    return best


def export_records(rows: list[dict[str, Any]], version: str, salt: str, id_map: dict[str, str],
                   first_number: int) -> tuple[list[dict[str, Any]], list[dict[str, str]], dict[str, str]]:
    """Pure transform: Lab rows in, dataset records out. IDs are stable across releases through id_map."""
    records: list[dict[str, Any]] = []
    skipped: list[dict[str, str]] = []
    new_map = dict(id_map)
    number = first_number
    for row in sorted(rows, key=lambda r: ((approval(r) or {}).get("decided_at", ""), r["id"])):
        reason = skip_reason(row)
        if reason:
            skipped.append({"submission": row["id"], "reason": reason})
            continue
        if row["id"] not in new_map:
            new_map[row["id"]] = f"aislop-text-{number:06d}"
            number += 1
        records.append(build_record(row, new_map[row["id"]], version, salt))
    return records, skipped, new_map


Opener = Callable[[urllib.request.Request], Any]


def fetch_rows(url: str, key: str, opener: Opener = urllib.request.urlopen) -> list[dict[str, Any]]:
    parts = urllib.parse.urlparse(url)
    if parts.scheme != "https" and parts.hostname not in ("localhost", "127.0.0.1"):
        raise ExportError("SUPABASE_URL must be https; the service-role key must not travel over plain http")
    rows: list[dict[str, Any]] = []
    while True:
        query = urllib.parse.urlencode({"status": "eq.approved", "select": SELECT, "order": "created_at.asc"})
        req = urllib.request.Request(
            f"{url.rstrip('/')}/rest/v1/submissions?{query}",
            headers={"apikey": key, "Authorization": f"Bearer {key}", "Range-Unit": "items",
                     "Range": f"{len(rows)}-{len(rows) + PAGE - 1}"})
        try:
            with opener(req) as resp:
                page = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise ExportError(f"Supabase answered HTTP {exc.code}; check SUPABASE_URL and the service-role key") from None
        except (urllib.error.URLError, OSError, ValueError) as exc:
            raise ExportError(f"could not read from Supabase: {type(exc).__name__}") from None
        rows += page
        if len(page) < PAGE:
            return rows


TOOL_STEPS = [
    ("deduplicate", ["tools/dataset/deduplicate.py", "{file}", "--write"]),
    ("build_splits", ["tools/dataset/build_splits.py", "{file}", "--out", "{dir}/splits"]),
    ("validate_dataset", ["tools/dataset/validate_dataset.py", "{file}", "--splits-dir", "{dir}/splits"]),
    ("report_dataset", ["tools/dataset/report_dataset.py", "{file}", "--out", "{dir}/report"]),
]


def run_tools(file: Path, directory: Path) -> None:
    for name, argv in TOOL_STEPS:
        cmd = [sys.executable, *[a.format(file=file, dir=directory) for a in argv]]
        done = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode != 0:
            raise ExportError(f"{name} failed, so this is not a release:\n{(done.stdout + done.stderr).strip()[-1500:]}")


def make_release(rows: list[dict[str, Any]], version: str, salt: str, out_root: Path, id_map_path: Path) -> dict[str, Any]:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ExportError("--version must look like 0.2.0")
    if not salt:
        raise ExportError("EXPORT_PSEUDONYM_SALT is required (a secret string; keep it the same for every release)")
    final = out_root / version
    if final.exists():
        raise ExportError(f"{final} already exists; a release is never modified. Choose a new version.")
    id_map = json.loads(id_map_path.read_text(encoding="utf-8")) if id_map_path.exists() else {}
    first = max(highest_existing_number(ROOT), *(int(v[-6:]) for v in id_map.values()), 0) + 1
    records, skipped, new_map = export_records(rows, version, salt, id_map, first)
    if not records:
        raise ExportError("nothing to export: no approved record passed the export rules (see the skipped reasons)")
    partial = out_root / f"{version}.partial"
    if partial.exists():
        raise ExportError(f"{partial} exists from an earlier failed run; delete it and retry")
    partial.mkdir(parents=True)
    file = partial / f"aislop-text-v{version}.jsonl"
    file.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8", newline="\n")
    run_tools(file, partial)
    summary = {"version": version, "exported": len(records), "skipped": skipped,
               "note": "Skipped submissions stay in the Lab, display-only. Fix the cause and export them in a later version."}
    (partial / "export-report.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    os.replace(partial, final)
    id_map_path.parent.mkdir(parents=True, exist_ok=True)
    id_map_path.write_text(json.dumps(new_map, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "releases")
    ap.add_argument("--id-map", type=Path, default=None, help="default: <out>/id-map.json")
    ap.add_argument("--from-json", type=Path, help="read the rows from a saved JSON file instead of Supabase")
    args = ap.parse_args(argv)
    try:
        if args.from_json:
            rows = json.loads(args.from_json.read_text(encoding="utf-8"))
        else:
            url, key = os.environ.get("SUPABASE_URL", ""), os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
            if not url or not key:
                raise ExportError("set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in the environment")
            rows = fetch_rows(url, key)
        summary = make_release(rows, args.version, os.environ.get("EXPORT_PSEUDONYM_SALT", ""), args.out,
                               args.id_map or args.out / "id-map.json")
    except (ExportError, OSError, ValueError) as exc:
        print(f"export failed: {exc}", file=sys.stderr)
        return 1
    print(f"exported {summary['exported']} record(s) to {args.out / args.version}; skipped {len(summary['skipped'])}")
    for s in summary["skipped"]:
        print(f"  skipped {s['submission']}: {s['reason']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
