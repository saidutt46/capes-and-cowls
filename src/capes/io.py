"""Path constants and raw/processed IO helpers."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

# project root = two levels up from this file (src/capes/io.py -> project)
ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
PROCESSED_PARQUET = DATA_PROCESSED / "marvel_dc_clean.parquet"
PROCESSED_CSV = DATA_PROCESSED / "marvel_dc_clean.csv"


def load_raw(filename: str) -> pd.DataFrame:
    """Load a raw CSV from data/raw by filename."""
    path = DATA_RAW / filename
    if not path.exists():
        raise FileNotFoundError(f"Raw file not found: {path}. Run 01_acquire first.")
    return pd.read_csv(path)


def save_processed(df: pd.DataFrame) -> None:
    """Write the cleaned frame to both parquet and csv."""
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_parquet(PROCESSED_PARQUET, index=False)
    df.to_csv(PROCESSED_CSV, index=False)
