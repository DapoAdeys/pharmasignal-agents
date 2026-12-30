from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from triage.agent.tools import get_sentence, record_review_decision

NEEDS_REVIEW = ("serious", "unknown")

class ReviewState(TypedDict, total=False):
    case_id: int
    case: dict
    decision: str
    note: str
    outcome: str

def load_case(state: ReviewState) -> dict:
    """Read the saved assessment of one case."""
    return {"case": get_sentence.invoke({"sentence_id": state["case_id"]})}

def route(state: ReviewState) -> str:
    """Send unreviewed serious or unknown adverse events to a human; close the rest."""
    case = state["case"]
    needs_review = case.get("is_adverse_event") and case.get("seriousness") in NEEDS_REVIEW and case.get("review_decision") is None
    return "human_review" if needs_review else "close"

def human_review(state: ReviewState) -> dict:
    """Pause until a reviewer answers with a decision (and an optional note)."""
    answer = interrupt({"case": state["case"]})
    return {"decision": answer["decision"], "note": answer.get("note", "")}

def record(state: ReviewState) -> dict:
    """Save the reviewer's decision."""
    record_review_decision.invoke({"sentence_id": state["case_id"], "decision": state["decision"], "note": state["note"]})
    return {"outcome": "decision recorded"}

def close(state: ReviewState) -> dict:
    return {"outcome": "case not found" if "error" in state["case"] else "no review needed"}

builder = StateGraph(ReviewState)
builder.add_node("load_case", load_case)
builder.add_node("human_review", human_review)
builder.add_node("record", record)
builder.add_node("close", close)
builder.add_edge(START, "load_case")
builder.add_conditional_edges("load_case", route, ["human_review", "close"])
builder.add_edge("human_review", "record")
builder.add_edge("record", END)
builder.add_edge("close", END)
review_graph = builder.compile(checkpointer=InMemorySaver())