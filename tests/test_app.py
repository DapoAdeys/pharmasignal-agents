from pathlib import Path

import httpx2
import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
SUMMARY = {"sentences_processed": 3, "adverse_events": 2,
           "by_seriousness": {"serious": {"cases": 1, "no_review_decision": 1}}}
CASE = {"text": "Made-up sentence.", "seriousness": "serious", "drug_names": ["drug"],
        "harmful_effects": ["effect"], "evidence_quote": "quote", "review_decision": None,
        "caveat": "The two ratings differ: serious vs unknown. Made-up reason."}
NOTE = "Other rating: outcome not stated. Made-up reason."
PENDING = {"status": "needs_approval", "pending": {"action_requests": [
    {"name": "record_review_decision", "args": {"sentence_id": 1, "decision": "confirmed_serious"}}]}}


@pytest.fixture
def api(monkeypatch):
    """Replace the HTTP calls with fixed replies and log what the page sends."""
    sent = []
    replies = {"/summary": SUMMARY, "/ask": {"status": "answered", "answer": "fake answer", "case_ids": [1],
                        "tools": [{"name": "case_summary", "args": {}}]},
               "/resume": {"status": "answered", "answer": "saved", "tools": [], "case_ids": []}}

    def fake_request(method, url, timeout, json=None):
        path = "/" + url.split("/", 3)[3]
        sent.append((path, json))
        return httpx2.Response(200, json=replies.get(path, CASE))

    monkeypatch.setattr(httpx2, "request", fake_request)
    return sent, replies


def button(page, label):
    return next(b for b in page.button if b.label == label)


def test_question_shows_the_answer(api):
    page = AppTest.from_file(APP).run()
    page.chat_input[0].set_value("How many?").run()
    assert not page.exception
    assert page.chat_message[-1].markdown[0].value == "fake answer"
    heading, table = [m.value for m in page.chat_message[-1].markdown[1:3]]
    assert heading == "**Serious** (1 shown)"
    assert f"| 1 | drug | effect | quote | {NOTE} |" in table
    assert "Review" not in table and "Seriousness" not in table
    assert page.metric[0].label == "Evaluated sentences"
    assert "case_summary()" in page.chat_message[-1].caption[0].value
    assert page.sidebar.info[0].value == NOTE


def test_levels_get_separate_tables_and_review_appears_once_decided(api):
    _, replies = api
    replies["/ask"] = {"status": "answered", "answer": "two levels", "tools": [], "case_ids": [1, 2]}
    replies["/cases/2"] = {**CASE, "seriousness": "unknown", "review_decision": "not_serious", "caveat": ""}
    page = AppTest.from_file(APP).run()
    page.chat_input[0].set_value("Which need review?").run()
    shown = [m.value for m in page.chat_message[-1].markdown[1:]]
    assert [shown[0], shown[2]] == ["**Serious** (1 shown)", "**Outcome not stated** (1 shown)"]
    assert "| Review |" not in shown[1] and "| Review |" in shown[3]
    assert "| 2 | drug | effect | not_serious | quote | — |" in shown[3]


@pytest.mark.parametrize("label, decision", [("Approve", "approve"), ("Reject", "reject")])
def test_save_waits_for_a_human_decision(api, label, decision):
    sent, replies = api
    replies["/ask"] = PENDING
    page = AppTest.from_file(APP).run()
    page.chat_input[0].set_value("Record case 1.").run()
    assert page.chat_input[0].disabled
    assert "/resume" not in [path for path, _ in sent]
    button(page, label).click().run()
    resumed = [body for path, body in sent if path == "/resume"]
    assert [body["decision"] for body in resumed] == [decision]
    assert not page.chat_input[0].disabled


def test_api_not_running_is_explained(monkeypatch):
    def refuse(*args, **kwargs):
        raise httpx2.ConnectError("refused")

    monkeypatch.setattr(httpx2, "request", refuse)
    page = AppTest.from_file(APP).run()
    assert not page.exception
    assert "Is it running?" in page.error[0].value
