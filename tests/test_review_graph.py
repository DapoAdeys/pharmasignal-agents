import pytest
from langgraph.types import Command

import triage.agent.tools as tools
from triage.agent.workflows.review import review_graph, route

@pytest.mark.parametrize("seriousness, decision, expected", [
    ("serious", None, "human_review"),
    ("unknown", None, "human_review"),
    ("serious", "confirmed_serious", "close"),
    ("not_serious", None, "close"),
])
def test_routing(seriousness, decision, expected):
    case = {"is_adverse_event": True, "seriousness": seriousness, "review_decision": decision}
    assert route({"case": case}) == expected

def test_missing_case_closes():
    assert route({"case": {"id": 1, "error": "No sentence found."}}) == "close"

def test_review_pauses_then_records(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "REVIEWS_PATH", tmp_path / "reviews.db")
    case_id = int(tools.list_priority_cases.invoke({"seriousness": "serious"})[0]["id"])
    config = {"configurable": {"thread_id": "test-review"}}
    review_graph.invoke({"case_id": case_id}, config)
    assert review_graph.get_state(config).next == ("human_review",)
    done = review_graph.invoke(Command(resume={"decision": "confirmed_serious"}), config)
    assert done["outcome"] == "decision recorded"
    assert tools.load_decisions()[case_id] == "confirmed_serious"