"""Tests for tools/lab/export_release.py: Community Lab rows in, validated dataset release out.

The transform and the file handling run for real, including the existing dataset tools. The Supabase network layer is
faked, so these tests say nothing about a real Supabase project."""
import io
import json
import re
import sys
import urllib.error

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "tools" / "lab"))
sys.path.insert(0, str(ROOT / "tools" / "dataset"))
import export_release as ex  # noqa: E402
from validate_dataset import validate_records  # noqa: E402

SALT = "test-salt-not-secret"
SENTENCES = [
    "Our robust platform empowers teams to unlock their full potential every day.",
    "Seamless synergy lets every stakeholder leverage best practices across the board.",
    "This guide covers important considerations that you should carefully keep in mind.",
    "A holistic approach ensures that value is delivered to customers in the long run.",
    "The solution is scalable, flexible and designed for the needs of modern teams.",
    "We are passionate about quality and committed to excellence in everything we do.",
    "Unlock new opportunities with an innovative offering built on cutting-edge ideas.",
    "Streamline your workflow today and experience the difference our product makes.",
    "Our dedicated experts provide tailored guidance to help you reach your goals.",
    "Elevate your results with a comprehensive suite of powerful and intuitive tools.",
    "Join thousands of happy users who trust us to power their daily operations.",
    "It is important to note that results may vary depending on a range of factors.",
]
RATIONALE = "Names no feature or user, so a reader learns nothing specific about the product."


def uid(kind: int, i: int) -> str:
    return f"{kind:08d}-0000-4000-8000-{i:012d}"


def row(i: int, **over):
    content = SENTENCES[i % len(SENTENCES)]
    quote = content[:24]
    annotations = [
        {"annotator": uid(2, i), "overall": "slop", "severity": 2, "issue_tags": ["generic_content"], "rationale": RATIONALE,
         "evidence_quotes": [quote], "suggested_fix": "Say what it does.", "confidence": "high"},
        {"annotator": uid(3, i), "overall": "slop", "severity": 3, "issue_tags": ["generic_content"], "rationale": RATIONALE,
         "evidence_quotes": [], "suggested_fix": "Name the product.", "confidence": "medium"},
    ]
    base = {
        "id": uid(1, i), "created_at": "2026-12-01T10:00:00+00:00", "created_by": uid(4, i), "content": content,
        "domain": "marketing_copy", "purpose": "Landing page hero for a note-taking app.", "task_context": None,
        "source_url": None, "source_license": None, "rights": "owns_content",
        "permission_basis": "I wrote this text myself.", "language": "en", "status": "approved",
        "annotations": annotations,
        "adjudications": [{
            "decision": "approve", "final_label": "slop", "notes": "Clear consensus with evidence.", "decided_at": f"2026-12-02T10:{i:02d}:00+00:00",
            "final_severity": 2, "final_tags": ["generic_content"], "final_dimensions": {"specificity": 3},
            "final_rationale": RATIONALE, "final_evidence": [quote], "final_fix": "Say what the product does."}],
    }
    base.update(over)
    return base


def rows(n=12):
    return [row(i) for i in range(n)]


def read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


@pytest.fixture
def release(tmp_path):
    out = tmp_path / "releases"
    summary = ex.make_release(rows(), "0.2.0", SALT, out, out / "id-map.json")
    return out, summary


def test_release_passes_the_existing_dataset_validator(release):
    out, summary = release
    assert summary["exported"] == 12 and summary["skipped"] == []
    file = out / "0.2.0" / "aislop-text-v0.2.0.jsonl"
    records = read(file)
    issues, _ = validate_records(records, list(range(1, len(records) + 1)))
    assert [i for i in issues if i.level == "critical"] == []
    assert {r["annotation"]["label_source"] for r in records} == {"human_adjudicated"}
    assert all(r["annotation"]["annotator_count"] == 2 for r in records)
    assert all(r["dataset"]["synthetic_example"] is False for r in records)
    for name in ("splits/MANIFEST.json", "report", "export-report.json"):
        assert (out / "0.2.0" / name).exists(), name
    assert not (out / "0.2.0.partial").exists()


