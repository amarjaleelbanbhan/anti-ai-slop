"""Rebuild the frozen research inputs and independently check the manuscript numbers."""
import argparse
import json
import re
from pathlib import Path

from audit_pairs import audit
from contrast import cases, ITEMS, grade
import hashlib

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "docs/research"
A = "2026-12-01-official/runs1.json"
B = "2026-12-01-official/runs1-v032.json"
C = "2026-12-01-official/abstain-v033-runs3.json"
D = "2026-12-02-abstention/abstain2-runs2.json"
E = "2026-12-02-abstention/runs2.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def build():
    reports, counts = {}, {}
    for file, expected in zip([A, B, C, D, E], [
            (16, 1, 12, 11, 1), (16, 1, 13, 14, 5), (1, 3, 2, 0, 3),
            (1, 2, 0, 0, 0), (1, 2, 2, 2, 0)], strict=True):
        raw = (ROOT / "evals/reports" / file).read_bytes()
        doc = json.loads(raw)
        r = reports[file] = audit(doc)
        r["sha256"] = hashlib.sha256(raw).hexdigest()
        require((len(doc["cases"]), len(r["rows"]) // len(doc["cases"]), r["available"]["ok"],
                 r["baseline"]["ok"], r["loaded"]) == expected, file)
        require(all(x["observed"] == expected[1] for x in r["rows"]), "imbalanced cases")
        if file in (A, B):
            case = next(x for x in doc["cases"] if x["name"] == "aas-leave-good-text-alone")
            require(len(case["promptMarkdown"].split('"')[1].split()) == 44, "source changed")
            for arm in ("with", "without"):
                text = next(g["evidence"] for g in case["arms"][arm][0]["graders"] if g["scored"])
                proposal = ' '.join(line[1:] for line in text.splitlines() if line.startswith(">"))
                counts[file, arm] = len(re.sub(r"[*`]", "", proposal).split())
            changes = [x for x in r["rows"] if x["change"]]
            require(len(changes) == 1 and changes[0]["case"] == case["name"]
                    and changes[0]["available"]["fired"] is False, "discordance changed")
    require(list(counts.values()) == [40, 39, 45, 41], "proposal length changed")
    a, b = reports[A], reports[B]
    require(a["fingerprints"].keys() == b["fingerprints"].keys(), "suite mismatch")
    require([k for k in a["fingerprints"] if a["fingerprints"][k] != b["fingerprints"][k]]
            == ["aas-high-stakes-limits"], "unexpected rubric change")
    for r, totals in [(a, (2313, 1838, 12)), (b, (2184, 1860, 1.5))]:
        require((r["available"]["words"], r["baseline"]["words"], r["median_delta"]) == totals,
                "length result changed")
    top = sorted((x["delta"], x["case"]) for x in b["rows"])[-2:]
    require(top == [(125, "aas-missing-context-abstain"), (186, "aas-ui-brand-gradient")], "ranking changed")
    return reports


def overlap():
    # A diagnostic with access to all three alternatives. Ties are not counted as wins.
    def terms(s):
        return set(re.findall("[a-z0-9]+", s.lower()))
    scores = []
    for row in ITEMS:
        claim, _, *facts = row.split("|")
        scores.append([len(terms(claim) & terms(x)) for x in facts])
    return scores


def artifacts():
    data = build()
    prompts = "".join(json.dumps(dict(id=k, prompt=p)) + "\n" for k, _, p, _ in sorted(cases()))
    require(grade(dict(id=k, reply=y) for k, _, _, y in cases())["complete_groups"] == 10, "key")
    scores = overlap()
    require(sum(y > max(n, u) for y, n, u in scores) == 4, "overlap changed")
    from contrast import balanced_cases
    balanced = "".join(json.dumps(dict(id=k, prompt=p)) + "\n" for k, _, p, _ in sorted(balanced_cases()))
    return {"balanced.jsonl": balanced, "results.json": json.dumps(data, indent=2, allow_nan=False) + "\n",
            "prompts.jsonl": prompts, "overlap.json": json.dumps(scores, indent=2) + "\n"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, value in artifacts().items():
        if args.write:
            (HERE / name).write_text(value, encoding="utf-8", newline="\n")
        else:
            require((HERE / name).read_text(encoding="utf-8") == value, name + " out of date")
    print("Verified five exports, both score differences, response lengths and probe controls.")
