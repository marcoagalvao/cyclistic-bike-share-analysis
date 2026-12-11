"""Metrics computed from the aggregated marts.

Every function takes the mart DataFrames produced by the SQL pipeline and
returns a small DataFrame or dict. The notebook and the Streamlit app call
the same functions, so a number shown in one is the number shown in the other.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from cyclistic import config

RIDERS = ["member", "casual"]
MORNING_PEAK_HOURS = (7, 8, 9)


def load_marts(marts_dir: Path = config.MARTS_DIR) -> dict[str, pd.DataFrame]:
    """Read every mart Parquet file into a dict keyed by table name."""
    marts = {name: pd.read_parquet(marts_dir / f"{name}.parquet") for name in config.MART_TABLES}
    for name in ("mart_trips", "mart_duration", "mart_stations"):
        marts[name]["month"] = pd.to_datetime(marts[name]["month"])
    return marts


def filter_mart(
    df: pd.DataFrame,
    months: Iterable | None = None,
    riders: Iterable[str] | None = None,
    bikes: Iterable[str] | None = None,
) -> pd.DataFrame:
    """Keep the rows matching the selected months, rider types and bike types.

    ``None`` means "no filter" for that dimension; an empty list keeps nothing.
    """
    mask = pd.Series(True, index=df.index)
    if months is not None:
        mask &= df["month"].isin(pd.to_datetime(list(months)))
    if riders is not None:
        mask &= df["rider_type"].isin(list(riders))
    if bikes is not None:
        mask &= df["rideable_type"].isin(list(bikes))
    return df.loc[mask]


def rider_kpis(trips: pd.DataFrame) -> pd.DataFrame:
    """Headline numbers per rider type from ``mart_trips``."""
    weekend = trips["day_of_week"] >= 6
    grouped = (
        trips.assign(
            weekend_trips=trips["trips"].where(weekend, 0),
        )
        .groupby("rider_type")[
            ["trips", "total_minutes", "round_trips", "trips_with_stations", "commute_like_trips", "weekend_trips"]
        ]
        .sum()
    )
    out = pd.DataFrame(index=grouped.index)
    out["trips"] = grouped["trips"]
    out["share_of_trips"] = grouped["trips"] / grouped["trips"].sum()
    out["avg_minutes"] = grouped["total_minutes"] / grouped["trips"]
    out["weekend_share"] = grouped["weekend_trips"] / grouped["trips"]
    out["round_trip_share"] = grouped["round_trips"] / grouped["trips_with_stations"]
    out["commute_like_share"] = grouped["commute_like_trips"] / grouped["trips"]
    return out.reindex([r for r in RIDERS if r in out.index])


def share_within_rider(trips: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Trips by ``dimension`` and rider type, plus each value's share of that rider's trips.

    Shares make members (about two thirds of trips) and casual riders
    comparable on the same axis.
    """
    out = trips.groupby(["rider_type", dimension], as_index=False)["trips"].sum()
    out["share"] = out["trips"] / out.groupby("rider_type")["trips"].transform("sum")
    return out


def monthly_trips(trips: pd.DataFrame) -> pd.DataFrame:
    """Trips per month and rider type, with the casual share of each month."""
    out = trips.groupby(["month", "rider_type"], as_index=False)["trips"].sum()
    totals = out.groupby("month")["trips"].transform("sum")
    out["share_of_month"] = out["trips"] / totals
    return out


def duration_profile(duration: pd.DataFrame) -> pd.DataFrame:
    """Share of each rider type's trips in each duration bin."""
    out = duration.groupby(["rider_type", "duration_bin_min"], as_index=False)["trips"].sum()
    out["share"] = out["trips"] / out.groupby("rider_type")["trips"].transform("sum")
    labels = {0: "<5", 5: "5-10", 10: "10-15", 15: "15-20", 20: "20-30", 30: "30-45", 45: "45-60", 60: "60+"}
    out["bin_label"] = out["duration_bin_min"].map(labels)
    return out.sort_values(["rider_type", "duration_bin_min"])


def bike_mix(trips: pd.DataFrame) -> pd.DataFrame:
    """Share of each bike type within each rider type."""
    return share_within_rider(trips, "rideable_type")


