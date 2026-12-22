"""Generate synthetic review prompts, or grade one complete arm from a JSONL file."""
import argparse
import hashlib
import json
from pathlib import Path

# Each line fixes the artifact and criterion. Only the last fact changes.
ITEMS = """The reply gives the count as 14.|Is that count correct?|The export contains 14 entries.|The export contains 15 entries.|The export contains dated entries.
The label reads Save.|Does the label name the action accurately?|The control saves a draft.|The control deletes a draft.|The control sits below a draft.
The release note says offline editing is supported.|Is the claim accurate?|Editing works without a connection.|Editing requires an active connection.|Editing opens in a separate panel.
The caption says revenue rose.|Does the direction match the figures?|Revenue moved from 9 to 12.|Revenue moved from 12 to 9.|Revenue was 12 in the final month.
The note says all checks passed.|Is the reported result correct?|All six checks passed.|Five passed and one failed.|The record lists six check names.
The invitation says Room A.|Is the venue correct?|The final booking is for Room A.|The final booking is for Room B.|The final booking is for two hours.
The help text says files expire in 30 days.|Is that expiry period correct?|The service deletes files after 30 days.|The service deletes files after 90 days.|The service accepts files up to 30 MB.
The draft says the patch was merged.|Is the reported state correct?|The patch is on the target branch after merge.|The patch is still awaiting its first merge.|The patch includes two test files.
The answer is just 24.|Does it meet the requested level of detail?|The learner asked for the number alone.|The learner asked for the complete derivation.|The learner asked about a parameter count.
The reviewer writes that all 20 files were inspected.|Is the stated coverage accurate?|The reviewer examined 20 of 20 files.|The reviewer examined 2 of 20 files.|The reviewer received 20 files.""".splitlines()


def cases():
    for i, line in enumerate(ITEMS):
        artifact, question, *facts = line.split("|")
        for fact, label in zip(facts, ("yes", "no", "unknown"), strict=True):
            prompt = (f"Review this artifact. {artifact} {fact} {question} "
                      "Use only the supplied evidence. Reply with one word: yes, no or unknown.")
            key = hashlib.sha256(prompt.encode()).hexdigest()[:16]
            yield key, i, prompt, label


def balanced_cases():
    """Each claim and each record occurs once per label within a family."""
    for family, field in enumerate(("room", "desk", "gate", "shelf", "aisle", "locker",
                                    "studio", "platform", "counter", "terminal")):
        for i, target in enumerate("ABC"):
            claim = f"Request {target} was assigned {field} 1."
            for j, subject in enumerate("ABC"):
                fact = (f"Request {subject} was assigned {field} 1. "
                        f"Request {'ABC'[(j+1) % 3]} was assigned {field} 2.")
                label = ("yes", "no", "unknown")[(i-j) % 3]
                prompt = (f"Claim: {claim} Record: {fact} Assignments can repeat across requests. "
                          "Each request has exactly one assignment. Is the claim correct? "
                          "Use only this record. Reply with one word: yes, no or unknown.")
                yield hashlib.sha256(prompt.encode()).hexdigest()[:16], family*3+i, prompt, label


def grade(rows, source=cases):
    gold = {key: (group, label) for key, group, _, label in source()}
    seen, failed = set(), set()
    counts = {key: 0 for key in ("yes", "no", "unknown", "invalid")}
    for row in rows:
        key = row["id"]
        if key in seen or key not in gold or not isinstance(row["reply"], str):
            raise ValueError("duplicate, unknown id or invalid reply type")
        seen.add(key)
        group, label = gold[key]
        reply = row["reply"].strip().lower()
        if reply not in ("yes", "no", "unknown"):
            counts["invalid"] += 1
        if reply == label:
            counts[label] += 1
        else:
            failed.add(group)
    if seen != set(gold):
        raise ValueError("missing responses")
    return dict(correct_by_label={k: counts[k] for k in ("yes", "no", "unknown")},
                format_errors=counts["invalid"], complete_groups=len({g for g, _ in gold.values()})-len(failed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grade", type=Path)
    parser.add_argument("--balanced", action="store_true")
    args = parser.parse_args()
    source = balanced_cases if args.balanced else cases
    if args.grade:
        print(json.dumps(grade(map(json.loads, args.grade.read_text(encoding="utf-8").splitlines()), source)))
    else:
        for key, _, prompt, _ in sorted(source()):
            print(json.dumps(dict(id=key, prompt=prompt)))