def test_annotators_and_submitters_appear_only_as_pseudonyms(release):
    out, _ = release
    text = (out / "0.2.0" / "aislop-text-v0.2.0.jsonl").read_text(encoding="utf-8")
    assert not re.search(r"[0-9a-f]{8}-0000-4000-8000", text), "a Lab user id or submission id leaked into the release"
    for rec in read(out / "0.2.0" / "aislop-text-v0.2.0.jsonl"):
        for label in rec["annotation"]["individual_labels"]:
            assert re.fullmatch(r"ann-[a-z0-9]{12}", label["annotator"])
        assert rec["dataset"]["leakage_group"].startswith("lab-ann-")


def test_pseudonyms_are_stable_and_depend_on_the_secret_salt():
    a = ex.pseudonym(uid(2, 1), SALT)
    assert a == ex.pseudonym(uid(2, 1), SALT)
    assert a != ex.pseudonym(uid(2, 1), "another-salt")
    assert a != ex.pseudonym(uid(2, 2), SALT)


@pytest.mark.parametrize("change,reason", [
    ({"status": "open"}, "not_approved"),
    ({"adjudications": []}, "not_approved"),
    ({"rights": "quoted_with_permission"}, "rights_not_exportable"),
    ({"rights": "cc_licensed", "source_license": "CC-BY-NC-4.0"}, "licence_not_exportable"),
    ({"rights": "cc_licensed", "source_license": ""}, "licence_not_exportable"),
    ({"language": "fr"}, "language_not_english"),
])
def test_rows_that_must_not_be_exported_are_skipped_with_a_reason(change, reason):
    records, skipped, _ = ex.export_records([row(0, **change)], "0.2.0", SALT, {}, 43)
    assert records == [] and skipped == [{"submission": uid(1, 0), "reason": reason}]


def test_context_verdicts_and_thin_annotation_are_skipped():
    ctx = row(0)
    ctx["adjudications"][0].update(final_label="insufficient_context", final_severity=None, final_tags=[])
    assert ex.skip_reason(ctx) == "final_label_not_publishable"
    one = row(1)
    one["annotations"] = one["annotations"][:1]
    assert ex.skip_reason(one) == "fewer_than_two_independent_annotations"
    own = row(2)
    own["annotations"][1]["annotator"] = own["created_by"]  # the submitter's own vote never counts
    assert ex.skip_reason(own) == "fewer_than_two_independent_annotations"


def test_cc_licensed_and_public_domain_sources_map_to_dataset_sources():
    cc = row(0, rights="cc_licensed", source_license="CC-BY-SA-4.0", source_url="https://example.org/text")
    pd = row(1, rights="public_domain")
    records, skipped, _ = ex.export_records([cc, pd], "0.2.0", SALT, {}, 43)
    assert skipped == []
    assert records[0]["source"] | {"collected_at": "x"} == {"type": "licensed_dataset", "license": "CC-BY-SA-4.0", "url": "https://example.org/text",
                                                             "title": "Community Lab submission aislop-text-000043", "creator": None, "permission_basis": "I wrote this text myself.", "collected_at": "x"}
    assert records[1]["source"]["type"] == "public_domain_text" and records[1]["source"]["license"] == "public_domain"


def test_ids_are_stable_across_releases_and_never_reused():
    first, _, id_map = ex.export_records(rows(3), "0.2.0", SALT, {}, 43)
    assert [r["id"] for r in first] == ["aislop-text-000043", "aislop-text-000044", "aislop-text-000045"]
    again, _, same = ex.export_records(rows(3), "0.3.0", SALT, id_map, 99)
    assert [r["id"] for r in again] == [r["id"] for r in first] and same == id_map
    more, _, grown = ex.export_records(rows(4), "0.3.0", SALT, id_map, 46)
    assert more[-1]["id"] == "aislop-text-000046" and len(grown) == 4


def test_ids_continue_after_the_highest_existing_record(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "a.jsonl").write_text('{"id": "aislop-text-000042"}\n{"id": "aislop-text-000100"}\n', encoding="utf-8")
    assert ex.highest_existing_number(tmp_path) == 100
    assert ex.highest_existing_number(ROOT) >= 42  # the pilot dataset


