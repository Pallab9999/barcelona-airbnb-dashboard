"""Pre-aggregated JSON tables for the 2-screen dashboard (R7, R8; DESIGN.md §4).

Every function takes the full listings DataFrame (processed/listings.parquet)
and returns a compact DataFrame with English snake_case columns.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

STRATEGIES_ORDER = ["Short-term (<31 nights)", "Mid-term (31+ nights)", "Unknown min stay"]
LICENCE_ORDER = [
    "HUT tourist licence",
    "Exempt: seasonal",
    "Exempt: hotel/other",
    "Other registration",
    "Missing / Unlisted",
]
SEGMENT_ORDER = [
    "Entire · Short-term",
    "Entire · Mid-term",
    "Private · Short-term",
    "Private · Mid-term",
    "Unknown min stay",
]


def _compute_slice_metrics(df: pd.DataFrame) -> dict[str, float | int | None]:
    """Computes scope counts, active/priced medians, and professional host share for one slice (R7)."""
    total_scope = int(len(df))
    pro_count = int((df["host_scale"] == "Professional (6+)").sum())
    pro_share = round(pro_count / total_scope * 100, 1) if total_scope else None

    ap = df[df["active"] & df["valid_price"]]
    active_priced = int(len(ap))
    med_price = round(float(ap["price"].median()), 1) if active_priced else None
    med_reviews = round(float(ap["number_of_reviews_ltm"].median()), 1) if active_priced else None

    return {
        "total_scope_listings": total_scope,
        "active_priced_listings": active_priced,
        "median_price": med_price,
        "median_reviews_12m": med_reviews,
        "pro_listings": pro_count,
        "pro_share_pct": pro_share,
    }


def district_strategy_summary(listings: pd.DataFrame) -> pd.DataFrame:
    """Exact district × strategy partition of investment-scope listings (R7, CA6)."""
    scope = listings[listings["in_investment_scope"]]
    rows: list[dict] = []
    for (district, strategy), grp in scope.groupby(["neighbourhood_group", "strategy"], sort=True):
        rows.append({"district": district, "strategy": strategy, **_compute_slice_metrics(grp)})
    return pd.DataFrame(rows).sort_values(["district", "strategy"], ignore_index=True)


def kpi_and_district_filters(listings: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pre-computes exact medians/shares for every (District, Strategy) dropdown combination (R7)."""
    scope = listings[listings["in_investment_scope"]]
    districts = sorted(scope["neighbourhood_group"].dropna().unique().tolist())
    strategy_filters = ["All", "Short-term (<31 nights)", "Mid-term (31+ nights)"]

    kpi_rows: list[dict] = []
    district_rows: list[dict] = []

    for sf in strategy_filters:
        sub_s = scope if sf == "All" else scope[scope["strategy"] == sf]
        city_metrics = _compute_slice_metrics(sub_s)
        kpi_rows.append({"district": "All", "strategy_filter": sf, **city_metrics})

        for d in districts:
            sub_ds = sub_s[sub_s["neighbourhood_group"] == d]
            m = _compute_slice_metrics(sub_ds)
            kpi_rows.append({"district": d, "strategy_filter": sf, **m})
            district_rows.append({
                "district": d,
                "strategy_filter": sf,
                **m,
                "city_median_price": city_metrics["median_price"],
                "city_median_reviews_12m": city_metrics["median_reviews_12m"],
                "city_pro_share_pct": city_metrics["pro_share_pct"],
            })

    return pd.DataFrame(kpi_rows), pd.DataFrame(district_rows)


def segment_matrix(listings: pd.DataFrame) -> pd.DataFrame:
    """District × (Room Type + Strategy) matrix counts for Screen 1 heatmap (DESIGN.md §4)."""
    scope = listings[listings["in_investment_scope"]].copy()
    short_room = scope["room_type"].map({"Entire home/apt": "Entire", "Private room": "Private"})
    short_strat = scope["strategy"].map({
        "Short-term (<31 nights)": "Short-term",
        "Mid-term (31+ nights)": "Mid-term",
        "Unknown min stay": "Unknown",
    })
    scope["segment"] = np.where(
        scope["strategy"] == "Unknown min stay",
        "Unknown min stay",
        short_room + " · " + short_strat,
    )
    counts = (
        scope.groupby(["neighbourhood_group", "segment", "strategy"])
        .size()
        .rename("listings")
        .reset_index()
        .rename(columns={"neighbourhood_group": "district"})
    )
    totals = counts.groupby("district")["listings"].transform("sum")
    counts["district_share_pct"] = (counts["listings"] / totals * 100).round(1)
    return counts


def map_listings(listings: pd.DataFrame) -> pd.DataFrame:
    """Compact spatial table of active, valid-price scope listings for Screen 1 map (R8)."""
    sub = listings[listings["in_investment_scope"] & listings["active"] & listings["valid_price"]]
    return pd.DataFrame({
        "district": sub["neighbourhood_group"],
        "barri": sub["neighbourhood"],
        "lon": sub["longitude"].round(4),
        "lat": sub["latitude"].round(4),
        "strategy": sub["strategy"],
        "room_type": sub["room_type"].map({"Entire home/apt": "Entire home", "Private room": "Private room"}),
        "price": sub["price"].astype(int),
        "reviews_12m": sub["number_of_reviews_ltm"].astype(int),
    }).reset_index(drop=True)


