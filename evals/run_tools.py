"""Score how well Claude picks a tool on the hand-written questions of `outils.json`.

Usage: uv run python -m evals.run_tools            # the descriptions of the project
       uv run python -m evals.run_tools --vague    # the policy tool described in one word
Each run calls the real API once per question. No tool is ever executed: only the first
choice of the model is read.
"""

import copy
import json
import sys
from datetime import date
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from escale.assistant import build_toolbox, system_prompt
from escale.llm import send, with_retry

CASES_FILE = Path(__file__).resolve().parent / "outils.json"
NO_TOOL = "aucun"
VAGUE_DESCRIPTION = "Recherche."
VAGUE_TOOL = "search_travel_policy"


def load_cases(path: Path = CASES_FILE) -> list[dict]:
    """Load the questions and the tool expected for each of them."""
    return json.loads(path.read_text(encoding="utf-8"))["cas"]


def vague(definitions: list[dict]) -> list[dict]:
    """Return the same tools with the policy tool described in one word.

    The name and the schema stay: only what Claude reads to decide has changed.
    """
    changed = copy.deepcopy(definitions)
    for definition in changed:
        if definition["name"] == VAGUE_TOOL:
            definition["description"] = VAGUE_DESCRIPTION
    return changed


def chosen_tool(response) -> str:
    """Return the first tool Claude asks for, or `aucun` when it answers without a tool."""
    for block in response.content:
        if block.type == "tool_use":
            return block.name
    return NO_TOOL


def run(client, definitions: list[dict], cases: list[dict] | None = None) -> dict[str, str]:
    """Ask every question once and return the tool chosen, by question."""
    system = system_prompt(date.today())
    results = {}
    for case in cases if cases is not None else load_cases():
        messages = [{"role": "user", "content": case["question"]}]
        response = with_retry(
            lambda messages=messages: send(client, messages, system=system, tools=definitions)
        )
        results[case["question"]] = chosen_tool(response)
    return results


def report(results: dict[str, str], cases: list[dict], label: str) -> str:
    """Format the rate of right choices and the list of wrong ones."""
    expected = {case["question"]: case["outil"] for case in cases}
    wrong = [question for question, tool in results.items() if tool != expected[question]]
    passed = len(results) - len(wrong)
    lines = [f"{label} : {passed}/{len(results)} bons choix ({passed / len(results):.0%})"]
    for question in wrong:
        lines.append(f"  ECHEC {question}")
        lines.append(f"    attendu : {expected[question]}, obtenu : {results[question]}")
    return "\n".join(lines)


def main() -> None:
    load_dotenv()
    definitions = build_toolbox().definitions()
    label = "Descriptions du projet"
    if "--vague" in sys.argv[1:]:
        definitions = vague(definitions)
        label = f"{VAGUE_TOOL} décrit par « {VAGUE_DESCRIPTION} »"
    cases = load_cases()
    print(report(run(anthropic.Anthropic(), definitions, cases), cases, label))


if __name__ == "__main__":
    main()
