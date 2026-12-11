"""Metric functions on small hand-made marts."""

import pandas as pd
import pytest

from cyclistic import metrics


@pytest.fixture
def trips() -> pd.DataFrame:
    rows = [
        # month, rider, bike, dow, hour, trips, minutes, round, with_stations, commute
        ("2026-07-01", "member", "classic_bike", 1, 8, 60, 600, 0, 60, 40),
        ("2026-07-01", "member", "electric_bike", 6, 14, 20, 300, 2, 20, 0),
        ("2026-07-01", "casual", "electric_bike", 2, 8, 10, 150, 0, 10, 8),
        ("2026-08-01", "casual", "classic_bike", 7, 13, 30, 900, 6, 20, 0),
    ]
    cols = [
        "month",
        "rider_type",
        "rideable_type",
        "day_of_week",
        "start_hour",
        "trips",
        "total_minutes",
        "round_trips",
        "trips_with_stations",
        "commute_like_trips",
    ]
    df = pd.DataFrame(rows, columns=cols)
    df["month"] = pd.to_datetime(df["month"])
    return df


def test_filter_by_each_dimension(trips):
    assert metrics.filter_mart(trips, months=["2026-08-01"])["trips"].sum() == 30
    assert metrics.filter_mart(trips, riders=["member"])["trips"].sum() == 80
    assert metrics.filter_mart(trips, bikes=["electric_bike"])["trips"].sum() == 30
    assert metrics.filter_mart(trips, riders=[]).empty


def test_rider_kpis(trips):
    kpis = metrics.rider_kpis(trips)
    assert list(kpis.index) == ["member", "casual"]
    assert kpis.loc["member", "trips"] == 80
    assert kpis.loc["casual", "share_of_trips"] == pytest.approx(40 / 120)
    assert kpis.loc["casual", "avg_minutes"] == pytest.approx(1050 / 40)
    assert kpis.loc["casual", "weekend_share"] == pytest.approx(30 / 40)
    assert kpis.loc["casual", "round_trip_share"] == pytest.approx(6 / 30)
    assert kpis.loc["member", "commute_like_share"] == pytest.approx(40 / 80)


def test_shares_sum_to_one_per_rider(trips):
    shares = metrics.share_within_rider(trips, "start_hour")
    assert shares.groupby("rider_type")["share"].sum().tolist() == pytest.approx([1.0, 1.0])


def test_opportunity_sizing(trips):
    opp = metrics.opportunity(trips)
    assert opp["casual_trips"] == 40
    assert opp["casual_commute_like_trips"] == 8
    assert opp["casual_morning_commute_trips"] == 8
    assert opp["casual_commute_like_share"] == pytest.approx(0.2)
    assert opp["member_commute_like_share"] == pytest.approx(0.5)


def test_implied_riders_states_its_assumption():
    table = metrics.implied_riders(1000, [50, 100])
    assert table.to_dict("records") == [
        {"assumed_trips_per_rider_per_year": 50, "implied_riders": 20},
        {"assumed_trips_per_rider_per_year": 100, "implied_riders": 10},
    ]


def test_station_summary_casual_share():
    stations = pd.DataFrame(
        {
            "month": pd.to_datetime(["2026-07-01"] * 3),
            "rider_type": ["casual", "member", "casual"],
            "rideable_type": ["classic_bike"] * 3,
            "station_name": ["Navy Pier", "Navy Pier", "Clark St"],
            "lat": [41.89, 41.89, 41.88],
            "lng": [-87.60, -87.60, -87.63],
            "trips": [30, 10, 5],
            "weekend_trips": [20, 2, 1],
            "commute_like_trips": [0, 5, 1],
        }
    )
    summary = metrics.station_summary(stations)
    pier = summary.set_index("station_name").loc["Navy Pier"]
    assert pier["casual_share"] == pytest.approx(0.75)
    assert pier["casual_weekend_trips"] == 20
    assert summary.iloc[0]["station_name"] == "Navy Pier"
