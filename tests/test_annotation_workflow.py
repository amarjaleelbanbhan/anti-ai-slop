import csv
import json

import pytest

import annotation_sheets as sheets
from agreement import cohen_kappa, krippendorff_alpha_nominal, percent_agreement
from common import load_jsonl
from validate_dataset import validate_records


# ---- agreement statistics (hand-computed cases) ------------------------------------------
def test_alpha_and_kappa_hand_computed():
    # coder 1: a a b b ; coder 2: a b b b
    units = [["a", "a"], ["a", "b"], ["b", "b"], ["b", "b"]]
    # coincidences: o_aa=2, o_ab=o_ba=1, o_bb=4 ; n_a=3, n_b=5, n=8
    # alpha = 1 - (n-1) * 2 / (2*3*5) = 1 - 14/30
    assert krippendorff_alpha_nominal(units) == pytest.approx(1 - 14 / 30)
    # kappa: po=0.75, pe=0.5*0.25+0.5*0.75=0.5 -> 0.5
    assert cohen_kappa(["a", "a", "b", "b"], ["a", "b", "b", "b"]) == pytest.approx(0.5)
    assert percent_agreement(units) == pytest.approx(0.75)


def test_agreement_edge_cases():
    assert krippendorff_alpha_nominal([["a", "a"], ["b", "b"]]) == pytest.approx(1.0)
    assert krippendorff_alpha_nominal([["a", "a"], ["a", "a"]]) is None  # one category: undefined
    assert krippendorff_alpha_nominal([["a"], ["b"]]) is None  # nothing pairable
    assert cohen_kappa(["a", "a"], ["a", "a"]) is None
    assert percent_agreement([["a"]]) is None
    with pytest.raises(ValueError):
        cohen_kappa(["a"], ["a", "b"])


def test_alpha_ignores_single_label_units_and_handles_three_annotators():
    with_missing = krippendorff_alpha_nominal([["a", "a", "a"], ["b", "b"], ["a"]])
    assert with_missing == pytest.approx(1.0)


# ---- sheet workflow ---------------------------------------------------------------------
CONTENT_1 = "Our robust platform empowers teams to unlock their full potential."
CONTENT_2 = "Restart the router, wait 5 minutes, and reply if the light stays amber."
CONTENT_3 = "The results were consistent with earlier findings."


def candidate(cid, content, group):
    return {"id": cid, "domain": "marketing_copy", "subdomain": None, "language": "en", "content": content,
            "context": "Test context written for this fixture.", "task_spec": None,
            "origin": {"label": "unknown", "evidence": None},
            "source": {"type": "community_submission", "url": "https://example.org/c", "title": None, "creator": None,
                       "license": "CC-BY-4.0", "permission_basis": "fixture", "collected_at": "2026-11-30"},
            "dataset": {"synthetic_example": False, "leakage_group": group, "dataset_version": "0.2.0"}}


@pytest.fixture
def cand_file(tmp_path):
    p = tmp_path / "candidates.jsonl"
    rows = [candidate("aislop-text-100001", CONTENT_1, "g1"), candidate("aislop-text-100002", CONTENT_2, "g2"),
            candidate("aislop-text-100003", CONTENT_3, "g3")]
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return p


SLOP = dict(overall="slop", severity="2", issue_tags="generic_content", dimensions="specificity=3",
            rationale="Names no feature or user, so a reader learns nothing about the product from this copy.",
            evidence_quotes="empowers teams to unlock their full potential", suggested_fix="State what the product does.",
            confidence="high", notes="")
NOT_SLOP = dict(overall="not_slop", severity="0", issue_tags="", dimensions="specificity=0",
                rationale="Gives a concrete test, a success signal and the next step for the customer to take.",
                evidence_quotes="", suggested_fix="", confidence="medium", notes="")


def fill(path, annotator, labels_by_id):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r.update(labels_by_id.get(r["id"], {}))
        r["annotator"] = annotator
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def make(tmp_path, cand_file, annotator, labels):
    out = tmp_path / f"{annotator}.csv"
    assert sheets.main(["make-sheet", str(cand_file), "--annotator", annotator, "--out", str(out)]) == 0
    fill(out, annotator, labels)
    return out


def test_make_sheet_rejects_real_names(tmp_path, cand_file):
    assert sheets.main(["make-sheet", str(cand_file), "--annotator", "Jane Doe", "--out", str(tmp_path / "x.csv")]) == 1


