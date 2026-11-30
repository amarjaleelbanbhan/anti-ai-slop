import json
from pathlib import Path

import pytest

import build_splits
import deduplicate
import render_taxonomy
import report_dataset
import validate_dataset as vd
from common import ROOT, load_json, load_jsonl, near_duplicate_pairs, content_hash

PROCESSED = ROOT / "data" / "processed" / "aislop-text-v0.1.jsonl"


def codes(issues, level="critical"):
    return {i.code for i in issues if i.level == level}


def check(record):
    schema, tax = vd.load_schema_and_taxonomy()
    return vd.validate_record(record, schema, tax, 1)


# ---- the valid fixture and the real file ------------------------------------------------
def test_fixture_is_valid(rec):
    assert check(rec()) == []


def test_real_dataset_has_no_critical_issues():
    loaded = load_jsonl(PROCESSED)
    assert not loaded.issues
    issues, stats = vd.validate_records(loaded.records, loaded.lines)
    assert codes(issues) == set(), [str(i) for i in issues if i.level == "critical"]
    assert stats["record_count"] == len(loaded.records) > 0


def test_real_dataset_is_honestly_labelled():
    recs = load_jsonl(PROCESSED).records
    assert all(r["dataset"]["synthetic_example"] for r in recs)
    assert all(r["annotation"]["label_source"] == "llm_suggested_unreviewed" for r in recs)
    assert all(r["annotation"]["annotator_count"] == 0 for r in recs)


# ---- schema and enum rules ---------------------------------------------------------------
@pytest.mark.parametrize("path,value,code", [
    (("domain",), "cooking", "schema"),
    (("language",), "English", "schema"),
    (("id",), "bad-id", "schema"),
    (("content",), "", "schema"),
    (("labels", "overall"), "terrible", "schema"),
])
def test_schema_rejects_bad_values(rec, path, value, code):
    r = rec()
    d = r
    for p in path[:-1]:
        d = d[p]
    d[path[-1]] = value
    assert code in codes(check(r))


def test_missing_required_field(rec):
    r = rec()
    del r["source"]["permission_basis"]
    assert "schema" in codes(check(r))


def test_unexpected_field_rejected(rec):
    r = rec()
    r["extra"] = 1
    assert "schema" in codes(check(r))


def test_unknown_tag(rec):
    r = rec()
    r["labels"].update(overall="borderline", severity=1, issue_tags=["vibes_off"])
    assert "unknown_tag" in codes(check(r))


# ---- severity / label consistency ---------------------------------------------------------
@pytest.mark.parametrize("overall,severity,expect", [
    ("not_slop", 2, "severity_mismatch"),
    ("borderline", 0, "severity_mismatch"),
    ("slop", 1, "severity_mismatch"),
    ("insufficient_context", 1, "severity_mismatch"),
])
def test_severity_label_mismatch(rec, overall, severity, expect):
    r = rec()
    r["labels"].update(overall=overall, severity=severity)
    assert expect in codes(check(r))


def test_slop_requires_tag_dimension_and_evidence(rec):
    r = rec()
    r["labels"].update(overall="slop", severity=2)
    c = codes(check(r))
    assert {"tags_missing", "dimension_mismatch", "evidence_missing"} <= c


def test_not_slop_cannot_have_severe_dimension(rec):
    r = rec()
    r["labels"]["dimensions"]["factuality"] = 3
    assert "dimension_mismatch" in codes(check(r))


# ---- spans and quotes ----------------------------------------------------------------------
def slop_record(rec):
    r = rec()
    r["labels"].update(overall="slop", severity=2, issue_tags=["generic_content"],
                       rationale="The text names nothing specific so the reader cannot act on it at all.")
    r["labels"]["dimensions"]["specificity"] = 3
    r["labels"]["evidence"] = [{"kind": "observation", "text": "no specifics"}]
    r["labels"]["suggested_fix"] = "Name the specific facts the task required."
    return r


