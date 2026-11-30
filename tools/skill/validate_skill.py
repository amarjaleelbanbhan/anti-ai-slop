#!/usr/bin/env python3
"""Check an Agent Skill directory against the documented SKILL.md format. Standard library only.

Usage: python tools/skill/validate_skill.py skills/anti-ai-slop
Exit code 0 = no errors (warnings allowed), 1 = errors, 2 = usage error.

Rules come from Anthropic's published Agent Skills docs (overview + best practices, fetched
2026-11-30): name <= 64 chars of [a-z0-9-], no reserved words 'anthropic'/'claude', no XML tags;
description non-empty, <= 1024 chars, no XML tags; body under 500 lines; reference files one level
deep from SKILL.md; reference files over 100 lines should open with a table of contents; forward
slashes only. For portability to claude.ai uploads and the Skills API only these frontmatter keys
are accepted: name, description, license, compatibility, metadata, allowed-tools.

This checks FORMAT. It cannot tell you whether the skill actually changes agent behaviour; that
needs the evaluation described in docs/skill-evaluation.md.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

PORTABLE_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
RESERVED = ("anthropic", "claude")
NAME_RE = re.compile(r"^[a-z0-9-]+$")
TAG_RE = re.compile(r"<[A-Za-z/][^>]*>")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
TARGET_BODY_LINES = 300
MAX_BODY_LINES = 500


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str, list[str]]:
    """Parse the small YAML subset skills use: `key: value` and one nested level. Returns (data, body, errors)."""
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, ["SKILL.md must start with a '---' frontmatter line"]
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}, text, ["frontmatter is not closed with a second '---' line"]
    data: dict[str, Any] = {}
    current: str | None = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        m = re.match(r"^\s*([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if not m:
            errors.append(f"cannot parse frontmatter line: {raw!r}")
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in ("|", ">", "|-", ">-"):
            errors.append(f"block scalars are not supported in frontmatter (key '{key}'); use a single-line value")
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        if indent == 0:
            current = key
            data[key] = val if val != "" else {}
        elif isinstance(data.get(current or ""), dict):
            data[current][key] = val  # type: ignore[index]
        else:
            errors.append(f"unexpected indented line under '{current}': {raw!r}")
    return data, "\n".join(lines[end + 1:]), errors


def validate_skill(skill_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"{skill_md} not found"], []
    data, body, perrs = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    errors += perrs

    name, desc = data.get("name"), data.get("description")
    if not isinstance(name, str) or not name:
        errors.append("frontmatter 'name' is required")
    else:
        if len(name) > 64:
            errors.append(f"name is {len(name)} chars; max 64")
        if not NAME_RE.match(name):
            errors.append("name must contain only lowercase letters, numbers, and hyphens")
        if TAG_RE.search(name):
            errors.append("name must not contain XML tags")
        for word in RESERVED:
            if word in name:
                errors.append(f"name must not contain reserved word '{word}'")
        if name != skill_dir.name:
            warnings.append(f"name '{name}' differs from directory name '{skill_dir.name}'")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("frontmatter 'description' is required and must be non-empty")
    else:
        if len(desc) > 1024:
            errors.append(f"description is {len(desc)} chars; max 1024")
        if TAG_RE.search(desc):
            errors.append("description must not contain XML tags")
        if re.match(r"^(i |you |we |my |your )", desc.strip(), re.IGNORECASE):
            warnings.append("description should be written in the third person")
        if not re.search(r"\b(use when|when to use|use for|use this when|activate when)\b", desc, re.IGNORECASE):
            warnings.append("description should say when to use the skill ('Use when ...')")
    for key in data:
        if key not in PORTABLE_KEYS:
            errors.append(f"frontmatter key '{key}' is not accepted for portable upload (allowed: {sorted(PORTABLE_KEYS)})")

    n_body = len(body.strip().splitlines())
    if n_body >= MAX_BODY_LINES:
        errors.append(f"SKILL.md body is {n_body} lines; must be under {MAX_BODY_LINES}")
    elif n_body > TARGET_BODY_LINES:
        warnings.append(f"SKILL.md body is {n_body} lines; project target is under {TARGET_BODY_LINES}")

    linked: set[Path] = set()
    for target in LINK_RE.findall(body):
        t = target.split("#")[0].strip()
        if not t or re.match(r"^[a-z]+://", t):
            continue
        if "\\" in t:
            errors.append(f"link uses a backslash path: {t}")
        p = (skill_dir / t).resolve()
        if not p.exists():
            errors.append(f"SKILL.md links to a missing file: {t}")
        else:
            linked.add(p)

    all_files = [p for p in skill_dir.rglob("*") if p.is_file() and p != skill_md]
    for f in all_files:
        rel = f.relative_to(skill_dir).as_posix()
        if f.suffix in (".py", ".sh", ".ps1", ".js", ".bat", ".exe"):
            errors.append(f"{rel}: executable/script file; this guidance-only skill must not ship scripts")
        if f.resolve() not in linked:
            warnings.append(f"{rel} is not linked from SKILL.md (orphan)")
        if f.suffix == ".md":
            text = f.read_text(encoding="utf-8")
            lines = text.splitlines()
            if len(lines) > 100 and not re.search(r"^#{1,3}\s+Contents\b", text, re.MULTILINE | re.IGNORECASE):
                warnings.append(f"{rel} is {len(lines)} lines and has no 'Contents' section")
            for target in LINK_RE.findall(text):
                t = target.split("#")[0].strip()
                if t.endswith(".md") and not re.match(r"^[a-z]+://", t):
                    warnings.append(f"{rel} links to another file ({t}); keep references one level deep from SKILL.md")
            if re.search(r"https?://", text):
                warnings.append(f"{rel} contains a URL; guidance skills should not depend on external fetches")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skill_dir", type=Path)
    args = ap.parse_args(argv)
    if not args.skill_dir.is_dir():
        print(f"not a directory: {args.skill_dir}")
        return 2
    errors, warnings = validate_skill(args.skill_dir)
    for e in errors:
        print("ERROR:", e)
    for w in warnings:
        print("WARNING:", w)
    print(f"{len(errors)} error(s), {len(warnings)} warning(s) -> {'FAIL' if errors else 'PASS'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
