import hashlib
from pathlib import Path
import pandas as pd

from triage.agent.chains.reader import reader_chain


def make_id(text):
    """Return a stable integer id made from the sentence text."""
    return int(hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:12], 16)

def ingest(texts, results_path):
    """Run the reader on texts not yet in the results file, append the new rows, and return how many were added."""
    results_path = Path(results_path)
    done_ids = set(pd.read_csv(results_path)["id"]) if results_path.exists() else set()
    unique_texts = {}
    for text in texts:
        unique_texts.setdefault(make_id(text), text)  # the id ignores outer whitespace; keep the first version
    new_texts = [text for text_id, text in unique_texts.items() if text_id not in done_ids]
    if not new_texts:
        return 0
    results_path.parent.mkdir(parents=True, exist_ok=True)  # before the paid calls, so their answers can be saved
    answers = reader_chain.batch([{"sentence": text} for text in new_texts], config={"max_concurrency": 2}, return_exceptions=True)
    rows = [{"id": make_id(text), "text": text, **answer.model_dump()} for text, answer in zip(new_texts, answers) if not isinstance(answer, Exception)]
    if rows:
        pd.DataFrame(rows).to_csv(results_path, mode="a", header=not results_path.exists(), index=False)
    return len(rows)