def test_valid_span_passes(rec):
    r = slop_record(rec)
    text = "the kettle boiled"
    s = r["content"].index(text)
    r["labels"]["span_annotations"] = [{"start": s, "end": s + len(text), "text": text, "tag": "generic_content", "note": None}]
    assert check(r) == []


def test_span_offset_mismatch(rec):
    r = slop_record(rec)
    r["labels"]["span_annotations"] = [{"start": 0, "end": 5, "text": "wrong", "tag": "generic_content", "note": None}]
    assert "span_text" in codes(check(r))


def test_span_out_of_range(rec):
    r = slop_record(rec)
    r["labels"]["span_annotations"] = [{"start": 0, "end": 99999, "text": "x", "tag": "generic_content", "note": None}]
    assert "span_range" in codes(check(r))


def test_span_tag_must_be_in_record_tags(rec):
    r = slop_record(rec)
    r["labels"]["span_annotations"] = [{"start": 0, "end": 6, "text": r["content"][:6], "tag": "repetition", "note": None}]
    assert "span_tag" in codes(check(r))


def test_quote_evidence_must_be_exact_substring(rec):
    r = slop_record(rec)
    r["labels"]["evidence"] = [{"kind": "quote", "text": "this was never in the text"}]
    assert "evidence_not_substring" in codes(check(r))


def test_quote_evidence_exact_substring_ok(rec):
    r = slop_record(rec)
    r["labels"]["evidence"] = [{"kind": "quote", "text": "after four minutes"}]
    assert check(r) == []


# ---- rights, provenance, origin, annotation honesty --------------------------------------
def test_missing_license_blocks(rec):
    r = rec()
    r["source"]["license"] = ""
    assert "schema" in codes(check(r))


def test_unknown_license_value_blocks(rec):
    r = rec()
    r["source"]["license"] = "all-rights-whatever"
    assert "schema" in codes(check(r))


def test_pointer_only_content_blocked(rec):
    r = rec()
    r["source"].update(type="pointer_only", license="pointer_only_no_redistribution", url="https://example.org/x")
    assert "not_redistributable" in codes(check(r))


def test_bad_url(rec):
    r = rec()
    r["source"].update(type="community_submission", url="not a url", license="CC-BY-4.0")
    assert "bad_url" in codes(check(r))


def test_licensed_dataset_needs_traceable_source(rec):
    r = rec()
    r["source"].update(type="licensed_dataset", license="CC-BY-4.0")
    assert "source_untraceable" in codes(check(r))


def test_synthetic_flag_consistency(rec):
    r = rec()
    r["source"]["type"] = "llm_generated_example"
    assert "synthetic_flag" in codes(check(r))
    r2 = rec()
    r2["dataset"]["synthetic_example"] = True
    r2["source"].update(type="community_submission", url="https://example.org/a", license="CC-BY-4.0")
    assert "synthetic_source" in codes(check(r2))


def test_origin_requires_evidence_unless_unknown(rec):
    r = rec()
    r["origin"] = {"label": "verified_human", "evidence": None}
    assert "origin_no_evidence" in codes(check(r))


def test_llm_labels_cannot_claim_human_review(rec):
    r = rec()
    r["annotation"].update(label_source="llm_suggested_unreviewed", annotator_count=2, adjudication_status="adjudicated")
    assert "annotation_inconsistent" in codes(check(r))


def test_adjudicated_requires_two_humans(rec):
    r = rec()
    r["annotation"].update(label_source="human_adjudicated", annotator_count=1, adjudication_status="adjudicated")
    assert "annotation_inconsistent" in codes(check(r))


