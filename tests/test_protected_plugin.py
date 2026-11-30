"""The academic-writing-plugin folder (plugin name: academic-writing-toolkit) must stay byte-for-byte identical to docs/academic-plugin-baseline.sha256.
44 files are unchanged since the first audit. At the author's request on 2026-11-30, LICENSE (Apache-2.0) was added and
one line of README.md (the install path) was updated after the folder rename, making 46."""
import hashlib
import os

import pytest

from conftest import ROOT

PLUGIN = ROOT / "academic-writing-plugin"
BASELINE = ROOT / "docs" / "academic-plugin-baseline.sha256"


def load_baseline():
    out = {}
    for line in BASELINE.read_text(encoding="utf-8").splitlines():
        digest, path = line.split(None, 1)
        out[path.lstrip("*").strip()] = digest
    return out


@pytest.mark.skipif(not PLUGIN.exists() or os.environ.get("CI") == "true",
                    reason="maintainer's local integrity guard; not a gate for contributors (audit D7)")
def test_protected_plugin_unchanged():
    baseline = load_baseline()
    current = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
               for p in PLUGIN.rglob("*") if p.is_file()}
    assert set(current) == set(baseline), {"added": sorted(set(current) - set(baseline)),
                                           "removed": sorted(set(baseline) - set(current))}
    changed = sorted(p for p in baseline if current[p] != baseline[p])
    assert changed == [], f"modified: {changed}"
    assert len(baseline) == 46
