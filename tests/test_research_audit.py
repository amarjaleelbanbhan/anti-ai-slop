import json

import pytest

import audit_pairs
import contrast
from conftest import ROOT


def original():
    return json.loads((ROOT / "evals/reports/2026-12-01-official/runs1-v032.json").read_text(encoding="utf-8"))


def test_actual_counts_and_unloaded_loss():
    report = audit_pairs.audit(original())
    assert len(report["rows"]) == 16
    assert (report["loaded"], report["eligible"]) == (5, 15)
    assert report["available"]["words"] - report["baseline"]["words"] == 324
    assert report["median_delta"] == 1.5
    assert [r["available"]["fired"] for r in report["rows"] if r["change"]] == [False]


@pytest.mark.parametrize("fault", ["partial", "unpaired", "evidence", "duplicate"])
def test_reject_bad_input(fault):
    d = original()
    pair = d["cases"][0]["arms"]
    if fault == "partial":
        d["partial"] = True
    elif fault == "unpaired":
        pair["without"].clear()
    elif fault == "duplicate":
        d["cases"][1]["name"] = d["cases"][0]["name"]
    else:
        pair["with"][0]["graders"][0]["evidence"] = ""
    with pytest.raises(ValueError):
        audit_pairs.audit(d)


def test_contrast_controls():
    rows = [dict(id=k, reply=y) for k, _, _, y in contrast.cases()]
    assert len(rows) == 30
    assert contrast.grade(rows)["complete_groups"] == 10
    for label in ("yes", "no", "unknown"):
        result = contrast.grade([dict(r, reply=label) for r in rows])
        assert result["complete_groups"] == 0
        assert sum(result["correct_by_label"].values()) == 10
    rows[0]["reply"] = "yes, certainly"
    assert contrast.grade(rows)["format_errors"] == 1
    with pytest.raises(ValueError):
        contrast.grade(rows[:-1])
    with pytest.raises(ValueError):
        contrast.grade(rows + rows[:1])


@pytest.mark.parametrize("fault", ["cost", "trigger", "vote", "rubric", "arm", "design"])
def test_reject_inconsistent_export(fault):
    d = original()
    pair = d["cases"][0]["arms"]
    grades = pair["with"][0]["graders"]
    if fault == "cost":
        d["costUsd"] += 1
    elif fault == "trigger":
        grades[-1]["passed"] = "false"
    elif fault == "vote":
        grades[0]["judgeVotes"] = [False] * 3
    elif fault == "rubric":
        grades[0]["name"] = "other"
    elif fault == "arm":
        pair["extra"] = []
    else:
        d["suite"]["ablation"] = "unknown"
    with pytest.raises(ValueError):
        audit_pairs.audit(d)


def test_manuscript_data_rebuilds():
    from verify_study import artifacts, HERE
    for name, expected in artifacts().items():
        assert (HERE / name).read_text(encoding="utf-8") == expected


def test_balanced_claim_and_evidence_margins():
    import re
    from collections import Counter, defaultdict
    claims, records = defaultdict(Counter), defaultdict(Counter)
    rows = []
    for key, group, prompt, gold in contrast.balanced_cases():
        claim, fact = prompt.split(" Record: ")
        claims[claim][gold] += 1
        records[fact][gold] += 1
        subject, first, second = re.findall(r"Request ([ABC])", prompt)
        expected = "yes" if subject == first else "no" if subject == second else "unknown"
        assert expected == gold
        rows.append({"id": key, "reply": expected})
    assert len(claims) == len(records) == 30
    assert all(d == {"yes": 1, "no": 1, "unknown": 1} for d in [*claims.values(), *records.values()])
    assert contrast.grade(rows, contrast.balanced_cases)["complete_groups"] == 30
