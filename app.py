"""Streamlit demo page. It talks to the FastAPI service in src/triage/api.py."""
import os
import re
from uuid import uuid4

import httpx2
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
EXAMPLES = [
    "What have we seen with methotrexate?",
    "Find serious cases related to the heart.",
    "Record case 3458 as confirmed_serious.",
]
# The words shown on the page. The saved data and the API keep the values on the left.
LABELS = {"serious": "Serious", "unknown": "Outcome not stated", "not_serious": "Not serious",
          "not_applicable": "No adverse event"}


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
        st.session_state.messages.append(("assistant", data["answer"], data["tools"], data["case_ids"]))


def label(seriousness):
    return LABELS.get(seriousness, seriousness)


def short_note(case):
    """Shorten the caveat to the other rating and the reason for it."""
    found = re.match(r"The two ratings differ: (\w+) vs (\w+)\.\s*", case["caveat"])
    if not found:
        return case["caveat"]
    other = next(rating for rating in found.groups() if rating != case["seriousness"])
    return f"Other rating: {label(other).lower()}. {case['caveat'][found.end():]}".strip()


def cell(value):
    return " ".join(str(value).split()).replace("|", "/") or "—"


def case_table(cases):
    """Draw one table. The Review column appears only once a case has a decision."""
    reviewed = any(case["review_decision"] for _, case in cases)
    headers = ["Case", "Drugs", "Harmful effects", *(["Review"] if reviewed else []), "Evidence quote", "Note"]
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for case_id, case in cases:
        review = [case["review_decision"] or "not reviewed"] if reviewed else []
        cells = [case_id, ", ".join(case["drug_names"]), ", ".join(case["harmful_effects"]),
                 *review, case["evidence_quote"], short_note(case)]
        lines.append("| " + " | ".join(cell(value) for value in cells) + " |")
    if not reviewed:
        st.caption("None reviewed yet.")
    st.markdown("\n".join(lines))


def show_cases(ids):
    """Show the cases the agent's tools found, one table for each seriousness level."""
    groups = {level: [] for level in LABELS}
    for case_id in ids[:10]:
        case, error = call_api("GET", f"/cases/{case_id}")
        if not error:
            groups.setdefault(case["seriousness"], []).append((case_id, case))
    for level, cases in groups.items():
        if cases:
            st.markdown(f"**{label(level)}** ({len(cases)} shown)")
            case_table(cases)
    if len(ids) > 10:
        st.caption(f"Showing 10 of {len(ids)} cases.")


def show_message(role, text, tools, case_ids=()):
    with st.chat_message(role):
        if tools:
            calls = [f"`{tool['name']}({', '.join(f'{key}={value!r}' for key, value in tool['args'].items())})`" for tool in tools]
            st.caption("Tools used: " + " ".join(calls))
        st.markdown(text)
        show_cases(case_ids)


def new_conversation():
    st.session_state.thread_id = uuid4().hex  # the API keeps the conversation under this id
    st.session_state.messages = []
    st.session_state.pending = None


st.set_page_config(page_title="PharmaSignal", page_icon="💊", layout="wide")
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
        st.markdown(f"**Seriousness:** {label(case['seriousness'])}")
        if case["caveat"]:
            st.info(short_note(case))
        st.markdown(f"**Drugs:** {', '.join(case['drug_names']) or 'none'}")
        st.markdown(f"**Harmful effects:** {', '.join(case['harmful_effects']) or 'none'}")
        st.markdown(f"**Evidence:** {case['evidence_quote']}")
        st.markdown(f"**Review decision:** {case['review_decision'] or 'not reviewed'}")
    st.divider()
    st.button("New conversation", on_click=new_conversation)

st.subheader("Ask the agent")
question = None
if not st.session_state.messages:
    for example in EXAMPLES:  # stacked, so each question shows in full
        if st.button(example):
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
