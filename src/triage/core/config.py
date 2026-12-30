import os
from dotenv import find_dotenv, load_dotenv
from pathlib import Path

load_dotenv(find_dotenv())
MODEL = os.getenv("MODEL", "gpt-6-luna")
JUDGE_MODEL = os.getenv("JUDGE_MODEL", MODEL)
ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
OUTPUTS_DIR = Path(os.getenv("OUTPUTS_DIR", ROOT / "outputs"))

def data_path(*parts) -> Path:
    return DATA_DIR.joinpath(*parts)

def output_path(*parts) -> Path:
    return OUTPUTS_DIR.joinpath(*parts)

# A relative RESULTS_PATH is read from the project root, so it works from any folder
RESULTS_PATH = ROOT / os.getenv("RESULTS_PATH", output_path("eval", "sample_a_b_100_judged.csv"))
REVIEWS_PATH = Path(os.getenv("REVIEWS_PATH", output_path("reviews.db")))

INPUT_PRICE_PER_M = float(os.getenv("INPUT_PRICE_PER_M", "0.10"))
OUTPUT_PRICE_PER_M = float(os.getenv("OUTPUT_PRICE_PER_M", "0.50"))