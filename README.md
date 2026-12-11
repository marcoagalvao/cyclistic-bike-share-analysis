<div align="center">

# Cyclistic Bike-Share Analysis

### How casual riders and annual members use Chicago's bike share, and which casual riders to convert

[![CI — Lint & Tests](https://github.com/marcoagalvao/cyclistic-bike-share-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/marcoagalvao/cyclistic-bike-share-analysis/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-0B5D6B?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![SQL · DuckDB](https://img.shields.io/badge/SQL-DuckDB-0B5D6B?style=flat-square&logo=duckdb&logoColor=white)](sql/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Open%20Live%20App-157A5C?style=flat-square&logo=streamlit&logoColor=white)](https://cyclistic-bike-share-analysis.streamlit.app/)
[![Tests](https://img.shields.io/badge/Pytest-60%20Passed-157A5C?style=flat-square&logo=pytest&logoColor=white)](tests/)

**[Open the live dashboard →](https://cyclistic-bike-share-analysis.streamlit.app/)** &nbsp;·&nbsp; **[Read the case study notebook →](notebooks/cyclistic_case_study.ipynb)**

<br>

![Cyclistic dashboard: overview](docs/assets/app_overview.png)

</div>

> Started as the capstone case study of the **Google Data Analytics Professional Certificate** (Coursera),
> using one winter month. Expanded to a full year of data, a SQL pipeline with a data quality log, a
> narrative notebook, a sized opportunity, tests, CI and an interactive dashboard.

---

## 30-second summary (for recruiters and reviewers)

| Area | What this project shows |
| --- | --- |
| **Business question** | Cyclistic (Chicago bike share) earns more from annual members than from casual riders. *How do the two groups ride differently, and which casual riders are most likely to buy a membership?* |
| **Data** | **6,386,317** public Divvy trips, **Dec 2025 to Nov 2026** (12 full months, every season). **164,774** rows removed by 9 documented rules, leaving **6,221,543** clean trips. |
| **Method** | SQL pipeline in **DuckDB** (load → flag → quality log → clean Parquet → marts), shared Python metrics, narrative notebook, Streamlit dashboard. Every number is produced by code that runs. |
| **Key numbers** | Casual riders take **35.2%** of trips, ride longer (median **11.0 min** vs **8.7 min**) and swing **14.5x** between July and January. **464,617** casual trips a year (**21.2%**) already look like a member's commute. |
| **Recommendations** | **1.** Commuter conversion at rail and office hubs · **2.** Summer lakefront day pass → membership · **3.** Show casual e-bike riders the member price. Each has an audience, a moment and a success metric. |
| **Engineering** | `src/` package reused by notebook and app, **60 pytest tests** (every cleaning rule, plus a check that each README number matches the code output), **Ruff**, **GitHub Actions CI**, reproducible data download. |

---

## Pipeline

```mermaid
flowchart LR
    A["Divvy public bucket<br/>12 monthly CSVs"] -->|scripts/download_data.py| B["data/raw/<br/>(not versioned)"]
    B -->|01_load_raw.sql| C["raw_trips<br/>(all text)"]
    C -->|02_flag_trips.sql| D["trips_flagged<br/>one drop reason per row"]
    D -->|03_quality_log.sql| E["quality_log<br/>rule · action · rows"]
    D -->|04_clean_trips.sql| F["trips_clean.parquet<br/>6.2M rows"]
    F -->|05_marts.sql| G["app/data/*.parquet<br/>small marts (versioned)"]
    F --> H["Notebook<br/>exact medians, sizing"]
    G --> H
    G --> I["Streamlit dashboard"]
```

The pipeline checks that **raw = removed + clean** and that the quality log adds up before it exports anything.

---

## Key findings

### 1. Casual demand is seasonal; membership is steady

Casual trips peak in **July 2026** and bottom out in **January 2026** (a **14.5x** swing); their share of all
trips moves from **17.9%** to **40.8%**. The original one-month (January) analysis saw only the low end.

![Trips per month](docs/assets/01_monthly_volume.png)

### 2. Members commute, casual riders ride for leisure

**17.5%** of member trips start between 07:00 and 09:59, against **9.6%** of casual trips. Casual riders ride
more on weekends (**37.5%** of their trips vs **23.7%**) and are more likely to return the bike where they took
it (**7.3%** round trips vs **2.2%**). The evening peak is shared: that is where the opportunity starts.

![Trips by hour](docs/assets/03_hourly_profile.png)

![Trips by weekday](docs/assets/02_weekday_profile.png)

### 3. Casual trips are longer, mostly on e-bikes

Median trip: **11.0 min** for casual riders vs **8.7 min** for members. E-bikes carry **75.9%** of casual trips
and **69.7%** of member trips.

![Trip length distribution](docs/assets/04_duration_distribution.png)

### 4. Casual riders gather on the lakefront

The top casual stations are Navy Pier, DuSable Lake Shore Dr & Monroe St and Michigan Ave & Oak St; the busiest
member stations are in the West Loop, by the commuter-rail terminals, and in River North.

![Station map from the dashboard](docs/assets/app_map.png)

### 5. Sizing the opportunity: casual riders who already ride like members

A trip is **commute-like** when it is a weekday trip starting 07:00-09:59 or 16:00-18:59, goes at least
0.5 km from start to end and takes 30 minutes or less (one SQL macro, `is_commute_like`).

| Measure | Value |
| --- | ---: |
| Casual commute-like trips in the year | **464,617** |
| Share of all casual trips | **21.2%** |
| Strictest subset: weekday morning (07:00-09:59) | **133,030** |
| Member trips matching the same rule (benchmark) | **34.4%** |

Ranking stations by the share of casual trips that are commute-like separates commuter hubs from tourist spots.
The top hubs are Wells St & Hubbard St, Canal St & Madison St and Clinton St & Washington Blvd 2: River North
offices and the Ogilvie and Union Station rail terminals.

![Casual commute-like trips per month](docs/assets/09_commute_seasonality.png)

> The public data has no rider id, so the segment is sized in **trips**. The notebook shows a scenario table
> of the riders these trips would imply under stated assumptions; Cyclistic's account data would replace it.

---

## Recommendations

| # | Recommendation | Audience | When and where | Success metric |
| --- | --- | --- | --- | --- |
| 1 | **Commuter conversion at rail and office hubs**: in-app message after the 2nd-3rd commute-like ride, first-month discount, employer and transit partnerships | Casual riders on weekday rush-hour, point-to-point trips (464,617 trips, 21.2% of casual trips) | Mon-Fri, 07:00-09:59 and 16:00-18:59, at Wells St & Hubbard St, Canal St & Madison St, Clinton St & Washington Blvd 2 and similar hubs. Launch in spring, repeat in September | Conversion rate of casual accounts with 3+ commute-like trips in 30 days vs a holdout group; member share of rush-hour trips at target stations |
| 2 | **Summer lakefront: day pass → membership**: credit the day pass toward a membership bought within 7 days | Weekend leisure riders (37.5% of casual trips are on weekends) | Summer weekends (casual peak in July) at Navy Pier, DuSable Lake Shore Dr & Monroe St, Michigan Ave & Oak St | Day-pass-to-member upgrade rate within 7 days, by station and week |
| 3 | **Price the e-bike minute for members**: show on the receipt what the ride would have cost as a member | Casual e-bike riders (75.9% of casual trips), whose trips run longer than members' | After long e-bike rides, all year; strongest in spring and fall | Conversion from the receipt message; members' share of e-bike minutes |

---

## Data quality log

Each row is counted once, under the first rule it breaks (rules apply in this order). All counts come from
[`sql/03_quality_log.sql`](sql/03_quality_log.sql).

| Step | Rule | Description | Action | Rows | % of raw |
| --- | --- | --- | --- | ---: | ---: |
| 1 | `missing_required_field` | ride_id, start/end time, bike type or rider type is missing or invalid | removed | 0 | 0.00% |
| 2 | `duplicate_ride_id` | Same ride_id appears more than once (first occurrence kept) | removed | 35 | 0.00% |
| 3 | `outside_source_month` | Trip started outside the month of its file (period boundary) | removed | 500 | 0.01% |
| 4 | `negative_duration` | Trip ends before it starts | removed | 249 | 0.00% |
| 5 | `under_60_seconds` | Trip shorter than 60 seconds: false start or re-docking (Divvy rule) | removed | 158,382 | 2.48% |
| 6 | `over_24_hours` | Trip longer than 24 hours: lost, stolen or not docked | removed | 4,942 | 0.08% |
| 7 | `test_or_maintenance_station` | Starts or ends at a test, repair, warehouse or staff station | removed | 349 | 0.01% |
| 8 | `missing_coordinates` | Start or end latitude/longitude is missing | removed | 285 | 0.00% |
| 9 | `coordinates_outside_chicago` | Start or end point outside the Chicago service area | removed | 32 | 0.00% |
| 10 | `missing_station_name` | Start or end station name is missing (mostly dockless e-bikes) | **flagged, kept** | 2,006,516 | 31.42% |

**Why missing stations are kept:** they are mostly dockless e-bike trips. Dropping them would remove a third of
the data and bias the bike-type and timing results. They are only left out of station-level analysis.

---

## Repository structure

```text
├── .github/workflows/
│   ├── ci.yml                   # Ruff + pytest on every push and pull request
│   └── keep-alive.yml           # Wakes and checks the live app twice a day
├── app/
│   ├── streamlit_app.py         # Dashboard: filters, charts, map, opportunity, quality log
│   └── data/                    # Small marts built by the pipeline (versioned, ~0.6 MB)
├── docs/
│   ├── assets/                  # Charts and screenshots used in this README
│   └── key_numbers.json         # Key numbers written by the notebook
├── notebooks/
│   └── cyclistic_case_study.ipynb  # Narrative analysis, executed with outputs
├── scripts/
│   ├── download_data.py         # Latest 12 months from the Divvy bucket -> data/raw/
│   ├── wake_streamlit.py        # Keep-alive health check run twice a day by GitHub Actions
│   ├── capture_screenshots.py   # Dashboard screenshots (Playwright)
│   └── make_social_preview.py   # GitHub social preview image
├── sql/                         # DuckDB pipeline, one readable file per step
├── src/cyclistic/
│   ├── config.py                # Paths and labels
│   ├── pipeline.py              # Runs the SQL steps, reconciles and exports
│   ├── metrics.py               # Metrics shared by the notebook and the app
│   └── charts.py                # Plotly charts shared by the notebook and the app
└── tests/                       # Cleaning rules, metrics, month selection, README numbers
```

---

## How to run

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1   ·   Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt

# 1. Download the data (about 1.2 GB of CSVs; pin --end for an exact rerun)
python scripts/download_data.py --end 202611

# 2. Build the clean table, quality log and marts (about 15 seconds)
PYTHONPATH=src python -m cyclistic.pipeline        # PowerShell: $env:PYTHONPATH="src"; python -m cyclistic.pipeline

# 3. Open the dashboard (works with the versioned marts alone, no download needed)
streamlit run app/streamlit_app.py

# 4. Lint and tests
ruff check . && pytest
```

The notebook runs top to bottom with Jupyter once steps 1 and 2 are done.

---

## Limitations

- **No rider id:** the opportunity is sized in trips, not people.
- **No prices or revenue:** the value of a conversion is not estimated.
- **Commute-like is a behavioural rule**, not a declared trip purpose; some tourist trips at rush hour match it,
  which is why station targeting filters for commuter hubs.
- **Dockless e-bike coordinates are rounded** to 0.01° (about 1 km), adding noise to their distances.
- Cyclistic is a fictional company; the data is Divvy's, used as in the Google certificate case study.

---

## Data source and license

Trip data from [Divvy](https://divvybikes.com/system-data), provided by **Lyft Bikes and Scooters, LLC**
("Bikeshare") under the [Divvy Data License Agreement](https://divvybikes.com/data-license-agreement). Downloaded
from the public bucket <https://divvy-tripdata.s3.amazonaws.com/index.html>. The raw files are not
redistributed in this repository; `scripts/download_data.py` fetches them. Map tiles © OpenStreetMap
contributors © CARTO.

---

## Author

Built by **Marco Galvão**. [Portfolio](https://www.marcogalvao.com.br/en) · [LinkedIn](https://www.linkedin.com/in/marcoagalvao/)
