"""Check the shape of every local tool definition. Run by the /ajouter-tool skill.

A script is executed, not loaded: its code never enters the context, only what it prints.
It checks what code can check. Whether a description makes Claude pick the tool is a
judgement, measured by `evals/run_tools.py`.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
MIN_DESCRIPTION = 30


def problems(definition: dict) -> list[str]:
    """Return what is wrong with one tool definition. [] means it is well formed."""
    found = []
    name = definition.get("name", "")
    schema = definition.get("input_schema", {})
    properties = schema.get("properties", {})
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        found.append("le nom doit être en snake_case")
    if len(definition.get("description", "")) < MIN_DESCRIPTION:
        found.append("la description est trop courte pour dire quand utiliser le tool")
    if definition.get("strict") is not True:
        found.append("strict doit valoir true")
    if schema.get("additionalProperties") is not False:
        found.append("additionalProperties doit valoir false")
    if sorted(schema.get("required", [])) != sorted(properties):
        found.append("required doit lister toutes les propriétés (exigé par strict)")
    for key, value in properties.items():
        if not value.get("description"):
            found.append(f"la propriété {key} n'a pas de description")
    return found


def check(tools) -> list[str]:
    """Check the local tools: a remote server answers for its own definitions."""
    lines = []
    for tool in tools:
        if tool.source != "local":
            continue
        lines += [f"{tool.name} : {problem}" for problem in problems(tool.definition)]
    return lines


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from escale import assistant

    # The check needs no network: a remote server answers for its own definitions.
    assistant.remote_tools = list
    tools = list(assistant.build_toolbox().tools.values())
    lines = check(tools)
    if lines:
        print("Définitions à corriger :")
        print("\n".join(f"  - {line}" for line in lines))
        return 1
    print(f"{len(tools)} tools vérifiés : définitions bien formées.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
