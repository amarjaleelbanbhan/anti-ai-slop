#!/usr/bin/env python3
"""Validate knowledge-base/patterns.json and render knowledge-base/PATTERNS.md.

Usage:
  python tools/kb/kb.py validate
  python tools/kb/kb.py render [--check]

Validation checks structure, unique IDs, enums, that dataset_tags exist in the dataset taxonomy,
and that references exist in sources/source-register.csv (or are 'PR' = project recommendation).
It also enforces the evidence rules: 'high' confidence and the 'external_evidence' basis need at least one
external source whose register entry is Verified or Partial (local files and secondary compilations do not
count); a 'project_recommendation' must cite PR and cannot be 'high'; a 'hypothesis' must be 'low'.
False-positive controls must reference existing patterns.
It cannot check whether a pattern is correct, or whether a source supports it; that is a human review question.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "knowledge-base" / "patterns.json"
OUT = ROOT / "knowledge-base" / "PATTERNS.md"
TAXONOMY = ROOT / "data" / "schema" / "taxonomy.json"
REGISTER = ROOT / "sources" / "source-register.csv"

REQUIRED = ["id", "category", "subcategory", "name", "description", "symptoms", "why_problematic", "bad_example",
            "improved_example", "detection", "correction", "severity", "domains", "dataset_tags", "references",
            "confidence", "evidence_basis", "limitations"]
FPC_REQUIRED = ["id", "feature", "not_a_defect_because", "becomes_a_finding_when", "detection", "related_patterns"]
# Local files and secondary compilations in the register never count as external evidence.
NON_EXTERNAL = {"S18", "S19", "S20", "S21"}
CATEGORY_PREFIX = {"writing": "WRT", "academic": "ACA", "research": "RES", "software": "COD", "testing": "TST",
                   "security": "SEC", "ui_ux": "UIX", "media": "MED", "agent": "AGT", "data_ml": "DAT",
                   "marketing": "MKT", "workplace": "WRK", "education": "EDU",
                   "documentation": "DOC", "open_source": "OSS", "high_stakes": "HSK", "social": "SOC", "conversation": "CNV"}
EXTRA_DOMAINS = {"any", "code", "ui_ux", "image", "video", "audio", "data_ml"}


def load() -> dict:
    return json.loads(KB.read_text(encoding="utf-8"))


def source_register() -> dict[str, dict]:
    with REGISTER.open(encoding="utf-8", newline="") as fh:
        return {row["id"]: row for row in csv.DictReader(fh)}


def source_ids() -> set[str]:
    return set(source_register())


def qualifying_external(refs: list[str], register: dict[str, dict]) -> list[str]:
    """External sources that were at least partly verified (register 'verification' starts Verified or Partial)."""
    return [r for r in refs if r in register and r not in NON_EXTERNAL
            and register[r]["verification"].startswith(("Verified", "Partial"))]


def validate(kb: dict) -> list[str]:
    errs: list[str] = []
    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    domains = set(tax["domains"]) | EXTRA_DOMAINS
    register = source_register()
    sources = set(register) | {"PR"}
    seen: set[str] = set()
    for i, p in enumerate(kb.get("patterns", [])):
        pid = p.get("id", f"#{i}")
        for key in REQUIRED:
            if key not in p or p[key] in ("", None) or (isinstance(p[key], list) and key not in ("dataset_tags",) and not p[key]):
                errs.append(f"{pid}: missing or empty '{key}'")
        extra = set(p) - set(REQUIRED)
        if extra:
            errs.append(f"{pid}: unexpected fields {sorted(extra)}")
        if pid in seen:
            errs.append(f"{pid}: duplicate id")
        seen.add(pid)
        prefix = CATEGORY_PREFIX.get(p.get("category"))
        if prefix is None:
            errs.append(f"{pid}: unknown category {p.get('category')!r}")
        elif not re.fullmatch(prefix + r"-\d{3}", str(pid)):
            errs.append(f"{pid}: id must match {prefix}-NNN for category {p.get('category')}")
        if p.get("severity") not in kb["severity_levels"]:
            errs.append(f"{pid}: severity {p.get('severity')!r} not in {list(kb['severity_levels'])}")
        if p.get("confidence") not in kb["confidence_levels"]:
            errs.append(f"{pid}: confidence {p.get('confidence')!r} not in {list(kb['confidence_levels'])}")
        if any(not isinstance(p.get(k), list) or any(not isinstance(x, str) or not x.strip() for x in p[k])
               for k in ("symptoms", "domains", "dataset_tags", "references")):
            errs.append(f"{pid}: symptoms, domains, dataset_tags and references must be lists of nonblank strings")
            continue
        for d in p.get("domains", []):
            if d not in domains:
                errs.append(f"{pid}: unknown domain {d!r}")
        for t in p.get("dataset_tags", []):
            if t not in tax["tags"]:
                errs.append(f"{pid}: dataset tag {t!r} not in data/schema/taxonomy.json")
        for r in p.get("references", []):
            if r not in sources:
                errs.append(f"{pid}: reference {r!r} not in sources/source-register.csv")
        external = qualifying_external(p.get("references", []), register)
        basis = p.get("evidence_basis")
        if basis not in kb.get("evidence_bases", {}):
            errs.append(f"{pid}: evidence_basis {basis!r} not in {list(kb.get('evidence_bases', {}))}")
        if p.get("confidence") == "high" and not external:
            errs.append(f"{pid}: confidence 'high' requires a verified or partly verified external source")
        if basis == "external_evidence" and not external:
            errs.append(f"{pid}: evidence_basis 'external_evidence' requires a verified or partly verified external source")
        if basis == "project_recommendation" and (p.get("confidence") == "high" or "PR" not in p.get("references", [])):
            errs.append(f"{pid}: a project recommendation must cite PR and cannot have 'high' confidence")
        if basis == "hypothesis" and p.get("confidence") != "low":
            errs.append(f"{pid}: a hypothesis must have 'low' confidence")
        if not isinstance(p.get("symptoms"), list):
            errs.append(f"{pid}: symptoms must be a list")
    return errs + validate_controls(kb, seen)


def validate_controls(kb: dict, pattern_ids: set[str]) -> list[str]:
    """False-positive controls: features that are not defects on their own."""
    controls = kb.get("false_positive_controls")
    if not controls:
        return ["false_positive_controls: missing or empty"]
    errs: list[str] = []
    seen: set[str] = set()
    for i, c in enumerate(controls):
        cid = c.get("id", f"control #{i}")
        for key in FPC_REQUIRED:
            if key not in c or c[key] in ("", None, []):
                errs.append(f"{cid}: missing or empty '{key}'")
        if set(c) - set(FPC_REQUIRED):
            errs.append(f"{cid}: unexpected fields {sorted(set(c) - set(FPC_REQUIRED))}")
        if not re.fullmatch(r"FPC-\d{3}", str(cid)) or cid in seen:
            errs.append(f"{cid}: id must be a unique FPC-NNN")
        seen.add(cid)
        for pid in c.get("related_patterns", []):
            if pid not in pattern_ids:
                errs.append(f"{cid}: unknown related pattern {pid}")
    return errs


def render(kb: dict) -> str:
    out = ["# Anti-AI-Slop pattern knowledge base", "",
           f"Generated from `knowledge-base/patterns.json` (kb_version {kb['kb_version']}) by `tools/kb/kb.py render`. Do not edit by hand.", "",
           kb["note"], "",
           "Severity: " + "; ".join(f"**{k}** = {v}" for k, v in kb["severity_levels"].items()), "",
           "Confidence (strength of evidence, not seriousness): "
           + "; ".join(f"**{k}** = {v}" for k, v in kb["confidence_levels"].items()), "",
           "Evidence basis: " + "; ".join(f"**{k}** = {v}" for k, v in kb["evidence_bases"].items()), "",
           "## Not defects on their own (false-positive controls)", "",
           "Each feature below is a legitimate choice. A finding must name a failure of purpose, never the feature alone. "
           "`contextual_review` means no automatic check can decide it; a person must judge it against the work's purpose.", "",
           "| ID | Feature | Why it is not a defect | A finding only when | Detection | Related |", "|---|---|---|---|---|---|"]
    for c in kb["false_positive_controls"]:
        related = ", ".join(f"[{r}](#{r.lower()})" for r in c["related_patterns"])
        out.append(f"| {c['id']} | {c['feature']} | {c['not_a_defect_because']} | {c['becomes_a_finding_when']} | {c['detection']} | {related} |")
    out += ["", "## Index", "", "| ID | Name | Category | Severity | Confidence | Evidence basis |", "|---|---|---|---|---|---|"]
    for p in kb["patterns"]:
        out.append(f"| [{p['id']}](#{p['id'].lower()}) | {p['name']} | {p['category']} / {p['subcategory']} | {p['severity']} "
                   f"| {p['confidence']} | {p['evidence_basis']} |")
    for p in kb["patterns"]:
        out += ["", f"## {p['id']}", "", f"**{p['name']}** ({p['category']} / {p['subcategory']}; severity {p['severity']}; "
                f"confidence {p['confidence']}; evidence basis {p['evidence_basis']})", "",
                p["description"], "",
                "- **Symptoms:** " + "; ".join(p["symptoms"]),
                f"- **Why it matters:** {p['why_problematic']}",
                f"- **Poor (synthetic):** `{p['bad_example']}`".replace("\n", " "),
                f"- **Improved (synthetic):** `{p['improved_example']}`".replace("\n", " "),
                f"- **Detect:** {p['detection']}",
                f"- **Correct:** {p['correction']}",
                f"- **Domains:** {', '.join(p['domains'])}",
                f"- **Dataset tags:** {', '.join(p['dataset_tags']) or 'none (no dataset track for this domain yet)'}",
                f"- **References:** {', '.join(p['references'])} (see `sources/source-register.csv`; PR = project recommendation)",
                f"- **Limits and false-positive risk:** {p['limitations']}"]
    return "\n".join(out) + "\n"


CATEGORIES = ROOT / "knowledge-base" / "categories.json"
COVERAGE_OUT = ROOT / "knowledge-base" / "COVERAGE.md"
SKILL_REFS = ROOT / "skills" / "anti-ai-slop" / "references"
TRACKS = {"text", "academic", "code", "ui", "image", "video", "audio", "agent", "none"}
CAT_REQUIRED = ["id", "name", "origin", "scope", "kb_patterns", "skill_references", "dataset_track", "dataset_status", "detection"]


def load_categories() -> dict:
    return json.loads(CATEGORIES.read_text(encoding="utf-8"))


def validate_categories(kb: dict, cats: dict) -> list[str]:
    """Every category links to existing patterns and skill references; every pattern belongs to a category;
    statuses come from the declared enums; KB IDs cited in skill references exist."""
    errs: list[str] = []
    pattern_ids = {p["id"] for p in kb["patterns"]}
    covered: set[str] = set()
    seen: set[str] = set()
    for c in cats.get("categories", []):
        cid = c.get("id", "?")
        for key in CAT_REQUIRED:
            if key not in c or c[key] in ("", None, []):
                errs.append(f"category {cid}: missing or empty '{key}'")
        if set(c) - set(CAT_REQUIRED):
            errs.append(f"category {cid}: unexpected fields {sorted(set(c) - set(CAT_REQUIRED))}")
        if cid in seen:
            errs.append(f"category {cid}: duplicate id")
        seen.add(cid)
        if len(c.get("kb_patterns", [])) != len(set(c.get("kb_patterns", []))):
            errs.append(f"category {cid}: duplicate pattern inflates coverage")
        for pid in c.get("kb_patterns", []):
            if pid not in pattern_ids:
                errs.append(f"category {cid}: unknown pattern {pid}")
            covered.add(pid)
        for ref in c.get("skill_references", []):
            if not (SKILL_REFS / ref).is_file():
                errs.append(f"category {cid}: skill reference {ref} does not exist")
        if c.get("dataset_track") not in TRACKS:
            errs.append(f"category {cid}: unknown dataset_track {c.get('dataset_track')!r}")
        if c.get("dataset_status") not in cats["dataset_statuses"]:
            errs.append(f"category {cid}: unknown dataset_status {c.get('dataset_status')!r}")
        if c.get("detection") not in cats["detection_statuses"]:
            errs.append(f"category {cid}: unknown detection status {c.get('detection')!r}")
    for pid in sorted(pattern_ids - covered):
        errs.append(f"pattern {pid} is not assigned to any category in categories.json")
    for ref in sorted(SKILL_REFS.glob("*.md")):
        for cited in sorted(set(re.findall(r"`([A-Z]{3}-\d{3})`", ref.read_text(encoding="utf-8")))):
            if cited not in pattern_ids:
                errs.append(f"{ref.name} cites unknown pattern {cited}")
    return errs


def render_coverage(kb: dict, cats: dict) -> str:
    sev = {p["id"]: p["severity"] for p in kb["patterns"]}
    out = ["# Coverage matrix", "",
           f"Generated from `knowledge-base/categories.json` (categories_version {cats['categories_version']}) by `tools/kb/kb.py render`. Do not edit by hand.", "",
           cats["note"], "",
           "| ID | Category | KB patterns | Skill guidance | Dataset track | Dataset status | Detection | Origin |",
           "|---|---|---|---|---|---|---|---|"]
    for c in cats["categories"]:
        refs = ", ".join(f"`{r}`" for r in c["skill_references"])
        out.append(f"| {c['id']} | {c['name']} | {len(c['kb_patterns'])} | {refs} | {c['dataset_track']} | {c['dataset_status']} | {c['detection']} | {c['origin']} |")
    out += ["", "Status meanings:", ""]
    out += [f"- dataset `{k}`: {v}" for k, v in cats["dataset_statuses"].items()]
    out += [f"- detection `{k}`: {v}" for k, v in cats["detection_statuses"].items()]
    out += ["", "## Categories", ""]
    for c in cats["categories"]:
        thin = " **(thin: fewer than 3 patterns)**" if len(c["kb_patterns"]) < 3 else ""
        out += [f"### {c['id']}. {c['name']}{thin}", "", c["scope"], "",
                "- Patterns: " + ", ".join(f"[{p}](PATTERNS.md#{p.lower()}) ({sev[p]})" for p in c["kb_patterns"]), ""]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["validate", "render"])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    kb = load()
    cats = load_categories()
    errs = validate(kb) + validate_categories(kb, cats)
    if args.command == "validate" or errs:
        for e in errs:
            print("ERROR:", e)
        print(f"{len(kb['patterns'])} patterns, {len(cats['categories'])} categories; {len(errs)} error(s) -> {'FAIL' if errs else 'PASS'}")
        if errs or args.command == "validate":
            return 1 if errs else 0
    outputs = {OUT: render(kb), COVERAGE_OUT: render_coverage(kb, cats)}
    if args.check:
        stale = [p.name for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        print("PATTERNS.md and COVERAGE.md are up to date" if not stale else f"out of date: {stale}; run tools/kb/kb.py render")
        return 1 if stale else 0
    for path, text in outputs.items():
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