# ---- secrets / personal data ------------------------------------------------------------
@pytest.mark.parametrize("text,code,level", [
    ("key AKIAABCDEFGHIJKLMNOP leaked", "secret_aws_key", "critical"),
    ("token ghp_" + "a" * 36, "secret_github_token", "critical"),
    ("-----BEGIN RSA PRIVATE KEY-----", "secret_private_key", "critical"),
    ("password = 'hunter2hunter2hunter2'", "secret_assignment", "critical"),
    ("write to jane.doe@realmail.org today", "pii_email", "warning"),
    ("call 555-123-4567 now", "pii_phone", "warning"),
])
def test_secret_and_pii_patterns(rec, text, code, level):
    r = rec(content=text)
    assert code in codes(check(r), level)


def test_example_domain_email_not_flagged(rec):
    r = rec(content="Contact someone@example.com for details.")
    assert "pii_email" not in codes(check(r), "warning")


# ---- dataset-level checks -----------------------------------------------------------------
def test_duplicate_id_and_content(rec):
    a, b = rec(1), rec(2)
    b["id"] = a["id"]
    b["content"] = a["content"].upper() + "  "
    issues, _ = vd.validate_records([a, b], [1, 2])
    assert {"duplicate_id", "duplicate_content"} <= codes(issues)


def test_near_duplicate_warns_until_grouped(rec):
    a = rec(1, content="the quick brown fox jumps over the lazy dog near the old river bank today")
    b = rec(2, content="the quick brown fox jumps over the lazy dog near the old river bank tonight")
    issues, _ = vd.validate_records([a, b], [1, 2])
    assert "near_duplicate" in codes(issues, "warning")
    a["dataset"]["near_duplicate_group"] = b["dataset"]["near_duplicate_group"] = "nd-001"
    issues, _ = vd.validate_records([a, b], [1, 2])
    assert "near_duplicate" not in codes(issues, "warning")


def test_jsonl_parse_error_reported(tmp_path):
    p = tmp_path / "bad.jsonl"
    p.write_text('{"id": 1}\nnot json\n', encoding="utf-8")
    loaded = load_jsonl(p)
    assert any(i.code == "json_parse" and i.line == 2 for i in loaded.issues)


def test_cli_exit_codes_and_reports(tmp_path, rec, write_jsonl_file):
    good = write_jsonl_file([rec(1), rec(2)])
    assert vd.main([str(good), "--report-dir", str(tmp_path / "rep")]) == 0
    report = json.loads((tmp_path / "rep" / "validation_report.json").read_text())
    assert report["passed"] is True and report["stats"]["record_count"] == 2
    assert (tmp_path / "rep" / "validation_summary.md").read_text().startswith("# Validation summary")
    bad = rec(3)
    bad["domain"] = "nope"
    badf = write_jsonl_file([bad], "bad.jsonl")
    assert vd.main([str(badf)]) == 1
    assert vd.main([str(tmp_path / "missing.jsonl")]) == 1


# ---- dedupe --------------------------------------------------------------------------------
def test_deduplicate_groups_and_reports_exact(rec):
    a = rec(1, content="alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu")
    b = rec(2, content="alpha beta gamma delta epsilon zeta eta theta iota kappa lambda nu")
    c = rec(3, content="completely different words about another subject with enough tokens here")
    groups = deduplicate.group_near([a, b, c], 0.5)
    assert groups[a["id"]] == groups[b["id"]] and c["id"] not in groups
    d = rec(4, content=a["content"].upper())
    assert deduplicate.find_exact([a, d]) == [[a["id"], d["id"]]]


def test_content_hash_ignores_case_and_whitespace():
    assert content_hash("A  b\nc") == content_hash("a b c")


# ---- splits --------------------------------------------------------------------------------
def many_records(rec, n=30):
    out = []
    for i in range(1, n + 1):
        r = rec(i, content=f"unique text number {i} about topic {i % 7} with words {i * 13} and {i * 29} filler")
        r["dataset"]["leakage_group"] = f"group-{i // 2}"  # pairs share a group
        out.append(r)
    return out


