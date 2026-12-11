"""Shared fixtures: a tiny raw CSV with one row per cleaning rule."""

import csv
from pathlib import Path

import duckdb
import pytest

from cyclistic import pipeline

HEADER = [
    "ride_id",
    "rideable_type",
    "started_at",
    "ended_at",
    "start_station_name",
    "start_station_id",
    "end_station_name",
    "end_station_id",
    "start_lat",
    "start_lng",
    "end_lat",
    "end_lng",
    "member_casual",
]

# Two docked stations about 1.1 km apart in the Loop.
A = ("Clark St & Lake St", "A1", "41.8860", "-87.6309")
B = ("State St & Harrison St", "B1", "41.8740", "-87.6277")


def trip(ride_id, start, end, *, rider="casual", bike="classic_bike", a=A, b=B, end_lat=None, end_lng=None):
    return [
        ride_id,
        bike,
        start,
        end,
        a[0],
        a[1],
        b[0],
        b[1],
        a[2],
        a[3],
        b[2] if end_lat is None else end_lat,
        b[3] if end_lng is None else end_lng,
        rider,
    ]


# Expected drop reason for each ride (None = kept). 2026-07-01 is a Wednesday.
CASES = {
    "ok_commute": (trip("ok_commute", "2026-07-01 08:00:00", "2026-07-01 08:12:00"), None),
    "ok_weekend": (trip("ok_weekend", "2026-07-04 14:00:00", "2026-07-04 14:40:00", rider="member"), None),
    "ok_dockless": (
        trip(
            "ok_dockless",
            "2026-07-02 17:00:00",
            "2026-07-02 17:10:00",
            bike="electric_bike",
            a=("", "", "41.89", "-87.63"),
            b=("", "", "41.87", "-87.63"),
        ),
        None,
    ),
    "dup": (trip("dup", "2026-07-01 09:00:00", "2026-07-01 09:10:00"), None),
    "dup_again": (trip("dup", "2026-07-01 09:00:00", "2026-07-01 09:10:00"), "duplicate_ride_id"),
    "missing_rider": (
        trip("missing_rider", "2026-07-01 10:00:00", "2026-07-01 10:10:00", rider=""),
        "missing_required_field",
    ),
    "bad_time": (trip("bad_time", "not a date", "2026-07-01 10:10:00"), "missing_required_field"),
    "boundary": (trip("boundary", "2026-06-30 23:55:00", "2026-07-01 00:10:00"), "outside_source_month"),
    "negative": (trip("negative", "2026-07-01 10:10:00", "2026-07-01 10:00:00"), "negative_duration"),
    "short": (trip("short", "2026-07-01 10:00:00", "2026-07-01 10:00:59"), "under_60_seconds"),
    "long": (trip("long", "2026-07-01 10:00:00", "2026-07-02 10:00:01"), "over_24_hours"),
    "test_station": (
        trip(
            "test_station",
            "2026-07-01 10:00:00",
            "2026-07-01 10:20:00",
            b=("Hastings Test Station", "T1", "41.88", "-87.63"),
        ),
        "test_or_maintenance_station",
    ),
    "no_end_coords": (
        trip("no_end_coords", "2026-07-01 10:00:00", "2026-07-01 10:20:00", end_lat="", end_lng=""),
        "missing_coordinates",
    ),
    "outside_chicago": (
        trip("outside_chicago", "2026-07-01 10:00:00", "2026-07-01 10:20:00", end_lat="0", end_lng="0"),
        "coordinates_outside_chicago",
    ),
}


@pytest.fixture(scope="session")
def raw_dir(tmp_path_factory) -> Path:
    folder = tmp_path_factory.mktemp("raw")
    with open(folder / "202607-divvy-tripdata.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(HEADER)
        for row, _ in CASES.values():
            writer.writerow(row)
    return folder


@pytest.fixture(scope="session")
def con(raw_dir) -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    pipeline.build(connection, raw_dir / "*-divvy-tripdata.csv")
    return connection