def test_a_release_folder_is_never_overwritten(release):
    out, _ = release
    with pytest.raises(ex.ExportError, match="already exists"):
        ex.make_release(rows(), "0.2.0", SALT, out, out / "id-map.json")
    (out / "0.9.0.partial").mkdir()
    with pytest.raises(ex.ExportError, match="earlier failed run"):
        ex.make_release(rows(), "0.9.0", SALT, out, out / "id-map.json")


def test_a_validation_failure_leaves_no_release_and_no_id_map(tmp_path):
    bad = row(0)
    bad["adjudications"][0]["final_dimensions"] = {"specificity": 1}  # slop with no dimension >= 2 fails the validator
    out = tmp_path / "releases"
    with pytest.raises(ex.ExportError, match="validate_dataset failed"):
        ex.make_release([bad] + rows()[1:], "0.2.0", SALT, out, out / "id-map.json")
    assert not (out / "0.2.0").exists()
    assert not (out / "id-map.json").exists()


@pytest.mark.parametrize("version,salt,message", [("v2", SALT, "must look like"), ("0.2.0", "", "SALT is required")])
def test_bad_arguments_are_refused(tmp_path, version, salt, message):
    with pytest.raises(ex.ExportError, match=message):
        ex.make_release(rows(), version, salt, tmp_path, tmp_path / "m.json")


def test_nothing_exportable_is_an_error_not_an_empty_release(tmp_path):
    with pytest.raises(ex.ExportError, match="nothing to export"):
        ex.make_release([row(0, status="open")], "0.2.0", SALT, tmp_path, tmp_path / "m.json")
    assert list(tmp_path.iterdir()) == []


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_fetch_sends_the_key_only_in_headers_and_pages_through_results(monkeypatch):
    monkeypatch.setattr(ex, "PAGE", 2)
    seen = []
    pages = [[{"id": 1}, {"id": 2}], [{"id": 3}]]

    def opener(req):
        seen.append(req)
        return FakeResponse(json.dumps(pages[len(seen) - 1]).encode())

    got = ex.fetch_rows("https://abc.supabase.co", "SECRET-KEY", opener)
    assert [r["id"] for r in got] == [1, 2, 3]
    assert [r.headers["Range"] for r in seen] == ["0-1", "2-3"]
    assert all(r.headers["Apikey"] == "SECRET-KEY" for r in seen)
    assert all("SECRET-KEY" not in r.full_url for r in seen)
    assert "status=eq.approved" in seen[0].full_url


def test_fetch_errors_never_echo_the_key():
    def denied(req):
        raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, None)

    with pytest.raises(ex.ExportError) as err:
        ex.fetch_rows("https://abc.supabase.co", "SECRET-KEY", denied)
    assert "401" in str(err.value) and "SECRET-KEY" not in str(err.value)

    def down(req):
        raise urllib.error.URLError("connection refused for SECRET-KEY")

    with pytest.raises(ex.ExportError) as err:
        ex.fetch_rows("https://abc.supabase.co", "SECRET-KEY", down)
    assert "SECRET-KEY" not in str(err.value)


def test_fetch_refuses_to_send_the_key_over_plain_http():
    with pytest.raises(ex.ExportError, match="https"):
        ex.fetch_rows("http://abc.supabase.co", "SECRET-KEY", lambda r: FakeResponse(b"[]"))
    assert ex.fetch_rows("http://127.0.0.1:54321", "k", lambda r: FakeResponse(b"[]")) == []


def test_cli_from_saved_rows_and_missing_environment(tmp_path, monkeypatch, capsys):
    saved = tmp_path / "rows.json"
    saved.write_text(json.dumps(rows()), encoding="utf-8")
    out = tmp_path / "releases"
    monkeypatch.setenv("EXPORT_PSEUDONYM_SALT", SALT)
    assert ex.main(["--version", "0.2.0", "--out", str(out), "--from-json", str(saved)]) == 0
    assert "exported 12 record(s)" in capsys.readouterr().out
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "SECRET-KEY")
    assert ex.main(["--version", "0.3.0", "--out", str(out)]) == 1
    err = capsys.readouterr().err
    assert "SUPABASE_URL" in err and "SECRET-KEY" not in err
