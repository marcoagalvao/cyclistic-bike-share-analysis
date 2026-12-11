"""Cyclistic bike-share dashboard.

    streamlit run app/streamlit_app.py

Reads only the small marts in app/data/ (built by the SQL pipeline), so it
deploys to Streamlit Community Cloud without the raw data.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cyclistic import charts, metrics  # noqa: E402
from cyclistic.config import BIKE_LABELS, RIDER_LABELS  # noqa: E402

REPO_URL = "https://github.com/marcoagalvao/cyclistic-bike-share-analysis"

st.set_page_config(page_title="Cyclistic Bike-Share Analysis", page_icon=":bike:", layout="wide")


@st.cache_data
def load() -> dict[str, pd.DataFrame]:
    return metrics.load_marts()


def pct(x: float) -> str:
    return f"{x:.1%}"


def num(x: float) -> str:
    return f"{x:,.0f}"


def plot(fig, key: str) -> None:
    st.plotly_chart(fig, width="stretch", key=key, config={"displaylogo": False})


marts = load()
all_trips = marts["mart_trips"]
summary = marts["pipeline_summary"].iloc[0]
months_available = sorted(all_trips["month"].unique())
month_labels = {pd.Timestamp(m): pd.Timestamp(m).strftime("%b %Y") for m in months_available}

# ---------------------------------------------------------------- filters
with st.sidebar:
    st.header("Filters")
    start, end = st.select_slider(
        "Months",
        options=list(month_labels),
        value=(list(month_labels)[0], list(month_labels)[-1]),
        format_func=lambda m: month_labels[m],
    )
    riders = st.multiselect(
        "Rider type", options=list(RIDER_LABELS), default=list(RIDER_LABELS), format_func=RIDER_LABELS.get
    )
    bike_options = sorted(all_trips["rideable_type"].unique())
    bikes = st.multiselect(
        "Bike type", options=bike_options, default=bike_options, format_func=lambda b: BIKE_LABELS.get(b, b)
    )
    st.caption(
        "Data: Divvy public trip data (Lyft Bikes and Scooters, LLC), "
        f"{month_labels[months_available[0]]} to {month_labels[months_available[-1]]}."
    )
    st.markdown(f"[Source code and notebook]({REPO_URL})")

selected_months = [m for m in month_labels if start <= m <= end]
trips = metrics.filter_mart(all_trips, selected_months, riders, bikes)
stations = metrics.filter_mart(marts["mart_stations"], selected_months, riders, bikes)
duration = metrics.filter_mart(marts["mart_duration"], selected_months, riders, bikes)

# ---------------------------------------------------------------- header
st.title("Cyclistic bike-share: casual riders vs. annual members")
st.markdown(
    "How do casual riders and annual members use Chicago's bike share differently, and which casual "
    "riders are most likely to buy a membership? Every number below is computed from "
    f"**{num(summary['clean_rows'])}** cleaned trips."
)

if trips.empty:
    st.warning("No trips match the filters. Select at least one month, rider type and bike type.")
    st.stop()

kpis = metrics.rider_kpis(trips)
total = int(trips["trips"].sum())
cols = st.columns(4)
cols[0].metric("Trips (filtered)", num(total))
if "casual" in kpis.index:
    cols[1].metric("Casual share of trips", pct(kpis.loc["casual", "share_of_trips"]))
    cols[2].metric("Avg casual trip", f"{kpis.loc['casual', 'avg_minutes']:.1f} min")
if "member" in kpis.index:
    cols[3].metric("Avg member trip", f"{kpis.loc['member', 'avg_minutes']:.1f} min")

tab_overview, tab_patterns, tab_map, tab_opportunity, tab_quality = st.tabs(
    ["Overview", "Trip patterns", "Stations & map", "Opportunity & recommendations", "Data quality"]
)

# ---------------------------------------------------------------- overview
with tab_overview:
    plot(charts.monthly_volume(metrics.monthly_trips(trips)), "monthly")
    left, right = st.columns(2)
    with left:
        plot(charts.weekday_profile(metrics.share_within_rider(trips, "day_of_week")), "weekday")
    with right:
        plot(charts.hourly_profile(metrics.share_within_rider(trips, "start_hour")), "hourly")
    table = kpis.rename(index=RIDER_LABELS).assign(
        trips=lambda d: d["trips"].map(num),
        share_of_trips=lambda d: d["share_of_trips"].map(pct),
        avg_minutes=lambda d: d["avg_minutes"].map(lambda v: f"{v:.1f}"),
        weekend_share=lambda d: d["weekend_share"].map(pct),
        round_trip_share=lambda d: d["round_trip_share"].map(pct),
        commute_like_share=lambda d: d["commute_like_share"].map(pct),
    )
    st.dataframe(table, width="stretch")

# ---------------------------------------------------------------- patterns
with tab_patterns:
    left, right = st.columns(2)
    with left:
        plot(charts.duration_distribution(metrics.duration_profile(duration)), "duration")
    with right:
        plot(charts.bike_mix_chart(metrics.bike_mix(trips)), "bikes")
    st.caption(
        "Shares are within each rider group, so members (about two thirds of trips) and casual riders "
        "can be compared on one axis."
    )

# ---------------------------------------------------------------- map
with tab_map:
    summary_stations = metrics.station_summary(stations)
    min_trips = st.slider("Show stations with at least this many casual trips", 0, 2000, 200, step=50)
    st.markdown("Bubble size = casual trips · color = casual share of the station's trips (orange = mostly casual).")
    plot(charts.station_map(summary_stations, min_casual_trips=min_trips), "map")
    left, right = st.columns(2)
    for rider, col in (("casual", left), ("member", right)):
        if rider in riders:
            with col:
                plot(charts.top_stations_chart(metrics.top_stations(stations, rider), rider), f"top_{rider}")

# ---------------------------------------------------------------- opportunity
with tab_opportunity:
    st.subheader("Casual riders who already ride like members")
    st.markdown(
        "A trip is **commute-like** when it is a weekday trip starting 07:00-09:59 or 16:00-18:59, goes at "
        "least 0.5 km from start to end and takes 30 minutes or less."
    )
    opp_trips = metrics.filter_mart(all_trips, selected_months, None, bikes)
    opp = metrics.opportunity(opp_trips)
    c = st.columns(4)
    c[0].metric("Casual commute-like trips", num(opp["casual_commute_like_trips"]))
    c[1].metric("Share of casual trips", pct(opp["casual_commute_like_share"]))
    c[2].metric("Weekday morning subset", num(opp["casual_morning_commute_trips"]))
    c[3].metric("Members matching the rule", pct(opp["member_commute_like_share"]))
    st.caption("Uses the month and bike filters; the rider filter does not apply here.")

    plot(charts.commute_seasonality_chart(metrics.commute_seasonality(opp_trips)), "commute_season")

    opp_stations = metrics.filter_mart(marts["mart_stations"], selected_months, None, bikes)
    commuter = metrics.commuter_stations(opp_stations)
    leisure = metrics.leisure_stations(opp_stations)
    left, right = st.columns(2)
    with left:
        st.markdown("**Commuter hubs** (commute-like ≥ 30% of casual trips)")
        st.dataframe(
            commuter.assign(commute_like_share=commuter["commute_like_share"].map(pct)),
            hide_index=True,
            width="stretch",
        )
    with right:
        st.markdown("**Leisure hotspots** (most casual weekend trips)")
        st.dataframe(leisure.assign(weekend_share=leisure["weekend_share"].map(pct)), hide_index=True, width="stretch")

    # Recommendations always use the full year so they do not change with the filters.
    year = metrics.opportunity(all_trips)
    year_kpis = metrics.rider_kpis(all_trips)
    year_mix = metrics.bike_mix(all_trips).pivot(index="rideable_type", columns="rider_type", values="share")
    year_commuter = metrics.commuter_stations(marts["mart_stations"])["station_name"].head(3).tolist()
    year_leisure = metrics.leisure_stations(marts["mart_stations"])["station_name"].head(3).tolist()
    monthly_casual = metrics.monthly_trips(all_trips).query("rider_type == 'casual'")
    peak_month = pd.Timestamp(monthly_casual.loc[monthly_casual["trips"].idxmax(), "month"]).strftime("%B")

    st.subheader("Recommendations (full year)")
    r1, r2, r3 = st.columns(3)
    with r1:
        st.markdown(
            f"""**1. Commuter conversion at rail and office hubs**

