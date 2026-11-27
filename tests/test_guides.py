"""The guides Claude Code reads stay honest: rules that load, skills that say when, evals that check."""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = sorted((ROOT / ".claude" / "rules").glob("*.md"))
SKILLS = sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md"))


def rule_paths(rule: Path) -> list[str]:
    """Read the `paths` patterns of a rule: the only frontmatter field Claude Code reads."""
    frontmatter = rule.read_text(encoding="utf-8").split("---")[1]
    return re.findall(r'^\s*-\s*"([^"]+)"\s*$', frontmatter, flags=re.MULTILINE)


def test_every_rule_is_scoped_to_files_that_exist():
    assert len(RULES) >= 3
    for rule in RULES:
        patterns = rule_paths(rule)
        assert patterns, f"{rule.name} : pas de champ paths"
        for pattern in patterns:
            # A pattern that matches nothing never loads the rule, and nothing says so.
            assert list(ROOT.glob(pattern)), (
                f"{rule.name} : {pattern} ne correspond à aucun fichier"
            )


def test_api_rules_live_in_a_scoped_rule_not_in_claude_md():
    claude_md = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    api_rule = (ROOT / ".claude" / "rules" / "api.md").read_text(encoding="utf-8")

    assert "stop_reason" not in claude_md
    assert "stop_reason" in api_rule
    assert "escale/llm.py" in rule_paths(ROOT / ".claude" / "rules" / "api.md")


def test_every_skill_says_what_it_does_and_when_to_use_it():
    assert len(SKILLS) >= 2
    for skill in SKILLS:
        text = skill.read_text(encoding="utf-8")
        assert text.startswith("---\ndescription:"), skill
        description = text.splitlines()[1]
        assert "Utiliser" in description, f"{skill.parent.name} : la description ne dit pas quand"
        assert len(description) < 1536  # beyond that, Claude Code truncates it in the listing


def test_tool_definitions_pass_the_check_of_the_skill():
    script = ROOT / ".claude" / "skills" / "ajouter-tool" / "scripts" / "verifier.py"

    result = subprocess.run(
        [sys.executable, str(script)], capture_output=True, text=True, check=False
    )

    assert result.returncode == 0, result.stdout
    assert "bien formées" in result.stdout


def test_the_skill_eval_cases_check_that_the_skill_fired():
    cases = sorted((ROOT / ".claude" / "skills" / "ajouter-tool" / "evals").glob("*/prompt.md"))

    assert len(cases) >= 2
    for case in cases:
        grader = (case.parent / "graders" / "skill.md").read_text(encoding="utf-8")
        assert "type: tool_used" in grader
        assert "ajouter-tool" in grader
