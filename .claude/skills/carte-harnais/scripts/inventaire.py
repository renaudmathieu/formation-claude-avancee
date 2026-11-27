"""Compare the harness pieces found in the repository with those written on HARNAIS.md.

Run by the /carte-harnais skill (its output is injected in the skill before Claude reads it)
and by `tests/test_harnais.py` with `--check`.

Usage: inventaire.py [--check] [project root]
Without --check the exit code is always 0: a failing command would cancel the skill.
"""

import re
import sys
from pathlib import Path

MAP_NAME = "HARNAIS.md"

# What must be on the map, as glob patterns from the project root.
PIECES = [
    "CLAUDE.md",
    ".claude/settings.json",
    ".claude/hooks/*",
    ".claude/rules/**/*.md",
    ".claude/skills/*/SKILL.md",
    "evals/run*.py",
    "outils/*/.claude-plugin/plugin.json",
    ".github/workflows/*.yml",
]


def pieces(root: Path) -> list[str]:
    """List the harness pieces that exist in the repository."""
    found = set()
    for pattern in PIECES:
        found |= {path.relative_to(root).as_posix() for path in root.glob(pattern)}
    return sorted(found)


ROOT_FILE = re.compile(r"[\w.-]+\.(?:md|py|json|sh|yml|toml)")


def cited(text: str) -> list[str]:
    """Return the paths written between backticks in the map.

    A path has a slash (`escale/agent.py`, `tests/`) or is a file at the root (`CLAUDE.md`).
    A command (`/carte-harnais`) or a name (`stop_reason`) is not a path.
    """
    spans = re.findall(r"`([^`\n]+)`", text)
    return sorted(
        {
            span
            for span in spans
            if re.fullmatch(r"[\w./-]+", span)
            and not span.startswith("/")
            and ("/" in span or ROOT_FILE.fullmatch(span))
        }
    )


def compare(root: Path) -> tuple[list[str], list[str], int]:
    """Return (pieces missing from the map, paths cited but not found, number of cited paths)."""
    map_file = root / MAP_NAME
    text = map_file.read_text(encoding="utf-8") if map_file.is_file() else ""
    paths = cited(text)
    folders = [path for path in paths if path.endswith("/")]
    missing = [
        piece
        for piece in pieces(root)
        if piece not in paths and not any(piece.startswith(folder) for folder in folders)
    ]
    absent = [path for path in paths if not (root / path).exists()]
    return missing, absent, len(paths)


def report(missing: list[str], absent: list[str], count: int) -> str:
    """Say what to fix on the map, in words Claude and a human can both act on."""
    if not missing and not absent:
        return f"La carte est à jour : {count} chemins cités, tous présents."
    lines = []
    if missing:
        lines.append(
            f"Pièces du dépôt absentes de {MAP_NAME} (à ajouter, ou lancer /carte-harnais) :"
        )
        lines += [f"  - {piece}" for piece in missing]
    if absent:
        lines.append(f"Chemins cités dans {MAP_NAME} mais introuvables (à corriger ou retirer) :")
        lines += [f"  - {path}" for path in absent]
    return "\n".join(lines)


def main() -> int:
    arguments = [argument for argument in sys.argv[1:] if argument != "--check"]
    root = Path(arguments[0]) if arguments else Path(__file__).resolve().parents[4]
    missing, absent, count = compare(root)
    print(report(missing, absent, count))
    return 1 if "--check" in sys.argv[1:] and (missing or absent) else 0


if __name__ == "__main__":
    sys.exit(main())
