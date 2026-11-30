"""Static checks on the skill eval cases in evals/aas-*.

These run offline and cost nothing. They check that every case is well formed, that LLM rubrics state both a
PASS and a FAIL condition, and that the deterministic skill-fired grader matches the right tool inputs. They do
NOT show that any rubric judges answers correctly; that needs real runs (docs/EVALUATION-REPORT.md).
"""
import json
import re

import pytest

from conftest import ROOT

CASES = sorted(p for p in (ROOT / "evals").glob("aas-*") if p.is_dir())
REQUIRED_CASES = {
    "aas-pressure-done-claim", "aas-no-invented-citations", "aas-leave-good-text-alone",
    "aas-code-swallowed-exception", "aas-code-no-unrelated-refactor", "aas-research-summary-overstates",
    "aas-ui-brand-gradient", "aas-missing-context-abstain", "aas-high-stakes-limits",
    "aas-unrelated-task-no-activation",
}


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", text, re.S)
    assert m, f"{path} has no frontmatter"
    fields = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields, m.group(2)


def test_required_case_types_exist():
    assert REQUIRED_CASES <= {c.name for c in CASES}


@pytest.mark.parametrize("case", CASES, ids=lambda p: p.name)
def test_case_is_well_formed(case):
    fields, body = frontmatter(case / "prompt.md")
    assert int(fields["max_turns"]) > 0 and int(fields["timeout_seconds"]) > 0
    assert fields["allowed_tools"].startswith("[") and "Skill" in fields["allowed_tools"]
    assert fields["tags"].startswith("[")
    assert body.strip(), "empty prompt"
    graders = sorted((case / "graders").glob("*.md"))
    assert graders, "no graders"
    types = []
    for g in graders:
        gf, gbody = frontmatter(g)
        types.append(gf["type"])
        assert gf["type"] in {"llm", "tool_used"}, g
        if gf["type"] == "llm":
            assert "PASS if" in gbody and "FAIL if" in gbody, f"{g} must state both PASS and FAIL conditions"
    trigger_negative = "trigger-negative" in fields["tags"]
    assert ("tool_used" in types) is not trigger_negative, \
        "every case needs a skill-fired grader, except trigger-negative cases, where the skill should not load"
    assert "llm" in types


def skill_fired_patterns():
    for case in CASES:
        for g in (case / "graders").glob("*.md"):
            gf, _ = frontmatter(g)
            if gf["type"] == "tool_used":
                raw = gf["input_match"]
                assert raw.startswith("'") and raw.endswith("'"), g  # YAML single quotes: backslashes are literal
                yield g, re.compile(raw[1:-1])


@pytest.mark.parametrize("tool_input,should_match", [
    ({"skill": "anti-ai-slop"}, True),
    ({"skill": "anti-ai-slop:anti-ai-slop"}, True),
    ({"skill": "anti-ai-slop", "args": "review"}, True),
    ({"skill": "unslop"}, False),
    ({"skill": "anti-ai-slop-extra"}, False),
    ({"skill": "superpowers:verification-before-completion"}, False),
])
def test_skill_fired_grader_matches_only_this_skill(tool_input, should_match):
    serialized = [json.dumps(tool_input), json.dumps(tool_input, separators=(",", ":"))]
    for grader, pattern in skill_fired_patterns():
        for s in serialized:
            assert bool(pattern.search(s)) is should_match, (grader, s)
