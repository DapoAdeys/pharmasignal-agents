import ast
import pandas as pd
import sqlite3

from pathlib import Path
from typing import Literal
from langchain.tools import tool
from triage.chains.reader import OrganSystem

RESULTS_FILE = Path(__file__).resolve().parents[2] / "outputs" / "eval_results_100.csv"
REVIEWS_FILE = RESULTS_FILE.with_name("reviews.db")
LIST_COLUMNS = ["drug_names", "harmful_effects", "organ_systems"]
CASE_COLUMNS = ["drug_names", "harmful_effects", "seriousness", "organ_systems", "evidence_quote"]

eval_results = pd.read_csv(RESULTS_FILE, index_col="id", converters={column: ast.literal_eval for column in LIST_COLUMNS})

@tool
def get_sentence(sentence_id: int) -> dict:
    """Return the id and text of one medical case report sentence."""
    if sentence_id not in eval_results.index:
        return {"id": sentence_id, "error": "No sentence found."}
    return {"id": sentence_id, "text": eval_results.loc[sentence_id, "text"]}


@tool
def search_drug_effects(drug_name: str = "", effect: str = "") -> list[dict] | str:
    """Find reported cases by drug name, harmful effect, or both."""
    if not (drug_name or effect):
        return "Give a drug name, an effect, or both."
    cases = eval_results[eval_results["is_adverse_event"]]
    drug_match = cases["drug_names"].str.join("; ").str.lower().str.contains(drug_name.lower(), regex=False)
    effect_match = cases["harmful_effects"].str.join("; ").str.lower().str.contains(effect.lower(), regex=False)
    matches = cases[drug_match & effect_match]
    return matches[CASE_COLUMNS].reset_index().to_dict("records") or "No matching case found in this data."


@tool
def list_priority_cases(seriousness: Literal["serious", "not_serious", "unknown"] | None = None, organ_system: OrganSystem | None = None) -> list[dict] | str:
    """List reported cases by seriousness, affected organ system, or both."""
    if not (seriousness or organ_system):
        return "Give a seriousness level, an organ system, or both."
    cases = eval_results[eval_results["is_adverse_event"]]
    if seriousness:
        cases = cases[cases["seriousness"] == seriousness]
    if organ_system:
        cases = cases[cases["organ_systems"].apply(lambda organs: organ_system in organs)]
    return cases[CASE_COLUMNS].reset_index().to_dict("records") or "No matching case found in this data."

@tool
def record_review_decision(sentence_id: int, decision: Literal["confirmed_serious", "not_serious", "needs_more_information"], note: str = "") -> str:
    """Save a reviewer's decision on one case. Use only when the user asks to record it."""
    if sentence_id not in eval_results.index:
        return f"No case found with id: {sentence_id}."
    with sqlite3.connect(REVIEWS_FILE) as database:
        database.execute("CREATE TABLE IF NOT EXISTS reviews (sentence_id INTEGER, decision TEXT, note TEXT, reviewed_at TEXT DEFAULT CURRENT_TIMESTAMP)")
        database.execute("INSERT INTO reviews (sentence_id, decision, note) VALUES (?, ?, ?)", (sentence_id, decision, note))
    return f"Recorded review for case id: {sentence_id} | decision: {decision}"