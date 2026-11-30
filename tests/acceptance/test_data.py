"""Acceptance tests for cleaned listings data (SPECS.md §6, Data; R1, R2)."""
import pandas as pd
import pytest
from pandas.api import types

REQUIRED_DERIVED = [
    "strategy",
    "licence_category",
    "host_scale",
    "active",
    "in_investment_scope",
    "valid_price",
]


@pytest.mark.criterio("CA1")
def test_parsed_counts_and_coverage(listings: pd.DataFrame):
    assert len(listings) == 15236
    assert listings["id"].duplicated().sum() == 0
    assert listings["neighbourhood_group"].nunique() == 10
    assert listings["neighbourhood"].nunique() == 68
    assert listings["last_review"].max() == pd.Timestamp("2026-09-18")


@pytest.mark.criterio("CA2")
def test_derived_columns_complete_and_accurate(listings: pd.DataFrame):
    for col in REQUIRED_DERIVED:
        assert col in listings.columns
        assert listings[col].isna().sum() == 0, f"{col} contains missing values"

    assert types.is_bool_dtype(listings["active"])
    assert types.is_bool_dtype(listings["in_investment_scope"])
    assert types.is_bool_dtype(listings["valid_price"])

    assert (listings["licence_category"] == "Missing / Unlisted").sum() == 5466
    assert (listings["host_scale"] == "Professional (6+)").sum() == 9042
    assert int(listings["in_investment_scope"].sum()) == 15032

    priced = listings["price"].notna()
    outside = priced & (~listings["price"].between(20, 2000))
    assert int(outside.sum()) == 143
    assert int(listings["valid_price"].sum()) == int(priced.sum()) - 143
