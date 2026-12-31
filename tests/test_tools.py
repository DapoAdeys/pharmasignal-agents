import pytest
import runpy
import triage.agent.tools as tools

def test_search_finds_case_ignoring_capitals():
    cases = tools.search_drug_effects.invoke({"drug_name": "Methotrexate", "effect": "anaphyla"})
    assert [case["id"] for case in cases] == [3458]

def test_serious_cases_count():
    result = tools.list_priority_cases.invoke({"seriousness": "serious", "limit": 1000})
    assert len(result) == tools.MAX_CASES + 1 and "of 31 cases" in result[-1]["note"]

def test_review_refuses_unknown_id(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "REVIEWS_PATH", tmp_path / "reviews.db")
    answer = tools.record_review_decision.invoke({"sentence_id": -1, "decision": "not_serious"})
    assert "No case found" in answer
    assert not tools.REVIEWS_PATH.exists()

def test_get_sentence_returns_text():
    assert "methotrexate" in tools.get_sentence.invoke({"sentence_id": 3458})["text"]

def test_search_without_filters_is_refused():
    assert "Give a drug name" in tools.search_drug_effects.invoke({})

def test_review_is_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "REVIEWS_PATH", tmp_path / "reviews.db")
    tools.record_review_decision.invoke({"sentence_id": 3458, "decision": "confirmed_serious"})
    rows = tools.sqlite3.connect(tools.REVIEWS_PATH).execute("SELECT sentence_id FROM reviews").fetchall()
    assert rows == [(3458,)]    

def test_review_is_saved_when_the_folder_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "REVIEWS_PATH", tmp_path / "outputs" / "reviews.db")
    tools.record_review_decision.invoke({"sentence_id": 3458, "decision": "confirmed_serious"})
    assert tools.load_decisions() == {3458: "confirmed_serious"}

def test_case_summary_counts_add_up():
    summary = tools.case_summary.invoke({})
    levels = summary["by_seriousness"].values()
    assert summary["adverse_events"] == sum(level["cases"] for level in levels)
    assert all(level["no_review_decision"] <= level["cases"] for level in levels)    

def test_second_rating_applies():
    assert tools.eval_results.loc[3426, "seriousness"] == "serious"
    assert tools.eval_results.loc[11406, "caveat"] != ""

def test_results_without_adverse_events_load(tmp_path, monkeypatch):
    results_path = tmp_path / "results.csv"
    results_path.write_text(
        "id,text,is_adverse_event,drug_names,harmful_effects,seriousness,evidence_quote,organ_systems,judge_seriousness,judge_reason,seriousness_agrees\n"
        "1,Nothing happened.,False,[],[],not_applicable,Nothing,[],,,\n")
    monkeypatch.setattr("triage.core.config.RESULTS_PATH", results_path)
    monkeypatch.setattr("triage.core.config.REVIEWS_PATH", tmp_path / "reviews.db")
    fresh = runpy.run_path(tools.__file__)  # a separate copy, so the shared tools module keeps its data
    assert fresh["case_summary"].invoke({})["adverse_events"] == 0
    assert fresh["get_sentence"].invoke({"sentence_id": 1})["seriousness"] == "not_applicable"
    assert fresh["list_priority_cases"].invoke({"seriousness": "serious"}) == "No matching case found in this data."
    assert fresh["search_drug_effects"].invoke({"drug_name": "x"}) == "No matching case found in this data."


@pytest.mark.parametrize("organ", [None, "liver"])
def test_needs_review_returns_both_levels_with_their_counts(monkeypatch, tmp_path, organ):
    monkeypatch.setattr(tools, "REVIEWS_PATH", tmp_path / "reviews.db")
    events = tools.eval_results[tools.eval_results["is_adverse_event"]]
    if organ:
        events = events[events["organ_systems"].apply(lambda organs: organ in organs)]
    counts = events["seriousness"].value_counts()
    *records, note = tools.list_priority_cases.invoke({"seriousness": "needs_review", "organ_system": organ})
    levels = [record["seriousness"] for record in records]
    assert levels == ["serious"] * min(counts["serious"], 10) + ["unknown"] * min(counts["unknown"], 10)
    assert note["note"] == (f"{counts['serious'] + counts['unknown']} cases still need review: "
                            f"{counts['serious']} serious or probably serious, and {counts['unknown']} with insufficient information.")


def test_needs_review_stops_counting_a_decided_case(monkeypatch, tmp_path):
    monkeypatch.setattr(tools, "REVIEWS_PATH", tmp_path / "reviews.db")
    args = {"seriousness": "needs_review", "organ_system": "liver"}
    before = tools.list_priority_cases.invoke(args)
    tools.record_review_decision.invoke({"sentence_id": before[0]["id"], "decision": "confirmed_serious"})
    after = tools.list_priority_cases.invoke(args)
    assert int(after[-1]["note"].split()[0]) == int(before[-1]["note"].split()[0]) - 1
