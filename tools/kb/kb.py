#!/usr/bin/env python3
"""Validate knowledge-base/patterns.json and render knowledge-base/PATTERNS.md.

Usage:
  python tools/kb/kb.py validate
  python tools/kb/kb.py render [--check]

Validation checks structure, unique IDs, enums, that dataset_tags exist in the dataset taxonomy,
and that references exist in sources/source-register.csv (or are 'PR' = project recommendation).
It cannot check whether a pattern is correct; that is a human review question.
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
            "confidence", "limitations"]
CATEGORY_PREFIX = {"writing": "WRT", "academic": "ACA", "research": "RES", "software": "COD", "testing": "TST",
                   "security": "SEC", "ui_ux": "UIX", "media": "MED", "agent": "AGT", "data_ml": "DAT",
                   "marketing": "MKT", "workplace": "WRK", "education": "EDU",
                   "documentation": "DOC", "open_source": "OSS", "high_stakes": "HSK", "social": "SOC"}
EXTRA_DOMAINS = {"any", "code", "ui_ux", "image", "video", "audio", "data_ml"}


def load() -> dict:
    return json.loads(KB.read_text(encoding="utf-8"))


def source_ids() -> set[str]:
    with REGISTER.open(encoding="utf-8", newline="") as fh:
        return {row["id"] for row in csv.DictReader(fh)}


def validate(kb: dict) -> list[str]:
    errs: list[str] = []
    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    domains = set(tax["domains"]) | EXTRA_DOMAINS
    sources = source_ids() | {"PR"}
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
        for d in p.get("domains", []):
            if d not in domains:
                errs.append(f"{pid}: unknown domain {d!r}")
        for t in p.get("dataset_tags", []):
            if t not in tax["tags"]:
                errs.append(f"{pid}: dataset tag {t!r} not in data/schema/taxonomy.json")
        for r in p.get("references", []):
            if r not in sources:
                errs.append(f"{pid}: reference {r!r} not in sources/source-register.csv")
        external = [r for r in p.get("references", []) if re.fullmatch(r"S\d+", r) and r != "S18"]
        if p.get("confidence") == "high" and not external:
            errs.append(f"{pid}: confidence 'high' requires an external source (not PR or S18)")
        if not isinstance(p.get("symptoms"), list):
            errs.append(f"{pid}: symptoms must be a list")
    return errs


def render(kb: dict) -> str:
    out = ["# Anti-AI-Slop pattern knowledge base", "",
           f"Generated from `knowledge-base/patterns.json` (kb_version {kb['kb_version']}) by `tools/kb/kb.py render`. Do not edit by hand.", "",
           kb["note"], "",
           "Severity: " + "; ".join(f"**{k}** = {v}" for k, v in kb["severity_levels"].items()), "",
           "Confidence: " + "; ".join(f"**{k}** = {v}" for k, v in kb["confidence_levels"].items()), "",
           "## Index", "", "| ID | Name | Category | Severity | Confidence |", "|---|---|---|---|---|"]
    for p in kb["patterns"]:
        out.append(f"| [{p['id']}](#{p['id'].lower()}) | {p['name']} | {p['category']} / {p['subcategory']} | {p['severity']} | {p['confidence']} |")
    for p in kb["patterns"]:
        out += ["", f"## {p['id']}", "", f"**{p['name']}** ({p['category']} / {p['subcategory']}; severity {p['severity']}; confidence {p['confidence']})", "",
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
