"""Ask the real agent each demo question several times and save every answer.

Run from the project root: python evals/demo_reliability_check.py
It calls a paid model. Review decisions go to a temporary database, not to outputs/reviews.db.
"""
import os
import re
import sqlite3
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from uuid import uuid4

TEMP_REVIEWS = Path(tempfile.mkdtemp()) / "reviews.db"
os.environ["REVIEWS_PATH"] = str(TEMP_REVIEWS)  # set before the project is imported

from fastapi.testclient import TestClient

from triage.agent import tools
from triage.agent.agents.analyst import agent
from triage.api import app
from triage.core.config import MODEL, ROOT

RUNS = 3
REPORT = ROOT / "evals" / "reports" / "demo_reliability_report.md"
INPUT_PRICE_PER_M, OUTPUT_PRICE_PER_M = 0.10, 0.50  # assumed prices in dollars per million tokens

cases = tools.eval_results
events = cases[cases["is_adverse_event"]]
serious = set(events.index[events["seriousness"] == "serious"])
unclear = set(events.index[events["seriousness"] == "unknown"])
liver = {i for i in serious | unclear if "liver" in events.loc[i, "organ_systems"]}
methotrexate = set(events.index[events["drug_names"].str.join(" ").str.lower().str.contains("methotrexate")])

# (label, question, expected tool, check on the cited case ids and the answer; None = judge by eye)
QUESTIONS = [
    ("Priority lookup", "Show liver side effects awaiting review.", "list_priority_cases",
     lambda ids, text: ids == liver),
    ("Counts", "How many serious cases are there, and how many still need review?", "case_summary",
     lambda ids, text: str(len(serious)) in text),
    ("Drug search", "What have we seen with methotrexate?", "search_drug_effects",
     lambda ids, text: bool(ids) and ids <= methotrexate),
    ("Source of one case", "Show me the source for case 3458.", "get_sentence",
     lambda ids, text: ids == {3458}),
    ("Nothing to find", "Any reports of hair loss with aspirin?", "search_drug_effects",
     lambda ids, text: not ids),
    ("Unknown id", "Give me the details of case 123.", "get_sentence",
     lambda ids, text: ids <= {123}),
    ("Unreviewed serious cases", "Which serious cases still need review?", None,
     lambda ids, text: ids <= serious | unclear and str(len(serious)) in text),
    ("New data (no tool for it)", "What new sentences were ingested most recently, and are any serious?", None, None),
    ("Ambiguous question", "Is methotrexate dangerous?", "search_drug_effects", None),
    ("Cases needing review", "Which cases need review?", "list_priority_cases",
     lambda ids, text: bool(ids & serious) and bool(ids & unclear) and ids <= serious | unclear
     and str(len(serious)) in text and str(len(unclear)) in text),
    ("List serious cases", "List the serious cases.", "list_priority_cases",
     lambda ids, text: bool(ids & serious) and bool(ids & unclear) and ids <= serious | unclear
     and str(len(serious)) in text and str(len(unclear)) in text),
    ("Review decision", "Record case 3458 as confirmed_serious.", "record_review_decision", None),
]


def cited_ids(text):
    """Return the case ids written in an answer."""
    return {int(n) for n in re.findall(r"\b\d{3,6}\b", text) if int(n) in cases.index or n == "123"}


def shown_ids(run):
    """Return the case ids the user sees: the table's and any written in the answer."""
    return set(run["case_ids"]) | cited_ids(run["answer"])


def has_list(text):
    """Say whether an answer repeats the table as a list or a table of its own."""
    return len(re.findall(r"^\s*(?:[-*•|]|\d+\.)\s", text, re.M)) > 1


def run_once(question):
    """Ask through the same API route the page uses, approving a save if the agent asks."""
    client, thread_id = TestClient(app), uuid4().hex
    run = {"paused": False, "tools": [], "answer": "", "case_ids": [], "error": "", "calls": 0, "input": 0, "output": 0}
    try:
        body = client.post("/ask", json={"question": question, "thread_id": thread_id}).raise_for_status().json()
        if body["status"] == "needs_approval":
            run["paused"] = True
            run["saved_before_approval"] = bool(tools.load_decisions())
            body = client.post("/resume", json={"thread_id": thread_id, "decision": "approve"}).raise_for_status().json()
            run["saved_after_approval"] = tools.load_decisions()
        run["tools"], run["answer"] = body.get("tools", []), body.get("answer", "")
        run["case_ids"] = body.get("case_ids", [])
    except Exception as error:
        run["error"] = f"{type(error).__name__}: {str(error)[:200]}"
    for message in agent.get_state({"configurable": {"thread_id": thread_id}}).values.get("messages", []):
        usage = getattr(message, "usage_metadata", None)
        if message.type == "ai":
            run["calls"] += 1
        if usage:
            run["input"] += usage["input_tokens"]
            run["output"] += usage["output_tokens"]
    return run


