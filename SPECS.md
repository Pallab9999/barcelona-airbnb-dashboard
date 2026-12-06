# SPECS · Barcelona Airbnb Investment Monitor

> **What we are building.** The team writes and owns this specification; the coding agent reads it to plan tasks and generate code, and does not modify it without team approval.

## 1. Objective

Help a real-estate investment analyst at a mid-sized Barcelona fund decide **which 1–2 districts** to target for acquiring 5–10 residential flats and **which rental strategy** (short-term `< 31` nights vs. mid-term `31+` nights) to underwrite, backed by transparent price, demand, competition, and licensing evidence.

The dashboard has **two single-viewport screens (frames)** that fit on one desktop monitor with **zero vertical or horizontal scrolling** and minimal prose:
- **Screen 1 (Global Overview):** Market-wide supply, pricing, demand, geography, and host competition across Barcelona's 10 districts (3 KPIs, 2 dropdown filters, 5 complementary charts).
- **Screen 2 (Specialized Case — The 31-Night Regulatory Cliff):** Deep-dive into how Barcelona's 31-night threshold splits pricing, within-district price spread, and licensing compliance across short-term vs. mid-term listings (3 distinct chart types with **zero chart-type overlap** with Screen 1).

## 2. Users and questions

- **Audience / Persona:** **Carles Puig, 36**, market analyst at a mid-sized real-estate investment fund in Barcelona.
- **Chart literacy:** High — reads medians, percentiles, box plots, and scatter plots daily in financial models, though not a visualization specialist and short on time.
- **Platform and frequency:** Desktop PC (`1920×1080` / `1440×900` wide screen, mouse and keyboard), used monthly for a 1–2 hour screening session plus a quick check on each new quarterly snapshot.
- **Knowledge gap:** Strong in real-estate finance, less familiar with Inside Airbnb mechanics (why `availability_365` is unreliable, why reviews are a lower-bound demand proxy, and what Barcelona `license` codes mean).
- **Core message:** Barcelona is not one Airbnb market — it is split by the 31-night rule into a high-rate/high-turnover tourist market and a lower-rate seasonal market, while **59.3% of all listings (9,042 of 15,236)** are operated by professional hosts (`6+` listings) concentrated in Eixample and Ciutat Vella.
- **Desired action:** Shortlist 1–2 target districts and select a primary rental strategy (HUT short-term vs. seasonal mid-term) to take into Monday's investment committee memo.

