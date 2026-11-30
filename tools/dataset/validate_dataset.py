#!/usr/bin/env python3
"""Validate an AI Slop text dataset (JSONL). Standard library only.

Usage:
  python tools/dataset/validate_dataset.py data/processed/aislop-text-v0.1.jsonl \
      [--splits-dir data/splits] [--report-dir data/reports]

Exit code 0 = no critical issues, 1 = at least one critical issue, 2 = usage error.

What this script CANNOT decide: whether a license claim is true, whether a label is right,
whether a fact is accurate, or whether personal data is truly absent. It flags mechanical
problems and suspicious patterns; humans must review the rest.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (Issue, SCHEMA_PATH, TAXONOMY_PATH, check_schema, content_hash,  # noqa: E402
                    load_json, load_jsonl, near_duplicate_pairs)

URL_RE = re.compile(r"^https?://[^\s/$.?#][^\s]*$", re.IGNORECASE)

# (code, regex, level). Critical = looks like a live credential; warning = possible personal data.
SECRET_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("secret_private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "critical"),
    ("secret_aws_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "critical"),
    ("secret_github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"), "critical"),
    ("secret_slack_token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"), "critical"),
    ("secret_api_key_prefix", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "critical"),
    ("secret_assignment", re.compile(r"(?i)\b(?:api[_-]?key|secret|password|passwd|token)\b\s*[:=]\s*['\"]?[A-Za-z0-9/+_\-]{16,}"), "critical"),
    ("pii_email", re.compile(r"\b[A-Za-z0-9._%+-]+@(?!example\.(?:com|org|net)\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "warning"),
    ("pii_phone", re.compile(r"(?<!\d)(?:\+?\d{1,3}[ -.])?(?:\(\d{2,4}\)|\d{2,4})[ -.]\d{3,4}[ -.]\d{3,4}(?!\d)"), "warning"),
    ("pii_ipv4", re.compile(r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b"), "warning"),
]


def load_schema_and_taxonomy() -> tuple[dict[str, Any], dict[str, Any]]:
    return load_json(SCHEMA_PATH), load_json(TAXONOMY_PATH)


def severity_label_issues(labels: dict[str, Any]) -> list[tuple[str, str]]:
    """Return (code, message) for label/severity/dimension inconsistencies."""
    out: list[tuple[str, str]] = []
    overall, sev = labels.get("overall"), labels.get("severity")
    dims = [v for v in (labels.get("dimensions") or {}).values() if isinstance(v, int)]
    tags = labels.get("issue_tags") or []
    if overall == "not_slop":
        if sev != 0:
            out.append(("severity_mismatch", "not_slop requires severity 0"))
        if any(d >= 2 for d in dims):
            out.append(("dimension_mismatch", "not_slop cannot have a dimension score >= 2"))
    elif overall == "borderline":
        if sev != 1:
            out.append(("severity_mismatch", "borderline requires severity 1"))
        if not tags:
            out.append(("tags_missing", "borderline requires at least one issue tag"))
    elif overall == "slop":
        if sev not in (2, 3):
            out.append(("severity_mismatch", "slop requires severity 2 or 3"))
        if not any(d >= 2 for d in dims):
            out.append(("dimension_mismatch", "slop requires at least one dimension score >= 2"))
        if not tags:
            out.append(("tags_missing", "slop requires at least one issue tag"))
    elif overall in ("insufficient_context", "out_of_scope"):
        if sev is not None:
            out.append(("severity_mismatch", f"{overall} requires severity null"))
        if tags:
            out.append(("tags_unexpected", f"{overall} must not carry issue tags"))
    return out


def expected_disagreement(indiv: list[dict[str, Any]]) -> str | None:
    """Highest level at which independent annotators differed; None if fewer than two labels."""
    if len(indiv) < 2:
        return None
    if len({x["overall"] for x in indiv}) > 1:
        return "overall_label"
    if len({x["severity"] for x in indiv}) > 1:
        return "severity_only"
    if len({tuple(sorted(x["issue_tags"])) for x in indiv}) > 1:
        return "tags_only"
    return "none"


def validate_record(rec: dict[str, Any], schema: dict[str, Any], tax: dict[str, Any],
                    line: int | None) -> list[Issue]:
    rid = rec.get("id") if isinstance(rec.get("id"), str) else None
    issues: list[Issue] = []

    def add(level: str, code: str, msg: str) -> None:
        issues.append(Issue(level, code, msg, rid, line))

    for err in check_schema(rec, schema):
        add("critical", "schema", err)
    if issues:  # structure is broken; cross-field checks would only add noise
        return issues

    content: str = rec["content"]
    labels, src, ann, ds, origin = rec["labels"], rec["source"], rec["annotation"], rec["dataset"], rec["origin"]

    if not content.strip():
        add("critical", "empty_content", "content is blank")
    if not rec["context"].strip():
        add("critical", "empty_context", "context is blank")

    # tags must come from the controlled taxonomy and apply to this domain
    for tag in labels["issue_tags"]:
        tdef = tax["tags"].get(tag)
        if tdef is None:
            add("critical", "unknown_tag", f"issue tag '{tag}' is not in taxonomy.json")
            continue
        domains = tdef["domains"]
        if domains != ["any"] and rec["domain"] not in domains:
            add("warning", "tag_domain", f"tag '{tag}' is not defined for domain '{rec['domain']}'")

    for code, msg in severity_label_issues(labels):
        add("critical", code, msg)

    if not isinstance(labels["rationale"], str) or len(labels["rationale"].split()) < 8:
        if labels["overall"] in ("slop", "borderline", "not_slop"):
            add("critical", "rationale_short", "rationale must explain standard, failure, and evidence (>= 8 words)")

    # evidence
    quotes = 0
    for i, ev in enumerate(labels["evidence"]):
        if ev["kind"] == "quote":
            quotes += 1
            if ev["text"] not in content:
                add("critical", "evidence_not_substring", f"evidence[{i}] quote is not an exact substring of content")
    if labels["overall"] in ("slop", "borderline") and not (labels["suggested_fix"] or "").strip():
        add("critical", "fix_missing", f"{labels['overall']} requires a non-empty labels.suggested_fix")
    if labels["overall"] == "slop" and not labels["evidence"]:
        add("critical", "evidence_missing", "slop label requires at least one evidence item")

    # spans: offsets must match the exact content string
    spans = labels["span_annotations"]
    for i, sp in enumerate(spans):
        s, e = sp["start"], sp["end"]
        if not (0 <= s < e <= len(content)):
            add("critical", "span_range", f"span[{i}] offsets {s}:{e} outside content length {len(content)}")
            continue
        if content[s:e] != sp["text"]:
            add("critical", "span_text", f"span[{i}] text does not equal content[{s}:{e}]")
        if sp["tag"] not in labels["issue_tags"]:
            add("critical", "span_tag", f"span[{i}] tag '{sp['tag']}' is not among the record's issue_tags")

    # provenance and rights
    if src["type"] in ("community_submission", "licensed_dataset", "public_domain_text") and not (src.get("url") or src.get("title")):
        add("critical", "source_untraceable", f"source.type '{src['type']}' needs a url or title")
    if src.get("url") is not None and not URL_RE.match(src["url"]):
        add("critical", "bad_url", f"source.url is not a valid http(s) URL: {src['url']!r}")
    if src["license"] == "pointer_only_no_redistribution" or src["type"] == "pointer_only":
        add("critical", "not_redistributable", "pointer-only sources must not carry content in a released file")
    if src["type"] in ("original_example", "llm_generated_example") and src["license"] != "project_owned":
        add("critical", "license_mismatch", "project-created examples must use license 'project_owned'")
    if src["type"] == "llm_generated_example" and not ds["synthetic_example"]:
        add("critical", "synthetic_flag", "llm_generated_example must set synthetic_example=true")
    if ds["synthetic_example"] and src["type"] not in ("original_example", "llm_generated_example"):
        add("critical", "synthetic_source", "synthetic_example=true requires source.type original_example or llm_generated_example")

    # origin is a separate variable and needs evidence when it is not 'unknown'
    if origin["label"] != "unknown" and not origin["evidence"]:
        add("critical", "origin_no_evidence", f"origin '{origin['label']}' requires origin.evidence (default is 'unknown')")

    # annotation honesty
    ls, status, n = ann["label_source"], ann["adjudication_status"], ann["annotator_count"]
    if ls == "llm_suggested_unreviewed" and (n != 0 or status != "provisional"):
        add("critical", "annotation_inconsistent", "llm_suggested_unreviewed requires annotator_count 0 and status 'provisional'")
    if ls == "human_single" and (n != 1 or status != "provisional"):
        add("critical", "annotation_inconsistent", "human_single requires annotator_count 1 and status 'provisional'")
    if ls in ("human_double", "human_adjudicated") and n < 2:
        add("critical", "annotation_inconsistent", f"{ls} requires annotator_count >= 2")
    if status == "double_annotated" and ls not in ("human_double", "human_adjudicated"):
        add("critical", "annotation_inconsistent", "double_annotated status requires human_double or human_adjudicated label_source")
    if status == "adjudicated" and ls != "human_adjudicated":
        add("critical", "annotation_inconsistent", "adjudicated status requires label_source human_adjudicated")

    # individual human labels and disagreement tracking (schema 0.2.0)
    indiv = ann["individual_labels"]
    if ls in ("human_double", "human_adjudicated") and len(indiv) < 2:
        add("critical", "individual_labels_missing", f"{ls} requires >= 2 individual_labels (one per human annotator)")
    if indiv and len(indiv) != n:
        add("critical", "annotator_count_mismatch", f"annotator_count {n} != number of individual_labels {len(indiv)}")
    if len({x["annotator"] for x in indiv}) != len(indiv):
        add("critical", "annotator_duplicate", "the same annotator appears twice in individual_labels")
    for j, x in enumerate(indiv):
        for tag in x["issue_tags"]:
            if tag not in tax["tags"]:
                add("critical", "unknown_tag", f"individual_labels[{j}] tag '{tag}' is not in taxonomy.json")
    expected = expected_disagreement(indiv)
    if ann["disagreement"] != expected:
        add("critical", "disagreement_mismatch", f"annotation.disagreement is {ann['disagreement']!r}; individual_labels imply {expected!r}")

    if ds["split"] != "unassigned" and not ds["leakage_group"]:
        add("critical", "no_group", "assigned split requires a leakage_group")

    # secrets / personal data scan over every free-text field
    texts = {"content": content, "context": rec["context"], "task_spec": rec.get("task_spec") or "",
             "rationale": labels["rationale"]}
    for fname, text in texts.items():
        for code, pat, level in SECRET_PATTERNS:
            if pat.search(text):
                add(level, code, f"possible sensitive pattern in {fname}; manual review required")
    return issues


def validate_records(records: list[dict[str, Any]], lines: list[int]) -> tuple[list[Issue], dict[str, Any]]:
    schema, tax = load_schema_and_taxonomy()
    issues: list[Issue] = []
    for rec, ln in zip(records, lines):
        issues += validate_record(rec, schema, tax, ln)

    ids: Counter[str] = Counter(r["id"] for r in records if isinstance(r.get("id"), str))
    for rid, c in ids.items():
        if c > 1:
            issues.append(Issue("critical", "duplicate_id", f"id appears {c} times", rid))

    by_hash: dict[str, list[str]] = {}
    for r in records:
        if isinstance(r.get("content"), str) and r["content"].strip():
            by_hash.setdefault(content_hash(r["content"]), []).append(r.get("id", "?"))
    for h, rids in by_hash.items():
        if len(rids) > 1:
            issues.append(Issue("critical", "duplicate_content", f"identical content (hash {h[:12]}) in {rids}"))

    good = [r for r in records if isinstance(r.get("content"), str) and isinstance(r.get("dataset"), dict)]
    near = near_duplicate_pairs(good)
    group_of = {r.get("id"): (r.get("dataset") or {}).get("near_duplicate_group") for r in good}
    for a, b, score in near:
        ga, gb = group_of.get(a), group_of.get(b)
        if ga is None or ga != gb:
            issues.append(Issue("warning", "near_duplicate", f"{a} and {b} are near-duplicates (Jaccard {score}) but not in the same near_duplicate_group"))
    return issues, build_stats(records, len(near))


def build_stats(records: list[dict[str, Any]], near_pairs: int) -> dict[str, Any]:
    def count(fn: Any) -> dict[str, int]:
        c: Counter[str] = Counter()
        for r in records:
            try:
                c[str(fn(r))] += 1
            except (KeyError, TypeError):
                c["<invalid>"] += 1
        return dict(sorted(c.items()))
    return {
        "record_count": len(records),
        "by_overall_label": count(lambda r: r["labels"]["overall"]),
        "by_domain": count(lambda r: r["domain"]),
        "by_language": count(lambda r: r["language"]),
        "by_origin": count(lambda r: r["origin"]["label"]),
        "by_source_type": count(lambda r: r["source"]["type"]),
        "by_synthetic": count(lambda r: r["dataset"]["synthetic_example"]),
        "by_label_source": count(lambda r: r["annotation"]["label_source"]),
        "by_adjudication_status": count(lambda r: r["annotation"]["adjudication_status"]),
        "by_split_field": count(lambda r: r["dataset"]["split"]),
        "by_leakage_group": count(lambda r: r["dataset"]["leakage_group"]),
        "near_duplicate_pairs_found": near_pairs,
    }


def validate_splits(splits_dir: Path, processed: list[dict[str, Any]]) -> list[Issue]:
    """Check split files against the processed file: coverage, disjointness, group leakage."""
    issues: list[Issue] = []
    split_records: dict[str, list[dict[str, Any]]] = {}
    for name in ("train", "validation", "test"):
        loaded = load_jsonl(splits_dir / f"{name}.jsonl")
        issues += loaded.issues
        split_records[name] = loaded.records
        for r in loaded.records:
            if r.get("dataset", {}).get("split") != name:
                issues.append(Issue("critical", "split_field_mismatch", f"record in {name}.jsonl has dataset.split={r.get('dataset', {}).get('split')!r}", r.get("id")))

    seen_id: dict[str, str] = {}
    group_split: dict[str, set[str]] = {}
    ndg_split: dict[str, set[str]] = {}
    hash_split: dict[str, set[str]] = {}
    for name, recs in split_records.items():
        for r in recs:
            rid = r.get("id")
            if rid in seen_id:
                issues.append(Issue("critical", "split_overlap", f"id present in both {seen_id[rid]} and {name}", rid))
            seen_id[rid] = name
            ds = r.get("dataset", {})
            group_split.setdefault(ds.get("leakage_group", "?"), set()).add(name)
            if ds.get("near_duplicate_group"):
                ndg_split.setdefault(ds["near_duplicate_group"], set()).add(name)
            if isinstance(r.get("content"), str):
                hash_split.setdefault(content_hash(r["content"]), set()).add(name)
    for g, s in group_split.items():
        if len(s) > 1:
            issues.append(Issue("critical", "group_leakage", f"leakage_group '{g}' spans splits {sorted(s)}"))
    for g, s in ndg_split.items():
        if len(s) > 1:
            issues.append(Issue("critical", "near_duplicate_leakage", f"near_duplicate_group '{g}' spans splits {sorted(s)}"))
    for h, s in hash_split.items():
        if len(s) > 1:
            issues.append(Issue("critical", "content_leakage", f"identical content (hash {h[:12]}) spans splits {sorted(s)}"))

    processed_ids = {r.get("id") for r in processed}
    if set(seen_id) != processed_ids:
        missing = sorted(processed_ids - set(seen_id))
        extra = sorted(set(seen_id) - processed_ids)
        issues.append(Issue("critical", "split_coverage", f"splits do not match processed file; missing={missing[:5]} extra={extra[:5]}"))
    return issues


def write_reports(report_dir: Path, path: Path, issues: list[Issue], stats: dict[str, Any]) -> None:
    report_dir.mkdir(parents=True, exist_ok=True)
    crit = [i for i in issues if i.level == "critical"]
    warn = [i for i in issues if i.level == "warning"]
    machine = {"file": path.name, "passed": not crit, "critical_count": len(crit), "warning_count": len(warn),
               "stats": stats, "issues": [i.as_dict() for i in issues]}
    (report_dir / "validation_report.json").write_text(json.dumps(machine, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [f"# Validation summary: {path.name}", "",
             f"Result: **{'PASS' if not crit else 'FAIL'}** ({len(crit)} critical, {len(warn)} warnings)", "",
             "Passing means the mechanical checks passed. It does not establish that licenses are valid, "
             "labels are correct, facts are accurate, or that no personal data remains.", "",
             f"Records: {stats['record_count']}", ""]
    for key in ("by_overall_label", "by_domain", "by_language", "by_origin", "by_source_type", "by_synthetic",
                "by_label_source", "by_adjudication_status", "by_split_field"):
        lines.append(f"- {key.replace('_', ' ')}: " + ", ".join(f"{k}={v}" for k, v in stats[key].items()))
    if issues:
        lines += ["", "## Issues", ""]
        lines += [f"- {i}" for i in issues]
    (report_dir / "validation_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dataset", type=Path)
    ap.add_argument("--splits-dir", type=Path, default=None)
    ap.add_argument("--report-dir", type=Path, default=None)
    args = ap.parse_args(argv)

    loaded = load_jsonl(args.dataset)
    issues = list(loaded.issues)
    stats: dict[str, Any] = build_stats(loaded.records, 0)
    if loaded.records:
        more, stats = validate_records(loaded.records, loaded.lines)
        issues += more
        if args.splits_dir:
            issues += validate_splits(args.splits_dir, loaded.records)
    else:
        issues.append(Issue("critical", "empty_dataset", "no valid records were loaded"))
    if args.report_dir:
        write_reports(args.report_dir, args.dataset, issues, stats)
    for i in issues:
        print(i)
    crit = sum(1 for i in issues if i.level == "critical")
    print(f"\n{stats['record_count']} records; {crit} critical, {len(issues) - crit} warnings -> {'FAIL' if crit else 'PASS'}")
    return 1 if crit else 0


if __name__ == "__main__":
    sys.exit(main())
