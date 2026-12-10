import os
from dotenv import find_dotenv, load_dotenv
from pathlib import Path

load_dotenv(find_dotenv())
MODEL = os.getenv("MODEL", "gpt-6-luna")
ROOT = Path(__file__).resolve().parents[2]
RESULTS_PATH = Path(os.getenv("RESULTS_PATH", ROOT / "outputs" / "eval_results_100.csv"))
REVIEWS_PATH = Path(os.getenv("REVIEWS_PATH", RESULTS_PATH.with_name("reviews.db")))

INPUT_PRICE_PER_M = float(os.getenv("INPUT_PRICE_PER_M", "0.10"))
OUTPUT_PRICE_PER_M = float(os.getenv("OUTPUT_PRICE_PER_M", "0.50"))