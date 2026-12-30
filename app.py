"""Streamlit demo page. It talks to the FastAPI service in src/triage/api.py."""
import os
import re
from uuid import uuid4

import httpx2
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
EXAMPLES = [
    "What have we seen with methotrexate?",
    "Which serious cases still need review?",
    "Record case 3458 as confirmed_serious.",
]


def call_api(method, path, **kwargs):
    """Return (data, None) on success, or (None, message) to show the user."""
    try:
        response = httpx2.request(method, API_URL + path, timeout=120, **kwargs)
    except httpx2.HTTPError:
        return None, f"Could not get a reply from the API at {API_URL}. Is it running?"
    if response.status_code == 404:
        return None, "No case found with that id."
    if response.is_error:
        return None, f"The API returned an error ({response.status_code}). See the API terminal for details."
    return response.json(), None


def add_reply(data, error):
    """Store the agent's reply, or the approval it is waiting for."""
    if error:
        st.session_state.messages.append(("assistant", error, []))
        return
    if data["status"] == "needs_approval":
        st.session_state.pending = data["pending"]["action_requests"]
    else:
        st.session_state.pending = None
        st.session_state.messages.append(("assistant", data["answer"], data["tools"]))


def show_cases(text):
    """Show a short table of the cases an answer mentions, so they can be compared at a glance."""
    ids = list(dict.fromkeys(re.findall(r"\b[Cc]ases? (?:id )?(\d+)", text)))[:10]
    rows = []
    for case_id in ids:
        case, error = call_api("GET", f"/cases/{case_id}")
        if not error:
            cells = [case_id, ", ".join(case["drug_names"]), ", ".join(case["harmful_effects"]),
                     case["seriousness"], case["review_decision"] or "not reviewed"]
            rows.append("| " + " | ".join(str(cell).replace("|", "/") for cell in cells) + " |")
    if rows:
        st.markdown("\n".join(["| Case | Drugs | Harmful effects | Seriousness | Review |", "|---|---|---|---|---|", *rows]))


def show_message(role, text, tools):
    with st.chat_message(role):
        if tools:
            calls = [f"`{tool['name']}({', '.join(f'{key}={value!r}' for key, value in tool['args'].items())})`" for tool in tools]
            st.caption("Tools used: " + " ".join(calls))
        st.markdown(text)
        if role == "assistant":
            show_cases(text)


def new_conversation():
    st.session_state.thread_id = uuid4().hex  # the API keeps the conversation under this id
    st.session_state.messages = []
    st.session_state.pending = None


st.set_page_config(page_title="PharmaSignal", page_icon="💊", layout="centered")
if "thread_id" not in st.session_state:
    new_conversation()

st.title("PharmaSignal")
st.caption("Drug safety review assistant. It supports a human reviewer and does not diagnose. "
           "Answers come from saved results for a sample of medical case report sentences.")

summary, error = call_api("GET", "/summary")
if error:
    st.error(error)
    st.stop()

serious = summary["by_seriousness"]["serious"]
columns = st.columns(4)
columns[0].metric("Evaluated sentences", summary["sentences_processed"])
columns[1].metric("Adverse events", summary["adverse_events"])
columns[2].metric("Serious", serious["cases"])
columns[3].metric("Serious, not reviewed", serious["no_review_decision"])

with st.sidebar:
    st.header("Case lookup")
    case_id = st.number_input("Case id", min_value=0, value=3458, step=1)
    case, error = call_api("GET", f"/cases/{case_id}")
    if error:
        st.warning(error)
    else:
        st.write(case["text"])
        st.markdown(f"**Seriousness:** {case['seriousness']}")
        if case["caveat"]:
            st.info(case["caveat"])
        st.markdown(f"**Drugs:** {', '.join(case['drug_names']) or 'none'}")
        st.markdown(f"**Harmful effects:** {', '.join(case['harmful_effects']) or 'none'}")
        st.markdown(f"**Evidence:** {case['evidence_quote']}")
        st.markdown(f"**Review decision:** {case['review_decision'] or 'not reviewed'}")
    st.divider()
    st.button("New conversation", on_click=new_conversation)

st.subheader("Ask the agent")
question = None
if not st.session_state.messages:
    for column, example in zip(st.columns(len(EXAMPLES)), EXAMPLES):
        if column.button(example):
            question = example
# No new question while a save is waiting for approval
question = st.chat_input("Ask about the processed cases", max_chars=500, disabled=bool(st.session_state.pending)) or question

for message in st.session_state.messages:
    show_message(*message)

if question:
    st.session_state.messages.append(("user", question, []))
    show_message("user", question, [])
    with st.spinner("The agent is working..."):
        add_reply(*call_api("POST", "/ask", json={"question": question, "thread_id": st.session_state.thread_id}))
    st.rerun()

if st.session_state.pending:
    count = len(st.session_state.pending)
    st.warning(f"The agent wants to save {count} review decision(s). Nothing is saved until you approve.")
    for request in st.session_state.pending:
        st.json(request["args"])
    approve, reject = st.columns(2)
    decision = "approve" if approve.button("Approve" if count == 1 else f"Approve all {count}", type="primary") else "reject" if reject.button("Reject" if count == 1 else f"Reject all {count}") else None
    if decision:
        with st.spinner("Sending your decision..."):
            data, error = call_api("POST", "/resume", json={"thread_id": st.session_state.thread_id, "decision": decision})
        if error:
            st.error(error)  # the approval stays pending, so it can be retried
        else:
            add_reply(data, None)
            st.rerun()
