# TASKS · Barcelona Airbnb Investment Monitor

> **The task list, in small steps.** The agent proposes and executes one task at a time; a human team member verifies each deliverable and signs `Verified by:`.

## Iteration 1 · Exploratory data analysis (EDA) & Data Pipeline

- [x] **T1. Robust pipeline & derived features:** `src/pipeline.py` parses `../data/airbnb barcelona.csv` (`15,335` lines → `15,236` records), preserves all rows without listwise deletion, derives `strategy`, `licence_category`, `host_scale`, `active`, `in_investment_scope`, and `valid_price`, and writes `processed/listings.parquet` (`SPECS.md §3–§5; R1, R2; CA1, CA2`).
  - Agent: Implemented `src/pipeline.py` and `tests/unit/test_pipeline.py`. Verified via `.venv\Scripts\python -m src.pipeline` (wrote `processed/listings.parquet`: `15,236 × 25`) and `pytest` (`CA1`, `CA2`, plus 2 unit tests passed). Notebook: `notebooks/bitacora/2026-11-26_T1_pipeline.ipynb`.
  - Verified by:
- [x] **T2. Exploration module & field/segmentation checks:** `src/exploration.py` implements `profile_fields`, `check_segmentation`, `check_geography`, and `describe_price_and_demand` (`R3–R6; CA3, CA4`), documented on real data in `notebooks/bitacora/`.
  - Agent: Implemented `src/exploration.py` and verified `CA3` & `CA4` in `pytest` (`10` districts, `68` neighbourhoods, `0` out-of-bounds coords, Spearman `minimum_nights vs price = -0.691`). Notebook: `notebooks/bitacora/2026-11-26_T2_exploration.ipynb`.
  - Verified by:

## Iteration 2 · Audience, Message & Questions (Human-Owned)

- [x] **T3. Audience persona, message, action & questions P1–P6:** Defined **Carles Puig** (real-estate investment analyst), desktop platform, core message (31-night split + 59.3% professional host share), desired action (shortlist 1–2 districts + strategy), and P1–P6 in `SPECS.md §1–§2`.
  - Agent: Transferred and refined Carles Puig persona from initial draft into `SPECS.md §1–§2` with explicit message/action framing.
  - Verified by: Axel Champredon · Obada Chaar · Pallab Mondal

## Iteration 3 · Reflection & Adjustment Loop (Human-Owned)

- [x] **T4. Reflection on data gaps vs. investor needs:** Documented in `SPECS.md §7 & §9` that purchase prices/yields are out of scope (CSV has nightly price & reviews only), rejected the 53.8% `dropna()` row loss from the first draft, and added explicit `"Missing / Unlisted"` and `"Unknown min stay"` tags (`R2, R7`).
  - Agent: Recorded human decisions in `SPECS.md §9` and `AGENTS.md §7`.
  - Verified by: Axel Champredon · Obada Chaar · Pallab Mondal

## Iteration 4 · Chart Selection & Low-Fi Structure (Human-Owned)

- [x] **T5. Two-frame non-overlapping chart architecture:** Specified 1-frame no-scroll layout in `DESIGN.md §4`: Screen 1 (`3 KPIs + 2 dropdowns + 5 charts`: Horizontal Bar, Bubble Scatter, Annotated Heatmap Matrix, Dot Map, Lollipop Chart) and Screen 2 (`3 distinct chart types with 0 overlap`: Spike Histogram, Price Box Plot, 100% Stacked Bar + 2 short takeaway callouts), adopting course perception/Gestalt/accessibility rules in `DESIGN.md §3`.
  - Agent: Captured human chart/layout selections and adopted course rules in `DESIGN.md`.
  - Verified by: Axel Champredon · Obada Chaar · Pallab Mondal

## Iteration 5 · Interaction & Acceptance Tests

- [x] **T6. Acceptance test suite (`CA1–CA7`):** Update `tests/conftest.py` and `tests/acceptance/` (`test_data.py`, `test_exploration.py`, `test_dashboard.py`) so every criterion in `SPECS.md §6` has an automated test verified by `python scripts/traceability.py`.
  - Agent: Updated `tests/conftest.py` and all three acceptance test files covering `CA1–CA7`. Verified `python scripts/traceability.py` -> `All criteria (7) have at least one test.` and `pytest -v` -> `14 passed`.
  - Verified by:

## Iteration 6 · Implementation & Delivery

- [x] **T7. Pre-aggregated JSON tables (`src/dashboard_data.py`):** Generate the 8 compact tables in `dashboard/data/*.json` (`district_strategy_summary`, `kpi_summary`, `district_overview`, `segment_matrix`, `map_listings`, `min_nights_hist`, `price_boxplot_stats`, `licence_mix`) plus unit tests (`R7, R8; CA5, CA6`).
  - Agent: Implemented `src/dashboard_data.py` and `tests/unit/test_dashboard_data.py` (4 unit tests passed). Generated all 8 JSON files (`15,032` scope listings, `8,923` active priced, `214 €` median price, `59.1%` pro share).
  - Verified by:
- [x] **T8. Two-screen Vega-Altair dashboard (`src/dashboard.py`):** Build `dashboard/index.html` with interactive Screen 1 filters (`District`, `Strategy`), linked click-to-highlight, dynamic data-driven titles, Screen 2 specialized 3-chart layout, and strict zero-scroll fit at `1440×900` (`R8–R11; CA5–CA7`).
  - Agent: Implemented `src/dashboard.py` (fixed Altair schema validation for `fontWeight`, lollipop stem sorting, and inline-free histogram axis/rule) and `tests/unit/test_dashboard_page.py`. Verified `14 passed` across unit and acceptance tests (`CA5–CA7`) and launched local server on port 8000 for human visual inspection.
  - Verified by:

## Iteration 7 · Reflections & Final Submission Package

- [x] **T9. Visual verification, human reflections & Campus Virtual zip:** Inspect both screens locally in browser, complete `README.md` (team names, AI disclosure, one-page summary for Carles Puig) and Part 7 reflections, sign all `Verified by:` lines, and package `DashboardTaskAxelChampredonObadaChaarPallabMondal.zip`.
  - Agent: Consolidated Parts 1–7 into `Barcelona_Airbnb_Dashboard_Report.ipynb` (including all team reflections), synced `SPECS.md`/`DESIGN.md`/`ARCHITECTURE.md` with the final District Pie-Bubble Map, multi-select Districts checkbox dropdown, softer `#F7ECC0` heatmap yellow, uniform Marigold card borders, and grey dropdowns, deployed to GitHub Pages, and packaged `DashboardTaskAxelChampredonObadaChaarPallabMondal.zip`.
  - Verified by: Axel Champredon · Obada Chaar · Pallab Mondal
