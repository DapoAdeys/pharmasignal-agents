from pathlib import Path
import pandas as pd

DATA_URL = "hf://datasets/ade-benchmark-corpus/ade_corpus_v2/Ade_corpus_v2_classification/train-00000-of-00001.parquet"
CACHE_FILE = Path(__file__).resolve().parents[2] / "data" / "raw" / "ade_corpus.parquet"

def load_clean_data():
    """Return the ADE sentences without repeated texts, downloading only once."""
    if not CACHE_FILE.exists():
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        pd.read_parquet(DATA_URL).to_parquet(CACHE_FILE)
    return pd.read_parquet(CACHE_FILE).drop_duplicates(subset="text")