# DESIGN · Barcelona Airbnb Investment Monitor

> **How it looks and behaves.** The team writes and owns this specification; the agent reads it and follows every adopted rule.

## 1. Naming conventions

- Code (modules, functions, variables) and JSON data columns: English `snake_case` (`AGENTS.md §6`), e.g. `district_summary.json` with columns `district`, `strategy`, `median_price`, `median_reviews_12m`, `active_listings`.
- Columns of `data/processed/listings.parquet`: original Inside Airbnb column names are preserved alongside clean English derived columns (`strategy`, `licence_category`, `host_scale`, `active`, `in_investment_scope`, `valid_price`).
- Text on screen: English. Official Barcelona district and neighbourhood names (`Eixample`, `Ciutat Vella`, `Sarrià-Sant Gervasi`, etc.) retain their Catalan spelling as in the data.
- Percentages are stored as numbers (`59.3` means `59.3%`) in JSON where rounded display formatting is applied, or proportions (`0.593`) formatted with `.1%` / `.0%` in Vega-Altair.
- "Investment scope": `Entire home/apt` and `Private room` (`in_investment_scope == True`), excluding `Shared room` and `Hotel room`.
- "Active listing": `number_of_reviews_ltm > 0` (at least one review in the last 12 months).

## 2. Formats

The same formats apply consistently to KPI tiles, chart titles, axes, direct labels, and tooltips.

| Item | Format | Example |
| --- | --- | --- |
| Counts | Whole numbers, comma or space thousands separator consistently (space across KPIs & tooltips) | `9 256` |
| Currency (Nightly price) | Whole euros, `€` suffix | `270 €` |
| Percentages | One decimal (or integer inside dense heatmap/stacked labels), `%` without space | `59.3%` |
| Correlation | Spearman $\rho$ rounded to 2 decimals with explicit sign | `ρ = -0.69` |
| Dates | `dd/mm/yyyy` | `18/09/2026` |
| Missing data | Never silently dropped without disclosure: missing `license` appears as `Missing / Unlisted`; missing `minimum_nights` appears as `Unknown min stay`; excluded invalid prices (`<20 €` or `>2,000 €`) and inactive rows are disclosed in chart subtitles/footnotes | `Excludes 143 outliers (<20 € or >2,000 €)` |

## 3. Chart style

- **Library:** Vega-Altair rendered as SVG (`vega 6.1.2`, `vega-lite 6.4.1`, `vega-embed 7.0.2`). Actions menu (`Export PNG / SVG`) enabled cleanly on hover/menu for analyst memo workflow, or kept unobtrusive.
- **Typeface:** `system-ui, -apple-system, "Segoe UI", sans-serif` everywhere; minimum `11 px` labels.
- **Theme:** Warm cream canvas `#FBF9F1` with crisp `#FFFFFF` cards framed by prominent `3.5px` Marigold (`#FFC53A`) borders across title, filter controls, KPIs, charts, and takeaway boxes, `10px` radius, and subtle shadow (`0 2px 6px rgba(22,16,50,0.08)`). All dropdowns (`Dashboard Screen`, `District`, `Rental Strategy`) share a uniform neutral grey style (`#F1EFF4` / `#C7C4CC`). Primary ink `#161032`, secondary ink `#5E596A`, gridlines `#EFECE4`, axis lines `#C7C4CC`.
- **Color (Team-selected Coolors palette `161032-faff81-ffc53a-e06d06-b26700` mapped by perceptual function per `05b`):**
  - **Palette anchors:** Deep Midnight `#161032`, Lemon `#FAFF81`, Marigold `#FFC53A`, Burnt Tangerine `#E06D06`, Deep Copper `#B26700`, paired with neutral grey `#C7C4CC` / `#9A96A1` for context.
  - **Strategy / Primary:** Short-term (`<31` nights) & primary focal highlights = Burnt Tangerine `#E06D06`; Mid-term (`31+` nights) = Deep Midnight `#161032` (high luminance/hue contrast); Unknown min stay = Deep Copper `#B26700`.
  - **Competition / Licences:** `HUT tourist licence` & Pro-host alert = Deep Midnight `#161032`; `Exempt: seasonal` = Burnt Tangerine `#E06D06`; `Exempt: hotel/other` = Lemon `#FAFF81`; `Other registration` = Marigold `#FFC53A`; `Missing / Unlisted` = Neutral Grey `#9A96A1`.
  - **Magnitude (Heatmap Matrix):** 5-step quantized ramp `#FCFBF2` → `#F7ECC0` (soft pastel yellow, avoiding harsh highlight glare) → `#FFC53A` → `#E06D06` → `#161032`.
  - **Reference / Baseline:** Dashed neutral grey `#6D6978` rule with direct text label.
