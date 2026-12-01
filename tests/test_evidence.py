"""Tests for the structured verification-record checker (tools/checks/evidence.py)."""
import json
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "tools" / "checks"))
import evidence as ev  # noqa: E402


@pytest.fixture
def base(tmp_path):
    (tmp_path / "pytest.log").write_text("....\n148 passed, 2 skipped in 14.27s\n", encoding="utf-8")
    (tmp_path / "fail.log").write_text("FAILED tests/test_x.py::test_y\n1 failed, 3 passed\n", encoding="utf-8")
    return tmp_path


def good():
    return {"id": "tests", "claim": "All tests pass.", "status": "verified", "command": "python -m pytest -q",
            "exit_code": 0, "evidence_file": "pytest.log", "evidence_excerpt": "148 passed, 2 skipped"}


def test_well_formed_verified_claim_passes(base):
    assert ev.check([good()], base) == {"tests": []}


@pytest.mark.parametrize("change,fragment", [
    ({"exit_code": 1}, "cannot support a verified claim"),
    ({"exit_code": None}, "needs 'exit_code'"),
    ({"command": ""}, "needs the exact 'command'"),
    ({"evidence_file": "missing.log"}, "does not exist"),
    ({"evidence_excerpt": "150 passed"}, "not found in pytest.log"),
    ({"evidence_excerpt": ""}, "needs an 'evidence_excerpt'"),
    ({"evidence_file": None}, "needs 'evidence_file'"),
    ({"exit_code": "0"}, "must be an integer"),
    ({"exit_code": True}, "must be an integer"),
    ({"status": "done"}, "must be one of"),
    ({"claim": " "}, "missing 'claim'"),
])
def test_verified_claim_rules(base, change, fragment):
    claim = {**good(), **change}
    errs = ev.check([claim], base)["tests"]
    assert any(fragment in e for e in errs), errs


def test_failed_command_recorded_honestly_passes_but_not_as_success(base):
    failed = {"id": "t", "claim": "1 test fails.", "status": "failed", "command": "python -m pytest -q",
              "exit_code": 1, "evidence_file": "fail.log"}
    assert ev.check([failed], base) == {"t": []}
    assert any("non-zero" in e for e in ev.check([{**failed, "exit_code": 0}], base)["t"])


def test_not_run_and_unverified(base):
    assert ev.check([{"id": "a", "claim": "Colab run", "status": "not_run"}], base) == {"a": []}
    assert ev.check([{"id": "b", "claim": "Looks right", "status": "unverified"}], base) == {"b": []}
    errs = ev.check([{"id": "a", "claim": "Colab run", "status": "not_run", "exit_code": 0}], base)["a"]
    assert any("nothing was executed" in e for e in errs)


def test_duplicate_ids_and_non_object(base):
    res = ev.check([good(), good(), "text"], base)
    assert any("duplicate id" in e for e in res["tests (#1)"])
    assert res["#2"] == ["claim must be a JSON object"]


def test_cli_exit_codes(base, capsys):
    ok = base / "ok.json"
    ok.write_text(json.dumps({"claims": [good()]}), encoding="utf-8")
    assert ev.main([str(ok)]) == 0
    bad = base / "bad.json"
    bad.write_text(json.dumps([{**good(), "exit_code": 2}]), encoding="utf-8")
    assert ev.main([str(bad)]) == 1
    broken = base / "broken.json"
    broken.write_text("{not json", encoding="utf-8")
    assert ev.main([str(broken)]) == 2
    assert ev.main([str(base / "absent.json")]) == 2
    out = capsys.readouterr().out
    assert "not the truth of the wording" in out