**Questions (from Carles's perspective):**

- **P1 (Screen 1):** Which districts command the highest median nightly price?
- **P2 (Screen 1):** Which districts balance high nightly price with strong booking demand (12-month reviews)?
- **P3 (Screen 1):** Where inside the city and districts is active supply geographically clustered?
- **P4 (Screen 1):** How does supply distribute across districts and property/licence types, and am I competing against individual owners or professional operators (`6+` listings)?
- **P5 (Screen 2):** How sharply does the 31-night minimum-stay threshold split the market, and what is the true within-district nightly price spread (IQR, median, extremes) under each strategy?
- **P6 (Screen 2):** What share of listings in each district hold a valid `HUT` tourist licence vs. `Exempt: seasonal` or `Missing / Unlisted` registration, and can a non-HUT flat realistically pivot to mid-term rentals?

## 3. Inputs

Raw dataset: `../data/airbnb barcelona.csv` (Inside Airbnb Barcelona snapshot; latest `last_review` = `2026-09-18`; observed snapshot data only, no forecasts). Read-only source file.

| File name | Description | Parsing & quality issues (exact observed counts) |
| --- | --- | --- |
| `airbnb barcelona.csv` (`15,335` physical lines → `15,236` logical records, `19` columns) | Listing-level snapshot of Barcelona Airbnb supply (`id`, `name`, `host_id`, `host_profile_id`, `host_name`, `neighbourhood_group`, `neighbourhood`, `latitude`, `longitude`, `room_type`, `price`, `minimum_nights`, `number_of_reviews`, `last_review`, `reviews_per_month`, `calculated_host_listings_count`, `availability_365`, `number_of_reviews_ltm`, `license`) | **1. Malformed CSV framing:** standard `pd.read_csv` fails (`Expected 19 fields...`). Every line ends with stray `;;`, lines with commas in `name` are double-wrapped in outer quotes with doubled inner quotes, `4` rows have a stray `" ", `, and `99` physical lines are multi-line `name` continuations. Reconstructing records by numeric `id` prefix parses all `15,236` records with `0` unparseable rows and `0` duplicate `id`s.<br>**2. Missing values (do NOT drop whole rows):** `license` missing in `5,466` (`35.9%`); `last_review` & `reviews_per_month` missing in `3,301` (`21.7%`, never-reviewed listings); `price` missing in `2,626` (`17.2%`); `minimum_nights` missing in `2,045` (`13.4%`). Dropping all incomplete rows would erase `8,190` listings (`53.8%`) and hide unlicensed/unreviewed supply.<br>**3. Price skew & extremes:** `price` ranges `13 €` to `11,245 €` (median `191 €`, mean `253.5 €`): `14` rows `< 20 €`, `129` rows `> 2,000 €`, `0` rows `<= 0`.<br>**4. Scope noise:** `204` listings are `Shared room` (`125`) or `Hotel room` (`79`), outside residential flat-investment scope (`Entire home/apt`: `10,602`, `Private room`: `4,430`).<br>**5. Dormant & uninformative fields:** `5,298` rows have `number_of_reviews_ltm == 0`; `availability_365` (`3,499` zeros, `512` at `365`) conflates booked nights with host-blocked calendars.<br>**6. Geography:** `10` districts (`neighbourhood_group`), `68` neighbourhoods (`neighbourhood`); all coordinates fall inside Barcelona (`lat` `41.35178–41.45638`, `lon` `2.09241–2.22089`). |

## 4. Outputs

- `processed/listings.parquet`: cleaned, typed listing-level table written by the pipeline (`15,236` rows, original fields + derived analytical flags/categories, zero silent row drops).
- `dashboard/data/*.json`: pre-aggregated JSON tables (one per chart or KPI group) referenced by URL (`alt.UrlData`) from the dashboard; never raw full-dataset dumps.
- `dashboard/index.html`: self-contained 2-screen Vega-Altair dashboard (`Screen 1: Overview`, `Screen 2: 31-Night Strategy & Licences`) viewable locally on a desktop screen without scrolling.

## 5. Requirements

### Data & Cleaning

- **R1 (Robust CSV parsing):** The pipeline reads `airbnb barcelona.csv`, strips trailing `;;`, rejoins multi-line listing names onto records starting with a numeric `id`, unwraps outer-quoted CSV rows and `" ", ` artifacts, and writes all `15,236` unique listings with explicit dtypes (`id`, `host_id` string; `price`, `latitude`, `longitude`, `reviews_per_month` float; count/day columns nullable `Int64`; `last_review` date).
- **R2 (Preserve missingness instead of listwise deletion):** The pipeline keeps all `15,236` records in `listings.parquet` and adds derived columns:
  - `strategy`: `"Short-term (<31 nights)"` if `minimum_nights < 31`; `"Mid-term (31+ nights)"` if `minimum_nights >= 31`; `"Unknown min stay"` if `minimum_nights` is missing.
  - `licence_category`: `"HUT tourist licence"` if `license` contains `HUTB` (case-insensitive, hyphens stripped); `"Exempt: seasonal"` if it contains `SEASONAL`; `"Exempt: hotel/other"` if it contains `EXEMPT`; `"Missing / Unlisted"` if `license` is missing; `"Other registration"` otherwise.
  - `host_scale`: `"Single (1)"` if `calculated_host_listings_count == 1`; `"Small (2-5)"` if `2..5`; `"Professional (6+)"` if `>= 6`.
  - `active`: `number_of_reviews_ltm > 0` (`bool`).
  - `in_investment_scope`: `room_type` in `("Entire home/apt", "Private room")` (`bool`).
  - `valid_price`: `price` not null and `20 <= price <= 2000` (`bool`).

### Exploration (`src/exploration.py`)

- **R3 (`profile_fields(df)`):** Returns one row per column with `column`, `dtype`, `missing`, `missing_pct` (1 decimal), `distinct`, `min`, and `max` (numeric/date only).
- **R4 (`check_segmentation(df)`):** Verifies counts across `room_type`, `strategy`, `licence_category`, and `host_scale`, confirming all `15,236` rows are accounted for without silent loss.
- **R5 (`check_geography(df)`):** Verifies `10` districts, `68` neighbourhoods, zero missing coordinates, and zero rows outside Barcelona's bounding box (`lon` `2.05–2.23`, `lat` `41.31–41.47`).
- **R6 (`describe_price_and_demand(df)`):** Computes median, IQR, 1.5×IQR upper fence, and count outside `20–2,000 €` for `price`, plus Spearman $\rho$ between `price`, `minimum_nights`, `number_of_reviews_ltm`, `availability_365`, and `calculated_host_listings_count`.

### Dashboard & Aggregations

- **R7 (Investment-scope aggregates):** Screen 1 KPIs, price rankings, price-vs-demand bubbles, and Screen 2 price box plots operate on `in_investment_scope == True` and `valid_price == True` (with price/demand metrics computed on `active == True`, and missing/excluded counts disclosed on screen). Licence composition and host-scale metrics include inactive and missing-licence listings so regulatory risk is never hidden.
- **R8 (Pre-aggregated JSON by URL):** Charts reference `data/<name>.json` via `alt.UrlData` (never inline full-dataset `values` in chart specs, except compact pre-aggregated tables `< 2,000` rows).
- **R9 (Source & currency disclosure):** The dashboard header displays the data source (`Inside Airbnb · Barcelona`), snapshot date (`18/09/2026`), and clear data-scope footnotes.
- **R10 (Reproducible build):** Running the pipeline regenerates `processed/listings.parquet`, `dashboard/data/*.json`, and `dashboard/index.html`; no generated dashboard file is edited manually.
- **R11 (No-scroll 2-screen layout & zero chart-type overlap):** Screen 1 (3 KPIs, 2 dropdown filters, 5 charts) and Screen 2 (3 distinct chart types with zero chart-type overlap with Screen 1) each fit inside a single `1440×900` / `1920×1080` desktop viewport without scrolling.

## 6. Acceptance criteria

**Data & Parsing (`tests/acceptance/test_data.py`)**

- **CA1 (R1):** `listings.parquet` contains all `15,236` parsed records, `0` duplicate `id`s, `10` distinct `neighbourhood_group` values, `68` distinct `neighbourhood` values, and latest `last_review` = `2026-09-18`.
- **CA2 (R2):** Every row has non-null `strategy`, `licence_category`, `host_scale`, `active`, `in_investment_scope`, and `valid_price`. Exact counts match raw CSV checks (`5,466` `Missing / Unlisted` licences; `9,042` `Professional (6+)` listings; `15,032` `in_investment_scope`; `143` non-null prices outside `20–2,000 €`).

**Exploration (`tests/acceptance/test_exploration.py`, small synthetic examples + real-data checks)**

- **CA3 (R3, R4):** On a 4-row synthetic table with missing `license`, `minimum_nights = 2` and `31`, and `calculated_host_listings_count = 1` and `8`, `profile_fields` and `check_segmentation` report exact missing counts and derived category counts summing to `4`.
- **CA4 (R5, R6):** `check_geography` reports `0` out-of-bounds coordinates on `listings.parquet`; `describe_price_and_demand` reproduces the negative Spearman correlation between `minimum_nights` and `price` on priced entire homes (`ρ < -0.60`).

**Dashboard (`tests/acceptance/test_dashboard.py`)**

- **CA5 (R8, R10):** After running the pipeline, `dashboard/index.html` and every `dashboard/data/*.json` file exist, are not older than `listings.parquet`, and all chart specs load data via `data/<name>.json` URLs rather than inline `values`.
- **CA6 (R7, R9):** `dashboard/index.html` displays the source (`Inside Airbnb`), latest snapshot date (`18/09/2026`), and total listing counts in the JSON summary tables match `listings.parquet` (`15,236` total; `15,032` in investment scope).
- **CA7 (R11 — verified by visual inspection at `1440×900`):** Both Screen 1 (3 KPIs, 2 dropdowns, 5 charts) and Screen 2 (3 distinct chart types not used in Screen 1) render cleanly with zero vertical or horizontal page scrolling and no internal chart scrollbars.

## 7. Out of scope

- No external datasets (e.g., property purchase prices, mortgage rates, municipal cadastre, or long-term rent indices) are merged; gross/net rental yield (`%`) is explicitly out of scope and left to the analyst's financial model.
- No forecasts or predictive price models (only observed September 2026 snapshot data).
- No `Shared room` or `Hotel room` listings in investment-opportunity rankings (`204` rows excluded from scope).
- No user login, backend server, or database — the deliverable runs locally from static HTML + JSON files.

## 8. Open questions

- *(All initial architectural & design questions resolved below; new questions discovered during EDA Tasks 2–6 will be logged here.)*

## 9. Decisions

- **2026-11-26 · Persona & Goal · §1, §2:** Adopted analyst **Carles Puig** (mid-sized Barcelona real-estate fund) from the initial draft, anchoring the dashboard around district + strategy selection for acquiring 5–10 flats.
- **2026-11-26 · Keep all 15,236 rows instead of listwise deletion · R2:** The rejected first draft dropped `8,190` rows (`53.8%`) via `dropna()`, erasing all `5,466` missing-licence listings and `3,301` never-reviewed listings. Keeping all rows and labelling `"Missing / Unlisted"` and `active` avoids hiding regulatory and vacancy risk.
- **2026-11-26 · 5 charts + 3 KPIs + 2 dropdowns on Screen 1, zero chart-type overlap on Screen 2 · R11:** Screen 1 uses 5 distinct overview charts (`Sorted Horizontal Bar`, `Bubble Scatter`, `Annotated Heatmap Matrix` of District × Room Type & Strategy, `District Pie-Bubble Map`, and `Lollipop Chart` of Professional 6+ Host Share vs. city benchmark); Screen 2 isolates the 31-night regulatory cliff using 3 entirely different chart types (`Discrete Spike Histogram`, `Box Plot`, `100% Normalized Stacked Bar`) with zero scrolling on either frame.
- **2026-11-26 · Self-contained raw data & pre-aggregated map JSON · R1, R8:** Read directly from `../data/airbnb barcelona.csv` (`template-main/data/` is protected from writes in this environment; the raw CSV will be bundled cleanly into the final submission zip). Screen 1 map loads pre-filtered spatial JSON (`dashboard/data/map_listings.json`, keeping only the fields needed by the map and tooltips) via `alt.UrlData`, while all analytical charts load small aggregated tables.
- **2026-11-26 · Human critique on Screen 1 visual design (bordered cards, tight map framing) · DESIGN §3–§4:** Added crisp `3.5px` colored borders around every card and moved the square-aspect Barcelona dot map into a matched compact card while giving the 5-column segment heatmap the wide lower-left slot.
- **2026-11-26 · Team color palette selection · DESIGN §3:** Adopted the team-provided Coolors palette (`#161032` Deep Midnight, `#FAFF81` Lemon, `#FFC53A` Marigold, `#E06D06` Burnt Tangerine, `#B26700` Deep Copper) mapped by luminance contrast and function with neutral grey context (`05b` guidelines) across both screens.
- **2026-12-02 · Header controls, descriptive titles, color legends & district pie-bubble map · DESIGN §3–§4:** Standardized all header dropdowns (`Dashboard Screen`, `District`, `Rental Strategy`) to neutral grey and unified all header/chart card borders to `#FFC53A` Marigold; replaced result-based chart titles and subtitle prose with descriptive chart titles and compact inline color legends; and upgraded Screen 1's map to a Barcelona district boundary map overlaid with non-overlapping district pie-chart bubbles (`390×265` canvas, `sqrt` radius `[4, 11.5] px`) sized by listing count and sliced by short-term vs. mid-term strategy.
- **2026-12-06 · Multi-select district comparison & softer heatmap yellow · DESIGN §3–§4:** Replaced the single-district dropdown with a multi-select checkbox dropdown (`All districts` + individual checkboxes) so the analyst can compare 2+ districts side by side across all Screen 1 charts and KPIs, and softened step 2 of the heatmap ramp from `#FAFF81` to `#F7ECC0` so mid-low cells do not look artificially highlighted.
