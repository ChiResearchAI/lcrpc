# Lincoln County Economic Baseline Toolkit

**Prepared by ChiResearch Technologies, LLC for its proposal to the Lincoln County Regional Planning Commission (LCRPC), "Lincoln County Economic Development Study and Strategy," December 2026.**

This toolkit is the data engine we propose to use for Tasks 2 and 5. It is built and it runs now: one command turns public federal data into the countywide baseline, a profile for each of the 19 towns, a preliminary target-industry screen, a progress-metrics dashboard and the action-plan workbook. On award, we extend it with the data list agreed with LCRPC in Task 2, and the Commission keeps a copy it can re-run when new data are released.

It is a working example prepared for this proposal. It is not an LCRPC product, and its figures are a starting baseline, not findings of the study.

## What is inside

**View online (no download needed):** [Interactive explorer](index.html) (start here) · [Town profiles](outputs/town_profiles/index.html) · [Target-industry screen](outputs/industry_screen/industry_screen.html) · [Metrics dashboard](outputs/metrics_dashboard.html) · [All 19 town profiles (PDF)](outputs/Town_Profiles_All_19.pdf) · [Action-plan workbook (Excel)](outputs/action_plan_workbook.xlsx)

| Output | Open it | Task it supports |
|---|---|---|
| Interactive explorer: town picker, population, jobs and pay, seasonality and the industry screen, with hover values and sortable tables | [index.html](index.html) | Tasks 2, 4 and 5: the baseline in one page |
| Countywide baseline figures and headline numbers (the figures in proposal Attachment B) | [Headline numbers](outputs/baseline/headline_numbers.md) · [Towns chart](outputs/baseline/fig1_towns.png) · [Labor force chart](outputs/baseline/fig2_labor.png) · [Industry chart](outputs/baseline/fig3_industry.png) | Task 2: current conditions |
| One-page profile for each of the 19 towns and plantations, plus an index | [outputs/town_profiles/index.html](outputs/town_profiles/index.html) | Task 2 and Task 4: town-level findings |
| Preliminary target-industry screen: 32 private industries tested on concentration, growth against Maine and pay | [outputs/industry_screen/industry_screen.html](outputs/industry_screen/industry_screen.html) | Task 4: target industries (a first filter, not a recommendation) |
| Progress-metrics dashboard with 13 baseline measures | [outputs/metrics_dashboard.html](outputs/metrics_dashboard.html) | Task 5: metrics LCRPC can refresh |
| Action-plan workbook (cost, jobs and earnings impact, cost per job, funding sources; RIMS II multiplier lookups) | [outputs/action_plan_workbook.xlsx](outputs/action_plan_workbook.xlsx) | Task 5: action plan with quantified impact |
| Printable PDF of all 19 town profiles | [outputs/Town_Profiles_All_19.pdf](outputs/Town_Profiles_All_19.pdf) | Review copy |

The outputs are already built. Open them online with the links above, or, from the downloaded folder, open the `.html` files in any web browser. No installation is needed to view them.

## Rebuild or refresh it yourself

You need Python 3.11 or newer.

```bash
pip install -r requirements.txt
python run_all.py              # rebuild every output from the data snapshot in data/raw/
CONTACT_EMAIL=you@example.org CENSUS_API_KEY=your-key python run_all.py --refresh   # download the latest public data, then rebuild
```

BLS asks automated clients to identify themselves, so set `CONTACT_EMAIL`. The American Community Survey step needs a free Census API key (sign up at https://api.census.gov/data/key_signup.html) in `CENSUS_API_KEY`; every other source needs no key. If a source is unavailable, the toolkit keeps the snapshot already in `data/raw/` and says so.

## Data sources (all public)

| Source | What it provides | Vintage in the snapshot |
|---|---|---|
| U.S. Census Bureau, Population Estimates Program | County and town population, births, deaths and migration, age | Vintage 2025 (July 1, 2020–2025) |
| U.S. Bureau of Labor Statistics, Quarterly Census of Employment and Wages | Jobs, average pay and location quotients by industry (supersector and 3-digit NAICS), County and Maine | Annual averages 2019, 2024, 2025 |
| U.S. Bureau of Labor Statistics, Local Area Unemployment Statistics | Monthly labor force and unemployment (not seasonally adjusted) | 2015, 2019, 2024, 2025 |
| U.S. Census Bureau, LEHD Origin-Destination Employment Statistics (LODES 8) | Jobs located in each town, where residents work, worker age and earnings | 2024 |
| U.S. Census Bureau, American Community Survey 5-year | Household income, home values, homeownership and seasonal homes by town | 2020–2024 |

Notes: BLS did not publish October 2025 labor-force data because of the 2025 lapse in federal appropriations, so 2025 averages use 11 months. BLS suppresses some industry cells for confidentiality. LODES adds statistical noise to protect confidentiality, so treat small-town job counts as approximate. ACS 5-year estimates carry wide margins of error for small towns.

## How it is organized

```
run_all.py            build everything (add --refresh to download first)
toolkit/config.py     geography (County, 19 towns), source URLs, data years
toolkit/fetch.py      download and extract the public data into data/raw/
toolkit/baseline.py   countywide figures and headline numbers
toolkit/industry_screen.py  preliminary target-industry screen (QCEW 3-digit NAICS)
toolkit/towns.py      19 town profiles (observations are computed from the figures, not written by hand)
toolkit/dashboard.py  metrics dashboard; targets are left for LCRPC to set
toolkit/workbook.py   action-plan workbook with live formulas
data/raw/             the data snapshot used for the shipped outputs
```

## What the full engagement adds

Under the proposal, Task 2 adds the sources agreed with LCRPC: further American Community Survey tables (commuting, age by migration, housing cost burden), BEA regional accounts, Maine Center for Workforce Research data, the Maine State Economist's projections and the Commission's listed studies. Task 5 adds goal-specific measures and the BEA RIMS II multipliers ordered for Lincoln County on award. Targets for every measure are set with LCRPC and the advisory committee.

## Contact

ChiResearch Technologies, LLC · Wilfred C. Ikejiofor, Principal Data Scientist
