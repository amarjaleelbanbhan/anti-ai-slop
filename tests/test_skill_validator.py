import shutil
from pathlib import Path

import pytest

import validate_skill as vs
from conftest import ROOT

SKILL = ROOT / "skills" / "anti-ai-slop"
GOOD = "---\nname: demo-skill\ndescription: Does a thing. Use when the user asks for the thing.\n---\n\n# Demo\n\nBody.\n"


def make(tmp_path, text=GOOD, name="demo-skill"):
    d = tmp_path / name
    d.mkdir()
    (d / "SKILL.md").write_text(text, encoding="utf-8")
    return d


def test_real_skill_passes_with_no_warnings():
    errors, warnings = vs.validate_skill(SKILL)
    assert errors == [] and warnings == []


def test_real_skill_is_under_target_length():
    body = vs.parse_frontmatter((SKILL / "SKILL.md").read_text(encoding="utf-8"))[1]
    assert len(body.strip().splitlines()) < vs.TARGET_BODY_LINES


def test_good_minimal_skill(tmp_path):
    assert vs.validate_skill(make(tmp_path)) == ([], [])


@pytest.mark.parametrize("name,fragment", [
    ("Bad_Name", "lowercase"),
    ("my-claude-helper", "reserved"),
    ("x" * 65, "max 64"),
])
def test_bad_names(tmp_path, name, fragment):
    text = GOOD.replace("demo-skill", name)
    errors, _ = vs.validate_skill(make(tmp_path, text, name="d"))
    assert any(fragment in e for e in errors), errors


def test_description_rules(tmp_path):
    errors, _ = vs.validate_skill(make(tmp_path, "---\nname: demo-skill\ndescription: \n---\nbody\n"))
    assert any("description" in e for e in errors)
    long = "---\nname: demo-skill\ndescription: " + "a" * 1025 + "\n---\nbody\n"
    errors, _ = vs.validate_skill(_mk(tmp_path, long))
    assert any("1024" in e for e in errors)


def _mk(tmp_path, text):
    d = tmp_path / "long-skill"
    d.mkdir()
    (d / "SKILL.md").write_text(text, encoding="utf-8")
    return d


def test_xml_tag_in_description(tmp_path):
    errors, _ = vs.validate_skill(make(tmp_path, GOOD.replace("Does a thing.", "Does <b>a</b> thing.")))
    assert any("XML" in e for e in errors)


def test_missing_frontmatter(tmp_path):
    errors, _ = vs.validate_skill(make(tmp_path, "# no frontmatter\n"))
    assert errors


def test_non_portable_key_is_error(tmp_path):
    errors, _ = vs.validate_skill(make(tmp_path, GOOD.replace("---\n\n#", "context: fork\n---\n\n#", 1)))
    assert any("context" in e for e in errors)


def test_body_over_500_lines_fails(tmp_path):
    text = GOOD + "\n".join(f"line {i}" for i in range(520))
    errors, _ = vs.validate_skill(make(tmp_path, text))
    assert any("500" in e for e in errors)


def test_missing_linked_file_and_orphan(tmp_path):
    d = make(tmp_path, GOOD + "\nSee [x](references/missing.md).\n")
    (d / "references").mkdir()
    (d / "references" / "orphan.md").write_text("# o\n", encoding="utf-8")
    errors, warnings = vs.validate_skill(d)
    assert any("missing file" in e for e in errors)
    assert any("orphan" in w for w in warnings)


def test_scripts_are_rejected(tmp_path):
    d = make(tmp_path)
    (d / "run.py").write_text("print(1)\n", encoding="utf-8")
    errors, _ = vs.validate_skill(d)
    assert any("script" in e for e in errors)


def test_cli_exit_codes(tmp_path, capsys):
    assert vs.main([str(SKILL)]) == 0
    assert vs.main([str(tmp_path / "nope")]) == 2