- **Marks & Baselines:**
  - Bar and histogram axes start strictly at zero (`0`).
  - Line/dot/box/scatter views clearly show units, medians, and reference lines.
  - Direct data labels on bars, heatmap cells, and lollipops so color is never the sole information cue.
- **Titles & Legends:** Short, descriptive chart titles naming what the chart shows (not a pre-computed result or conclusion); no subtitle prose above charts — instead, every color-coded chart displays a compact inline color legend directly below its title.
- **Tooltips:** Every mark has a formatted tooltip showing category, metric with unit, and listing count (`n`).

## Adopted Dashboard Design Rules

All rules below are explicitly adopted from the course framework to guide every layout, encoding, and interaction choice.

### Purpose, audience, and content

### Rule — Start with the dashboard's goal
State the objective, decision, or monitoring need the dashboard serves. Include only information that helps users achieve that goal.
Source: Mireia Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27); UX Planet.

### Rule — Design for the audience
Identify the intended users, their expertise, responsibilities, and use context. Match the dashboard's content, detail, update frequency, and controls to their needs.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27).

### Rule — Select relevant KPIs
Include measures that directly support the dashboard's goal and users' decisions. Make KPI names, units, and meanings clear.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27).

### Rule — Provide context
Give users enough context to interpret each KPI, such as a target, time period, comparison, unit, or short explanation.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27), citing Stephen Few (2013).

### Rule — Organize components around user needs
Group charts and KPIs into high-level components, each addressing a use case or user need.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27), citing Ondrej Langr.

### Layout and visual hierarchy

### Rule — Prefer simplicity
Prioritize the information users need and remove details that distract from the dashboard's purpose. Avoid clutter and unnecessary decoration.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27), citing Stephen Few (2013).

### Rule — Establish a focal point
Make the most important measure or chart visually prominent. Keep supporting information secondary.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27), citing Stephen Few (2013).

### Rule — Arrange content and whitespace deliberately
Group related information, arrange components in a clear reading order, and use whitespace to separate groups and make the dashboard easier to scan.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27), citing Stephen Few (2013) and UX Planet.

### Hard rule — Fit each dashboard screen on one computer screen
Each dashboard screen must fit within one computer-screen viewport (`1440×900` / `1920×1080`) without vertical or horizontal scrolling, and with no internal chart scrollbars. Prioritize and arrange content to preserve an at-a-glance view.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27), citing Stephen Few (2013).

### Rule — Keep the layout consistent
Use a consistent visual structure, reading order, and hierarchy across related dashboard components.
Source: Ribera, "Presentation and Visualization: Dashboard Design," course slides (2026–27), citing Stephen Few (2013).

### Chart choice and visual encodings

### Rule — Give each chart one primary question
Choose a chart suited to the relationship being shown. If a chart is trying to answer distinct questions, separate them.
Source: `data-viz-best-practices` and Ribera (2026–27).

### Preference — Choose charts for the relationship
Use horizontal bars for category rankings, scatter/bubble plots for bivariate trade-offs, annotated heatmaps for two discrete dimensions, georeferenced dot maps for spatial clusters, Cleveland/lollipop dot plots for benchmark comparisons, histograms for discrete distributions, box plots for group spread/skew, and 100% stacked bars for part-to-whole shares across groups. Avoid 3D charts and dual y-axes.
Source: `data-viz-best-practices` and Draco Core v0.0.6 (Moritz et al., 2019).

