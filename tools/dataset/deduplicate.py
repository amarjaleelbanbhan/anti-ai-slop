#!/usr/bin/env python3
"""Detect exact and near duplicates and assign `dataset.near_duplicate_group`.

Exact duplicates (same whitespace/case-normalised text) are REPORTED and never deleted:
removing a record is a human decision. Near-duplicates (word 5-gram Jaccard >= threshold)
are given a shared near_duplicate_group so split building keeps them together.

Usage: python tools/dataset/deduplicate.py data/processed/aislop-text-v0.1.jsonl [--threshold 0.6] [--write]
Exit code 1 if exact duplicates exist.

Limits: lexical overlap only. Paraphrases with different wording are NOT detected; that needs
human review (see data/ANNOTATION_GUIDE.md, "Near-duplicate review").
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import content_hash, load_jsonl, near_duplicate_pairs, write_jsonl  # noqa: E402


def find_exact(records: list[dict[str, Any]]) -> list[list[str]]:
    by: dict[str, list[str]] = {}
    for r in records:
        by.setdefault(content_hash(r["content"]), []).append(r["id"])
    return [ids for ids in by.values() if len(ids) > 1]


def group_near(records: list[dict[str, Any]], threshold: float) -> dict[str, str]:
    """Union-find over near-duplicate pairs. Returns {record_id: group_id} for groups of size > 1."""
    parent = {r["id"]: r["id"] for r in records}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b, _ in near_duplicate_pairs(records, threshold):
        parent[find(a)] = find(b)
    members: dict[str, list[str]] = {}
    for rid in parent:
        members.setdefault(find(rid), []).append(rid)
    out: dict[str, str] = {}
    n = 0
    for rids in sorted(members.values(), key=lambda m: min(m)):
        if len(rids) > 1:
            n += 1
            for rid in rids:
                out[rid] = f"nd-{n:03d}"
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dataset", type=Path)
    ap.add_argument("--threshold", type=float, default=0.6)
    ap.add_argument("--write", action="store_true", help="write near_duplicate_group back into the file")
    args = ap.parse_args(argv)

    loaded = load_jsonl(args.dataset)
    if loaded.issues or not loaded.records:
        for i in loaded.issues:
            print(i)
        return 2
    exact = find_exact(loaded.records)
    groups = group_near(loaded.records, args.threshold)
    for ids in exact:
        print(f"EXACT DUPLICATE: {ids}")
    for gid in sorted(set(groups.values())):
        print(f"near-duplicate group {gid}: {sorted(r for r, g in groups.items() if g == gid)}")
    print(f"{len(exact)} exact-duplicate sets, {len(set(groups.values()))} near-duplicate groups (threshold {args.threshold})")
    if args.write:
        for r in loaded.records:
            r["dataset"]["near_duplicate_group"] = groups.get(r["id"])
        write_jsonl(args.dataset, loaded.records)
        print(f"updated {args.dataset}")
    return 1 if exact else 0


if __name__ == "__main__":
    sys.exit(main())
