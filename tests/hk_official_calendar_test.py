"""Regression fixtures transcribed from the linked HKEX securities circulars."""

import datetime
import json
from pathlib import Path
from typing import Dict, List

import pytest

from cn_stock_holidays.common import _get_from_file_with_half_day

ROOT = Path(__file__).resolve().parents[1]


def test_official_hk_calendars() -> None:
    records: Dict[str, Dict[str, List[str]]] = json.loads(
        (ROOT / "docs/hk-calendar-sources.json").read_text()
    )
    holidays, half_days = _get_from_file_with_half_day(
        str(ROOT / "cn_stock_holidays/data_hk.txt")
    )
    for year, record in records.items():
        expected_holidays = {
            datetime.datetime.strptime(value, "%Y%m%d").date()
            for value in record["holidays"]
        }
        expected_half_days = {
            datetime.datetime.strptime(value, "%Y%m%d").date()
            for value in record["half_days"]
        }
        assert {day for day in holidays if day.year == int(year)} == expected_holidays
        assert {day for day in half_days if day.year == int(year)} == expected_half_days
        assert expected_holidays.isdisjoint(expected_half_days)
        assert all(day.weekday() < 5 for day in expected_holidays | expected_half_days)


def test_corrected_dates_through_public_api(monkeypatch: pytest.MonkeyPatch) -> None:
    from cn_stock_holidays import data_hk

    holidays, half_days = _get_from_file_with_half_day(
        str(ROOT / "cn_stock_holidays/data_hk.txt")
    )
    monkeypatch.setattr(
        data_hk, "get_cached_with_half_day", lambda: (holidays, half_days)
    )
    assert data_hk.is_trading_day(datetime.date(2025, 2, 3))
    assert not data_hk.is_trading_day(datetime.date(2025, 4, 21))
    assert not data_hk.is_half_day_trading_day(datetime.date(2025, 9, 30))
    assert data_hk.is_half_day_trading_day(datetime.date(2027, 2, 5))
    assert data_hk.is_trading_day(datetime.date(2027, 2, 5))
    assert not data_hk.is_trading_day(datetime.date(2027, 2, 8))