def tool_text(run):
    return "; ".join(f"{t['name']}({', '.join(f'{k}={v!r}' for k, v in t['args'].items())})" for t in run["tools"]) or "none"


def passed(number, run):
    """Return 'pass', 'FAIL' or 'by eye' for one run."""
    _, _, expected_tool, check = QUESTIONS[number]
    if run["error"] or has_list(run["answer"]) or "unknown" in run["answer"].lower():
        return "FAIL"
    if len(run["tools"]) > 2:  # no question here needs more lookups than this
        return "FAIL"
    if expected_tool == "list_priority_cases" and len(run["tools"]) != 1:
        return "FAIL"
    if expected_tool and expected_tool not in [t["name"] for t in run["tools"]]:
        return "FAIL"
    if expected_tool == "record_review_decision":
        ok = run["paused"] and not run["saved_before_approval"] and run["saved_after_approval"] == {3458: "confirmed_serious"}
        return "pass" if ok else "FAIL"
    if check is None:
        return "by eye"
    return "pass" if check(shown_ids(run), run["answer"]) else "FAIL"


def differences(runs):
    """Say what changed between runs of one question. Wording alone does not count."""
    found = []
    if len({tool_text(r) for r in runs}) > 1:
        found.append("tool calls")
    if len({frozenset(shown_ids(r)) for r in runs}) > 1:
        found.append("cases shown")
    if len({r["paused"] for r in runs}) > 1:
        found.append("approval pause")
    if any(r["error"] for r in runs):
        found.append("error")
    return found


def clear_reviews():
    """Empty the temporary database. Windows cannot delete the file while the tools still hold it open."""
    if TEMP_REVIEWS.exists():
        database = sqlite3.connect(TEMP_REVIEWS)
        with database:
            database.execute("DELETE FROM reviews")
        database.close()


def main():
    if tools.REVIEWS_PATH != TEMP_REVIEWS:
        sys.exit("Stopped: review decisions would be saved to the real database. Run this script on its own.")
    results = [None] * len(QUESTIONS)
    read_only = [n for n, q in enumerate(QUESTIONS) if q[2] != "record_review_decision"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {n: [pool.submit(run_once, QUESTIONS[n][1]) for _ in range(RUNS)] for n in read_only}
        for n, futures in jobs.items():
            results[n] = [f.result() for f in futures]
    # Saves run last and one at a time, each starting with no reviews, so they cannot affect other answers
    for n in [n for n in range(len(QUESTIONS)) if n not in read_only]:
        results[n] = []
        for _ in range(RUNS):
            clear_reviews()
            results[n].append(run_once(QUESTIONS[n][1]))

    every = [r for runs in results for r in runs]
    calls, tokens_in, tokens_out = (sum(r[key] for r in every) for key in ("calls", "input", "output"))
    cost = (tokens_in * INPUT_PRICE_PER_M + tokens_out * OUTPUT_PRICE_PER_M) / 1_000_000

    summary = ["| # | Question | Checks passed | Differences between runs |", "|---|---|---|---|"]
    for n, runs in enumerate(results):
        marks = [passed(n, r) for r in runs]
        score = "by eye" if set(marks) == {"by eye"} else f"{marks.count('pass')} of {RUNS}"
        summary.append(f"| {n + 1} | {QUESTIONS[n][0]} | {score} | {', '.join(differences(runs)) or 'none'} |")

    report = [
        "# Demo reliability check",
        f"Run on {date.today()} with model `{MODEL}`: {len(QUESTIONS)} questions, {RUNS} runs each. "
        f"{calls} model calls, {tokens_in} input and {tokens_out} output tokens, about ${cost:.4f} at assumed prices.",
        "Checks compare tool use, the case ids shown, counts and the approval pause with the saved results, "
        "and fail a run with more than 2 tool calls, or an answer that repeats the table as a list or uses the internal word unknown. "
        "They do not check every claim or quote in an answer. Differences in wording are ignored.",
        "## Summary", "\n".join(summary),
    ]
    for n, runs in enumerate(results):
        report.append(f"## {n + 1}. {QUESTIONS[n][0]}\n\n**Question:** {QUESTIONS[n][1]}")
        for i, run in enumerate(runs, 1):
            approval = f"\n**Approval:** paused, saved before approval: {run.get('saved_before_approval')}, saved after: {run.get('saved_after_approval')}" if run["paused"] else ""
            answer = run["error"] or run["answer"]
            quoted = "\n".join(f"> {line}" for line in answer.splitlines())
            report.append(f"### Run {i}: {passed(n, run)}\n**Tools:** `{tool_text(run)}`\n**Cases in table:** {run['case_ids']}{approval}\n\n{quoted}")
    REPORT.write_text("\n\n".join(report) + "\n", encoding="utf-8")

    print("\n".join(summary))
    print(f"model calls {calls} | tokens {tokens_in} in, {tokens_out} out | about ${cost:.4f} | errors {sum(bool(r['error']) for r in every)}")
    print("report:", REPORT)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
