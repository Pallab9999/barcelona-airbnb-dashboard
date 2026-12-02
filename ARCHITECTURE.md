# ARCHITECTURE · Barcelona Airbnb Investment Monitor

> **How it is built.** The team writes and owns this architecture; the agent implements strictly within these module boundaries.

## 1. Data flow

```
../data/airbnb barcelona.csv (read-only, 15,335 physical lines)
        │
        ▼  src/pipeline.py (R1, R2) — robust CSV record parser + derived flags
processed/listings.parquet (15,236 unique listings, 25 columns)
        │
        ├──▶ src/exploration.py (R3–R6) — read-only EDA metrics & checks
        │          ▲
        │          └── notebooks/bitacora/*.ipynb (audit & findings)
        │
        └──▶ src/dashboard_data.py (R7, R8) — 6 pre-aggregated JSON tables
                   │
                   ▼  dashboard/data/*.json
             src/dashboard.py (R8–R11) — Vega-Altair 2-screen specs + HTML
                   │
                   ▼
             dashboard/index.html (Screen 1: Overview | Screen 2: 31-Night Cliff)
```

- Single entry point: `python -m src.pipeline` (or `uv run python -m src.pipeline`) rebuilds `processed/listings.parquet`, all `dashboard/data/*.json` files, and `dashboard/index.html` in one deterministic pass.

## 2. Folders

| Folder | Contents |
| --- | --- |
| `../data/` | Raw CSV (`airbnb barcelona.csv`), read-only |
| `processed/` | Generated `listings.parquet` intermediate table (not manually edited) |
| `src/` | All production Python modules (`pipeline.py`, `exploration.py`, `dashboard_data.py`, `dashboard.py`) |
| `dashboard/` | Generated `index.html` and `dashboard/data/*.json` |
| `tests/acceptance/` | Acceptance tests verifying `CA1–CA6` from `SPECS.md` |
| `tests/unit/` | Unit tests for parsing, derived rules, aggregation, and HTML structure |
| `notebooks/bitacora/` | Task-by-task audit notebooks documenting prompts, principles, reasoning, code diffs, and real outputs |
| `scripts/` | Traceability checker (`traceability.py`) linking `SPECS.md` criteria to pytest markers |

## 3. Modules and responsibilities

| Module | Does | Does NOT do |
| --- | --- | --- |
| `src/pipeline.py` | Reconstructs multi-line/quoted CSV records, applies explicit dtypes, computes derived columns (`strategy`, `licence_category`, `host_scale`, `active`, `in_investment_scope`, `valid_price`), writes `processed/listings.parquet`, invokes `build_dashboard()` | Does not drop rows with missing `license` or `last_review`; does not hardcode KPI figures; does not build Altair specs |
| `src/exploration.py` | Pure read-only profiling and check functions (`profile_fields`, `check_segmentation`, `check_geography`, `describe_price_and_demand`) returning DataFrames/dicts | Does not mutate `listings.parquet` or write dashboard files |
| `src/dashboard_data.py` | Computes the compact pre-aggregated tables (`district_strategy_summary`, `kpi_summary`, `district_overview`, `segment_matrix`, `map_listings`, `district_pie_map`, `min_nights_hist`, `price_boxplot_stats`, `licence_mix`) and writes `dashboard/data/*.json` | Does not generate HTML/Vega-Lite specs or alter raw data |
| `src/dashboard.py` | Builds the 8 Vega-Altair chart specs referencing `data/*.json` via `alt.UrlData`, formats KPIs/titles from computed tables, and writes the 2-frame no-scroll `dashboard/index.html` | Does not embed full-dataset raw rows inline; does not compute aggregations that belong in `dashboard_data.py` |

## 4. Dependencies

| Library | Purpose |
| --- | --- |
| `pandas` | DataFrame parsing, grouping, quantile/Spearman statistics |
| `pyarrow` | Fast typed Parquet I/O (`processed/listings.parquet`) |
| `altair` | Declarative Vega-Lite 6 chart specifications and interactive parameter bindings |
| `pytest` | Automated unit and acceptance testing with `@pytest.mark.criterio("CA…")` |
| `nbformat` | Programmatic creation and execution verification of bitácora notebooks |

## 5. Performance

- `15,236` records parse and write to Parquet in under 1 second.
- All heavy grouping (medians, quartiles, Spearman $\rho$, segment counts, licence shares) is pre-calculated once in Python (`src/dashboard_data.py`) into small JSON files (`< 200` rows each, except `map_listings.json` holding compact spatial coordinates for active scope points).
- Browser interaction (`District` and `Strategy` dropdowns, click-to-highlight) runs client-side in Vega-Lite with zero backend server calls.

## 6. What is protected

- Raw data (`../data/airbnb barcelona.csv`) is strictly read-only.
- The agent never modifies `SPECS.md`, `DESIGN.md`, `ARCHITECTURE.md`, or `tests/acceptance/` without explicit team review and approval.