def district_pie_map(listings: pd.DataFrame) -> pd.DataFrame:
    """District centroids & strategy counts for Screen 1 pie-bubble map (P3, R8)."""
    scope = listings[listings["in_investment_scope"]]
    centroids = (
        scope.groupby("neighbourhood_group", sort=True)[["longitude", "latitude"]]
        .median()
        .round(4)
        .rename(columns={"longitude": "lon", "latitude": "lat"})
    )
    grouped = (
        scope.groupby(["neighbourhood_group", "strategy"], sort=True)
        .size()
        .rename("listings")
        .reset_index()
        .rename(columns={"neighbourhood_group": "district"})
    )
    grouped["total_listings"] = grouped.groupby("district")["listings"].transform("sum")
    grouped["share_pct"] = (grouped["listings"] / grouped["total_listings"] * 100).round(1)
    return grouped.merge(centroids, left_on="district", right_index=True, how="left").reset_index(drop=True)


def district_map_summary(listings: pd.DataFrame) -> pd.DataFrame:
    """Wide district-level strategy totals & percentages for map polygon hover tooltips (P3, R8)."""
    scope = listings[listings["in_investment_scope"]]
    piv = (
        scope.groupby(["neighbourhood_group", "strategy"], sort=True)
        .size()
        .unstack(fill_value=0)
    )
    for col in STRATEGIES_ORDER:
        if col not in piv.columns:
            piv[col] = 0
    out = pd.DataFrame({
        "district": piv.index,
        "short_term": piv["Short-term (<31 nights)"].astype(int).values,
        "mid_term": piv["Mid-term (31+ nights)"].astype(int).values,
        "unknown_stay": piv["Unknown min stay"].astype(int).values,
    })
    out["total_listings"] = out["short_term"] + out["mid_term"] + out["unknown_stay"]
    out["short_pct"] = (out["short_term"] / out["total_listings"] * 100).round(1)
    out["mid_pct"] = (out["mid_term"] / out["total_listings"] * 100).round(1)
    return out.reset_index(drop=True)


def min_nights_hist(listings: pd.DataFrame) -> pd.DataFrame:
    """Discrete minimum_nights distribution (1–35+) proving the 31-night cliff (Screen 2, P5)."""
    sub = listings[listings["in_investment_scope"] & listings["minimum_nights"].notna()].copy()
    sub["min_nights_capped"] = sub["minimum_nights"].clip(upper=35).astype(int)
    grouped = (
        sub.groupby(["min_nights_capped", "strategy"])
        .size()
        .rename("listings")
        .reset_index()
        .sort_values("min_nights_capped", ignore_index=True)
    )
    grouped["bin_label"] = np.where(
        grouped["min_nights_capped"] == 35,
        "35+",
        grouped["min_nights_capped"].astype(str),
    )
    return grouped


def price_boxplot_stats(listings: pd.DataFrame) -> pd.DataFrame:
    """Pre-aggregated IQR, median, and 1.5×IQR whiskers per district & strategy (Screen 2, P5)."""
    sub = listings[
        listings["in_investment_scope"]
        & listings["active"]
        & listings["valid_price"]
        & listings["strategy"].isin(["Short-term (<31 nights)", "Mid-term (31+ nights)"])
    ]
    rows: list[dict] = []
    for (district, strategy), grp in sub.groupby(["neighbourhood_group", "strategy"], sort=True):
        prices = grp["price"]
        q1, med, q3 = prices.quantile([0.25, 0.50, 0.75]).tolist()
        iqr = q3 - q1
        low_fence = q1 - 1.5 * iqr
        high_fence = q3 + 1.5 * iqr
        w_low = float(prices[prices >= low_fence].min())
        w_high = float(prices[prices <= high_fence].max())
        rows.append({
            "district": district,
            "strategy": strategy,
            "n": int(len(prices)),
            "min": float(prices.min()),
            "q1": round(float(q1), 1),
            "median": round(float(med), 1),
            "q3": round(float(q3), 1),
            "max": float(prices.max()),
            "whisker_low": round(w_low, 1),
            "whisker_high": round(w_high, 1),
        })
    return pd.DataFrame(rows)


def licence_mix(listings: pd.DataFrame) -> pd.DataFrame:
    """Licence composition by district and strategy, keeping missing licences visible (Screen 2, P6)."""
    scope = listings[listings["in_investment_scope"]]
    grouped = (
        scope.groupby(["neighbourhood_group", "strategy", "licence_category"])
        .size()
        .rename("listings")
        .reset_index()
        .rename(columns={"neighbourhood_group": "district"})
    )
    totals = grouped.groupby("district")["listings"].transform("sum")
    grouped["district_share_pct"] = (grouped["listings"] / totals * 100).round(1)
    return grouped


def build_tables(listings: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Builds all pre-aggregated JSON tables keyed by filename stem (R7, R8)."""
    kpi_df, district_ov_df = kpi_and_district_filters(listings)
    return {
        "district_strategy_summary": district_strategy_summary(listings),
        "kpi_summary": kpi_df,
        "district_overview": district_ov_df,
        "segment_matrix": segment_matrix(listings),
        "map_listings": map_listings(listings),
        "district_pie_map": district_pie_map(listings),
        "district_map_summary": district_map_summary(listings),
        "min_nights_hist": min_nights_hist(listings),
        "price_boxplot_stats": price_boxplot_stats(listings),
        "licence_mix": licence_mix(listings),
    }


def write_tables(tables: dict[str, pd.DataFrame], folder: Path) -> None:
    """Writes each pre-aggregated table to <folder>/<name>.json as JSON records (R8)."""
    folder.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_json(folder / f"{name}.json", orient="records", force_ascii=False, indent=1)
