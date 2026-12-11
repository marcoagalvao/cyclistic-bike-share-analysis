"""Each cleaning rule removes exactly the rows it should, and the log adds up."""

import pytest

from cyclistic import pipeline
from tests.conftest import CASES


def drop_reasons(con) -> dict:
    rows = con.execute("SELECT ride_id, drop_reason, ride_id_rank FROM trips_flagged").fetchall()
    return {(rid, rank): reason for rid, reason, rank in rows}


@pytest.mark.parametrize("case", [c for c in CASES if c not in ("dup_again", "missing_rider", "bad_time")])
def test_each_row_gets_expected_reason(con, case):
    reasons = drop_reasons(con)
    assert reasons[(case, 1)] == CASES[case][1]


def test_duplicate_keeps_first_occurrence(con):
    reasons = drop_reasons(con)
    assert reasons[("dup", 1)] is None
    assert reasons[("dup", 2)] == "duplicate_ride_id"


def test_missing_and_unparseable_fields_are_removed(con):
    reasons = drop_reasons(con)
    assert reasons[("missing_rider", 1)] == "missing_required_field"
    assert reasons[("bad_time", 1)] == "missing_required_field"


def test_quality_log_counts_match_cases(con):
    log = dict(con.execute("SELECT rule, rows_affected FROM quality_log WHERE action = 'removed'").fetchall())
    expected = {}
    for _, reason in CASES.values():
        if reason:
            expected[reason] = expected.get(reason, 0) + 1
    assert {k: v for k, v in log.items() if v} == expected


def test_quality_log_lists_every_rule_in_order(con):
    steps = [row[0] for row in con.execute("SELECT step FROM quality_log").fetchall()]
    assert steps == sorted(steps)
    assert len(steps) == 10


def test_missing_station_is_flagged_not_removed(con):
    flagged = con.execute("SELECT rows_affected FROM quality_log WHERE rule = 'missing_station_name'").fetchone()[0]
    assert flagged == 1
    kept = con.execute("SELECT has_stations, is_round_trip FROM trips_clean WHERE ride_id = 'ok_dockless'").fetchone()
    assert kept == (False, None)


def test_reconciliation_holds(con):
    summary = pipeline.check_reconciliation(con)
    expected_clean = sum(1 for _, reason in CASES.values() if reason is None)
    assert summary["clean_rows"] == expected_clean
    assert summary["raw_rows"] == len(CASES)


def test_commute_flag_and_derived_columns(con):
    row = con.execute(
        "SELECT is_commute_like, day_of_week, start_hour, season, duration_min, distance_km "
        "FROM trips_clean WHERE ride_id = 'ok_commute'"
    ).fetchone()
    is_commute, dow, hour, season, minutes, km = row
    assert is_commute is True
    assert (dow, hour, season, minutes) == (3, 8, "Summer", 12.0)
    assert km == pytest.approx(1.36, abs=0.05)
    weekend = con.execute("SELECT is_commute_like, is_weekend FROM trips_clean WHERE ride_id = 'ok_weekend'").fetchone()
    assert weekend == (False, True)
