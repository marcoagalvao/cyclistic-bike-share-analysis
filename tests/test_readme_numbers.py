"""The README quotes numbers produced by code: check they still match.

docs/key_numbers.json is written by the notebook and app/data/ by the
pipeline. If either changes, this test fails until the README is updated.
"""

import json
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
KEY = json.loads((ROOT / "docs" / "key_numbers.json").read_text(encoding="utf-8"))


def pct(x: float) -> str:
    return f"{x:.1%}"


EXPECTED = [
    f"{KEY['raw_rows']:,}",
    f"{KEY['removed_rows']:,}",
    f"{KEY['clean_rows']:,}",
    KEY["period"],
    pct(KEY["casual_share_of_trips"]),
    f"{KEY['casual_median_minutes']:.1f} min",
    f"{KEY['member_median_minutes']:.1f} min",
    f"{KEY['casual_peak_to_low']:.1f}x",
    KEY["casual_peak_month"],
    KEY["casual_low_month"],
    pct(KEY["casual_share_low"]),
    pct(KEY["casual_share_peak"]),
    pct(KEY["member_share_7_9"]),
    pct(KEY["casual_share_7_9"]),
    pct(KEY["casual_weekend_share"]),
    pct(KEY["member_weekend_share"]),
    pct(KEY["casual_round_trip_share"]),
    pct(KEY["member_round_trip_share"]),
    pct(KEY["casual_ebike_share"]),
    pct(KEY["member_ebike_share"]),
    f"{KEY['casual_commute_like_trips']:,}",
    pct(KEY["casual_commute_like_share"]),
    f"{KEY['casual_morning_commute_trips']:,}",
    pct(KEY["member_commute_like_share"]),
    *KEY["commuter_stations"][:3],
    *KEY["leisure_stations"][:3],
]


@pytest.mark.parametrize("value", EXPECTED)
def test_readme_quotes_computed_value(value):
    assert value in README


def test_readme_quality_log_matches_pipeline():
    log = pd.read_parquet(ROOT / "app" / "data" / "quality_log.parquet")
    for row in log.itertuples():
        assert f"`{row.rule}`" in README
        assert f"| {row.rows_affected:,} |" in README
