#!/usr/bin/env python3
"""Build reproducible, group-aware train/validation/test splits.

Records are first merged into units: any two records that share a `leakage_group` OR a
`near_duplicate_group` belong to the same unit, and a unit is never split. Units are ordered by
SHA-256(seed + unit key) and assigned greedily to the split furthest below its target size.
No randomness other than the fixed seed is used, so the output is reproducible.

Usage:
  python tools/dataset/build_splits.py data/processed/aislop-text-v0.1.jsonl --out data/splits [--seed 20261130]
  python tools/dataset/build_splits.py data/processed/aislop-text-v0.1.jsonl --out data/splits --verify

Test-set protection: this script writes data/splits/MANIFEST.json with SHA-256 hashes. `--verify`
fails if any split file changed. A script cannot stop a human from peeking at test.jsonl; the
rule (never tune on it) is procedural and documented in data/DATASET_CARD.md.

Limits: with few records and few groups the split sizes and class balance are poor; the report
shows per-split label counts so that is visible. It does not stratify.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_jsonl, write_jsonl  # noqa: E402

DEFAULT_SEED = 20261130
RATIOS = {"train": 0.6, "validation": 0.2, "test": 0.2}


def build_units(records: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    parent = {r["id"]: r["id"] for r in records}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    first_by_key: dict[str, str] = {}
    for r in records:
        for key in (f"lg:{r['dataset']['leakage_group']}",
                    f"nd:{r['dataset']['near_duplicate_group']}" if r["dataset"]["near_duplicate_group"] else None):
            if key is None:
                continue
            if key in first_by_key:
                parent[find(r["id"])] = find(first_by_key[key])
            else:
                first_by_key[key] = r["id"]
    units: dict[str, list[dict[str, Any]]] = {}
    for r in records:
        units.setdefault(find(r["id"]), []).append(r)
    return list(units.values())


def unit_key(unit: list[dict[str, Any]]) -> str:
    return min(r["id"] for r in unit)


def assign(units: list[list[dict[str, Any]]], seed: int) -> dict[str, str]:
    total = sum(len(u) for u in units)
    target = {k: v * total for k, v in RATIOS.items()}
    size = {k: 0 for k in RATIOS}
    ordered = sorted(units, key=lambda u: hashlib.sha256(f"{seed}:{unit_key(u)}".encode()).hexdigest())
    out: dict[str, str] = {}
    for unit in ordered:
        split = max(RATIOS, key=lambda k: (target[k] - size[k], -list(RATIOS).index(k)))
        size[split] += len(unit)
        for r in unit:
            out[r["id"]] = split
    return out


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_splits(records: list[dict[str, Any]], assignment: dict[str, str], out_dir: Path, seed: int, source: Path) -> dict[str, Any]:
    for r in records:
        r["dataset"]["split"] = assignment[r["id"]]
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {"seed": seed, "ratios": RATIOS, "source_file": source.name, "files": {}, "counts": {},
                                "note": "PILOT splits over LLM-drafted, human-unreviewed records. Not a valid benchmark. Test set is locked: do not tune on it."}
    for name in RATIOS:
        subset = [r for r in records if r["dataset"]["split"] == name]
        path = out_dir / f"{name}.jsonl"
        write_jsonl(path, subset)
        manifest["files"][f"{name}.jsonl"] = sha256_file(path)
        manifest["counts"][name] = {"records": len(subset),
                                    "by_label": dict(sorted(Counter(r["labels"]["overall"] for r in subset).items())),
                                    "by_domain": dict(sorted(Counter(r["domain"] for r in subset).items()))}
    (out_dir / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def verify(out_dir: Path) -> list[str]:
    problems: list[str] = []
    mpath = out_dir / "MANIFEST.json"
    if not mpath.exists():
        return [f"{mpath} missing"]
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    for fname, expected in manifest["files"].items():
        p = out_dir / fname
        if not p.exists():
            problems.append(f"{fname} missing")
        elif sha256_file(p) != expected:
            problems.append(f"{fname} changed since MANIFEST.json was written")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dataset", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--verify", action="store_true", help="only check split files against MANIFEST.json")
    args = ap.parse_args(argv)

    if args.verify:
        problems = verify(args.out)
        for p in problems:
            print("FAIL:", p)
        print("splits match manifest" if not problems else f"{len(problems)} problem(s)")
        return 1 if problems else 0

    loaded = load_jsonl(args.dataset)
    if loaded.issues or not loaded.records:
        for i in loaded.issues:
            print(i)
        return 2
    units = build_units(loaded.records)
    assignment = assign(units, args.seed)
    manifest = write_splits(loaded.records, assignment, args.out, args.seed, args.dataset)
    write_jsonl(args.dataset, loaded.records)  # keep dataset.split in the processed file in sync
    print(f"{len(loaded.records)} records, {len(units)} leakage units, seed {args.seed}")
    for name, c in manifest["counts"].items():
        print(f"  {name}: {c['records']} records {c['by_label']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