def test_splits_are_reproducible_and_group_safe(rec):
    recs = many_records(rec)
    a = build_splits.assign(build_splits.build_units(recs), 7)
    b = build_splits.assign(build_splits.build_units(recs), 7)
    c = build_splits.assign(build_splits.build_units(recs), 8)
    assert a == b
    assert a != c
    by_group = {}
    for r in recs:
        by_group.setdefault(r["dataset"]["leakage_group"], set()).add(a[r["id"]])
    assert all(len(s) == 1 for s in by_group.values())
    assert set(a.values()) == {"train", "validation", "test"}


def test_near_duplicate_group_merges_units(rec):
    recs = many_records(rec, 6)
    recs[0]["dataset"]["near_duplicate_group"] = recs[5]["dataset"]["near_duplicate_group"] = "nd-001"
    a = build_splits.assign(build_splits.build_units(recs), 3)
    assert a[recs[0]["id"]] == a[recs[5]["id"]]


def test_split_leakage_detected(rec, tmp_path):
    recs = many_records(rec, 10)
    out = tmp_path / "splits"
    assign = build_splits.assign(build_splits.build_units(recs), 1)
    build_splits.write_splits(recs, assign, out, 1, Path("x.jsonl"))
    assert vd.validate_splits(out, recs) == []
    # move one record of a shared group into another split -> leakage must be caught
    train = load_jsonl(out / "train.jsonl").records
    test = load_jsonl(out / "test.jsonl").records
    leaked = dict(test[0])
    leaked["dataset"] = dict(leaked["dataset"], leakage_group=train[0]["dataset"]["leakage_group"])
    (out / "test.jsonl").write_text(json.dumps(leaked) + "\n", encoding="utf-8")
    assert "group_leakage" in codes(vd.validate_splits(out, recs))


