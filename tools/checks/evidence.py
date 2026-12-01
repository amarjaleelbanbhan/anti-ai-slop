#!/usr/bin/env python3
"""Check a machine-readable verification record: does each "verified" claim have real evidence behind it?

Usage: python tools/checks/evidence.py <claims.json> [--json]

Input: a JSON list of claims (or {"claims": [...]}). Each claim:
  id              short unique name
  claim           the sentence as it appears in the report (not interpreted, only shown)
  status          verified | failed | not_run | unverified
  command         the exact command that was run (required unless status is not_run or unverified)
  exit_code       its integer exit status (required unless status is not_run or unverified)
  evidence_file   path to the saved output, relative to the claims file (required for verified and failed)
  evidence_excerpt  a line that must appear verbatim in evidence_file (required for verified)

Rules (each violation is an error):
  - verified needs a command, exit_code 0, an evidence_file that exists, and an excerpt found in that file.
  - a non-zero exit_code can never be verified; failed needs a non-zero exit_code.
  - not_run must not carry an exit_code or evidence: nothing was executed.
  - ids are unique and statuses come from the list above.

What this can verify: that the record is internally consistent and that the quoted output exists in the saved
file. What it cannot verify: that the command really produced that file, that the command tests what the claim
says, or that the claim's wording is true. A person still has to read the claim against the command.
Exit status: 0 if every claim passes, 1 otherwise, 2 for an unreadable claims file.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

STATUSES = ("verified", "failed", "not_run", "unverified")


def check_claim(c: dict, base: Path) -> list[str]:
    errs: list[str] = []
    status = c.get("status")
    if status not in STATUSES:
        return [f"status {status!r} must be one of {list(STATUSES)}"]
    if not str(c.get("claim", "")).strip():
        errs.append("missing 'claim' text")
    code = c.get("exit_code")
    if code is not None and (not isinstance(code, int) or isinstance(code, bool)):
        errs.append(f"exit_code must be an integer, not {code!r}")
        code = None
    if status in ("verified", "failed"):
        if not str(c.get("command", "")).strip():
            errs.append(f"{status} needs the exact 'command'")
        if c.get("exit_code") is None:
            errs.append(f"{status} needs 'exit_code'")
        evidence = c.get("evidence_file")
        if not evidence:
            errs.append(f"{status} needs 'evidence_file'")
        else:
            path = (base / evidence).resolve()
            if not path.is_file():
                errs.append(f"evidence_file {evidence} does not exist")
            elif status == "verified":
                excerpt = str(c.get("evidence_excerpt", "")).strip()
                if not excerpt:
                    errs.append("verified needs an 'evidence_excerpt' copied from the evidence file")
                elif excerpt not in path.read_text(encoding="utf-8", errors="replace"):
                    errs.append(f"evidence_excerpt not found in {evidence}")
    if status == "verified" and code not in (None, 0):
        errs.append(f"exit_code {code} is a failure; a failed command cannot support a verified claim")
    if status == "failed" and code == 0:
        errs.append("failed needs a non-zero exit_code; exit_code 0 means the command succeeded")
    if status == "not_run" and (code is not None or c.get("evidence_file")):
        errs.append("not_run must not have an exit_code or evidence_file: nothing was executed")
    return errs


def check(claims: list[dict], base: Path) -> dict[str, list[str]]:
    results: dict[str, list[str]] = {}
    for i, c in enumerate(claims):
        cid = str(c.get("id") or f"#{i}") if isinstance(c, dict) else f"#{i}"
        errs = check_claim(c, base) if isinstance(c, dict) else ["claim must be a JSON object"]
        if cid in results:
            errs = [f"duplicate id {cid}"] + errs
            cid = f"{cid} (#{i})"
        results[cid] = errs
    return results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        data = json.loads(args.file.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"cannot read claims file {args.file}: {exc}", file=sys.stderr)
        return 2
    claims = data.get("claims") if isinstance(data, dict) else data
    if not isinstance(claims, list):
        print("claims file must be a JSON list or an object with a 'claims' list", file=sys.stderr)
        return 2
    results = check(claims, args.file.resolve().parent)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for cid, errs in results.items():
            print(f"{'PASS' if not errs else 'FAIL'} {cid}" + "".join(f"\n  - {e}" for e in errs))
        bad = sum(1 for e in results.values() if e)
        print(f"{len(results)} claim(s), {bad} with errors. This checks the record's consistency, not the truth of the wording.")
    return 1 if any(results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
