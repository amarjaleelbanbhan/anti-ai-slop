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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["validate", "render"])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    kb = load()
    errs = validate(kb)
    if args.command == "validate" or errs:
        for e in errs:
            print("ERROR:", e)
        print(f"{len(kb['patterns'])} patterns; {len(errs)} error(s) -> {'FAIL' if errs else 'PASS'}")
        if errs or args.command == "validate":
            return 1 if errs else 0
    text = render(kb)
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("PATTERNS.md is up to date" if ok else "PATTERNS.md is out of date; run tools/kb/kb.py render")
        return 0 if ok else 1
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
