"""Month selection in the download script (no network)."""

import pytest

from scripts.download_data import select_months

AVAILABLE = [f"2026{m:02d}" for m in range(1, 12)]


def test_latest_months_by_default():
    assert select_months(AVAILABLE, 3, None) == ["202609", "202610", "202611"]


def test_end_month_pins_the_period():
    assert select_months(AVAILABLE, 2, "202605") == ["202604", "202605"]


def test_rejects_unknown_end_month():
    with pytest.raises(SystemExit):
        select_months(AVAILABLE, 2, "209901")


def test_rejects_too_few_months():
    with pytest.raises(SystemExit):
        select_months(AVAILABLE, 24, None)
