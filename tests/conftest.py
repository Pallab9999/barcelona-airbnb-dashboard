"""Shared fixtures: the pipeline outputs (SPECS.md §4).

- `processed/listings.parquet`: cleaned, typed listing-level table (R1, R2).
- `dashboard/data/*.json`: pre-aggregated tables loaded by the dashboard (R7, R8).
"""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "processed"
DASHBOARD_DATA_DIR = ROOT / "dashboard" / "data"


def _require(path: Path) -> Path:
    """Fails the test with a hint if a pipeline output is missing (R10)."""
    if not path.exists():
        pytest.fail(
            f"{path.relative_to(ROOT)} does not exist. Run `python -m src.pipeline` first.",
            pytrace=False,
        )
    return path


def _read_parquet(name: str) -> pd.DataFrame:
    """Reads a cleaned table from processed/ (SPECS.md §4)."""
    return pd.read_parquet(_require(PROCESSED_DIR / f"{name}.parquet"))


def _read_json(name: str) -> pd.DataFrame:
    """Reads an aggregated table from dashboard/data/ (R8)."""
    return pd.read_json(_require(DASHBOARD_DATA_DIR / f"{name}.json"))


@pytest.fixture(scope="session")
def listings() -> pd.DataFrame:
    return _read_parquet("listings")


@pytest.fixture(scope="session")
def dashboard_tables() -> dict[str, pd.DataFrame]:
    """All JSON tables in dashboard/data/, keyed by file name without extension (R8)."""
    paths = sorted(_require(DASHBOARD_DATA_DIR).glob("*.json"))
    return {path.stem: _read_json(path.stem) for path in paths}
