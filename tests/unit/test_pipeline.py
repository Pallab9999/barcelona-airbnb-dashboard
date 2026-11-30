"""Unit tests for src/pipeline.py (R1, R2) using synthetic malformed CSV inputs."""
from pathlib import Path

import pandas as pd
import pytest

from src.pipeline import build_listings_table, classify_licence

HEADER = (
    "id,name,host_id,host_profile_id,host_name,neighbourhood_group,neighbourhood,"
    "latitude,longitude,room_type,price,minimum_nights,number_of_reviews,last_review,"
    "reviews_per_month,calculated_host_listings_count,availability_365,"
    "number_of_reviews_ltm,license"
)

# Mimics trailing ;;, multi-line quoted name, outer-quoted row, and missing license/min_nights.
RAW_SAMPLE = "\n".join([
    HEADER + ";;",
    '101,"Sunny flat\nin Eixample",1,p1,Ana,Eixample,la Dreta,41.39,2.17,Entire home/apt,250,2,10,2026-09-01,1.0,1,120,5,HUTB-001;;',
    '"102,""Quiet room, Gracia"",2,p2,Pau,Gràcia,la Vila,41.40,2.15,Private room,95,31,4,2026-08-15,0.5,8,200,0,Exempt: seasonal";;',
    '103,"Unlisted loft",3,p3,Eva,Ciutat Vella,el Raval,41.38,2.17,Entire home/apt,3000,,0,,,3,50,0,;;',
    '104,"Hotel suite",4,p4,Leo,Eixample,el Fort Pienc,41.39,2.18,Hotel room,15,1,2,2026-06-01,0.2,10,300,1,Exempt: hotel;;',
])


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    path = tmp_path / "sample.csv"
    path.write_text(RAW_SAMPLE, encoding="utf-8")
    return path


def test_parse_malformed_csv_and_derived_flags(sample_csv: Path):
    df = build_listings_table(sample_csv)
    assert len(df) == 4
    assert df["strategy"].tolist() == [
        "Short-term (<31 nights)",
        "Mid-term (31+ nights)",
        "Unknown min stay",
        "Short-term (<31 nights)",
    ]
    assert df["licence_category"].tolist() == [
        "HUT tourist licence",
        "Exempt: seasonal",
        "Missing / Unlisted",
        "Exempt: hotel/other",
    ]
    assert df["host_scale"].tolist() == [
        "Single (1)",
        "Professional (6+)",
        "Small (2-5)",
        "Professional (6+)",
    ]
    assert df["active"].tolist() == [True, False, False, True]
    assert df["in_investment_scope"].tolist() == [True, True, True, False]
    assert df["valid_price"].tolist() == [True, True, False, False]


def test_classify_licence_variants():
    assert classify_licence("HUTB-012345") == "HUT tourist licence"
    assert classify_licence("ESFCTU-SEASONAL") == "Exempt: seasonal"
    assert classify_licence("Exempt") == "Exempt: hotel/other"
    assert classify_licence(None) == "Missing / Unlisted"
    assert classify_licence("ES-REG-99") == "Other registration"
