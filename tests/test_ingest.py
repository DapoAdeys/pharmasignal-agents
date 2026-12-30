import pandas as pd

from triage.core import ingest as ingest_module


class FakeAnswer:
    def model_dump(self):
        return {"is_adverse_event": False}


class FakeReader:
    """Stands in for the reader chain, so no model is called."""
    def __init__(self):
        self.sentences = []

    def batch(self, inputs, **kwargs):
        self.sentences += [item["sentence"] for item in inputs]
        return [FakeAnswer() for _ in inputs]


def test_ingest_skips_texts_differing_only_by_outer_whitespace(tmp_path, monkeypatch):
    reader = FakeReader()
    monkeypatch.setattr(ingest_module, "reader_chain", reader)
    results_path = tmp_path / "results.csv"

    added = ingest_module.ingest(["Same text.", "  Same text. ", "Same text.\n", "Other text."], results_path)

    assert added == 2
    assert reader.sentences == ["Same text.", "Other text."]
    assert pd.read_csv(results_path)["id"].is_unique
    assert ingest_module.ingest([" Other text. "], results_path) == 0
