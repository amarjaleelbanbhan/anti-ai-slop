"""Citation checker tests. They use a fake fetcher, so they run offline and deterministically.
Set NETWORK_TESTS=1 to also run one live check against doi.org and arXiv."""
import json
import os
import sys

import pytest

from conftest import ROOT

sys.path.insert(0, str(ROOT / "tools" / "checks"))
import citations as c  # noqa: E402

TEXT = ("See https://doi.org/10.1037/0033-2909.132.3.354, also doi 10.9999/fake.123. "
        "Preprint arXiv:2509.19163v3 and https://arxiv.org/abs/9999.99999. Docs: https://example.org/page.")


def test_extract_dedupes_and_strips_punctuation():
    found = c.extract(TEXT)
    assert found["doi"] == ["10.1037/0033-2909.132.3.354", "10.9999/fake.123"]
    assert found["arxiv"] == ["2509.19163", "9999.99999"]
    assert found["url"] == ["https://example.org/page"]


def fake_fetch(url, method):
    if url.startswith("https://doi.org/api/handles/10.1037/"):
        return 200, json.dumps({"responseCode": 1}).encode()
    if url.startswith("https://doi.org/api/handles/10.9999/"):
        return 404, json.dumps({"responseCode": 100}).encode()
    if url.startswith("https://api.crossref.org/works/10.1037/"):
        return 200, json.dumps({"message": {"title": ["Distributed practice in verbal recall tasks"]}}).encode()
    if "id_list=2509.19163" in url:
        return 200, b"<feed><entry><title>Measuring AI \"Slop\" in Text</title></entry></feed>"
    if "id_list=9999.99999" in url:
        return 200, b"<feed><entry><title>Error</title></entry></feed>"
    if url == "https://example.org/page":
        return 405, b"" if method == "HEAD" else (200, b"")
    raise AssertionError(url)


def fake_fetch_fixed(url, method):
    if url == "https://example.org/page":
        return (405, b"") if method == "HEAD" else (200, b"ok")
    return fake_fetch(url, method)


def test_statuses_with_fake_services():
    res = {r.identifier: r for r in c.check_text(TEXT, fake_fetch_fixed)}
    assert res["10.1037/0033-2909.132.3.354"].status == "resolves"
    assert res["10.1037/0033-2909.132.3.354"].title == "Distributed practice in verbal recall tasks"
    assert res["10.9999/fake.123"].status == "not_found"
    assert res["2509.19163"].status == "resolves" and "Slop" in res["2509.19163"].title
    assert res["9999.99999"].status == "not_found"
    assert res["https://example.org/page"].status == "resolves"  # HEAD refused, GET fallback


def test_network_failure_is_unverified_never_not_found():
    def broken(url, method):
        raise OSError("timed out")
    assert {r.status for r in c.check_text(TEXT, broken)} == {"unverified"}


def test_unexpected_http_status_is_unverified():
    def busy(url, method):
        return 429, b""
    assert {r.status for r in c.check_text(TEXT, busy)} == {"unverified"}


def test_no_network_mode_and_cli_exit_codes(tmp_path, capsys):
    f = tmp_path / "t.txt"
    f.write_text(TEXT, encoding="utf-8")
    assert c.main([str(f), "--no-network"]) == 0
    assert "Existence check only" in capsys.readouterr().out
    empty = tmp_path / "e.txt"
    empty.write_text("No identifiers here.", encoding="utf-8")
    assert c.main([str(empty), "--no-network"]) == 0


@pytest.mark.skipif(os.environ.get("NETWORK_TESTS") != "1", reason="live network test; set NETWORK_TESTS=1")
def test_live_known_identifiers():
    res = {r.identifier: r.status for r in c.check_text("10.1037/0033-2909.132.3.354 arXiv:2509.19163")}
    assert res == {"10.1037/0033-2909.132.3.354": "resolves", "2509.19163": "resolves"}


def test_non_utf8_input_does_not_crash(tmp_path, capsys):
    f = tmp_path / "cp1252.txt"
    f.write_bytes("Pages 354–380 doi 10.9999/fake.123".encode("cp1252"))
    assert c.main([str(f), "--no-network"]) == 0
    assert "10.9999/fake.123" in capsys.readouterr().out


def test_doi_with_parentheses_is_not_truncated():
    """A truncated real DOI could be reported not_found, which reads as an accusation of fabrication."""
    found = c.extract("Lancet: https://doi.org/10.1016/S0140-6736(20)30183-5. Also (see 10.1037/abc.1).")
    assert found["doi"] == ["10.1016/S0140-6736(20)30183-5", "10.1037/abc.1"]


@pytest.mark.parametrize("text", ["10.12/too-short-prefix", "doi:10.", "arXiv:12.345", "https://", "no identifiers"])
def test_malformed_identifiers_are_ignored(text):
    assert c.extract(text) == {"doi": [], "arxiv": [], "url": []}


def test_fake_fetchers_are_not_rate_limited(monkeypatch):
    monkeypatch.setattr(c.time, "sleep", lambda s: (_ for _ in ()).throw(AssertionError("slept")))
    c.check_text(TEXT, fake_fetch_fixed)  # two arXiv IDs, no sleep with an injected fetcher
