"""Acceptance tests for the dashboard files (SPECS.md §6, Dashboard; R7–R11)."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
INDEX_HTML = ROOT / "dashboard" / "index.html"
DASHBOARD_DATA_DIR = ROOT / "dashboard" / "data"
LISTINGS_PARQUET = ROOT / "processed" / "listings.parquet"

EXPECTED_TABLES = {
    "district_strategy_summary",
    "kpi_summary",
    "district_overview",
    "segment_matrix",
    "map_listings",
    "min_nights_hist",
    "price_boxplot_stats",
    "licence_mix",
}


@pytest.fixture(scope="module")
def index_html() -> str:
    if not INDEX_HTML.exists():
        pytest.fail(
            f"{INDEX_HTML.relative_to(ROOT)} does not exist. Run `python -m src.pipeline` first.",
            pytrace=False,
        )
    return INDEX_HTML.read_text(encoding="utf-8")


@pytest.mark.criterio("CA5")
def test_dashboard_files_and_url_data(index_html: str, dashboard_tables: dict):
    assert EXPECTED_TABLES.issubset(set(dashboard_tables))
    parquet_time = LISTINGS_PARQUET.stat().st_mtime
    generated = [INDEX_HTML, *DASHBOARD_DATA_DIR.glob("*.json")]
    older = [p.name for p in generated if p.stat().st_mtime < parquet_time]
    assert not older, f"Older than listings.parquet: {older}"

    assert not re.search(r'"values"\s*:', index_html), "A chart spec contains inline values"
    urls = re.findall(r'"url"\s*:\s*"([^"]+)"', index_html)
    assert urls, "No chart loads its data by URL"
    assert all(re.fullmatch(r"data/[\w-]+\.json", url) for url in urls), urls


@pytest.mark.criterio("CA6")
def test_source_date_and_totals_match(index_html: str, listings, dashboard_tables: dict):
    assert "Inside Airbnb" in index_html
    assert "18/09/2026" in index_html

    summary = dashboard_tables["district_strategy_summary"]
    assert int(summary["total_scope_listings"].sum()) == int(listings["in_investment_scope"].sum())

    lic = dashboard_tables["licence_mix"]
    assert int(lic["listings"].sum()) == int(listings["in_investment_scope"].sum())


@pytest.mark.criterio("CA7")
def test_two_screens_no_scroll_and_zero_chart_overlap(index_html: str):
    assert "overflow:hidden" in index_html
    assert "height:100vh" in index_html
    assert "district-select" in index_html and "strategy-select" in index_html

    match = re.search(r"const specs = (\{.*?\});", index_html, flags=re.S)
    assert match is not None
    specs = json.loads(match.group(1))
    assert set(specs) == {
        "price_bar", "price_demand", "segment_heat", "supply_map", "pro_lollipop",
        "min_nights_hist", "price_boxplot", "licence_stacked",
    }
