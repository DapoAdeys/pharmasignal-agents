import json
import sqlite3
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from langgraph.types import Command
from pydantic import BaseModel, Field

from triage.agent import tools
from triage.agent.tools import (MAX_CASES, OrganSystem, case_summary, eval_results,
                                get_sentence, list_priority_cases, search_drug_effects)
from triage.core.tracing import flush_traces, traced

app = FastAPI(title="PharmaSignal")

class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    thread_id: str = Field(default_factory=lambda: uuid4().hex)

class Decision(BaseModel):
    thread_id: str
    decision: Literal["approve", "reject"]
    message: str = ""

def get_agent():
    from triage.agent.agents.analyst import agent
    return agent

def tools_used(messages):
    """Return the tool calls made since the latest question."""
    calls = []
    for message in reversed(messages):
        if getattr(message, "type", None) == "human":
            break
        calls = [{"name": call["name"], "args": call["args"]} for call in getattr(message, "tool_calls", [])] + calls
    return calls

CASE_TOOLS = {"get_sentence", "search_drug_effects", "list_priority_cases"}

def case_ids(messages):
    """Return the ids of the cases the tools found since the latest question."""
    ids = []
    for message in reversed(messages):
        kind = getattr(message, "type", None)
        if kind == "human":
            break
        if kind != "tool" or message.name not in CASE_TOOLS:
            continue
        try:
            found = json.loads(message.content)
        except ValueError:  # a plain sentence, such as "No matching case found"
            continue
        records = found if isinstance(found, list) else [found]
        ids = [record["id"] for record in records if "id" in record and "error" not in record] + ids
    return list(dict.fromkeys(ids))

def reply(result, thread_id):
    if result.get("__interrupt__"):
        return {"status": "needs_approval", "thread_id": thread_id, "pending": result["__interrupt__"][0].value}
    return {"status": "answered", "thread_id": thread_id, "answer": result["messages"][-1].text,
            "tools": tools_used(result["messages"]), "case_ids": case_ids(result["messages"])}

@app.get("/cases/{case_id}")
def read_case(case_id: int):
    case = get_sentence.invoke({"sentence_id": case_id})
    if "error" in case:
        raise HTTPException(status_code=404, detail=case["error"])
    return {**case, "caveat": eval_results.loc[case_id, "caveat"]}  # set when the two ratings differ

@app.get("/cases")
def read_cases(seriousness: Literal["serious", "not_serious", "unknown", "needs_review"] | None = None, organ_system: OrganSystem | None = None, limit: int = MAX_CASES):
    return list_priority_cases.invoke({"seriousness": seriousness, "organ_system": organ_system, "limit": limit})

@app.get("/search")
def search_cases(drug_name: str = "", effect: str = ""):
    if not drug_name and not effect:
        raise HTTPException(status_code=422, detail="Give a drug_name or an effect.")
    return search_drug_effects.invoke({"drug_name": drug_name, "effect": effect})

@app.get("/reviews")
def read_reviews():
    """Return the latest decision for each reviewed case, newest first."""
    if not tools.REVIEWS_PATH.exists():
        return []
    database = sqlite3.connect(tools.REVIEWS_PATH)
    rows = database.execute("SELECT sentence_id, decision, note, reviewed_at FROM reviews ORDER BY rowid").fetchall()
    database.close()
    latest = {row[0]: dict(zip(("id", "decision", "note", "reviewed_at"), row)) for row in rows}
    return sorted(latest.values(), key=lambda review: review["reviewed_at"], reverse=True)

@app.get("/summary")
def read_summary():
    return case_summary.invoke({})

@app.post("/ask")
def ask(body: Question):
    config = traced({"configurable": {"thread_id": body.thread_id}})
    try:
        result = get_agent().invoke({"messages": [{"role": "user", "content": body.question}]}, config=config)
    finally:
        flush_traces()
    return reply(result, body.thread_id)

@app.post("/resume")
def resume(body: Decision):
    agent = get_agent()
    config = traced({"configurable": {"thread_id": body.thread_id}})
    state = agent.get_state(config)
    if not state.next:
        raise HTTPException(status_code=409, detail="No paused action for this thread.")
    decision = {"type": body.decision}
    if body.decision == "reject" and body.message:
        decision["message"] = body.message
    # The agent can pause on several saves at once and needs one decision for each
    pending = sum(len(interrupt.value["action_requests"]) for interrupt in state.interrupts)
    try:
        result = agent.invoke(Command(resume={"decisions": [decision] * pending}), config=config)
    finally:
        flush_traces()
    return reply(result, body.thread_id)