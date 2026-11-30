"""Pipeline: malformed Airbnb CSV -> processed/listings.parquet -> dashboard/ (R1, R2, R10).

    python -m src.pipeline

Reads ../data/airbnb barcelona.csv without listwise deletion, derives strategy,
licence_category, host_scale, active, in_investment_scope, and valid_price,
writes processed/listings.parquet, and regenerates dashboard/ artifacts.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RAW_CSV = ROOT.parent / "data" / "airbnb barcelona.csv"
LISTINGS_PARQUET = ROOT / "processed" / "listings.parquet"
DASHBOARD_DIR = ROOT / "dashboard"

NUMERIC_COLUMNS = [
    "latitude",
    "longitude",
    "price",
    "minimum_nights",
    "number_of_reviews",
    "reviews_per_month",
    "calculated_host_listings_count",
    "availability_365",
    "number_of_reviews_ltm",
]

NULLABLE_INT_COLUMNS = [
    "minimum_nights",
    "number_of_reviews",
    "calculated_host_listings_count",
    "availability_365",
    "number_of_reviews_ltm",
]

RECORD_START_RE = re.compile(r'^"?\d{3,},')
INVESTMENT_ROOM_TYPES = ("Entire home/apt", "Private room")


def classify_licence(value: object) -> str:
    """Maps raw license strings into analytical categories without dropping missing values (R2)."""
    if pd.isna(value) or str(value).strip() == "":
        return "Missing / Unlisted"
    normalized = str(value).upper().replace("-", "")
    if "HUTB" in normalized:
        return "HUT tourist licence"
    if "SEASONAL" in normalized:
        return "Exempt: seasonal"
    if "EXEMPT" in normalized:
        return "Exempt: hotel/other"
    return "Other registration"


def classify_strategy(minimum_nights: pd.Series) -> pd.Series:
    """Splits listings at the 31-night regulatory boundary while preserving unknown values (R2)."""
    is_midterm = (minimum_nights >= 31).fillna(False).to_numpy(dtype=bool)
    is_missing = minimum_nights.isna().to_numpy(dtype=bool)
    return pd.Series(
        np.where(is_missing, "Unknown min stay", np.where(is_midterm, "Mid-term (31+ nights)", "Short-term (<31 nights)")),
        index=minimum_nights.index,
        dtype="object",
    )


def classify_host_scale(host_listings: pd.Series) -> pd.Series:
    """Groups host portfolio sizes into Single (1), Small (2-5), and Professional (6+) (R2)."""
    return pd.cut(
        host_listings,
        bins=[0, 1, 5, 10**9],
        labels=["Single (1)", "Small (2-5)", "Professional (6+)"],
    ).astype(str)


def parse_airbnb_csv(path: Path) -> pd.DataFrame:
    """Reconstructs and parses the malformed Inside Airbnb Barcelona CSV into a typed DataFrame (R1)."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines:
        raise ValueError(f"Empty CSV file: {path}")
    header = next(csv.reader([lines[0].rstrip(";")]))
    expected_fields = len(header)

    records: list[str] = []
    for raw_line in lines[1:]:
        cleaned = raw_line.rstrip(";")
        if RECORD_START_RE.match(cleaned) or not records:
            records.append(cleaned)
        else:
            records[-1] += " " + cleaned

    rows: list[list[str]] = []
    bad_rows: list[str] = []
    for rec in records:
        rec_clean = rec.replace('" ", ', ", ")
        if rec_clean.startswith('"') and rec_clean.endswith('"'):
            parsed = next(csv.reader([rec_clean[1:-1].replace('""', '"')]))
            if len(parsed) == expected_fields:
                rows.append(parsed)
                continue
        parsed = next(csv.reader([rec_clean]))
        if len(parsed) == expected_fields:
            rows.append(parsed)
        else:
            bad_rows.append(rec_clean)

    if bad_rows:
        raise ValueError(f"Found {len(bad_rows)} unparseable records in {path}")

    df = pd.DataFrame(rows, columns=header).replace("", np.nan)
    for col in ["id", "host_id", "host_profile_id"]:
        if col in df.columns:
            df[col] = df[col].astype("string")

    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in NULLABLE_INT_COLUMNS:
        df[col] = df[col].astype("Int64")

    df["last_review"] = pd.to_datetime(df["last_review"], errors="coerce")
    return df


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Adds transparent analytical flags and groupings without dropping rows (R2)."""
    out = df.copy()
    out["strategy"] = classify_strategy(out["minimum_nights"])
    out["licence_category"] = out["license"].map(classify_licence)
    out["host_scale"] = classify_host_scale(out["calculated_host_listings_count"])
    out["active"] = (out["number_of_reviews_ltm"].fillna(0) > 0).astype(bool)
    out["in_investment_scope"] = out["room_type"].isin(INVESTMENT_ROOM_TYPES).astype(bool)
    out["valid_price"] = (out["price"].notna() & out["price"].between(20, 2000)).astype(bool)
    return out


def build_listings_table(raw_csv: Path = DEFAULT_RAW_CSV) -> pd.DataFrame:
    """Parses raw CSV and appends derived analytical columns (R1, R2)."""
    return add_derived_columns(parse_airbnb_csv(raw_csv))


def write_parquet(df: pd.DataFrame, path: Path) -> None:
    """Writes cleaned listings table to Parquet (R1)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)


def run(raw_csv: Path = DEFAULT_RAW_CSV, output: Path = LISTINGS_PARQUET) -> pd.DataFrame:
    """Generates processed/listings.parquet from the raw CSV (R1, R2)."""
    df = build_listings_table(raw_csv)
    write_parquet(df, output)
    return df


def main() -> None:
    """Full pipeline: write processed/listings.parquet and regenerate dashboard/ (R1, R2, R10)."""
    df = run()
    from src.dashboard import build_dashboard

    build_dashboard(df, DASHBOARD_DIR)


if __name__ == "__main__":
    main()
