import copy
import csv
import json
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "tools" / "kb"))
sys.path.insert(0, str(ROOT / "tools" / "model"))
import kb  # noqa: E402
import validate_prediction as vp  # noqa: E402


# ---- source register -------------------------------------------------------------------
def test_source_register_parses_with_required_columns():
    with (ROOT / "sources" / "source-register.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    cols = ["id", "title", "author_or_org", "source_type", "publication_date", "access_date", "url_or_doi",
            "verification", "claims_supported", "limitations", "license_or_reuse", "notes"]
    assert rows and list(rows[0].keys()) == cols
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert all(r["verification"].strip() for r in rows)


# ---- knowledge base --------------------------------------------------------------------
def test_kb_is_valid_and_rendered():
    assert kb.validate(kb.load()) == []
    assert kb.main(["render", "--check"]) == 0


def test_kb_covers_required_domains():
    cats = {p["category"] for p in kb.load()["patterns"]}
    assert {"writing", "academic", "research", "software", "testing", "security", "ui_ux", "media", "agent", "data_ml"} <= cats


@pytest.mark.parametrize("mutate,fragment", [
    (lambda p: p.update(id="XXX-001"), "id must match"),
    (lambda p: p.update(severity="extreme"), "severity"),
    (lambda p: p.update(dataset_tags=["not_a_tag"]), "not in data/schema/taxonomy.json"),
    (lambda p: p.update(references=["S999"]), "not in sources/source-register.csv"),
    (lambda p: p.pop("correction"), "missing or empty 'correction'"),
    (lambda p: p.update(domains=["cooking"]), "unknown domain"),
])
def test_kb_validation_catches_errors(mutate, fragment):
    data = copy.deepcopy(kb.load())
    mutate(data["patterns"][0])
    assert any(fragment in e for e in kb.validate(data))


def test_kb_duplicate_id_detected():
    data = copy.deepcopy(kb.load())
    data["patterns"].append(copy.deepcopy(data["patterns"][0]))
    assert any("duplicate id" in e for e in kb.validate(data))


# ---- detection output contract ---------------------------------------------------------
TEXT = "Our robust platform empowers teams to unlock their full potential."


def good_pred():
    return {"overall": "borderline", "risk_score": None, "confidence": "medium", "domain": "marketing_copy",
            "findings": [{"tag": "generic_content", "severity": 1, "evidence_quote": "empowers teams to unlock their full potential",
                          "why_it_matters": "Names no feature.", "suggested_fix": "State what the product does."}],
            "limitations": ["No task specification was supplied."], "abstain": False,
            "disclaimer": "This is a quality-risk estimate, not proof of AI authorship."}


def test_contract_accepts_valid_prediction():
    assert vp.validate_prediction(TEXT, good_pred()) == []


def test_kb_ids_are_accepted_as_tags():
    p = good_pred()
    p["findings"][0]["tag"] = "WRT-001"
    assert vp.validate_prediction(TEXT, p) == []


@pytest.mark.parametrize("mutate,fragment", [
    (lambda p: p["findings"][0].update(evidence_quote="empowers every team"), "exact substring"),
    (lambda p: p.update(risk_score=1.7), "risk_score"),
    (lambda p: p.update(overall="ai_written"), "overall"),
    (lambda p: p.update(disclaimer="Quality estimate."), "not proof of AI authorship"),
    (lambda p: p.update(ai_probability=0.9), "authorship fields"),
    (lambda p: p.update(findings=[]), "needs at least one finding"),
    (lambda p: p["findings"][0].update(tag="made_up"), "not in the taxonomy"),
    (lambda p: p.update(overall="insufficient_context"), "requires abstain=true"),
    (lambda p: p.update(abstain=True, confidence="high"), "abstain=true requires"),
])
def test_contract_rejects_violations(mutate, fragment):
    p = good_pred()
    mutate(p)
    errs = vp.validate_prediction(TEXT, p)
    assert any(fragment in e for e in errs), errs


def test_contract_cli(tmp_path):
    t = tmp_path / "in.txt"
    t.write_text(TEXT, encoding="utf-8")
    pj = tmp_path / "p.json"
    pj.write_text(json.dumps(good_pred()), encoding="utf-8")
    assert vp.main([str(t), str(pj)]) == 0


def test_record_ids_cited_in_docs_exist():
    import re
    ids = {json.loads(l)["id"] for l in (ROOT / "data" / "processed" / "aislop-text-v0.1.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    skip = {"academic-writing-plugin", ".tmp_js", "evals"}
    for md in ROOT.rglob("*.md"):
        if skip & set(md.relative_to(ROOT).parts):
            continue
        for cited in re.findall(r"aislop-text-\d{6}", md.read_text(encoding="utf-8")):
            assert cited in ids, f"{md}: {cited} does not exist"


# ---- category coverage matrix ------------------------------------------------------------
def test_categories_valid_and_cover_every_pattern():
    assert kb.validate_categories(kb.load(), kb.load_categories()) == []


@pytest.mark.parametrize("mutate,fragment", [
    (lambda c: c["categories"][0].update(kb_patterns=["ZZZ-999"]), "unknown pattern"),
    (lambda c: c["categories"][0].update(skill_references=["nope.md"]), "does not exist"),
    (lambda c: c["categories"][0].update(detection="production"), "unknown detection status"),
    (lambda c: c["categories"][0].update(dataset_track="hologram"), "unknown dataset_track"),
    (lambda c: c["categories"].pop(), "not assigned to any category"),
])
def test_category_validation_catches_errors(mutate, fragment):
    cats = copy.deepcopy(kb.load_categories())
    mutate(cats)
    assert any(fragment in e for e in kb.validate_categories(kb.load(), cats))


def test_no_category_claims_detection():
    assert {c["detection"] for c in kb.load_categories()["categories"]} == {"none"}


def test_high_confidence_requires_external_source():
    data = copy.deepcopy(kb.load())
    target = next(p for p in data["patterns"] if p["references"] == ["PR"])
    target["confidence"] = "high"
    assert any("requires an external source" in e for e in kb.validate(data))