def station_summary(stations: pd.DataFrame) -> pd.DataFrame:
    """One row per start station: trips by rider type and the casual share."""
    wide = stations.pivot_table(
        index=["station_name", "lat", "lng"],
        columns="rider_type",
        values="trips",
        aggfunc="sum",
        fill_value=0,
    ).reset_index()
    wide.columns.name = None
    for rider in RIDERS:
        if rider not in wide:
            wide[rider] = 0
    wide["total"] = wide["member"] + wide["casual"]
    wide["casual_share"] = wide["casual"] / wide["total"].where(wide["total"] > 0)
    weekend = stations[stations["rider_type"] == "casual"].groupby("station_name")["weekend_trips"].sum()
    wide["casual_weekend_trips"] = wide["station_name"].map(weekend).fillna(0).astype(int)
    return wide.sort_values("casual", ascending=False, ignore_index=True)


def top_stations(stations: pd.DataFrame, rider: str, n: int = 10) -> pd.DataFrame:
    """The ``n`` busiest start stations for one rider type."""
    summary = station_summary(stations)
    return summary.nlargest(n, rider)[["station_name", rider, "total", "casual_share"]].reset_index(drop=True)


def opportunity(trips: pd.DataFrame) -> dict:
    """Size the casual segment that already rides like members.

    A trip is "commute-like" when it is a weekday, rush-hour, point-to-point
    trip of 30 minutes or less (see ``is_commute_like`` in sql/00_macros.sql).
    The morning-peak subset (07:00-09:59) is the strictest signal: leisure
    rides are rare at that hour.
    """
    casual = trips[trips["rider_type"] == "casual"]
    member = trips[trips["rider_type"] == "member"]
    morning = casual["start_hour"].isin(MORNING_PEAK_HOURS)
    casual_trips = int(casual["trips"].sum())
    commute = int(casual["commute_like_trips"].sum())
    morning_commute = int(casual.loc[morning, "commute_like_trips"].sum())
    member_trips = int(member["trips"].sum())
    member_commute = int(member["commute_like_trips"].sum())
    return {
        "casual_trips": casual_trips,
        "casual_commute_like_trips": commute,
        "casual_commute_like_share": commute / casual_trips if casual_trips else 0.0,
        "casual_morning_commute_trips": morning_commute,
        "member_commute_like_share": member_commute / member_trips if member_trips else 0.0,
    }


def commute_seasonality(trips: pd.DataFrame) -> pd.DataFrame:
    """Casual commute-like trips per month: when the conversion window opens."""
    casual = trips[trips["rider_type"] == "casual"]
    out = casual.groupby("month", as_index=False)[["trips", "commute_like_trips"]].sum()
    out["commute_like_share"] = out["commute_like_trips"] / out["trips"]
    return out


def implied_riders(commute_trips: int, trips_per_rider_per_year: Iterable[int]) -> pd.DataFrame:
    """Scenario table: riders implied by a trip count under assumed usage.

    The data has no rider id, so this is a sensitivity table, not a finding:
    each row states its assumption.
    """
    rows = [
        {"assumed_trips_per_rider_per_year": k, "implied_riders": round(commute_trips / k)}
        for k in trips_per_rider_per_year
    ]
    return pd.DataFrame(rows)


def commuter_stations(stations: pd.DataFrame, min_commute_share: float = 0.30, n: int = 10) -> pd.DataFrame:
    """Stations where casual riders behave like commuters.

    Ranked by casual commute-like trips, keeping only stations where those
    trips are at least ``min_commute_share`` of the station's casual trips.
    This separates commuter hubs from tourist spots that are busy at rush hour.
    """
    casual = stations[stations["rider_type"] == "casual"]
    out = casual.groupby("station_name", as_index=False)[["trips", "commute_like_trips"]].sum()
    out["commute_like_share"] = out["commute_like_trips"] / out["trips"]
    out = out[out["commute_like_share"] >= min_commute_share]
    out = out.rename(columns={"trips": "casual_trips", "commute_like_trips": "casual_commute_like_trips"})
    return out.nlargest(n, "casual_commute_like_trips").reset_index(drop=True)


def leisure_stations(stations: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Stations with the most casual weekend trips."""
    casual = stations[stations["rider_type"] == "casual"]
    out = casual.groupby("station_name", as_index=False)[["trips", "weekend_trips"]].sum()
    out["weekend_share"] = out["weekend_trips"] / out["trips"]
    out = out.rename(columns={"trips": "casual_trips", "weekend_trips": "casual_weekend_trips"})
    return out.nlargest(n, "casual_weekend_trips").reset_index(drop=True)
