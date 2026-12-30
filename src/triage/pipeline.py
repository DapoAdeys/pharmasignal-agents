import pandas as pd

from triage.agent.chains.judge import add_judgements
from triage.core.config import output_path
from triage.core.ingest import ingest

# New cases stay apart from the evaluation files, so published counts never change
READ_PATH = output_path("pipeline", "new_cases_read.csv")
JUDGED_PATH = output_path("pipeline", "new_cases_judged.csv")


def run_pipeline(texts):
    """Drop blank texts, ingest the rest, judge the rows not judged yet, save them, and return how many were saved."""
    texts = [text for text in texts if isinstance(text, str) and text.strip()]
    ingest(texts, READ_PATH)
    if not READ_PATH.exists():
        return 0
    rows = pd.read_csv(READ_PATH)
    if JUDGED_PATH.exists():
        # Compared with the saved file, so rows left unjudged by a failed run are picked up next time
        rows = rows[~rows["id"].isin(pd.read_csv(JUDGED_PATH)["id"])]
    if rows.empty:
        return 0
    add_judgements(rows).to_csv(JUDGED_PATH, mode="a", header=not JUDGED_PATH.exists(), index=False)
    return len(rows)
