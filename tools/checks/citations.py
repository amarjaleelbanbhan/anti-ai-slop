#!/usr/bin/env python3
"""Check that DOIs, arXiv IDs and URLs in a text exist. Standard library only; free public services only.

Usage: python tools/checks/citations.py <text-file> [--json] [--no-network]

Statuses:
  resolves   the identifier exists (DOI registered at doi.org, arXiv entry found, URL answered 2xx/3xx);
             for DOIs and arXiv IDs the registered title is shown so a human can compare it with the claim
  not_found  the authority answered and said the identifier does not exist (doi.org responseCode 100,
             arXiv returned no entry, URL answered 404/410)
  unverified anything else: network error, timeout, rate limit, other HTTP status, or --no-network

This proves existence only. It does NOT check that a source supports the claim it is attached to, and a
`not_found` identifier may be a typo rather than a fabrication. Report results in those words.

Services: https://doi.org/api/handles/<doi> (DOI existence), https://api.crossref.org/works/<doi> (title,
Crossref DOIs only), https://export.arxiv.org/api/query (arXiv, one call every 3 seconds).
Only new-style arXiv IDs (YYMM.NNNNN) are recognised; old-style IDs such as hep-th/9901001 are not extracted. All services are free and need no account.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

# Balanced parentheses are allowed inside a DOI (for example 10.1016/S0140-6736(20)30183-5); a closing
# parenthesis with no opening one is treated as surrounding prose. Truncating a real DOI could turn it into a
# false not_found, which reads as an accusation of fabrication.
DOI_RE = re.compile(r"\b10\.\d{4,9}/(?:[^\s\"'<>()\[\]]|\([^\s\"'<>()\[\]]*\))+", re.IGNORECASE)
ARXIV_RE = re.compile(r"(?:arxiv\.org/(?:abs|pdf)/|arXiv:\s?)(\d{4}\.\d{4,5})(v\d+)?", re.IGNORECASE)
URL_RE = re.compile(r"https?://[^\s\"'<>)\]]+", re.IGNORECASE)
TRAILING = ".,;:"
USER_AGENT = "anti-ai-slop-citation-check/0.1 (+https://github.com/amarjaleelbanbhan/anti-ai-slop)"
TIMEOUT = 15  # seconds; slow links are reported as unverified rather than retried
ARXIV_PAUSE = 3.0  # seconds between arXiv API calls, as the arXiv API terms of use ask

Fetch = Callable[[str, str], tuple[int, bytes]]  # (url, method) -> (status, body); raises OSError on network failure


@dataclass
class Result:
    kind: str
    identifier: str
    status: str
    detail: str
    title: str | None = None


def http_fetch(url: str, method: str = "GET") -> tuple[int, bytes]:
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status, resp.read(200_000) if method == "GET" else b""
    except urllib.error.HTTPError as exc:
        return exc.code, b""


def extract(text: str) -> dict[str, list[str]]:
    """Find identifiers. DOIs inside doi.org URLs are reported once, as DOIs."""
    dois = sorted({m.group(0).rstrip(TRAILING) for m in DOI_RE.finditer(text)})
    arxiv = sorted({m.group(1) for m in ARXIV_RE.finditer(text)})
    urls = []
    for m in URL_RE.finditer(text):
        u = m.group(0).rstrip(TRAILING)
        if DOI_RE.search(u) or ARXIV_RE.search(u):
            continue
        if u not in urls:
            urls.append(u)
    return {"doi": dois, "arxiv": arxiv, "url": urls}


def check_doi(doi: str, fetch: Fetch) -> Result:
    try:
        status, body = fetch(f"https://doi.org/api/handles/{urllib.parse.quote(doi, safe='/')}", "GET")
    except OSError as exc:
        return Result("doi", doi, "unverified", f"network error: {exc}")
    code = None
    if body:
        try:
            code = json.loads(body).get("responseCode")
        except (ValueError, AttributeError):
            code = None
    if status == 404 or code == 100:
        return Result("doi", doi, "not_found", "doi.org reports this DOI is not registered")
    if status != 200 or code != 1:
        return Result("doi", doi, "unverified", f"doi.org answered HTTP {status}, responseCode {code}")
    return Result("doi", doi, "resolves", "registered at doi.org", crossref_title(doi, fetch))


def crossref_title(doi: str, fetch: Fetch) -> str | None:
    """Title from Crossref when available. Missing titles are normal (non-Crossref DOIs)."""
    try:
        status, body = fetch(f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='/')}", "GET")
        if status != 200:
            return None
        titles = json.loads(body).get("message", {}).get("title") or []
        return titles[0] if titles else None
    except (OSError, ValueError, AttributeError):
        return None


def check_arxiv(arxiv_id: str, fetch: Fetch) -> Result:
    try:
        status, body = fetch(f"https://export.arxiv.org/api/query?id_list={arxiv_id}", "GET")
    except OSError as exc:
        return Result("arxiv", arxiv_id, "unverified", f"network error: {exc}")
    if status != 200:
        return Result("arxiv", arxiv_id, "unverified", f"arXiv API answered HTTP {status}")
    text = body.decode("utf-8", errors="replace")
    entries = re.findall(r"<entry>(.*?)</entry>", text, re.S)
    if not entries or "<title>Error</title>" in entries[0]:
        return Result("arxiv", arxiv_id, "not_found", "arXiv API returned no entry for this ID")
    m = re.search(r"<title>(.*?)</title>", entries[0], re.S)
    title = re.sub(r"\s+", " ", m.group(1)).strip() if m else None
    return Result("arxiv", arxiv_id, "resolves", "arXiv entry found", title)


def check_url(url: str, fetch: Fetch) -> Result:
    try:
        status, _ = fetch(url, "HEAD")
        if status in (405, 403, 501):  # some servers refuse HEAD; try one GET
            status, _ = fetch(url, "GET")
    except OSError as exc:
        return Result("url", url, "unverified", f"network error: {exc}")
    if status in (404, 410):
        return Result("url", url, "not_found", f"HTTP {status}")
    if 200 <= status < 400:
        return Result("url", url, "resolves", f"HTTP {status}")
    return Result("url", url, "unverified", f"HTTP {status}")


def check_text(text: str, fetch: Fetch | None = http_fetch) -> list[Result]:
    found = extract(text)
    if fetch is None:
        return [Result(k, i, "unverified", "network checks disabled") for k, ids in found.items() for i in ids]
    out = [check_doi(d, fetch) for d in found["doi"]]
    for n, a in enumerate(found["arxiv"]):
        if n and fetch is http_fetch:  # only real network calls are rate-limited
            time.sleep(ARXIV_PAUSE)
        out.append(check_arxiv(a, fetch))
    out += [check_url(u, fetch) for u in found["url"]]
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-network", action="store_true")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # titles may contain non-ASCII
    # Identifiers are ASCII, so undecodable bytes (for example a Windows-1252 file) are replaced, not fatal.
    text = args.file.read_bytes().decode("utf-8", errors="replace")
    results = check_text(text, None if args.no_network else http_fetch)
    if args.json:
        print(json.dumps([asdict(r) for r in results], indent=2, ensure_ascii=False))
    else:
        for r in results:
            title = f" | registered title: {r.title}" if r.title else ""
            print(f"{r.status.upper():10} {r.kind:5} {r.identifier} ({r.detail}){title}")
        if not results:
            print("No DOIs, arXiv IDs or URLs found.")
        print("Existence check only: it does not show that a source supports the claim it is cited for.")
    return 1 if any(r.status == "not_found" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
