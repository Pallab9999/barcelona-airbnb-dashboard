"""Unit tests for src/dashboard_data.py (R7, R8) on small synthetic tables."""
import json
from pathlib import Path

import pandas as pd

from src.dashboard_data import (
    build_tables,
    district_strategy_summary,
    licence_mix,
    min_nights_hist,
    price_boxplot_stats,
    write_tables,
)


def _sample_listings() -> pd.DataFrame:
    return pd.DataFrame({
        "neighbourhood_group": ["Eixample", "Eixample", "Gràcia", "Gràcia", "Eixample"],
        "neighbourhood": ["la Dreta", "la Dreta", "la Vila", "la Vila", "el Fort Pienc"],
        "latitude": [41.39, 41.39, 41.40, 41.40, 41.39],
        "longitude": [2.17, 2.17, 2.15, 2.15, 2.18],
        "room_type": ["Entire home/apt", "Entire home/apt", "Private room", "Entire home/apt", "Hotel room"],
        "price": [250.0, 100.0, 80.0, 3000.0, 150.0],
        "minimum_nights": [2, 31, 1, None, 1],
        "number_of_reviews_ltm": [10, 4, 0, 5, 2],
        "strategy": [
            "Short-term (<31 nights)",
            "Mid-term (31+ nights)",
            "Short-term (<31 nights)",
            "Unknown min stay",
            "Short-term (<31 nights)",
        ],
        "licence_category": [
            "HUT tourist licence",
            "Exempt: seasonal",
            "Missing / Unlisted",
            "Missing / Unlisted",
            "Exempt: hotel/other",
        ],
        "host_scale": ["Professional (6+)", "Single (1)", "Professional (6+)", "Small (2-5)", "Professional (6+)"],
        "active": [True, True, False, True, True],
        "in_investment_scope": [True, True, True, True, False],
        "valid_price": [True, True, True, False, True],
    })


def test_district_strategy_summary_excludes_out_of_scope_and_keeps_missing():
    df = _sample_listings()
    summary = district_strategy_summary(df)
    assert int(summary["total_scope_listings"].sum()) == 4
    assert int(summary["active_priced_listings"].sum()) == 2


def test_licence_mix_preserves_missing_licences():
    df = _sample_listings()
    lic = licence_mix(df)
    assert int(lic["listings"].sum()) == 4
    assert "Missing / Unlisted" in set(lic["licence_category"])


def test_min_nights_hist_and_boxplot_stats():
    df = _sample_listings()
    hist = min_nights_hist(df)
    assert int(hist["listings"].sum()) == 3
    box = price_boxplot_stats(df)
    assert len(box) == 2
    assert set(box["strategy"]) == {"Short-term (<31 nights)", "Mid-term (31+ nights)"}


def test_write_tables_outputs_all_json(tmp_path: Path):
    tables = build_tables(_sample_listings())
    write_tables(tables, tmp_path)
    written = {p.stem for p in tmp_path.glob("*.json")}
    assert written == set(tables)
    payload = json.loads((tmp_path / "district_strategy_summary.json").read_text(encoding="utf-8"))
    assert isinstance(payload, list) and len(payload) > 0
