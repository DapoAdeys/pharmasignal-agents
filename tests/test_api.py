from fastapi.testclient import TestClient
from triage import api

client = TestClient(api.app)

class FakeMessage:
    text = "fake answer"

class FakeInterrupt:
    value = {"action_requests": [{"name": "record_review_decision", "args": {"sentence_id": 1}}]}

class FakeState:
    def __init__(self, next):
        self.next = next
        self.interrupts = [FakeInterrupt() for _ in next]

class FakeAgent:
    def __init__(self, interrupt=False, paused=False):
        self.interrupt, self.paused = interrupt, paused

    def invoke(self, payload, config):
        if self.interrupt:
            return {"__interrupt__": [FakeInterrupt()]}
        return {"messages": [FakeMessage()]}

    def get_state(self, config):
        return FakeState(("tools",) if self.paused else ())

def use_agent(monkeypatch, **kwargs):
    monkeypatch.setattr(api, "get_agent", lambda: FakeAgent(**kwargs))

def test_read_case_found():
    assert client.get("/cases/10609").status_code == 200

def test_read_case_not_found():
    assert client.get("/cases/123").status_code == 404

def test_read_case_rejects_text():
    assert client.get("/cases/abc").status_code == 422

def test_summary():
    assert "by_seriousness" in client.get("/summary").json()

def test_list_cases():
    assert client.get("/cases?seriousness=serious").status_code == 200

def test_list_cases_rejects_bad_seriousness():
    assert client.get("/cases?seriousness=bad").status_code == 422

def test_search_needs_a_term():
    assert client.get("/search").status_code == 422

def test_search_unknown_drug():
    assert client.get("/search?drug_name=zzzz").status_code == 200

def test_ask_returns_answer(monkeypatch):
    use_agent(monkeypatch)
    body = client.post("/ask", json={"question": "How many cases?"}).json()
    assert body["status"] == "answered" and body["answer"] == "fake answer"

def test_ask_rejects_empty_question():
    assert client.post("/ask", json={"question": ""}).status_code == 422

def test_ask_reports_pending_approval(monkeypatch):
    use_agent(monkeypatch, interrupt=True)
    body = client.post("/ask", json={"question": "Record a decision"}).json()
    assert body["status"] == "needs_approval" and body["pending"]["action_requests"]

def test_resume_needs_a_paused_thread(monkeypatch):
    use_agent(monkeypatch)
    assert client.post("/resume", json={"thread_id": "t1", "decision": "approve"}).status_code == 409

def test_resume_approve(monkeypatch):
    use_agent(monkeypatch, paused=True)
    body = client.post("/resume", json={"thread_id": "t1", "decision": "approve"}).json()
    assert body["status"] == "answered"

def test_resume_sends_one_decision_per_pending_save(monkeypatch):
    sent = []

    class TwoSaves(FakeAgent):
        def invoke(self, payload, config):
            sent.append(payload.resume["decisions"])
            return super().invoke(payload, config)

        def get_state(self, config):
            state = FakeState(("tools",))
            state.interrupts = [type("Pending", (), {"value": {"action_requests": [{}, {}]}})()]
            return state

    monkeypatch.setattr(api, "get_agent", lambda: TwoSaves())
    assert client.post("/resume", json={"thread_id": "t1", "decision": "approve"}).status_code == 200
    assert sent == [[{"type": "approve"}, {"type": "approve"}]]

def test_tools_used_lists_only_calls_since_the_latest_question():
    def message(kind, *names):
        return type("Message", (), {"type": kind, "tool_calls": [{"name": n, "args": {}} for n in names]})()

    history = [message("human"), message("ai", "old_tool"), message("human"), message("ai", "first"), message("tool"), message("ai", "second")]
    assert [call["name"] for call in api.tools_used(history)] == ["first", "second"]

def test_case_ids_come_from_the_latest_tool_results():
    def message(kind, content="", name=None):
        return type("Message", (), {"type": kind, "content": content, "name": name})()

    history = [message("human"), message("tool", '[{"id": 9}]', "list_priority_cases"), message("human"),
               message("tool", '[{"id": 1}, {"id": 2}, {"note": "more"}]', "list_priority_cases"),
               message("tool", '{"id": 1}', "get_sentence"), message("tool", '{"id": 3, "error": "none"}', "get_sentence"),
               message("tool", "No matching case found in this data.", "search_drug_effects")]
    assert api.case_ids(history) == [1, 2]

def test_read_case_shows_when_ratings_differ():
    assert client.get("/cases/11406").json()["caveat"].startswith("The two ratings differ")

def test_reviews_lists_the_latest_decision_per_case(monkeypatch, tmp_path):
    monkeypatch.setattr(api.tools, "REVIEWS_PATH", tmp_path / "reviews.db")
    assert client.get("/reviews").json() == []
    for decision in ("needs_more_information", "confirmed_serious"):
        api.tools.record_review_decision.invoke({"sentence_id": 10609, "decision": decision})
    assert [(r["id"], r["decision"]) for r in client.get("/reviews").json()] == [(10609, "confirmed_serious")]

def test_resume_rejects_bad_decision():
    assert client.post("/resume", json={"thread_id": "t1", "decision": "maybe"}).status_code == 422