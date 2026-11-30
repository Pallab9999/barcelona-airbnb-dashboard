"""Acceptance tests for src/exploration.py (SPECS.md §6, Exploration; R3–R6)."""
import importlib
from types import ModuleType

import pandas as pd
import pytest


@pytest.fixture(scope="module")
def exploration() -> ModuleType:
    """Imports src/exploration.py so missing implementation fails cleanly."""
    return importlib.import_module("src.exploration")


@pytest.mark.criterio("CA3")
def test_profile_and_segmentation_synthetic(exploration):
    df = pd.DataFrame({
        "room_type": ["Entire home/apt", "Entire home/apt", "Private room", "Shared room"],
        "strategy": ["Short-term (<31 nights)", "Mid-term (31+ nights)", "Unknown min stay", "Short-term (<31 nights)"],
        "licence_category": ["HUT tourist licence", "Exempt: seasonal", "Missing / Unlisted", "Other registration"],
        "host_scale": ["Single (1)", "Professional (6+)", "Small (2-5)", "Professional (6+)"],
        "price": [200.0, 90.0, None, 40.0],
        "last_review": pd.to_datetime(["2026-09-01", None, "2026-08-01", "2026-07-01"]),
    })

    profile = exploration.profile_fields(df).set_index("column")
    assert (profile.loc["price", "missing"], profile.loc["price", "missing_pct"], profile.loc["price", "distinct"]) == (1, 25.0, 3)
    assert (profile.loc["price", "min"], profile.loc["price", "max"]) == (40.0, 200.0)
    assert pd.isna(profile.loc["room_type", "min"]) and pd.isna(profile.loc["room_type", "max"])

    seg = exploration.check_segmentation(df)
    assert seg["total_rows"] == 4
    assert sum(seg["by_strategy"].values()) == 4
    assert sum(seg["by_licence"].values()) == 4
    assert sum(seg["by_host_scale"].values()) == 4


@pytest.mark.criterio("CA4")
def test_geography_and_price_demand_spearman(exploration, listings):
    geo = exploration.check_geography(listings)
    assert geo["districts"] == 10
    assert geo["neighbourhoods"] == 68
    assert geo["missing_coordinates"] == 0
    assert geo["outside_barcelona"] == 0

    stats = exploration.describe_price_and_demand(listings)
    assert stats["price_outliers_outside_20_2000"] == 143
    assert stats["spearman_entire_priced"]["minimum_nights_vs_price"] < -0.60