def test_exact_content_across_splits_detected(rec, tmp_path):
    recs = many_records(rec, 10)
    out = tmp_path / "splits"
    build_splits.write_splits(recs, build_splits.assign(build_splits.build_units(recs), 1), out, 1, Path("x.jsonl"))
    train = load_jsonl(out / "train.jsonl").records
    dup = json.loads(json.dumps(train[0]))
    dup["id"] = "aislop-text-999999"
    dup["dataset"].update(split="test", leakage_group="other-group")
    with (out / "test.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(dup) + "\n")
    assert "content_leakage" in codes(vd.validate_splits(out, recs))


def test_manifest_verify_detects_test_set_change(rec, tmp_path):
    recs = many_records(rec, 10)
    out = tmp_path / "splits"
    build_splits.write_splits(recs, build_splits.assign(build_splits.build_units(recs), 1), out, 1, Path("x.jsonl"))
    assert build_splits.verify(out) == []
    with (out / "test.jsonl").open("a", encoding="utf-8") as fh:
        fh.write("\n")
    assert build_splits.verify(out) == ["test.jsonl changed since MANIFEST.json was written"]


def test_real_splits_validate_and_match_manifest():
    assert build_splits.verify(ROOT / "data" / "splits") == []
    issues = vd.validate_splits(ROOT / "data" / "splits", load_jsonl(PROCESSED).records)
    assert codes(issues) == set()


# ---- report and taxonomy -----------------------------------------------------------------
def test_report_flags_gaps_and_counts(rec):
    recs = many_records(rec, 4)
    rep = report_dataset.build_report(recs)
    assert rep["record_count"] == 4 and rep["human_reviewed_labels"] == 4
    assert "marketing_copy" in rep["domains_with_no_records"]
    assert "citation_mismatch" in rep["tags_with_no_examples"]


def test_schema_enums_match_taxonomy():
    schema = load_json(ROOT / "data" / "schema" / "record.schema.json")
    tax = load_json(ROOT / "data" / "schema" / "taxonomy.json")
    props = schema["properties"]
    assert set(props["domain"]["enum"]) == set(tax["domains"])
    assert props["labels"]["properties"]["overall"]["enum"] == tax["overall_labels"]
    assert props["origin"]["properties"]["label"]["enum"] == tax["origin_labels"]
    assert props["source"]["properties"]["type"]["enum"] == tax["source_types"]
    assert props["source"]["properties"]["license"]["enum"] == tax["licenses"]
    assert props["annotation"]["properties"]["label_source"]["enum"] == tax["label_sources"]
    assert props["annotation"]["properties"]["adjudication_status"]["enum"] == tax["adjudication_statuses"]
    assert set(props["labels"]["properties"]["dimensions"]["required"]) == set(tax["dimensions"])


def test_every_tag_domain_is_a_known_domain():
    tax = load_json(ROOT / "data" / "schema" / "taxonomy.json")
    for tag, t in tax["tags"].items():
        assert t["domains"] == ["any"] or set(t["domains"]) <= set(tax["domains"]), tag
        assert {"definition", "signal", "counterexample", "verify"} <= set(t), tag


def test_taxonomy_md_is_current():
    assert render_taxonomy.main(["--check"]) == 0


def test_optional_jsonschema_agrees_with_builtin_checker():
    jsonschema = pytest.importorskip("jsonschema")
    schema = load_json(ROOT / "data" / "schema" / "record.schema.json")
    validator = jsonschema.Draft202012Validator(schema)
    for r in load_jsonl(PROCESSED).records:
        assert list(validator.iter_errors(r)) == []


# ---- schema 0.2.0: individual labels and disagreement ------------------------------------
def human_double(rec, labels, disagreement):
    r = rec()
    r["annotation"].update(label_source="human_double", annotator_count=len(labels),
                           adjudication_status="double_annotated", individual_labels=labels, disagreement=disagreement)
    return r


def lab(a, overall="not_slop", sev=0, tags=()):
    return {"annotator": a, "overall": overall, "severity": sev, "issue_tags": list(tags), "notes": None}


def test_double_annotation_with_agreement_passes(rec):
    assert check(human_double(rec, [lab("ann-a1"), lab("ann-b2")], "none")) == []


def test_disagreement_must_match_labels(rec):
    r = human_double(rec, [lab("ann-a1"), lab("ann-b2", "borderline", 1, ["generic_content"])], "none")
    assert "disagreement_mismatch" in codes(check(r))
    r["annotation"]["disagreement"] = "overall_label"
    assert check(r) == []


def test_severity_and_tag_disagreement_levels():
    assert vd.expected_disagreement([lab("ann-a1", "slop", 2, ["repetition"]), lab("ann-b2", "slop", 3, ["repetition"])]) == "severity_only"
    assert vd.expected_disagreement([lab("ann-a1", "slop", 2, ["repetition"]), lab("ann-b2", "slop", 2, ["generic_content"])]) == "tags_only"
    assert vd.expected_disagreement([lab("ann-a1")]) is None


def test_double_label_source_needs_two_individual_labels(rec):
    r = human_double(rec, [lab("ann-a1")], None)
    r["annotation"]["annotator_count"] = 2
    c = codes(check(r))
    assert "individual_labels_missing" in c and "annotator_count_mismatch" in c


def test_duplicate_annotator_and_bad_pseudonym(rec):
    r = human_double(rec, [lab("ann-a1"), lab("ann-a1")], "none")
    assert "annotator_duplicate" in codes(check(r))
    r2 = human_double(rec, [lab("Jane Doe"), lab("ann-b2")], "none")
    assert "schema" in codes(check(r2))


def test_slop_and_borderline_need_suggested_fix(rec):
    r = slop_record(rec)
    r["labels"]["suggested_fix"] = None
    assert "fix_missing" in codes(check(r))
    r["labels"]["suggested_fix"] = "Name the specific facts the task required."
    assert "fix_missing" not in codes(check(r))


def test_dataset_version_format(rec):
    r = rec()
    r["dataset"]["dataset_version"] = "v1"
    assert "schema" in codes(check(r))
