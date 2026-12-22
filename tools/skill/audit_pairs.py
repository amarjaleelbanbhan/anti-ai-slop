"""Offline audit for completed two-arm plugin eval exports with one scored rubric."""
import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def measure(run):
    grades = [g for g in run["graders"] if g["scored"]]
    triggers = [g["passed"] for g in run["graders"] if g["name"] == "skill-fired"]
    if run["error"] or run["skippedPaidGraders"] or len(grades) != 1 or len(triggers) > 1:
        raise ValueError("invalid run or incompatible rubric count")
    g = grades[0]
    cost = run["costUsd"]
    votes = g.get("judgeVotes") or []
    if (any(type(v) is not bool for v in votes + triggers)
            or type(g["passed"]) is not bool or type(cost) not in (int, float)
            or (votes and (len(votes) % 2 == 0 or (sum(votes) > len(votes)/2) != g["passed"]))):
        raise ValueError("invalid verdict, majority or cost")
    if (not isinstance(g["evidence"], str) or not g["evidence"].strip()
            or not isinstance(run["passed"], bool) or run["passed"] != g["passed"]
            or not math.isfinite(cost) or cost < 0):
        raise ValueError("missing evidence, inconsistent verdict or invalid cost")
    return dict(ok=run["passed"], words=len(g["evidence"].split()), cost=cost,
                fired=triggers[0] if triggers else None,
                split=len(set(g.get("judgeVotes") or [])) > 1)


def audit(doc):
    cases = doc["cases"]
    if doc["partial"] or not cases or len(cases) != doc["aggregates"]["casesTotal"]:
        raise ValueError("incomplete suite")
    rows, fingerprints = [], {}
    if doc["suite"]["ablation"] != "with-without":
        raise ValueError("expected with-without design")
    for case in cases:
        name, arms = case["name"], case["arms"]
        if set(arms) != {"with", "without"} or name in fingerprints or not arms["with"] or len(arms["with"]) != len(arms["without"]):
            raise ValueError("duplicate case or incomplete arms")
        fingerprints[name] = digest([case["promptMarkdown"], case["graders"]])
        for idx, (a, b) in enumerate(zip(arms["with"], arms["without"], strict=True)):
            x, y = measure(a), measure(b)
            rubric = [g["name"] for g in case["graders"] if g["type"] == "llm"]
            if y["fired"] is not None or any([g["name"] for g in r["graders"] if g["scored"]] != rubric
                                             for r in (a, b)):
                raise ValueError("unexpected baseline trigger or mismatched rubric")
            if any(g["name"] == "skill-fired" for g in case["graders"]) != (x["fired"] is not None):
                raise ValueError("trigger record mismatch")
            rows.append(dict(case=name, declared=case["runsPerCase"], observed=len(arms["with"]), replicate=idx+1, available=x, baseline=y,
                             delta=x["words"]-y["words"], change=int(x["ok"])-int(y["ok"])))
    deltas = [r["delta"] for r in rows]
    result = dict(plugins=[(p["name"], p["version"]) for p in doc["suite"]["plugins"]],
                  fingerprints=fingerprints, rows=rows, median_delta=statistics.median(deltas),
                  gains=sum(r["change"] == 1 for r in rows), losses=sum(r["change"] == -1 for r in rows),
                  eligible=sum(r["available"]["fired"] is not None for r in rows),
                  loaded=sum(r["available"]["fired"] is True for r in rows))
    for arm in ("available", "baseline"):
        result[arm] = {key: sum(r[arm][key] for r in rows) for key in ("words", "cost", "ok", "split")}
    if not math.isclose(sum(result[k]["cost"] for k in ("available", "baseline")),
                        doc["costUsd"], abs_tol=1e-7):
        raise ValueError("suite cost mismatch")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="+", type=Path)
    args = parser.parse_args()
    out = {}
    for path in args.reports:
        raw = path.read_bytes()
        report = audit(json.loads(raw))
        report["sha256"] = hashlib.sha256(raw).hexdigest()
        out[path.as_posix()] = report
    print(json.dumps(out, indent=2, allow_nan=False))
