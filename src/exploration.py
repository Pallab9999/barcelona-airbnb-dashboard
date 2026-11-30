"""Read-only exploratory analysis helpers for the Airbnb listings table (R3–R6)."""
from __future__ import annotations

import pandas as pd
from pandas.api import types

BCN_LON_MIN, BCN_LON_MAX = 2.05, 2.23
BCN_LAT_MIN, BCN_LAT_MAX = 41.31, 41.47


def profile_fields(df: pd.DataFrame) -> pd.DataFrame:
    """Profiles every column with missing count/pct, distinct values, and numeric/date min-max (R3)."""
    total = len(df)
    rows: list[dict] = []
    for col in df.columns:
        series = df[col]
        missing = int(series.isna().sum())
        missing_pct = round(missing / total * 100, 1) if total else 0.0
        distinct = int(series.dropna().nunique())
        is_num_or_date = types.is_numeric_dtype(series) or types.is_datetime64_any_dtype(series)
        if is_num_or_date and not types.is_bool_dtype(series) and series.dropna().shape[0] > 0:
            min_val = series.min()
            max_val = series.max()
        else:
            min_val = pd.NA
            max_val = pd.NA
        rows.append({
            "column": col,
            "dtype": str(series.dtype),
            "missing": missing,
            "missing_pct": missing_pct,
            "distinct": distinct,
            "min": min_val,
            "max": max_val,
        })
    return pd.DataFrame(rows)


def check_segmentation(df: pd.DataFrame) -> dict[str, object]:
    """Counts listings across room_type, strategy, licence_category, and host_scale (R4)."""
    return {
        "total_rows": int(len(df)),
        "by_room_type": df["room_type"].value_counts(dropna=False).to_dict(),
        "by_strategy": df["strategy"].value_counts(dropna=False).to_dict(),
        "by_licence": df["licence_category"].value_counts(dropna=False).to_dict(),
        "by_host_scale": df["host_scale"].value_counts(dropna=False).to_dict(),
    }


def check_geography(df: pd.DataFrame) -> dict[str, int]:
    """Verifies district/neighbourhood counts and coordinate bounds inside Barcelona (R5)."""
    missing_coords = int((df["latitude"].isna() | df["longitude"].isna()).sum())
    in_box = (
        df["longitude"].between(BCN_LON_MIN, BCN_LON_MAX)
        & df["latitude"].between(BCN_LAT_MIN, BCN_LAT_MAX)
    )
    outside = int((~in_box & df["latitude"].notna() & df["longitude"].notna()).sum())
    return {
        "districts": int(df["neighbourhood_group"].dropna().nunique()),
        "neighbourhoods": int(df["neighbourhood"].dropna().nunique()),
        "missing_coordinates": missing_coords,
        "outside_barcelona": outside,
    }


def describe_price_and_demand(df: pd.DataFrame) -> dict[str, object]:
    """Summarizes price distribution, IQR fence, outliers, and Spearman correlations (R6)."""
    priced = df["price"].dropna()
    q1, median, q3 = priced.quantile([0.25, 0.50, 0.75]).tolist()
    iqr_fence = q3 + 1.5 * (q3 - q1)
    outliers_20_2000 = int((~priced.between(20, 2000)).sum())

    entire_priced = df[(df["room_type"] == "Entire home/apt") & df["price"].between(20, 2000)]
    corr_cols = [
        "price",
        "minimum_nights",
        "number_of_reviews_ltm",
        "availability_365",
        "calculated_host_listings_count",
    ]
    corr = entire_priced[corr_cols].corr(method="spearman")

    return {
        "price_count": int(len(priced)),
        "price_q1": float(q1),
        "price_median": float(median),
        "price_q3": float(q3),
        "price_iqr_upper_fence": float(iqr_fence),
        "price_outliers_outside_20_2000": outliers_20_2000,
        "spearman_entire_priced": {
            "minimum_nights_vs_price": float(corr.loc["minimum_nights", "price"]),
            "reviews_ltm_vs_price": float(corr.loc["number_of_reviews_ltm", "price"]),
            "availability_vs_price": float(corr.loc["availability_365", "price"]),
            "host_listings_vs_price": float(corr.loc["calculated_host_listings_count", "price"]),
        },
    }
