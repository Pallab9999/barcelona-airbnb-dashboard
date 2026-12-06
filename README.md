# Barcelona Airbnb Investment Monitor

**Team:** Axel Champredon (`@AxelChampredon`) · Obada Chaar · Pallab Mondal (`@pallab9999`)

Spec-driven, human-in-the-loop analytical dashboard built with **Vega-Altair** on the Inside Airbnb Barcelona snapshot (`15,236` listings, latest review `18/09/2026`).

## How this project works

Every analytical, visual, and data-cleaning decision is specified by the team first in plain language; the AI coding agent implements strictly within those specs and records verification evidence in `notebooks/bitacora/`:

| File | Role | Owner |
| --- | --- | --- |
| [SPECS.md](SPECS.md) | Objective, persona, questions `P1–P6`, data rules `R1–R11`, acceptance criteria `CA1–CA7`, decision log | Team |
| [DESIGN.md](DESIGN.md) | Formats, Okabe–Ito palette, adopted perception/Gestalt rules, 2-frame zero-scroll layout, interactions | Team |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Data flow, module contracts, performance, protected files | Team |
| [TASKS.md](TASKS.md) | Step-by-step backlog with `Agent:` implementation logs and `Verified by:` human sign-offs | Agent proposes, Team verifies |
| [AGENTS.md](AGENTS.md) | Rules, data quirks, and reporting protocol for the coding agent | Teaching staff + Team |

## Run the project

```bash
python -m src.pipeline          # parses CSV -> processed/listings.parquet -> dashboard/data/*.json + dashboard/index.html
python -m pytest                # runs unit and acceptance tests
python scripts/traceability.py  # verifies every CA1..CA6 criterion in SPECS.md has a test
```

*(Open `dashboard/index.html` via a local HTTP server such as `python -m http.server` inside `dashboard/` so `alt.UrlData` can fetch `data/*.json` cleanly.)*

## Use of AI (Human-in-the-Loop Disclosure)

All analytical questions, chart choices, and design decisions were driven by the team and grounded in our own lived experience — for example, the lower-left segment matrix comparing entire-home vs. private-room and short-term vs. mid-term supply came directly from living long-term in a rented private room in Barcelona, showing that districts like **Sarrià-Sant Gervasi** (where short-term entire-home indicators are low, yet private mid-term room supply is high at `302` listings) are not out of choice for renting, but offer a different investment opportunity. An AI assistant (Antigravity) was used strictly as an implementation aid within the professor's spec-driven template (`SPECS.md`, `DESIGN.md`, `ARCHITECTURE.md`, `TASKS.md`) to refactor the initial notebook, implement the modular Python pipeline (`src/`), write unit/acceptance tests, and generate the Vega-Altair specifications under our step-by-step review.

## Summary for Carles Puig (Investment Analyst Memo)

<!-- Verify exact numbers after running T7/T8 and update any bracketed values if needed: -->

**The situation.** Barcelona's Airbnb supply (`15,236` listings as of `18/09/2026`) operates as two distinct markets separated by the city's 31-night regulatory rule, with **59.3%** of all listings controlled by multi-listing professional operators (`6+` properties).

**Key findings**
1. **Price vs. demand sweet spot:** Entire-home short-term (`<31` nights) listings charge more than double mid-term (`31+` nights) listings (`270 €` vs `100.5 €` median/night across priced entire homes) and generate `22` vs `1` median 12-month reviews.
2. **District divergence:** Supply clusters heavily in Eixample (`5,845` listings) and Ciutat Vella (`3,254`), while smaller or outer districts require checking both median rates and review velocity before underwriting.
3. **Regulatory & data reality:** `5,466` listings (`35.9%`) lack a visible licence string and `1,691` priced entire homes omit `minimum_nights` (yet are `97.4%` active at `226 €` median), proving why hiding missing values distorts competitive risk.

**Recommendation.** Target **1–2 districts** in the upper-right price–demand quadrant on Screen 1, confirm the within-district IQR price range on Screen 2, and decide upfront whether the acquisition relies on an existing `HUT` licence (`<31` nights) or a `31+` night seasonal model (`Exempt: seasonal`).

**What these data do not tell us.** Inside Airbnb provides asking nightly prices and review counts on a single snapshot — not actual occupancy rates, achieved revenues, purchase prices, or net rental yields, and mid-term stays (`31+` nights) naturally earn fewer reviews per year than short tourist stays.
