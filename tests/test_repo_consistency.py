"""Cheap guards for facts that drifted before: version numbers, and unpinned CI actions."""
import json
import re

from conftest import ROOT


def skill_version() -> str:
    text = (ROOT / "skills" / "anti-ai-slop" / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r'^\s+version:\s*"([^"]+)"', text, re.M)
    assert m, "SKILL.md has no metadata version"
    return m.group(1)


def test_plugin_version_matches_the_skill_it_ships():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert plugin["version"] == skill_version(), (
        "the plugin's only content is the skill, so they share a version; bump .claude-plugin/plugin.json with SKILL.md")


def test_ci_actions_are_pinned_to_a_full_commit_sha():
    """A tag can be moved after the fact; a commit hash cannot. Each pin keeps a '# vX.Y.Z' comment for humans."""
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    uses = re.findall(r"^\s*-?\s*uses:\s*(\S+)(.*)$", text, re.M)
    assert uses, "no actions found in ci.yml"
    for ref, rest in uses:
        assert re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", ref), f"{ref} is not pinned to a 40-character commit"
        assert re.search(r"#\s*v\d+\.\d+\.\d+", rest), f"{ref} has no '# vX.Y.Z' comment"
