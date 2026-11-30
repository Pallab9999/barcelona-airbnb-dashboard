"""Unit tests for src/dashboard.py (R8–R11; DESIGN.md) on synthetic tables."""
import json
import re
from pathlib import Path

import pandas as pd

from src.dashboard import build_dashboard


def _sample_listings() -> pd.DataFrame:
    return pd.DataFrame({
        "neighbourhood_group": ["Eixample", "Eixample", "Gràcia", "Gràcia"],
        "neighbourhood": ["la Dreta", "el Fort Pienc", "la Vila", "la Salut"],
        "latitude": [41.39, 41.395, 41.40, 41.41],
        "longitude": [2.17, 2.18, 2.15, 2.16],
        "room_type": ["Entire home/apt", "Entire home/apt", "Private room", "Entire home/apt"],
        "price": [250.0, 110.0, 75.0, 200.0],
        "minimum_nights": [2, 31, 3, None],
        "number_of_reviews_ltm": [12, 3, 5, 0],
        "last_review": pd.to_datetime(["2026-09-18", "2026-08-01", "2026-07-01", None]),
        "strategy": [
            "Short-term (<31 nights)",
            "Mid-term (31+ nights)",
            "Short-term (<31 nights)",
            "Unknown min stay",
        ],
        "licence_category": [
            "HUT tourist licence",
            "Exempt: seasonal",
            "Missing / Unlisted",
            "Missing / Unlisted",
        ],
        "host_scale": ["Professional (6+)", "Single (1)", "Small (2-5)", "Professional (6+)"],
        "active": [True, True, True, False],
        "in_investment_scope": [True, True, True, True],
        "valid_price": [True, True, True, True],
    })


def test_build_dashboard_writes_two_screens_and_url_charts(tmp_path: Path):
    build_dashboard(_sample_listings(), tmp_path)
    page = (tmp_path / "index.html").read_text(encoding="utf-8")

    assert "Inside Airbnb" in page and "18/09/2026" in page
    assert "overflow:hidden" in page
    assert not re.search(r'"values"\s*:', page)
    urls = set(re.findall(r'"url"\s*:\s*"([^"]+)"', page))
    assert urls and all((tmp_path / url).exists() for url in urls)
    kpi = json.loads((tmp_path / "data" / "kpi_summary.json").read_text(encoding="utf-8"))
    assert any(row["district"] == "All" and row["strategy_filter"] == "All" for row in kpi)
