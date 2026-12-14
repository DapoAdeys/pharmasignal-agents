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

class FakeAgent:
    def __init__(self, interrupt=False, paused=False):
        self.interrupt, self.paused = interrupt, paused

    def invoke(self, payload, config):
        if self.interrupt:
            return {"__interrupt__": [FakeInterrupt()]}
        return {"messages": [FakeMessage()]}

    def get_state(self, config):
        return FakeState(("tools",) if self.paused else ())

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

def test_resume_rejects_bad_decision():
    assert client.post("/resume", json={"thread_id": "t1", "decision": "maybe"}).status_code == 422