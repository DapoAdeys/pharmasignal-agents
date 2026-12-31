import ast
import pandas as pd
import sqlite3
from typing import Literal
from langchain.tools import tool
from triage.agent.chains.reader import OrganSystem
from triage.core.config import RESULTS_PATH, REVIEWS_PATH

MAX_CASES = 10

LIST_COLUMNS = ["drug_names", "harmful_effects", "organ_systems"]
CASE_COLUMNS = ["drug_names", "harmful_effects", "seriousness", "organ_systems", "evidence_quote"]

# Read the judge columns as text: with no adverse events they are empty and would load as numbers
JUDGE_TYPES = {"judge_seriousness": str, "judge_reason": str}
eval_results = pd.read_csv(RESULTS_PATH, index_col="id", converters={column: ast.literal_eval for column in LIST_COLUMNS}, dtype=JUDGE_TYPES)

def final_seriousness(reader, judge):
    if reader == "serious" or judge == "serious":
        return "serious"
    if reader == "unknown" or judge == "unknown":
        return "unknown"
    return reader
disagree = eval_results["seriousness_agrees"] == False
eval_results["caveat"] = ("The two ratings differ: " + eval_results["seriousness"] + " vs " + eval_results["judge_seriousness"] + ". " + eval_results["judge_reason"]).where(disagree, "")
eval_results["seriousness"] = [final_seriousness(r, j) for r, j in zip(eval_results["seriousness"], eval_results["judge_seriousness"])]
CASE_COLUMNS = [*CASE_COLUMNS, "caveat"]

@tool
def get_sentence(sentence_id: int) -> dict:
    """Return the full record of one case: the sentence, what the reader found
    (adverse event, drugs, effects, seriousness, evidence quote, organ systems)."""
    if sentence_id not in eval_results.index:
        return {"id": sentence_id, "error": "No sentence found."}
    case = eval_results.loc[sentence_id]
    return {
        "id": sentence_id,
        "text": case["text"],
        "is_adverse_event": bool(case["is_adverse_event"]),
        "drug_names": case["drug_names"],
        "harmful_effects": case["harmful_effects"],
        "seriousness": case["seriousness"],
        "evidence_quote": case["evidence_quote"],
        "organ_systems": case["organ_systems"],
        "review_decision": load_decisions().get(sentence_id),
    }

@tool
def search_drug_effects(drug_name: str = "", effect: str = "") -> list[dict] | str:
    """Find reported cases by drug name, harmful effect, or both.
    A case may include second_opinion, the reason a second check rated it differently."""
    if not (drug_name or effect):
        return "Give a drug name, an effect, or both."
    cases = eval_results[eval_results["is_adverse_event"]]
    drug_match = cases["drug_names"].str.join("; ").str.lower().str.contains(drug_name.lower(), regex=False)
    effect_match = cases["harmful_effects"].str.join("; ").str.lower().str.contains(effect.lower(), regex=False)
    matches = cases[drug_match & effect_match]
    return add_review_status(matches[CASE_COLUMNS].reset_index().to_dict("records")) or "No matching case found in this data."

@tool
def list_priority_cases(seriousness: Literal["serious", "not_serious", "unknown", "needs_review"] | None = None, organ_system: OrganSystem | None = None, limit: int = MAX_CASES) -> list[dict] | str:
    """List reported cases by seriousness, affected organ system, or both. Returns at most 10 cases, unreviewed first; when more cases match, a final note gives the total and the unreviewed count.
    Use needs_review to get the serious and the unknown cases together: up to 10 of each, with a final note giving the unreviewed counts.
    A case may include second_opinion, the reason a second check rated it differently."""
    limit = max(1, min(limit, MAX_CASES))
    if not (seriousness or organ_system):
        return "Give a seriousness level, an organ system, or both."
    cases = eval_results[eval_results["is_adverse_event"]]
    levels = ["serious", "unknown"] if seriousness == "needs_review" else [seriousness]
    if seriousness:
        cases = cases[cases["seriousness"].isin(levels)]
    if organ_system:
        cases = cases[cases["organ_systems"].apply(lambda organs: organ_system in organs)]
    records = add_review_status(cases[CASE_COLUMNS].reset_index().to_dict("records"))
    if not records:
        return "No matching case found in this data."
    if seriousness == "needs_review":
        return group_for_review(records, limit)
    if limit is None or limit >= len(records):
        return records
    unreviewed = sum(record["review_decision"] is None for record in records)
    note = {"note": f"Showing {limit} of {len(records)} cases; {unreviewed} of them have no review decision yet."}
    return records[:limit] + [note]

def group_for_review(records: list[dict], limit: int) -> list[dict]:
    """Return up to limit serious and limit unknown cases, then the sentence that counts the unreviewed ones."""
    groups = [[record for record in records if record["seriousness"] == level] for level in ("serious", "unknown")]
    serious, unclear = (sum(record["review_decision"] is None for record in group) for group in groups)
    note = {"note": f"{serious + unclear} cases still need review: {serious} serious or probably serious, "
                    f"and {unclear} with insufficient information."}
    return [record for group in groups for record in group[:limit]] + [note]

@tool
def record_review_decision(sentence_id: int, decision: Literal["confirmed_serious", "not_serious", "needs_more_information"], note: str = "") -> str:
    """Save a reviewer's decision on one case. Use only when the user asks to record it."""
    if sentence_id not in eval_results.index:
        return f"No case found with id: {sentence_id}."
    REVIEWS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(REVIEWS_PATH) as database:
        database.execute("CREATE TABLE IF NOT EXISTS reviews (sentence_id INTEGER, decision TEXT, note TEXT, reviewed_at TEXT DEFAULT CURRENT_TIMESTAMP)")
        database.execute("INSERT INTO reviews (sentence_id, decision, note) VALUES (?, ?, ?)", (sentence_id, decision, note))
    return f"Recorded review for case id: {sentence_id} | decision: {decision}"

def load_decisions() -> dict:
    """Return the latest review decision for each reviewed case id."""
    if not REVIEWS_PATH.exists():
        return {}
    with sqlite3.connect(REVIEWS_PATH) as database:
        rows = database.execute("SELECT sentence_id, decision FROM reviews ORDER BY rowid").fetchall()
    return dict(rows)

def add_review_status(records: list[dict]) -> list[dict]:
    """Add each case's latest review decision and list unreviewed cases first."""
    decisions = load_decisions()
    for record in records:
        record["review_decision"] = decisions.get(record["id"])  # None if no reviewer has decided this case yet
    return sorted(records, key=lambda record: record["review_decision"] is not None)

@tool
def case_summary() -> dict:
    """Counts for all reported cases: sentences processed, adverse events, and per seriousness level how many cases have no review decision yet. Use this for any 'how many' question."""
    cases = eval_results[eval_results["is_adverse_event"]]
    records = add_review_status(cases[CASE_COLUMNS].reset_index().to_dict("records"))
    by_level = {}
    for level in ("serious", "not_serious", "unknown"):
        group = [r for r in records if r["seriousness"] == level]
        by_level[level] = {"cases": len(group), "no_review_decision": sum(r["review_decision"] is None for r in group)}
    return {"sentences_processed": len(eval_results), "adverse_events": len(records), "by_seriousness": by_level}