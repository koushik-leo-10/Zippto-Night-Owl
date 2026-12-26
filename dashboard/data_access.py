"""Load and filter the self-contained, validated dashboard bundle."""
from dataclasses import dataclass
from pathlib import Path
import json
import os
import pandas as pd

DEFAULT_DATA = Path(__file__).resolve().parent / "data"
DATA = Path(os.getenv("ZIPPTO_DATA_DIR") or DEFAULT_DATA).expanduser().resolve()
LAUNCH = pd.Timestamp("2026-09-28")
REQUIRED_BUNDLE_FILES = (
    "metadata.json",
    "orders.parquet",
    "users.parquet",
    "overhead.parquet",
    "experiment_results.csv",
)

@dataclass(frozen=True)
class Filters:
    cities: tuple
    weeks: tuple
    start: pd.Timestamp
    end: pd.Timestamp
    bands: tuple
    periods: tuple
    groups: tuple

def load_bundle(path=DATA):
    base = Path(path)
    missing = [name for name in REQUIRED_BUNDLE_FILES if not (base / name).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Dashboard data bundle at {base} is missing required files: {', '.join(missing)}"
        )
    meta = json.loads((base / "metadata.json").read_text(encoding="utf-8"))
    orders = pd.read_parquet(base / "orders.parquet")
    users = pd.read_parquet(base / "users.parquet")
    overhead = pd.read_parquet(base / "overhead.parquet")
    orders["date"] = pd.to_datetime(orders.date)
    if not overhead.empty:
        overhead["date"] = pd.to_datetime(overhead.date)
    if len(orders) != meta["orders"] or len(users) != meta["users"]:
        raise ValueError("Dashboard data bundle failed its row-count check.")
    return orders, users, overhead, meta

def apply_filters(frame, f, include_groups=True):
    if frame.empty:
        return frame.copy()
    mask = (frame.city.isin(f.cities) & frame.week.isin(f.weeks) &
            frame.date.between(f.start,f.end) & frame.hour_band.isin(f.bands) &
            frame.order_period.isin(f.periods))
    if include_groups:
        mask &= frame["group"].isin(f.groups)
    return frame.loc[mask].copy()
