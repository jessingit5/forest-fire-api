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
    rows = []
    region = None

    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if "Region" in line:
            region = "bejaia" if "Bejaia" in line else "sidi"   # capital B, like the file
            continue
        if not line[:1].isdigit():
            continue

        parts = [p.strip() for p in line.split(",")]
        numbers = parts[:-1]
        label = parts[-1]

        numbers = " ".join(numbers).split()

        numbers = [float(n) for n in numbers]
        fire = 1 if label == "fire" else 0
        rows.append(numbers + [fire, region])

    return pd.DataFrame(rows, columns=COLUMNS)
