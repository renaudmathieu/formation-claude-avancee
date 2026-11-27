import pytest

from escale import assistant
from escale.assistant import build_toolbox
from evals import run_tools
from tests.fakes import FakeClient, response, text, thinking, tool_use


@pytest.fixture(autouse=True)
def no_mcp_server(monkeypatch):
    """No network in a test: the toolbox is built from the local tools only."""
    monkeypatch.setattr(assistant, "remote_tools", list)


def test_the_cases_name_tools_that_exist():
    cases = run_tools.load_cases()
    names = {definition["name"] for definition in build_toolbox().definitions()}

    assert len(cases) >= 10
    assert {case["outil"] for case in cases} <= names | {run_tools.NO_TOOL}
    # Without cases where no tool is expected, a model that always calls one would score 100 %.
    assert sum(case["outil"] == run_tools.NO_TOOL for case in cases) >= 2


def test_the_first_tool_asked_is_the_choice():
    asked = response(
        thinking("Je cherche."),
        tool_use("search_travel_policy", {"query": "plafond hôtel Lyon"}),
        tool_use("get_weather", {"city": "Lyon"}, "toolu_2"),
        stop_reason="tool_use",
    )

    assert run_tools.chosen_tool(asked) == "search_travel_policy"


def test_an_answer_without_a_tool_is_no_tool():
    assert run_tools.chosen_tool(response(text("Bonjour."))) == run_tools.NO_TOOL


def test_vague_changes_only_the_description_of_the_policy_tool():
    definitions = build_toolbox().definitions()

    changed = run_tools.vague(definitions)

    by_name = {definition["name"]: definition for definition in changed}
    assert by_name["search_travel_policy"]["description"] == run_tools.VAGUE_DESCRIPTION
    assert definitions != changed  # the project definitions are left untouched
    for before in definitions:
        after = by_name[before["name"]]
        assert after["input_schema"] == before["input_schema"]
        if before["name"] != "search_travel_policy":
            assert after == before


def test_run_sends_the_tools_and_never_executes_one():
    cases = [
        {"question": "Quel est le plafond d'hôtel à Lyon ?", "outil": "search_travel_policy"},
        {"question": "Bonjour", "outil": "aucun"},
    ]
    definitions = build_toolbox().definitions()
    client = FakeClient(
        response(tool_use("search_travel_policy", {"query": "hôtel Lyon"}), stop_reason="tool_use"),
        response(text("Bonjour.")),
    )

    results = run_tools.run(client, definitions, cases)

    assert results == {
        "Quel est le plafond d'hôtel à Lyon ?": "search_travel_policy",
        "Bonjour": "aucun",
    }
    # One request per question: the tool call is read, not followed.
    assert len(client.requests) == 2
    assert client.requests[0]["tools"] == definitions


def test_report_counts_the_wrong_choices():
    cases = [
        {"question": "Plafond hôtel ?", "outil": "search_travel_policy"},
        {"question": "Bonjour", "outil": "aucun"},
    ]
    results = {"Plafond hôtel ?": "aucun", "Bonjour": "aucun"}

    report = run_tools.report(results, cases, "Essai")

    assert report.startswith("Essai : 1/2 bons choix (50%)")
    assert "ECHEC Plafond hôtel ?" in report
    assert "attendu : search_travel_policy, obtenu : aucun" in report
