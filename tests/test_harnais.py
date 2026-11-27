"""The harness map stays true: what it cites exists, and what exists is on it."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".claude" / "skills" / "carte-harnais" / "scripts" / "inventaire.py"
HEADER = "| Pièce | Où | Nature | Section |\n| --- | --- | --- | --- |\n"


def inventory(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *arguments], capture_output=True, text=True, check=False
    )


def project(tmp_path: Path, rows: str) -> Path:
    """A tiny project with one hook, and a map made of the given rows."""
    (tmp_path / ".claude" / "hooks").mkdir(parents=True)
    (tmp_path / ".claude" / "hooks" / "garde.py").write_text("", encoding="utf-8")
    (tmp_path / "HARNAIS.md").write_text(HEADER + rows, encoding="utf-8")
    return tmp_path


def test_the_map_of_this_repository_is_up_to_date():
    result = inventory("--check")

    assert result.returncode == 0, result.stdout
    assert "à jour" in result.stdout


def test_the_map_has_its_four_parts():
    text = (ROOT / "HARNAIS.md").read_text(encoding="utf-8")

    for title in ("## Guides", "## Barrières", "## Capteurs", "## Boucle"):
        assert title in text


def test_a_piece_missing_from_the_map_is_reported(tmp_path):
    root = project(tmp_path, "| Tests | `tests/` | code | 2 |\n")
    (root / "tests").mkdir()

    result = inventory("--check", str(root))

    assert result.returncode == 1
    assert "absentes" in result.stdout
    assert ".claude/hooks/garde.py" in result.stdout


def test_a_path_that_no_longer_exists_is_reported(tmp_path):
    root = project(
        tmp_path,
        "| Garde | `.claude/hooks/garde.py` | code | 5 |\n| Éval | `evals/lancer.py` | code | 3 |\n",
    )

    result = inventory("--check", str(root))

    assert result.returncode == 1
    assert "introuvables" in result.stdout
    assert "evals/lancer.py" in result.stdout


def test_a_command_or_a_name_between_backticks_is_not_a_path(tmp_path):
    root = project(
        tmp_path,
        "| Garde, lancée par `/carte-harnais`, lit `stop_reason` | `.claude/hooks/` | code | 5 |\n",
    )

    result = inventory("--check", str(root))

    assert result.returncode == 0, result.stdout


def test_without_check_the_exit_code_is_zero_so_the_skill_is_never_cancelled(tmp_path):
    root = project(tmp_path, "")

    result = inventory(str(root))

    assert result.returncode == 0
    assert ".claude/hooks/garde.py" in result.stdout
