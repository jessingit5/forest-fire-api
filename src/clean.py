"""Milestone 1: turn the messy raw CSV into a clean DataFrame."""
from pathlib import Path

import pandas as pd

RAW_PATH = Path(__file__).parent.parent / "data" / "raw" / "algerian_forest_fires.csv"

COLUMNS = [
    "day", "month", "year", "temperature", "rh", "ws", "rain",
    "ffmc", "dmc", "dc", "isi", "bui", "fwi", "fire", "region",
]


def load_clean(path: Path = RAW_PATH) -> pd.DataFrame:
    """Return 244 rows with exactly the columns in COLUMNS, in that order.

    fire:   1 for "fire", 0 for "not fire"
    region: "bejaia" or "sidi"
    every column except region is numeric
    """
    # TODO: open the CSV in a text editor BEFORE you write any code.
    # It is two tables stacked in one file, and one row is broken.
    raise NotImplementedError("Milestone 1")
