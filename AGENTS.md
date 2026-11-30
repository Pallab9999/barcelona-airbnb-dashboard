# AGENTS.md

Instructions for any AI assistant or agent working in this repository. **Read them at the start of every conversation and always follow them.**

## 1. Before doing anything

Read the following, in this order:

1. `SPECS.md`: **what** we are building (objective, inputs, outputs, requirements and acceptance criteria).
2. `DESIGN.md`: **how it looks and behaves** (names, formats, charts, screens).
3. `ARCHITECTURE.md`: **how it is built** (folders, modules, data flow).
4. `TASKS.md`: **what comes next**. Work on the first unchecked task unless a person instructs you otherwise.

If any of these files is empty or lacks information needed for the task, **do not make assumptions**: say so and ask.

## 2. Commands

| Purpose | Command |
| --- | --- |
| Generate `processed/listings.parquet` and `dashboard/` | `python -m src.pipeline` *(or `uv run python -m src.pipeline`)* |
| Run all tests | `python -m pytest` *(or `uv run pytest`)* |
| Check criterion traceability | `python scripts/traceability.py` |
| Add a library | Explain why first and obtain team approval before adding |

## 3. How you work

1. **One task at a time.** Before writing code, summarise the task, state which requirements (`R…`) and criteria (`CA…`) it covers and which files you will modify. Wait for confirmation if the task is large or ambiguous.
2. **Implement the minimum** required by the task, complying with `ARCHITECTURE.md` and `DESIGN.md`.
3. **Verify according to the scope of the task:**
   - Run the unit and acceptance tests relevant to the current task.
   - Run `python -m src.pipeline` whenever `pipeline.py`, `dashboard_data.py`, or `dashboard.py` changes.
   - Run `python -m pytest` and `python scripts/traceability.py` when criteria are covered.
   - If a test depends on a later task, explain the dependency instead of altering the test.
4. **Update `TASKS.md`:** mark the task with `[x]` only if all tests applicable to that task pass, and add a line below it labelled `Agent:` describing what was done, how it was verified, and the path to the task notebook (see §4). Leave the `Verified by:` line for a human team member to complete.
5. **Stop** or ask for human sign-off on decisions outside the current task.

## 4. How you report your work

Every implementation task ends with a Jupyter notebook in `notebooks/bitacora/`:

- **Location and name:** `notebooks/bitacora/YYYY-MM-DD_<task_id>_<short_desc>.ipynb`.
- **Required sections, in this order:**
  1. **Prompt:** exact prompt(s) received, quoted verbatim.
  2. **Task and scope:** task from `TASKS.md`, `R…` and `CA…` covered, and what is out of scope.
  3. **Principles and best practices applied:** cite `AGENTS.md`, `ARCHITECTURE.md`, or `DESIGN.md`.
  4. **Reasoning and decisions:** alternatives considered, chosen approach, and human-confirmed assumptions.
  5. **Changes to the source code:** table (`file | change | reason | R/CA`) + concise excerpts.
  6. **Verification:** commands run and real outputs (plus a code cell importing from `src/` on real data).
  7. **Pending issues:** anything deferred or noticed out of scope.
- **Rules for the notebook:**
  - Logic lives in `src/`; notebooks import from `src/` (`ARCHITECTURE.md`).
  - Run top to bottom with a clean kernel and save with outputs; no personal absolute paths or secrets.
  - Report actual observed results honestly.

## 5. What you never do

- **Never modify** `tests/acceptance/`, `SPECS.md`, `DESIGN.md`, or `ARCHITECTURE.md` without human approval.
- **Never change a test to make it pass.** Fix the code instead.
- **Never invent columns, values, or data.**
- **Never modify `../data/airbnb barcelona.csv`.** It is read-only.
- **Never drop rows silently** with blanket `.dropna()` — follow `SPECS.md` R2 & R7.
- **Never hard-code results** (fixed KPI figures, fixed titles that could drift from data).
- **Never add chart-type overlap between Screen 1 and Screen 2**, and never introduce scrolling on either screen.

## 6. Coding style

- Python 3.11+ with `pandas`. Small, pure functions with type hints and no hidden side effects.
- Variable, function, and JSON column names in English `snake_case`.
- Each function docstring cites the requirement it implements, e.g. `"""Parses malformed Airbnb CSV into typed DataFrame (R1)."""`.
- Mark acceptance-criterion tests with `@pytest.mark.criterio("CA…")`.

## 7. Data: what you need to know

1. **Raw file path:** `../data/airbnb barcelona.csv` (15,335 physical lines → 15,236 logical records, 19 columns, latest `last_review` = `2026-09-18`).
2. **Malformed CSV framing:** Do NOT call plain `pd.read_csv()` directly on the raw file. Every line ends with stray `;;`, lines with commas in `name` are wrapped in extra outer quotes with doubled inner quotes, 4 rows contain a stray `" ", `, and 99 lines are multi-line `name` continuations. Rejoin lines starting with numeric `id` (`^\d{3,},` or `"^\d{3,},`) and unwrap outer quotes with Python's `csv.reader`.
3. **Missingness is informative:** `license` is missing in 5,466 rows (35.9%) and `last_review`/`reviews_per_month` in 3,301 rows (21.7%). Keep all 15,236 rows and label missing `license` as `"Missing / Unlisted"` and missing `minimum_nights` (2,045 rows) as `"Unknown min stay"`.
4. **Price outliers:** Observed `price` spans `13 €` to `11,245 €`. Aggregate price/demand metrics filter `valid_price` (`20 <= price <= 2000`, excluding 143 extreme rows) and `active` (`number_of_reviews_ltm > 0`), and disclose exclusions on screen.
5. **Scope:** `in_investment_scope` keeps `Entire home/apt` (10,602) and `Private room` (4,430), excluding `Shared room` (125) and `Hotel room` (79).

## 8. Technical notes

- Store intermediate cleaned data in Parquet (`processed/listings.parquet`), not CSV.
- Every chart on `dashboard/index.html` loads pre-aggregated JSON from `dashboard/data/*.json` via `alt.UrlData`.

## 9. Done means

- Implementation complies with `SPECS.md`, `DESIGN.md`, and `ARCHITECTURE.md`.
- `python -m pytest` and `python scripts/traceability.py` pass with zero failures.
- `TASKS.md` has updated `Agent:` notes, leaving `Verified by:` for the human team.
- Task notebook in `notebooks/bitacora/` runs cleanly top-to-bottom and includes all 7 sections.
- Both Screen 1 and Screen 2 render in one `1440×900` viewport with zero scrollbars.
