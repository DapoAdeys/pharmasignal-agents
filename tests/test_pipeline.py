import pandas as pd
import pytest

from triage import pipeline
from triage.agent.chains import judge
from triage.agent.chains.reader import AdverseEventAssessment
from triage.core import ingest as ingest_module
from triage.core.config import RESULTS_PATH, ROOT, output_path


@pytest.fixture
def run(tmp_path, monkeypatch):
    """Point the pipeline at a temporary folder and replace both models with fakes that log each step."""
    steps = []
    read_path, judged_path = tmp_path / "new" / "read.csv", tmp_path / "new" / "judged.csv"
    monkeypatch.setattr(pipeline, "READ_PATH", read_path)
    monkeypatch.setattr(pipeline, "JUDGED_PATH", judged_path)

    class FakeReader:
        def batch(self, inputs, **kwargs):
            steps.append(("read", [item["sentence"] for item in inputs], judged_path.exists()))
            return [AdverseEventAssessment(is_adverse_event="harm" in item["sentence"], drug_names=[], harmful_effects=[],
                                           seriousness="unknown", evidence_quote="", organ_systems=[]) for item in inputs]

    class FakeJudge:
        fail = False

        def batch(self, inputs, **kwargs):
            steps.append(("judge", [item["sentence"] for item in inputs], judged_path.exists()))
            if self.fail:
                raise RuntimeError("judge is down")
            return [judge.Judgement(seriousness="serious", reason="fake") for _ in inputs]

    fake_judge = FakeJudge()
    monkeypatch.setattr(ingest_module, "reader_chain", FakeReader())
    monkeypatch.setattr(judge, "judge_chain", fake_judge)
    return steps, judged_path, fake_judge


def test_order_is_drop_blanks_ingest_judge_save(run):
    steps, judged_path, _ = run
    saved = pipeline.run_pipeline(["", "  ", None, "harm one", " harm one ", "fine two"])
    assert steps == [("read", ["harm one", "fine two"], False), ("judge", ["harm one"], False)]
    assert saved == 2
    results = pd.read_csv(judged_path)
    assert list(results["text"]) == ["harm one", "fine two"]
    assert results["judge_seriousness"].notna().tolist() == [True, False]


def test_only_blanks_calls_no_model(run):
    steps, judged_path, _ = run
    assert pipeline.run_pipeline(["", " \n"]) == 0
    assert steps == [] and not judged_path.exists()


def test_second_run_judges_only_new_rows(run):
    steps, judged_path, _ = run
    pipeline.run_pipeline(["harm one"])
    steps.clear()
    assert pipeline.run_pipeline(["harm one", "harm two"]) == 1
    assert [sentences for _, sentences, _ in steps] == [["harm two"], ["harm two"]]
    assert pd.read_csv(judged_path)["id"].is_unique


def test_rows_left_by_a_failed_judge_are_judged_next_time(run):
    steps, judged_path, fake_judge = run
    fake_judge.fail = True
    with pytest.raises(RuntimeError):
        pipeline.run_pipeline(["harm one"])
    fake_judge.fail = False
    steps.clear()
    assert pipeline.run_pipeline(["harm one"]) == 1
    assert [name for name, _, _ in steps] == ["judge"]


def test_default_files_are_not_the_published_ones():
    for path in (pipeline.READ_PATH, pipeline.JUDGED_PATH):
        assert path != RESULTS_PATH
        assert not path.is_relative_to(ROOT / "evals")
        assert not path.is_relative_to(output_path("eval"))