### Preference — Use position for quantitative comparisons
Prefer position on a shared axis for primary quantitative measures (Cleveland & McGill, 1984; Heer & Bostock, 2010).

### Hard rule — Use bar, area, and rect marks appropriately
Include zero on the continuous axis for bars, histograms, and areas. Use `rect` marks only when both x and y are discrete.
Source: Draco Core v0.0.6 (Moritz et al., 2019).

### Hard rule — Limit encoding cardinality
Do not encode more than 20 discrete values with color or more than 8 values with shape.

### Rule — Represent the data honestly
Show the data source and update date. Clearly disclose missing, excluded, partial, or caveat data.

### Color, consistency, and perception

### Recommendation — Use accessible color
Use colorblind-safe Okabe–Ito palettes and no more than 7 distinct categorical colors. Never rely on color alone to communicate meaning.

### Rule — Keep visual meaning consistent
Use the same colors, labels, units, and conventions for the same measures and categories across both screens.

### Recommendation — Apply Gestalt principles & Ware's Encoding Guidelines (`05-GraphicDesign.pdf`, `05b`)
- **G5.3 / G5.7 / G5.8 (Preattentive Pop-out & Grey Context):** Use neutral warm grey (`#C5BDB3` / `#B8AFA6`) for background/below-threshold context bars and points so high-value sweet-spot districts (`#C2532B`) and above-average professional host alerts (`#9B2C2C`) pop out preattentively without serial search.
- **G5.9 / Added Focal Marks:** Use a shaded quadrant enclosure + dashed city medians on the Price-vs-Demand scatter and a vertical dashed cliff marker (`30.5` nights) + callout label on the Minimum-Nights histogram.
- **G5.11 / G5.15 (Redundant & Separable Coding):** Pair hue + luminance + size on benchmark highlights; keep color and spatial/axial position separable.
- **G6.1 / G6.4 / G6.5 (Proximity, Symmetry, Enclosure):** Every chart sits inside a prominent `3.5px` closed contour (`#C96B47` terracotta for charts/KPIs, `#2D6A4F` forest for controls); Screen 2 pairs Short-term vs. Mid-term box plots symmetrically per district.
- **Weber's Law (Rule 1) & Luminance Contrast:** Use discrete 5-step quantized thresholds on the heatmap matrix rather than smooth continuous washes, and preserve strong luminance differences across all hues for colorblind and low-vision accessibility.

### Interaction and validation

### Rule — Include purposeful interaction
Add filters and controls only when they help users answer questions or explore relevant data.

### Recommendation — Make interactions understandable and reversible
Provide a clear initial state (`All districts`, `All strategies`), update all Screen 1 KPIs and charts together, support tooltips on every mark, and let users reset cleanly.

### Checklists (verified before final delivery)
- [ ] The dashboard goal, audience, message, and action are clear.
- [ ] Screen 1 and Screen 2 each fit on one desktop viewport (`1440×900`) without scrolling or internal scrollbars.
- [ ] Screen 1 and Screen 2 have **zero chart-type overlap**.
- [ ] Field types, encodings, zero baselines, and color accessibility follow all hard constraints.
- [ ] Data source (`Inside Airbnb · Barcelona`), snapshot date (`18/09/2026`), and missing/excluded rules are visible.

## 4. Dashboard structure

Both screens share a compact top navigation header (`Barcelona Airbnb Investment Monitor`, snapshot `18/09/2026`, tabs: **1. Market Overview** and **2. 31-Night Strategy & Licences**) and fit inside a single `1440×900` (or `1920×1080`) desktop frame with zero scrolling.

### Screen 1 · Market Overview (3 KPIs · 2 Dropdown Filters · 5 Charts)

