"""Builds the 2-screen zero-scroll Vega-Altair dashboard/index.html (R8–R11; DESIGN.md).

Applies Colin Ware & Mireia Ribera perception guidelines (05-GraphicDesign.pdf, 05b):
- G5.3/G5.7/G5.8: Neutral warm grey context + high-contrast preattentive pop-out highlights.
- G5.11: Redundant coding (color + size/luminance) on focal marks.
- G6.4/G6.5: Prominent closed contours (3.5px borders) and symmetric paired comparisons.
- Weber's Law: Discrete 5-step quantized scale on the heatmap matrix.
- Single unified top row (title + view switcher + filters + KPIs side-by-side) and
  absolutely-fitted SVG slots so no chart ever clips at the bottom on wide/short screens.
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path

import altair as alt
import pandas as pd

from src.dashboard_data import LICENCE_ORDER, SEGMENT_ORDER, build_tables, write_tables

DATA_SOURCE = "Inside Airbnb · Barcelona"
DATA_URL = "data/{name}.json"

# Team-selected Coolors palette (161032-faff81-ffc53a-e06d06-b26700) + neutral grey context
MIDNIGHT = "#161032"    # Darkest ink, Mid-term (31+ nights), HUT licence, Pro-host alert
LEMON = "#FAFF81"       # Light heatmap step, Exempt: hotel/other, soft sweet-spot fill
MARIGOLD = "#FFC53A"    # Prominent card borders, Other registration, mid heatmap step
TANGERINE = "#E06D06"   # Primary focal highlight & Short-term (<31 nights)
COPPER = "#B26700"      # Control borders, Unknown min stay
GREY_CTX = "#C7C4CC"    # Context / below-threshold bars & points (Ware / Ribera grey rule)
STONE = "#7D7987"       # Missing / Unlisted & dashed reference lines

INK = MIDNIGHT
INK_2 = "#4A4458"
GRID = "#EFECE4"
AXIS = "#C7C4CC"
PALETTE_RAMP = ["#FCFBF2", "#F7ECC0", MARIGOLD, TANGERINE, MIDNIGHT]

STRATEGY_DOMAIN = ["Short-term (<31 nights)", "Mid-term (31+ nights)", "Unknown min stay"]
STRATEGY_RANGE = [TANGERINE, MIDNIGHT, COPPER]
LICENCE_RANGE = [MIDNIGHT, TANGERINE, LEMON, MARIGOLD, STONE]

FORMAT_LOCALE = {"decimal": ".", "thousands": " ", "grouping": [3], "currency": ["", " €"]}
CHART_CONFIG = {
    "font": "system-ui, -apple-system, 'Segoe UI', sans-serif",
    "background": "transparent",
    "padding": {"top": 2, "left": 4, "right": 8, "bottom": 2},
    "view": {"stroke": None},
    "axis": {
        "labelColor": INK,
        "titleColor": INK_2,
        "gridColor": GRID,
        "domainColor": AXIS,
        "tickColor": AXIS,
        "labelFontSize": 10.5,
        "titleFontSize": 11,
        "titleFontWeight": 600,
        "titleLimit": 320,
        "labelLimit": 180,
    },
    "legend": {"labelColor": INK, "titleColor": INK_2, "labelFontSize": 10.5, "titleFontSize": 11},
}


def _legend_swatch(color: str, label: str, shape: str = "square", border: str = "") -> str:
    """Renders a compact inline HTML legend item for a card header."""
    b = f"border:1px solid {border};" if border else ""
    if shape == "circle":
        style = f"width:9px;height:9px;border-radius:50%;background:{color};{b}"
    elif shape == "dashed":
        style = f"width:14px;height:0;border-top:2px dashed {color};"
    elif shape == "tick":
        style = f"width:2px;height:10px;background:{color};"
    else:
        style = f"width:9px;height:9px;border-radius:2px;background:{color};{b}"
    return (
        f'<span class="leg-item"><span class="leg-mark" style="{style}"></span>'
        f"<span>{html.escape(label)}</span></span>"
    )


def _legend_ramp(colors: list[str], label: str) -> str:
    """Renders a discrete 5-step color ramp legend."""
    boxes = "".join(
        f'<span class="leg-step" style="background:{c};"></span>' for c in colors
    )
    return f'<span class="leg-item"><span class="leg-ramp">{boxes}</span><span>{html.escape(label)}</span></span>'


def _url(name: str) -> alt.UrlData:
    """Loads pre-aggregated chart data by relative URL (R8)."""
    return alt.UrlData(DATA_URL.format(name=name))


def _screen1_params() -> tuple[alt.Parameter, alt.Parameter, alt.Parameter]:
    """Shared interactive filter signals and district highlight selection for Screen 1."""
    district_filter = alt.param(name="district_filter", value=["All"])
    strategy_filter = alt.param(name="strategy_filter", value="All")
    district_sel = alt.selection_point(
        name="district_sel", fields=["district"], on="click", clear="dblclick", empty=True
    )
    return district_filter, strategy_filter, district_sel


def chart_price_by_district(
    overview_df: pd.DataFrame,
    district_filter: alt.Parameter,
    strategy_filter: alt.Parameter,
    district_sel: alt.Parameter,
) -> tuple[alt.LayerChart, str, str]:
    """Screen 1 Chart 1: Sorted Horizontal Bar with grey context + warm focal highlight (G5.7, P1)."""
    title = "Median Nightly Price by District"
    legend = (
        _legend_swatch(TANGERINE, "≥ city median")
        + _legend_swatch(GREY_CTX, "< city median")
        + _legend_swatch(STONE, "City median", shape="dashed")
    )

    base = (
        alt.Chart(_url("district_overview"))
        .transform_filter("datum.strategy_filter == strategy_filter")
        .transform_filter("indexof(district_filter, 'All') >= 0 || indexof(district_filter, datum.district) >= 0")
        .transform_calculate(above_med="datum.median_price >= datum.city_median_price")
    )
    bars = base.mark_bar(cornerRadiusEnd=4).encode(
        y=alt.Y("district:N", sort="-x", title=None),
        x=alt.X("median_price:Q", title="Median nightly price (€)", scale=alt.Scale(domainMin=0, nice=True)),
        color=alt.condition("datum.above_med", alt.value(TANGERINE), alt.value(GREY_CTX)),
        opacity=alt.condition(district_sel, alt.value(0.95), alt.value(0.22)),
        tooltip=[
            alt.Tooltip("district:N", title="District"),
            alt.Tooltip("median_price:Q", title="Median price (€/night)", format=".0f"),
            alt.Tooltip("active_priced_listings:Q", title="Active priced listings", format=","),
        ],
    ).add_params(district_filter, strategy_filter, district_sel)

    labels = base.mark_text(align="left", dx=4, fontSize=10.5, fontWeight=600).encode(
        y=alt.Y("district:N", sort="-x"),
        x=alt.X("median_price:Q"),
        text=alt.Text("median_price:Q", format=".0f"),
        color=alt.condition("datum.above_med", alt.value(INK), alt.value(INK_2)),
    )
    city_rule = base.mark_rule(color=STONE, strokeDash=[4, 3], strokeWidth=1.6).encode(
        x="mean(city_median_price):Q",
        tooltip=[alt.Tooltip("mean(city_median_price):Q", title="City median (€/night)", format=".0f")],
    )
    return (bars + labels + city_rule).properties(width=300, height=205), title, legend


def chart_price_vs_demand(
    overview_df: pd.DataFrame,
    district_filter: alt.Parameter,
    strategy_filter: alt.Parameter,
    district_sel: alt.Parameter,
) -> tuple[alt.LayerChart, str, str]:
    """Screen 1 Chart 2: Bubble Scatter with sweet-spot enclosure & non-overlapping labels (G5.7, G6.5, P2)."""
    title = "Price vs. 12-Month Review Demand"
    legend = (
        _legend_swatch(TANGERINE, "Sweet spot (high price & demand)", shape="circle")
        + _legend_swatch(GREY_CTX, "Other districts", shape="circle")
        + _legend_swatch("transparent", "Size = listings", shape="circle", border=STONE)
    )

    base = (
        alt.Chart(_url("district_overview"))
        .transform_filter("datum.strategy_filter == strategy_filter")
        .transform_filter("indexof(district_filter, 'All') >= 0 || indexof(district_filter, datum.district) >= 0")
        .transform_calculate(
            sweet_spot="datum.median_price >= datum.city_median_price && datum.median_reviews_12m >= datum.city_median_reviews_12m"
        )
    )
    sweet_zone = base.transform_aggregate(
        x0="mean(city_median_price)",
        y0="mean(city_median_reviews_12m)",
        xmax="max(median_price)",
        ymax="max(median_reviews_12m)",
    ).transform_calculate(
        x_end="datum.xmax * 1.12",
        y_end="datum.ymax * 1.14",
    ).mark_rect(fill="#FFFCE0", stroke=MARIGOLD, strokeDash=[3, 3], opacity=0.75).encode(
        x=alt.X("x0:Q", scale=alt.Scale(zero=False, padding=10)),
        x2="x_end:Q",
        y=alt.Y("y0:Q", scale=alt.Scale(domain=[0, 33], nice=False)),
        y2="y_end:Q",
    )

    bubbles = base.mark_circle(stroke="#FFFFFF", strokeWidth=1.3).encode(
        x=alt.X("median_price:Q", title="Median price (€/night)", scale=alt.Scale(zero=False, padding=10)),
        y=alt.Y("median_reviews_12m:Q", title="Median reviews (12m)", scale=alt.Scale(domain=[0, 33], nice=False)),
        size=alt.Size("active_priced_listings:Q", scale=alt.Scale(range=[70, 880]), legend=None),
        color=alt.condition("datum.sweet_spot", alt.value(TANGERINE), alt.value(GREY_CTX)),
        opacity=alt.condition(district_sel, alt.value(0.92), alt.value(0.22)),
        tooltip=[
            alt.Tooltip("district:N", title="District"),
            alt.Tooltip("median_price:Q", title="Median €/night", format=".0f"),
            alt.Tooltip("median_reviews_12m:Q", title="Median reviews 12m", format=".0f"),
            alt.Tooltip("active_priced_listings:Q", title="Active priced listings", format=","),
        ],
    ).add_params(district_filter, strategy_filter, district_sel)

    labels_above = base.transform_filter(
        "datum.district != 'Sant Martí' && datum.district != 'Nou Barris' && datum.district != 'Sants-Montjuïc'"
    ).mark_text(dy=-11, fontSize=9.5, fontWeight=600).encode(
        x="median_price:Q",
        y="median_reviews_12m:Q",
        text="district:N",
        color=alt.condition("datum.sweet_spot", alt.value(INK), alt.value(INK_2)),
        opacity=alt.condition(district_sel, alt.value(1.0), alt.value(0.25)),
    )
    labels_below = base.transform_filter(
        "datum.district == 'Sant Martí' || datum.district == 'Nou Barris'"
    ).mark_text(dy=13, fontSize=9.5, fontWeight=600).encode(
        x="median_price:Q",
        y="median_reviews_12m:Q",
        text="district:N",
        color=alt.condition("datum.sweet_spot", alt.value(INK), alt.value(INK_2)),
        opacity=alt.condition(district_sel, alt.value(1.0), alt.value(0.25)),
    )
    labels_left = base.transform_filter(
        "datum.district == 'Sants-Montjuïc'"
    ).mark_text(align="right", dx=-9, dy=3, fontSize=9.5, fontWeight=600).encode(
        x="median_price:Q",
        y="median_reviews_12m:Q",
        text="district:N",
        color=alt.value(INK_2),
        opacity=alt.condition(district_sel, alt.value(1.0), alt.value(0.25)),
    )
    x_rule = base.mark_rule(color=STONE, strokeDash=[4, 3]).encode(x="mean(city_median_price):Q")
    y_rule = base.mark_rule(color=STONE, strokeDash=[4, 3]).encode(y="mean(city_median_reviews_12m):Q")

    return (sweet_zone + x_rule + y_rule + bubbles + labels_above + labels_below + labels_left).properties(
        width=360, height=205
    ), title, legend


def chart_supply_map(
    pie_df: pd.DataFrame,
    district_filter: alt.Parameter,
    strategy_filter: alt.Parameter,
    district_sel: alt.Parameter,
) -> tuple[alt.LayerChart, str, str]:
    """Screen 1 Chart 3: District Pie-Bubble Map over Barcelona district boundaries (P3)."""
    title = "Supply & Rental Strategy by District"
    legend = (
        _legend_swatch(TANGERINE, "Short-term (<31n)", shape="circle")
        + _legend_swatch(MIDNIGHT, "Mid-term (31+n)", shape="circle")
        + _legend_swatch(COPPER, "Unknown stay", shape="circle")
        + _legend_swatch("transparent", "Size = apartments", shape="circle", border=STONE)
    )
    bg = alt.Chart(
        alt.UrlData(DATA_URL.format(name="barcelona_districts"), format={"type": "json", "property": "features"})
    ).mark_geoshape(fill="#F3EFE4", stroke="#9A96A1", strokeWidth=1.0)

    pies = (
        alt.Chart(_url("district_pie_map"))
        .transform_filter("indexof(district_filter, 'All') >= 0 || indexof(district_filter, datum.district) >= 0")
        .transform_filter("strategy_filter == 'All' || datum.strategy == strategy_filter")
        .transform_joinaggregate(active_total="sum(listings)", groupby=["district"])
        .transform_calculate(share="datum.listings / datum.active_total")
        .transform_stack(
            stack="share",
            groupby=["district"],
            sort=[alt.SortField("strategy")],
            as_=["theta1", "theta2"],
        )
        .mark_arc(innerRadius=0, stroke="#FFFFFF", strokeWidth=1.0)
        .encode(
            longitude="lon:Q",
            latitude="lat:Q",
            theta=alt.Theta("theta1:Q", scale=alt.Scale(domain=[0, 1], range=[0, 2 * math.pi])),
            theta2="theta2:Q",
            radius=alt.Radius("active_total:Q", scale=alt.Scale(type="sqrt", domain=[0, 6000], range=[4, 11.5])),
            color=alt.Color(
                "strategy:N",
                scale=alt.Scale(domain=STRATEGY_DOMAIN, range=STRATEGY_RANGE),
                legend=None,
            ),
            opacity=alt.condition(district_sel, alt.value(0.95), alt.value(0.22)),
        )
        .add_params(district_filter, strategy_filter)
    )

    hover = (
        alt.Chart(
            alt.UrlData(DATA_URL.format(name="barcelona_districts"), format={"type": "json", "property": "features"})
        )
        .transform_calculate(district="datum.properties.district")
        .transform_lookup(
            lookup="district",
            from_=alt.LookupData(
                _url("district_map_summary"),
                key="district",
                fields=["total_listings", "short_term", "mid_term", "unknown_stay", "short_pct", "mid_pct"],
            ),
        )
        .mark_geoshape(fill="transparent", stroke="transparent")
        .encode(
            tooltip=[
                alt.Tooltip("district:N", title="District"),
                alt.Tooltip("total_listings:Q", title="Total apartments", format=","),
                alt.Tooltip("short_term:Q", title="Short-term (<31n)", format=","),
                alt.Tooltip("short_pct:Q", title="Short-term %", format=".1f"),
                alt.Tooltip("mid_term:Q", title="Mid-term (31+n)", format=","),
                alt.Tooltip("mid_pct:Q", title="Mid-term %", format=".1f"),
                alt.Tooltip("unknown_stay:Q", title="Unknown min stay", format=","),
            ],
        )
        .add_params(district_sel)
    )
    chart = (bg + pies + hover).project(type="mercator").properties(width=390, height=265)
    return chart, title, legend


def chart_segment_heatmap(
    matrix_df: pd.DataFrame,
    district_filter: alt.Parameter,
    strategy_filter: alt.Parameter,
    district_sel: alt.Parameter,
) -> tuple[alt.LayerChart, str, str]:
    """Screen 1 Chart 4: Discrete 5-step quantized Heatmap Matrix (Weber's Law Rule 1, P4)."""
    title = "Supply by District & Property Segment"
    legend = _legend_ramp(PALETTE_RAMP, "Low → High listing count (5-step)")

    base = (
        alt.Chart(_url("segment_matrix"))
        .transform_filter("indexof(district_filter, 'All') >= 0 || indexof(district_filter, datum.district) >= 0")
        .transform_filter("strategy_filter == 'All' || datum.strategy == strategy_filter")
    )
    rects = base.mark_rect(cornerRadius=3, stroke="#FFFFFF", strokeWidth=1.5).encode(
        x=alt.X("segment:N", sort=SEGMENT_ORDER, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("district:N", title=None, sort=alt.EncodingSortField(field="listings", op="sum", order="descending")),
        color=alt.Color(
            "listings:Q",
            scale=alt.Scale(type="quantize", range=PALETTE_RAMP, domain=[0, 2500]),
            legend=None,
        ),
        opacity=alt.condition(district_sel, alt.value(1.0), alt.value(0.22)),
        tooltip=[
            alt.Tooltip("district:N", title="District"),
            alt.Tooltip("segment:N", title="Segment"),
            alt.Tooltip("listings:Q", title="Scope listings", format=","),
            alt.Tooltip("district_share_pct:Q", title="Share of district (%)", format=".1f"),
        ],
    ).add_params(district_filter, strategy_filter, district_sel)

    texts = base.mark_text(fontSize=10.5, fontWeight="bold").encode(
        x=alt.X("segment:N", sort=SEGMENT_ORDER),
        y=alt.Y("district:N", sort=alt.EncodingSortField(field="listings", op="sum", order="descending")),
        text=alt.Text("listings:Q", format=","),
        color=alt.condition("datum.listings >= 2000", alt.value("#FFFFFF"), alt.value(INK)),
    )
    return (rects + texts).properties(width=640, height=205), title, legend


def chart_pro_host_lollipop(
    overview_df: pd.DataFrame,
    district_filter: alt.Parameter,
    strategy_filter: alt.Parameter,
    district_sel: alt.Parameter,
) -> tuple[alt.LayerChart, str, str]:
    """Screen 1 Chart 5: Redundant-coded Lollipop Chart (color + size above city average; G5.11, P4)."""
    title = "Professional Host Share (6+ Listings) by District"
    legend = (
        _legend_swatch(MIDNIGHT, "≥ city average", shape="circle")
        + _legend_swatch(GREY_CTX, "< city average", shape="circle")
        + _legend_swatch(STONE, "City average", shape="dashed")
    )

    base = (
        alt.Chart(_url("district_overview"))
        .transform_filter("datum.strategy_filter == strategy_filter")
        .transform_filter("indexof(district_filter, 'All') >= 0 || indexof(district_filter, datum.district) >= 0")
        .transform_calculate(above_avg="datum.pro_share_pct >= datum.city_pro_share_pct")
    )
    stems = base.mark_bar(height=2.5).encode(
        y=alt.Y("district:N", sort=alt.EncodingSortField(field="pro_share_pct", order="descending"), title=None),
        x=alt.X(
            "pro_share_pct:Q",
            title="Professional hosts (6+ listings, %)",
            scale=alt.Scale(domain=[0, 100], nice=False, padding=12),
            axis=alt.Axis(tickCount=5),
        ),
        color=alt.condition("datum.above_avg", alt.value(MIDNIGHT), alt.value(AXIS)),
        opacity=alt.condition(district_sel, alt.value(0.9), alt.value(0.22)),
    )
    dots = base.mark_circle().encode(
        y=alt.Y("district:N", sort=alt.EncodingSortField(field="pro_share_pct", order="descending"), title=None),
        x=alt.X("pro_share_pct:Q", scale=alt.Scale(domain=[0, 100], nice=False, padding=12)),
        color=alt.condition("datum.above_avg", alt.value(MIDNIGHT), alt.value(GREY_CTX)),
        size=alt.condition("datum.above_avg", alt.value(115), alt.value(65)),
        opacity=alt.condition(district_sel, alt.value(1.0), alt.value(0.25)),
        tooltip=[
            alt.Tooltip("district:N", title="District"),
            alt.Tooltip("pro_share_pct:Q", title="Professional host share (%)", format=".1f"),
            alt.Tooltip("pro_listings:Q", title="Pro listings", format=","),
            alt.Tooltip("total_scope_listings:Q", title="Total scope listings", format=","),
        ],
    ).add_params(district_filter, strategy_filter, district_sel)

    labels = base.mark_text(align="left", dx=9, fontSize=10, fontWeight=600).encode(
        y=alt.Y("district:N", sort=alt.EncodingSortField(field="pro_share_pct", order="descending")),
        x="pro_share_pct:Q",
        text=alt.Text("pro_share_pct:Q", format=".0f"),
        color=alt.condition("datum.above_avg", alt.value(MIDNIGHT), alt.value(INK_2)),
    )
    city_rule = base.mark_rule(color=STONE, strokeDash=[4, 3], strokeWidth=1.6).encode(
        x="mean(city_pro_share_pct):Q",
        tooltip=[alt.Tooltip("mean(city_pro_share_pct):Q", title="City average (%)", format=".1f")],
    )
    return (stems + city_rule + dots + labels).properties(width=380, height=205), title, legend


def chart_min_nights_histogram(
    hist_df: pd.DataFrame, unknown_stay_rows: int
) -> tuple[alt.LayerChart, str, str]:
    """Screen 2 Chart 6 (Histogram): Minimum nights distribution with focal 31-night cliff mark (G5.9, P5)."""
    title = "Minimum Stay Distribution (1–35+ Nights)"
    legend = (
        _legend_swatch(TANGERINE, "Short-term (<31 nights)")
        + _legend_swatch(MIDNIGHT, "Mid-term (31+ nights)")
        + _legend_swatch(COPPER, "31-night cliff", shape="dashed")
    )

    base = alt.Chart(_url("min_nights_hist"))
    bars = base.mark_bar(width=11).encode(
        x=alt.X(
            "min_nights_capped:Q",
            title="Minimum stay required (nights, 35 = 35+)",
            scale=alt.Scale(domain=[0.5, 35.5], nice=False, padding=10),
            axis=alt.Axis(tickMinStep=5),
        ),
        y=alt.Y("listings:Q", title="Listings", scale=alt.Scale(zero=True)),
        color=alt.Color(
            "strategy:N",
            scale=alt.Scale(domain=STRATEGY_DOMAIN[:2], range=STRATEGY_RANGE[:2]),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("bin_label:N", title="Min nights"),
            alt.Tooltip("strategy:N", title="Strategy"),
            alt.Tooltip("listings:Q", title="Listings", format=","),
        ],
    )
    cliff = base.mark_rule(color=COPPER, strokeDash=[4, 3], strokeWidth=1.8).encode(x=alt.datum(30.5))
    cliff_lbl = base.mark_text(
        align="right", dx=-6, y=14, fontSize=11, fontWeight="bold", color=COPPER
    ).encode(x=alt.datum(30.5), text=alt.value("31-night cliff →"))
    return (bars + cliff + cliff_lbl).properties(width=520, height=195), title, legend


def chart_price_boxplot(box_df: pd.DataFrame) -> tuple[alt.LayerChart, str, str]:
    """Screen 2 Chart 7 (Box Plot): Symmetric paired within-district price spread (G6.4, P5)."""
    title = "Nightly Price Spread by District & Strategy"
    legend = (
        _legend_swatch(TANGERINE, "Short-term (<31 nights)")
        + _legend_swatch(MIDNIGHT, "Mid-term (31+ nights)")
        + _legend_swatch(STONE, "Median (white tick) · 1.5×IQR whiskers", shape="tick")
    )

    base = alt.Chart(_url("price_boxplot_stats"))
    whiskers = base.mark_rule(color=STONE, strokeWidth=1.3).encode(
        y=alt.Y("district:N", title=None, sort=alt.EncodingSortField(field="median", op="max", order="descending")),
        yOffset="strategy:N",
        x=alt.X("whisker_low:Q", title="Nightly price (€/night, active 20–2,000 €)", scale=alt.Scale(zero=True)),
        x2="whisker_high:Q",
    )
    iqr_box = base.mark_bar(height=9, cornerRadius=2).encode(
        y=alt.Y("district:N", sort=alt.EncodingSortField(field="median", op="max", order="descending")),
        yOffset="strategy:N",
        x="q1:Q",
        x2="q3:Q",
        color=alt.Color(
            "strategy:N",
            scale=alt.Scale(domain=STRATEGY_DOMAIN[:2], range=STRATEGY_RANGE[:2]),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("district:N", title="District"),
            alt.Tooltip("strategy:N", title="Strategy"),
            alt.Tooltip("n:Q", title="Active priced n", format=","),
            alt.Tooltip("q1:Q", title="25th pct (€)", format=".0f"),
            alt.Tooltip("median:Q", title="Median (€)", format=".0f"),
            alt.Tooltip("q3:Q", title="75th pct (€)", format=".0f"),
            alt.Tooltip("whisker_high:Q", title="Upper whisker (€)", format=".0f"),
        ],
    )
    med_tick = base.mark_tick(thickness=2.2, size=9, color="#FFFFFF").encode(
        y=alt.Y("district:N", sort=alt.EncodingSortField(field="median", op="max", order="descending")),
        yOffset="strategy:N",
        x="median:Q",
    )
    return (whiskers + iqr_box + med_tick).properties(width=500, height=430), title, legend


def chart_licence_stacked_bar(
    lic_df: pd.DataFrame, scope_rows: int, missing_lic_rows: int
) -> tuple[alt.Chart, str, str]:
    """Screen 2 Chart 8 (100% Normalized Stacked Bar): Licence mix with grey missing-context bar (P6)."""
    title = "Licence Status Mix by District"
    legend = (
        _legend_swatch(MIDNIGHT, "HUT licence")
        + _legend_swatch(TANGERINE, "Exempt: seasonal")
        + _legend_swatch(LEMON, "Exempt: hotel/other", border=STONE)
        + _legend_swatch(MARIGOLD, "Other")
        + _legend_swatch(STONE, "Missing / Unlisted")
    )

    chart = (
        alt.Chart(_url("licence_mix"))
        .transform_aggregate(listings="sum(listings)", groupby=["district", "licence_category"])
        .transform_joinaggregate(total="sum(listings)", groupby=["district"])
        .transform_calculate(
            share="datum.listings / datum.total",
            lic_order=f"indexof({json.dumps(LICENCE_ORDER)}, datum.licence_category)",
            hut_val="datum.licence_category == 'HUT tourist licence' ? datum.share : 0",
        )
        .transform_joinaggregate(hut_share="max(hut_val)", groupby=["district"])
        .mark_bar()
        .encode(
            y=alt.Y(
                "district:N",
                title=None,
                sort=alt.EncodingSortField(field="hut_share", op="max", order="descending"),
            ),
            x=alt.X("share:Q", stack="normalize", axis=alt.Axis(format="%"), title="Share of scope listings (0–100%)"),
            color=alt.Color(
                "licence_category:N",
                scale=alt.Scale(domain=LICENCE_ORDER, range=LICENCE_RANGE),
                legend=None,
            ),
            order=alt.Order("lic_order:Q"),
            tooltip=[
                alt.Tooltip("district:N", title="District"),
                alt.Tooltip("licence_category:N", title="Licence status"),
                alt.Tooltip("listings:Q", title="Listings", format=","),
                alt.Tooltip("share:Q", title="Share", format=".1%"),
            ],
        )
        .properties(width=520, height=195)
    )
    return chart, title, legend


def build_charts(
    tables: dict[str, pd.DataFrame],
    scope_rows: int,
    unknown_stay_rows: int,
    missing_lic_rows: int,
) -> tuple[dict[str, dict], dict[str, tuple[str, str]]]:
    """Builds all 8 Vega-Lite specs and crisp HTML card headers (R8, R11)."""
    d_param, s_param, d_sel = _screen1_params()
    items = {
        "price_bar": chart_price_by_district(tables["district_overview"], d_param, s_param, d_sel),
        "price_demand": chart_price_vs_demand(tables["district_overview"], d_param, s_param, d_sel),
        "supply_map": chart_supply_map(tables["district_pie_map"], d_param, s_param, d_sel),
        "segment_heat": chart_segment_heatmap(tables["segment_matrix"], d_param, s_param, d_sel),
        "pro_lollipop": chart_pro_host_lollipop(tables["district_overview"], d_param, s_param, d_sel),
        "min_nights_hist": chart_min_nights_histogram(tables["min_nights_hist"], unknown_stay_rows),
        "price_boxplot": chart_price_boxplot(tables["price_boxplot_stats"]),
        "licence_stacked": chart_licence_stacked_bar(tables["licence_mix"], scope_rows, missing_lic_rows),
    }
    specs: dict[str, dict] = {}
    headers: dict[str, tuple[str, str]] = {}
    for k, (chart, title, subtitle) in items.items():
        cfg = {**CHART_CONFIG, "view": {"fill": "#FAF8EE", "stroke": MARIGOLD}} if k == "supply_map" else CHART_CONFIG
        specs[k] = chart.configure(**cfg).to_dict()
        headers[k] = (title, subtitle)
    return specs, headers


def render_html(
    specs: dict[str, dict],
    headers: dict[str, tuple[str, str]],
    kpi_df: pd.DataFrame,
    latest_date: pd.Timestamp,
    total_rows: int,
    scope_rows: int,
    unknown_stay_rows: int,
    missing_lic_rows: int,
) -> str:
    """Renders the 2-screen zero-scroll dashboard HTML (R8–R11; DESIGN.md §2–§5)."""
    districts = sorted([d for d in kpi_df["district"].unique() if d != "All"])
    district_checks = "\n".join(
        f'<label class="ms-opt"><input type="checkbox" class="dist-cb" value="{html.escape(d)}" checked> {html.escape(d)}</label>'
        for d in districts
    )
    kpi_lookup = {
        f"{r['district']}|{r['strategy_filter']}": {
            "active_priced": int(r["active_priced_listings"]),
            "median_price": None if pd.isna(r["median_price"]) else float(r["median_price"]),
            "pro_share": None if pd.isna(r["pro_share_pct"]) else float(r["pro_share_pct"]),
            "pro_listings": int(r["pro_listings"]),
            "total_scope": int(r["total_scope_listings"]),
        }
        for _, r in kpi_df.iterrows()
    }
    init_kpi = kpi_lookup["All|All"]
    header_fields = {}
    for k, (t, leg) in headers.items():
        header_fields[f"{k}_title"] = html.escape(t)
        header_fields[f"{k}_leg"] = leg

    return PAGE_HTML.format(
        source=html.escape(DATA_SOURCE),
        latest=f"{latest_date:%d/%m/%Y}",
        total_rows=f"{total_rows:,}".replace(",", " "),
        scope_rows=f"{scope_rows:,}".replace(",", " "),
        unknown_stay=f"{unknown_stay_rows:,}".replace(",", " "),
        missing_lic=f"{missing_lic_rows:,}".replace(",", " "),
        district_checks=district_checks,
        init_active=f"{init_kpi['active_priced']:,}".replace(",", " "),
        init_price=f"{init_kpi['median_price']:.0f} €",
        init_pro=f"{init_kpi['pro_share']:.1f}%",
        specs=json.dumps(specs, ensure_ascii=False),
        kpi_lookup=json.dumps(kpi_lookup, ensure_ascii=False),
        locale=json.dumps(FORMAT_LOCALE),
        **header_fields,
    )


def build_dashboard(listings: pd.DataFrame, folder: Path) -> None:
    """Writes dashboard/data/*.json and dashboard/index.html from listings (R10)."""
    tables = build_tables(listings)
    write_tables(tables, folder / "data")
    geo_src = Path(__file__).resolve().parent / "barcelona_districts.json"
    if geo_src.exists():
        (folder / "data" / "barcelona_districts.json").write_text(
            geo_src.read_text(encoding="utf-8"), encoding="utf-8"
        )
    scope = listings[listings["in_investment_scope"]]
    scope_rows = int(scope.shape[0])
    unknown_stay_rows = int((scope["strategy"] == "Unknown min stay").sum())
    missing_lic_rows = int((scope["licence_category"] == "Missing / Unlisted").sum())
    specs, headers = build_charts(tables, scope_rows, unknown_stay_rows, missing_lic_rows)
    page = render_html(
        specs=specs,
        headers=headers,
        kpi_df=tables["kpi_summary"],
        latest_date=listings["last_review"].max(),
        total_rows=len(listings),
        scope_rows=scope_rows,
        unknown_stay_rows=unknown_stay_rows,
        missing_lic_rows=missing_lic_rows,
    )
    (folder / "index.html").write_text(page, encoding="utf-8")


PAGE_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Barcelona Airbnb Investment Monitor</title>
<script src="https://cdn.jsdelivr.net/npm/vega@6.1.2"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-lite@6.4.1"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-embed@7.0.2"></script>
<style>
  :root {{
    --bg:#FBF9F1; --card:#FFFFFF; --ink:#161032; --muted:#4A4458;
    --border-warm:#FFC53A; --border-control:#B26700; --border-tab:#C7C4CC;
    --accent:#E06D06; --accent-2:#B26700; --shadow:0 2px 6px rgba(22,16,50,0.08);
  }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin:0; height:100%; background:var(--bg); color:var(--ink);
                font-family: system-ui, -apple-system, "Segoe UI", sans-serif; overflow:hidden; }}
  .app {{ height:100vh; display:flex; flex-direction:column; padding:8px 14px 8px; gap:8px; }}

  /* Single unified top header bar: Title + View Dropdown | Filters | 3 KPIs */
  .top-bar {{ display:grid; grid-template-columns: 2.2fr 0.95fr 0.95fr 0.85fr 0.85fr 0.85fr; gap:8px; flex-shrink:0; }}
  .top-bar.is-detail {{ grid-template-columns: 2.2fr 1fr 1fr 1fr; }}
  .title-card, .filter-card, .kpi-card, .card {{
    background:var(--card); border-radius:10px; box-shadow:var(--shadow);
  }}
  .title-card {{ padding:5px 12px; border:3.5px solid var(--border-warm); display:flex; align-items:center; justify-content:space-between; gap:10px; }}
  .title-text h1 {{ font-size:15.5px; margin:0; font-weight:750; letter-spacing:-0.01em; color:var(--ink); line-height:1.15; }}
  .meta {{ font-size:10.5px; color:var(--muted); margin-top:2px; }}
  .view-switch {{ display:flex; flex-direction:column; gap:2px; flex-shrink:0; }}
  .view-switch label {{ font-size:10px; font-weight:700; color:var(--muted); text-transform:uppercase; letter-spacing:0.04em; }}
  .view-switch select {{ font:inherit; font-size:12px; font-weight:500; padding:3px 8px; border:1.5px solid #B8B4C0;
                         border-radius:6px; background:#EAE8EE; color:var(--ink); cursor:pointer; }}

  .filter-card {{ padding:5px 10px; display:flex; flex-direction:column; justify-content:center; gap:2px;
                  border:3.5px solid var(--border-warm); }}
  .filter-card label {{ font-size:10px; font-weight:700; color:var(--muted); text-transform:uppercase; letter-spacing:0.04em; }}
  .filter-card select {{ font:inherit; font-size:12px; font-weight:500; padding:3px 6px; border:1.5px solid #B8B4C0;
                         border-radius:6px; background:#EAE8EE; color:var(--ink); cursor:pointer; }}
  .ms-wrap {{ position:relative; }}
  .ms-btn {{ width:100%; display:flex; align-items:center; justify-content:space-between; gap:6px;
             font:inherit; font-size:12px; font-weight:500; padding:3px 8px; border:1.5px solid #B8B4C0;
             border-radius:6px; background:#EAE8EE; color:var(--ink); cursor:pointer; text-align:left; }}
  .ms-caret {{ font-size:10px; color:var(--muted); }}
  .ms-menu {{ position:absolute; top:calc(100% + 4px); left:0; min-width:195px; max-height:290px; overflow-y:auto;
              background:#FFFFFF; border:2px solid var(--border-warm); border-radius:8px; padding:6px 8px;
              box-shadow:0 8px 20px rgba(22,16,50,0.16); z-index:50; display:flex; flex-direction:column; gap:3px; }}
  .ms-menu[hidden] {{ display:none; }}
  .ms-opt {{ display:flex; align-items:center; gap:6px; font-size:11.5px; color:var(--ink); cursor:pointer;
             padding:2px 3px; border-radius:4px; text-transform:none !important; letter-spacing:0 !important; font-weight:500 !important; }}
  .ms-opt:hover {{ background:#FAF7F2; }}
  .ms-all {{ font-weight:700 !important; }}
  .ms-sep {{ height:1px; background:#EFECE4; margin:2px 0; }}
  .kpi-card {{ padding:5px 10px; display:flex; flex-direction:column; justify-content:center;
               border:3.5px solid var(--border-warm); }}
  .kpi-label {{ font-size:10.5px; color:var(--muted); font-weight:600; }}
  .kpi-value {{ font-size:20px; font-weight:750; line-height:1.1; margin-top:1px; color:var(--ink); }}
  .kpi-sub {{ font-size:10px; color:var(--muted); }}
  .s2-only[hidden], .s1-only[hidden] {{ display:none !important; }}

  main {{ flex:1; min-height:0; }}
  section {{ height:100%; display:flex; flex-direction:column; gap:8px; }}
  section[hidden] {{ display:none; }}

  /* Screen 1: Row 2 (3 cards, wider map slot) | Row 3 (2 cards) */
  .row2 {{ display:grid; grid-template-columns: 0.95fr 1.05fr 1.25fr; gap:8px; flex:1; min-height:0; }}
  .row3 {{ display:grid; grid-template-columns: 1.45fr 1fr; gap:8px; flex:1; min-height:0; }}

  .card {{ padding:6px 10px 6px; overflow:hidden; display:flex; flex-direction:column; align-items:stretch;
           border:3.5px solid var(--border-warm); position:relative; min-height:0; min-width:0; }}
  .card-head {{ flex-shrink:0; margin-bottom:2px; padding-right:22px; position:relative; z-index:2; background:var(--card); }}
  .card-title {{ font-size:13px; font-weight:700; color:var(--ink); line-height:1.2; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .card-legend {{ display:flex; flex-wrap:wrap; align-items:center; gap:6px 10px; font-size:10px; color:var(--muted); line-height:1.2; margin-top:3px; }}
  .leg-item {{ display:inline-flex; align-items:center; gap:4px; white-space:nowrap; }}
  .leg-mark {{ display:inline-block; flex-shrink:0; }}
  .leg-ramp {{ display:inline-flex; border:1px solid #C7C4CC; border-radius:2px; overflow:hidden; }}
  .leg-step {{ width:9px; height:9px; display:inline-block; }}

  /* Crucial: position:absolute inset:0 + .chart-wrapper sizing guarantees SVG fits 100% inside flex slot */
  .chart-slot {{ flex:1; min-height:0; min-width:0; position:relative; overflow:hidden; }}
  .chart-slot .vega-embed {{ position:absolute !important; inset:0; width:100%; height:100%; display:flex !important;
                             align-items:center; justify-content:center; }}
  .chart-slot .chart-wrapper {{ width:100%; height:100%; display:flex; align-items:center; justify-content:center;
                                min-height:0; min-width:0; }}
  .chart-slot .vega-embed svg.marks {{ width:100% !important; height:100% !important; max-width:100% !important; max-height:100% !important; display:block; }}
  .card .vega-embed details {{ position:fixed; top:auto; display:none; }}
  .card:hover .vega-embed details {{ display:block; position:absolute; top:2px !important; right:2px !important; opacity:0.65; z-index:4; }}

  /* Screen 2: 2-column specialized split + compact takeaway strip */
  .s2-grid {{ display:grid; grid-template-columns: 1fr 1fr; gap:8px; flex:1; min-height:0; }}
  .s2-left {{ display:grid; grid-template-rows: 1fr 1fr; gap:8px; min-height:0; }}
  .takeaways {{ display:grid; grid-template-columns: 1fr 1fr; gap:8px; flex-shrink:0; }}
  .note-box {{ background:var(--card); border:3.5px solid var(--border-warm);
               border-radius:10px; padding:6px 12px; font-size:11px; color:var(--ink); line-height:1.3; box-shadow:var(--shadow); }}
  .note-box strong {{ color:var(--accent); }}
</style>
</head>
<body>
<div class="app">
  <header class="top-bar" id="top-bar">
    <div class="title-card">
      <div class="title-text">
        <h1>Barcelona Airbnb Investment Monitor</h1>
        <div class="meta">Source: {source} · Latest review: {latest} · {total_rows} listings ({scope_rows} in scope)</div>
      </div>
      <div class="view-switch">
        <label for="screen-select">Dashboard Screen</label>
        <select id="screen-select">
          <option value="overview">1. Market Overview</option>
          <option value="detail">2. 31-Night Strategy &amp; Licences</option>
        </select>
      </div>
    </div>

    <div class="filter-card s1-only">
      <label for="district-btn">Districts</label>
      <div class="ms-wrap" id="district-select">
        <button type="button" class="ms-btn" id="district-btn" aria-expanded="false">
          <span id="district-label">All districts</span>
          <span class="ms-caret">▾</span>
        </button>
        <div class="ms-menu" id="district-menu" hidden>
          <label class="ms-opt ms-all"><input type="checkbox" id="dist-all" checked> All districts</label>
          <div class="ms-sep"></div>
          {district_checks}
        </div>
      </div>
    </div>
    <div class="filter-card s1-only">
      <label for="strategy-select">Rental Strategy</label>
      <select id="strategy-select">
        <option value="All">All strategies</option>
        <option value="Short-term (&lt;31 nights)">Short-term (&lt;31 nights)</option>
        <option value="Mid-term (31+ nights)">Mid-term (31+ nights)</option>
      </select>
    </div>

    <div class="kpi-card s1-only">
      <div class="kpi-label">Active Priced Listings</div>
      <div class="kpi-value" id="kpi-active">{init_active}</div>
      <div class="kpi-sub">reviewed 12m · 20–2,000 €</div>
    </div>
    <div class="kpi-card s1-only">
      <div class="kpi-label">Median Nightly Price</div>
      <div class="kpi-value" id="kpi-price">{init_price}</div>
      <div class="kpi-sub">entire homes &amp; private rooms</div>
    </div>
    <div class="kpi-card s1-only">
      <div class="kpi-label">Professional Hosts (6+)</div>
      <div class="kpi-value" id="kpi-pro">{init_pro}</div>
      <div class="kpi-sub">share of scope listings</div>
    </div>

    <div class="kpi-card s2-only" hidden>
      <div class="kpi-label">Short-Term Entire Median</div>
      <div class="kpi-value">270 €</div>
      <div class="kpi-sub">&lt;31 nights · 22 median reviews</div>
    </div>
    <div class="kpi-card s2-only" hidden>
      <div class="kpi-label">Mid-Term Entire Median</div>
      <div class="kpi-value">101 €</div>
      <div class="kpi-sub">31+ nights · 1 median review</div>
    </div>
    <div class="kpi-card s2-only" hidden>
      <div class="kpi-label">Stay vs. Rate Correlation</div>
      <div class="kpi-value">ρ = -0.69</div>
      <div class="kpi-sub">Spearman on priced entire homes</div>
    </div>
  </header>

  <main>
    <section id="overview">
      <div class="row2">
        <div class="card">
          <div class="card-head"><div class="card-title">{price_bar_title}</div><div class="card-legend">{price_bar_leg}</div></div>
          <div class="chart-slot"><div id="price_bar"></div></div>
        </div>
        <div class="card">
          <div class="card-head"><div class="card-title">{price_demand_title}</div><div class="card-legend">{price_demand_leg}</div></div>
          <div class="chart-slot"><div id="price_demand"></div></div>
        </div>
        <div class="card">
          <div class="card-head"><div class="card-title">{supply_map_title}</div><div class="card-legend">{supply_map_leg}</div></div>
          <div class="chart-slot"><div id="supply_map"></div></div>
        </div>
      </div>

      <div class="row3">
        <div class="card">
          <div class="card-head"><div class="card-title">{segment_heat_title}</div><div class="card-legend">{segment_heat_leg}</div></div>
          <div class="chart-slot"><div id="segment_heat"></div></div>
        </div>
        <div class="card">
          <div class="card-head"><div class="card-title">{pro_lollipop_title}</div><div class="card-legend">{pro_lollipop_leg}</div></div>
          <div class="chart-slot"><div id="pro_lollipop"></div></div>
        </div>
      </div>
    </section>

    <section id="detail" hidden>
      <div class="s2-grid">
        <div class="s2-left">
          <div class="card">
            <div class="card-head"><div class="card-title">{min_nights_hist_title}</div><div class="card-legend">{min_nights_hist_leg}</div></div>
            <div class="chart-slot"><div id="min_nights_hist"></div></div>
          </div>
          <div class="card">
            <div class="card-head"><div class="card-title">{licence_stacked_title}</div><div class="card-legend">{licence_stacked_leg}</div></div>
            <div class="chart-slot"><div id="licence_stacked"></div></div>
          </div>
        </div>
        <div class="card">
          <div class="card-head"><div class="card-title">{price_boxplot_title}</div><div class="card-legend">{price_boxplot_leg}</div></div>
          <div class="chart-slot"><div id="price_boxplot"></div></div>
        </div>
      </div>
      <div class="takeaways">
        <div class="note-box">
          <strong>Data transparency:</strong> {missing_lic} scope listings lack a visible licence (kept as <em>Missing / Unlisted</em>) and {unknown_stay} omit <code>minimum_nights</code>. Mid-term stays generate fewer reviews per year, undercounting occupancy.
        </div>
        <div class="note-box">
          <strong>Decision takeaway:</strong> Nightly rates drop steeply with minimum stay (<strong>ρ = -0.69</strong>). Without an existing <code>HUT</code> tourist licence, underwriting must use the lower <strong>31+ night seasonal</strong> rate band (Deep Midnight).
        </div>
      </div>
    </section>
  </main>
</div>

<script>
const specs = {specs};
const kpiLookup = {kpi_lookup};
const options = {{ actions: {{ export: true, source: false, compiled: false, editor: false }}, renderer: "svg", formatLocale: {locale} }};
const screen1Views = {{}};
const screen1Keys = ["price_bar", "price_demand", "supply_map", "segment_heat", "pro_lollipop"];

for (const [id, spec] of Object.entries(specs)) {{
  vegaEmbed("#" + id, spec, options).then(res => {{
    if (screen1Keys.includes(id)) screen1Views[id] = res.view;
    const svg = document.querySelector("#" + id + " svg.marks");
    if (svg) svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
  }});
}}

function formatSpace(n) {{
  return n == null ? "—" : Math.round(n).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, " ");
}}

function getSelectedDistricts() {{
  const cbs = Array.from(document.querySelectorAll(".dist-cb"));
  const checked = cbs.filter(cb => cb.checked).map(cb => cb.value);
  return {{ allCount: cbs.length, checked }};
}}

function applyFilters() {{
  const {{ allCount, checked }} = getSelectedDistricts();
  const s = document.getElementById("strategy-select").value;
  const distAllCb = document.getElementById("dist-all");
  const labelEl = document.getElementById("district-label");

  let dParam;
  let kpiRow = null;
  if (checked.length === allCount) {{
    distAllCb.checked = true;
    labelEl.textContent = "All districts";
    dParam = ["All"];
    kpiRow = kpiLookup["All|" + s];
  }} else if (checked.length === 0) {{
    distAllCb.checked = false;
    labelEl.textContent = "None selected";
    dParam = [];
  }} else {{
    distAllCb.checked = false;
    labelEl.textContent = checked.length === 1 ? checked[0] : checked.length + " districts";
    dParam = checked;
    if (checked.length === 1) {{
      kpiRow = kpiLookup[checked[0] + "|" + s];
    }} else {{
      let activeSum = 0, proSum = 0, scopeSum = 0, priceWeighted = 0, priceWeight = 0;
      for (const d of checked) {{
        const r = kpiLookup[d + "|" + s];
        if (!r) continue;
        activeSum += r.active_priced || 0;
        proSum += r.pro_listings || 0;
        scopeSum += r.total_scope || 0;
        if (r.median_price != null && r.active_priced > 0) {{
          priceWeighted += r.median_price * r.active_priced;
          priceWeight += r.active_priced;
        }}
      }}
      kpiRow = {{
        active_priced: activeSum,
        median_price: priceWeight > 0 ? priceWeighted / priceWeight : null,
        pro_share: scopeSum > 0 ? (proSum / scopeSum) * 100 : null,
      }};
    }}
  }}

  document.getElementById("kpi-active").textContent = kpiRow ? formatSpace(kpiRow.active_priced) : "—";
  document.getElementById("kpi-price").textContent = (kpiRow && kpiRow.median_price != null) ? Math.round(kpiRow.median_price) + " €" : "—";
  document.getElementById("kpi-pro").textContent = (kpiRow && kpiRow.pro_share != null) ? kpiRow.pro_share.toFixed(1) + "%" : "—";

  for (const view of Object.values(screen1Views)) {{
    view.signal("district_filter", dParam).signal("strategy_filter", s).runAsync();
  }}
}}

function switchScreen(screenId) {{
  const isDetail = screenId === "detail";
  document.getElementById("top-bar").classList.toggle("is-detail", isDetail);
  document.querySelectorAll(".s1-only").forEach(el => el.hidden = isDetail);
  document.querySelectorAll(".s2-only").forEach(el => el.hidden = !isDetail);
  document.querySelectorAll("main section").forEach(sec => sec.hidden = sec.id !== screenId);
  document.getElementById("screen-select").value = screenId;
  window.dispatchEvent(new Event("resize"));
}}

const distBtn = document.getElementById("district-btn");
const distMenu = document.getElementById("district-menu");
distBtn.addEventListener("click", e => {{
  e.stopPropagation();
  const next = !distMenu.hidden;
  distMenu.hidden = next;
  distBtn.setAttribute("aria-expanded", String(!next));
}});
document.addEventListener("click", e => {{
  if (!document.getElementById("district-select").contains(e.target)) {{
    distMenu.hidden = true;
    distBtn.setAttribute("aria-expanded", "false");
  }}
}});
document.getElementById("dist-all").addEventListener("change", e => {{
  document.querySelectorAll(".dist-cb").forEach(cb => cb.checked = e.target.checked);
  applyFilters();
}});
document.querySelectorAll(".dist-cb").forEach(cb => cb.addEventListener("change", applyFilters));
document.getElementById("strategy-select").addEventListener("change", applyFilters);
document.getElementById("screen-select").addEventListener("change", e => switchScreen(e.target.value));

const params = new URLSearchParams(location.search);
if (params.has("district")) {{
  const wanted = new Set(params.get("district").split(",").map(x => x.trim()));
  if (!wanted.has("All")) {{
    document.querySelectorAll(".dist-cb").forEach(cb => cb.checked = wanted.has(cb.value));
  }}
}}
if (params.has("strategy")) document.getElementById("strategy-select").value = params.get("strategy");
if (params.has("district") || params.has("strategy")) {{
  setTimeout(applyFilters, 600);
}}
if (location.hash === "#detail" || params.get("screen") === "detail") switchScreen("detail");
</script>
</body>
</html>
"""