def test_merge_agreement_disagreement_and_adjudication(tmp_path, cand_file):
    a = make(tmp_path, cand_file, "ann-a1", {"aislop-text-100001": SLOP, "aislop-text-100002": NOT_SLOP})
    b = make(tmp_path, cand_file, "ann-b2", {"aislop-text-100001": SLOP,
                                              "aislop-text-100002": dict(SLOP, evidence_quotes="")})
    out, pending, report = tmp_path / "merged.jsonl", tmp_path / "pending.jsonl", tmp_path / "report.json"
    args = ["merge", str(cand_file), str(a), str(b), "--out", str(out), "--pending", str(pending), "--report", str(report)]
    assert sheets.main(args) == 0
    merged = load_jsonl(out).records
    assert [r["id"] for r in merged] == ["aislop-text-100001"]
    rec = merged[0]
    assert rec["annotation"]["label_source"] == "human_double"
    assert rec["annotation"]["disagreement"] == "none"
    assert rec["annotation"]["confidence"] == "high"
    assert [x["annotator"] for x in rec["annotation"]["individual_labels"]] == ["ann-a1", "ann-b2"]
    pend = {p["id"]: p for p in load_jsonl(pending).records}
    assert pend["aislop-text-100002"]["reason"] == "disagreement: overall_label"
    assert pend["aislop-text-100003"]["reason"] == "only 0 annotation(s)"
    rep = json.loads(report.read_text())
    assert rep["merged"] == 1 and rep["pending"] == 2
    # QC signals: 100001 has the same rationale from both annotators (possible copying); 100002 does not
    assert rep["identical_rationale_items"] == ["aislop-text-100001"]
    assert rep["label_counts_by_annotator"] == {"ann-a1": {"not_slop": 1, "slop": 1}, "ann-b2": {"slop": 2}}

    # adjudication resolves the disagreement; the record keeps both original labels
    adj = make(tmp_path, cand_file, "ann-adj", {"aislop-text-100002": NOT_SLOP})
    assert sheets.main(args + ["--adjudication", str(adj)]) == 0
    merged = {r["id"]: r for r in load_jsonl(out).records}
    rec2 = merged["aislop-text-100002"]
    assert rec2["annotation"]["label_source"] == "human_adjudicated"
    assert rec2["labels"]["overall"] == "not_slop"
    assert {x["overall"] for x in rec2["annotation"]["individual_labels"]} == {"slop", "not_slop"}
    issues, _ = validate_records(list(merged.values()), [1, 2])
    assert [i for i in issues if i.level == "critical"] == []


@pytest.mark.parametrize("bad,fragment", [
    (dict(SLOP, evidence_quotes="text that is not in the content"), "not an exact substring"),
    (dict(SLOP, overall="slopp"), "overall must be one of"),
    (dict(SLOP, severity="5"), "severity must be 0-3"),
    (dict(SLOP, dimensions="vibes=3"), "unknown dimension"),
    (dict(SLOP, confidence="sure"), "confidence must be"),
])
def test_invalid_rows_stop_the_merge(tmp_path, cand_file, capsys, bad, fragment):
    a = make(tmp_path, cand_file, "ann-a1", {"aislop-text-100001": bad})
    b = make(tmp_path, cand_file, "ann-b2", {"aislop-text-100001": SLOP})
    code = sheets.main(["merge", str(cand_file), str(a), str(b), "--out", str(tmp_path / "o.jsonl"),
                        "--pending", str(tmp_path / "p.jsonl"), "--report", str(tmp_path / "r.json")])
    assert code == 1 and fragment in capsys.readouterr().out


def test_agreed_but_invalid_record_is_rejected_by_validator(tmp_path, cand_file, capsys):
    unknown_tag = dict(SLOP, issue_tags="made_up_tag")
    a = make(tmp_path, cand_file, "ann-a1", {"aislop-text-100001": unknown_tag})
    b = make(tmp_path, cand_file, "ann-b2", {"aislop-text-100001": unknown_tag})
    code = sheets.main(["merge", str(cand_file), str(a), str(b), "--out", str(tmp_path / "o.jsonl"),
                        "--pending", str(tmp_path / "p.jsonl"), "--report", str(tmp_path / "r.json")])
    assert code == 1 and "fails validation" in capsys.readouterr().out


def test_merge_needs_two_sheets(tmp_path, cand_file, capsys):
    a = make(tmp_path, cand_file, "ann-a1", {})
    assert sheets.main(["merge", str(cand_file), str(a), "--out", str(tmp_path / "o"), "--pending",
                        str(tmp_path / "p"), "--report", str(tmp_path / "r")]) == 1
    assert "at least two" in capsys.readouterr().out