| Grid slot | Element | Chart Type (**What**) | Perceptual Rationale (**Why**) | Usage & Question (**How**) |
| --- | --- | --- | --- | --- |
| **Row 1 Left** | Global controls | **2 Filters**: `Districts` (multi-select checkbox dropdown: `All districts` + 10 districts for side-by-side comparison), `Rental Strategy` (`All`, `Short-term (<31 nights)`, `Mid-term (31+ nights)`) | Minimal persistent controls without wasting vertical space | Slices all Screen 1 KPIs and charts simultaneously |
| **Row 1 Right** | Headline numbers | **3 KPI Cards**: `Active Scope Listings`, `Median Price (€/night)`, `Professional Host % (6+)` | Pre-attentive orientation before scanning charts | Establishes scale, price benchmark, and competitive dominance |
| **Row 2 Left** | Price ranking | **1. Sorted Horizontal Bar Chart** (`Median €/night` by District + dashed city median rule) | Position/length on a common zero baseline = highest perceptual accuracy; horizontal accommodates Catalan names | Answers **P1**: identifies top-pricing districts at a glance |
| **Row 2 Mid** | Price vs. demand | **2. Bubble Scatter Plot** (`Median €/night` vs. `Median 12m Reviews` by District, bubble size = active listings + quadrant median lines) | Encodes two continuous variables simultaneously to expose high-price / low-demand traps | Answers **P2**: spots upper-right sweet-spot districts |
| **Row 2 Right** | Spatial footprint | **3. District Pie-Bubble Map** (Barcelona district boundary GeoJSON behind district-level pie-chart bubbles sized by scope listings with non-overlapping `sqrt` radii `[4, 11.5] px` on a wider `1.25fr` / `390×265` card, sliced by `Short-term` vs. `Mid-term` + `Unknown min stay`) | District polygons provide immediate geographic context while calibrated non-overlapping pie-bubbles compare volume + strategy mix cleanly even in dense central districts | Answers **P3**: pinpoints district supply volume and short/mid-term split across the city |
| **Row 3 Left (wide)** | Segment matrix | **4. Annotated Heatmap Matrix** (`District × (Room Type + Strategy)` with horizontal labels, exact counts inside cells & 5-step quantized palette ramp) | Wide lower-left card fits all 5 segment labels horizontally with zero rotation/cramping | Answers **P4**: shows how supply splits across `Entire/Private × Short/Mid-term` |
| **Row 3 Right** | Competition benchmark | **5. Cleveland Lollipop / Dot Chart** (`Professional 6+ Host Share %` by District vs. dashed city scope average `59.1%`) | Clean dot-and-stem encoding distinguishes competition benchmarking visually from Row 2's bar chart | Answers **P4**: warns where professional operators dominate |

### Screen 2 · Specialized Case: *The 31-Night Regulatory Cliff* (3 Distinct Chart Types · 0 Overlap with Screen 1)

| Grid slot | Chart Type (**What**) | Perceptual Rationale (**Why**) | Usage & Question (**How**) |
| --- | --- | --- | --- |
| **Left Top** | **6. Discrete Spike Histogram** (`minimum_nights` 1–35+, colored by `<31` Blue vs. `31+` Green) | Distribution chart with zero-based count axis proves the bimodal regulatory cliff at `31` nights | Answers **P5**: explains visually why Barcelona splits into two separate markets |
| **Right (Full Height)** | **7. Box Plot** (Nightly `price` median, IQR box, and whiskers by District, faceted/grouped by `Short-term` vs. `Mid-term`) | Exposes within-district price spread, skew, and realistic 25th–75th percentile bands hidden by Screen 1's medians | Answers **P5**: lets Carles underwrite realistic € ranges per district and strategy |
| **Left Bottom** | **8. 100% Normalized Stacked Bar Chart** (`licence_category` share by District & Strategy: `HUT`, `Exempt: seasonal`, `Exempt: hotel/other`, `Other`, `Missing / Unlisted`) | Part-to-whole comparison on a shared `0%–100%` baseline keeps all `5,466` missing-licence listings visible | Answers **P6**: shows where a non-HUT flat can legally operate via seasonal `31+` stays |
| **Bottom Strip (2 concise cards)** | **2 Short Takeaway Callouts** (max 2 bullets each, no long prose) | Mirrors best-practice analytical transparency (data gaps + non-causal limits) | Documents `Unknown min stay` (`1,691` priced entire homes) and why 31+ stays have fewer reviews |