- **Who:** casual riders on weekday rush-hour, point-to-point trips:
  {num(year["casual_commute_like_trips"])} trips ({pct(year["casual_commute_like_share"])} of casual trips).
- **Where / when:** {", ".join(year_commuter)}; Mon-Fri at rush hour; launch in spring, repeat in September.
- **Measure:** conversion of casual accounts with 3+ commute-like trips in 30 days vs a holdout group."""
        )
    with r2:
        st.markdown(
            f"""**2. Summer lakefront: day pass to membership**

- **Who:** weekend leisure riders: {pct(year_kpis.loc["casual", "weekend_share"])} of casual trips are on weekends.
- **Where / when:** {", ".join(year_leisure)}; summer weekends, peaking in {peak_month}.
- **Measure:** day-pass-to-member upgrade rate within 7 days, by station and week."""
        )
    with r3:
        st.markdown(
            f"""**3. Price the e-bike minute for members**

- **Who:** casual e-bike riders: {pct(year_mix.loc["electric_bike", "casual"])} of casual trips are on e-bikes.
- **Where / when:** receipt screen after long e-bike rides, all year; strongest in spring and fall.
- **Measure:** conversion from the receipt message; members' share of e-bike minutes."""
        )

# ---------------------------------------------------------------- quality
with tab_quality:
    st.markdown(
        f"**Raw trips:** {num(summary['raw_rows'])} · **removed:** {num(summary['removed_rows'])} · "
        f"**clean:** {num(summary['clean_rows'])}. Each row is counted once, under the first rule it breaks."
    )
    st.dataframe(marts["quality_log"], hide_index=True, width="stretch")
    st.caption(
        "Rows with a missing station name are kept (mostly dockless e-bikes) and only excluded from "
        "station-level analysis. Rules live in sql/02_flag_trips.sql."
    )