### Chart-Type Overlap Check
- **Screen 1 uses:** `Sorted Horizontal Bar`, `Bubble Scatter`, `Annotated Heatmap Matrix`, `District Pie-Bubble Map`, `Cleveland Lollipop Chart`.
- **Screen 2 uses:** `Discrete Spike Histogram`, `Box Plot`, `100% Normalized Stacked Bar`.
- **Overlap:** **0 chart types shared** between Screen 1 and Screen 2.

### Pre-Aggregated Data Files (`dashboard/data/`, R8)

| File | Grain & Key Columns | Used by |
| --- | --- | --- |
| `district_strategy_summary.json` | `district`, `strategy`, `active_listings`, `total_scope_listings`, `median_price`, `median_reviews_12m`, `pro_share_pct` | Screen 1 KPIs, Horizontal Bar, Bubble Scatter, Lollipop Chart |
| `segment_matrix.json` | `district`, `segment` (`Entire · Short-term`, `Entire · Mid-term`, `Private · Short-term`, `Private · Mid-term`, `Unknown min stay`), `listings`, `share_pct` | Screen 1 Annotated Heatmap Matrix |
| `district_pie_map.json` | `district`, `lon`, `lat`, `strategy`, `listings`, `total_listings`, `share_pct` (district centroids + strategy breakdown for pie-bubble map) | Screen 1 District Pie-Bubble Map |
| `barcelona_districts.json` | GeoJSON FeatureCollection of Barcelona's 10 official district boundaries | Screen 1 District Pie-Bubble Map background |
| `map_listings.json` | `district`, `barri`, `lon`, `lat`, `strategy`, `room_type`, `price`, `reviews_12m` (active scope listings, compact spatial table) | Pre-aggregated spatial table |
| `min_nights_hist.json` | `min_nights_capped` (`1..35+`), `strategy`, `listings` | Screen 2 Spike Histogram |
| `price_boxplot_stats.json` | `district`, `strategy`, `n`, `min`, `q1`, `median`, `q3`, `whisker_low`, `whisker_high` (pre-computed IQR stats for active entire/private homes) | Screen 2 Box Plot |
| `licence_mix.json` | `district`, `strategy`, `licence_category`, `listings`, `share_pct` | Screen 2 100% Normalized Stacked Bar |

## 5. Filters and interaction

Following **Shneiderman's Visual Information-Seeking Mantra** (*Overview first → Zoom & Filter → Details on demand*) and **Yi et al. (2007)** interaction intents:

- **Filter (`District` & `Strategy` dropdowns on Screen 1):** Immediately filter Screen 1's 3 KPI cards, Horizontal Bar, Bubble Scatter, Heatmap, Dot Map, and Lollipop Chart together using Vega-Lite parameters, with `"All"` as the reversible initial/reset state.
- **Select + Connect (Click-to-highlight on Screen 1):** Clicking a district bar, bubble, or lollipop point highlights that district across Screen 1 while fading non-selected districts (focus + context); double-click clears selection.
- **Elaborate (Details on demand):** Hovering any mark shows exact formatted values, units (`€`, `%`, `reviews/12m`), and sample size (`n`).
- **Navigate (2-Frame Tabs):** Clean top tab switcher (`1. Market Overview` ↔ `2. 31-Night Strategy & Licences`) preserves the 1-frame no-scroll layout on each screen.
- **Empty-state protection:** Pre-aggregated tables include explicit zero/missing handling; if a filter combination has zero active priced listings (e.g. a small district with zero mid-term private rooms), KPIs show `—` rather than crashing or showing misleading `0 €`.
