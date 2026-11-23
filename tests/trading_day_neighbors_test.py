"""Check neighbor queries against independently enumerated calendar days."""

import datetime
import json
from pathlib import Path

import pytest

from cn_stock_holidays import data, data_hk

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("is_hk", [False, True], ids=["mainland", "hong-kong"])
def test_2027_trading_day_neighbors(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    request: pytest.FixtureRequest,
    is_hk: bool,
) -> None:
    if is_hk:
        record = json.loads((ROOT / "docs/hk-calendar-sources.json").read_text())[
            "2027"
        ]
    else:
        record = json.loads((ROOT / "docs/mainland-calendar-2027.json").read_text())
    holidays = {
        datetime.datetime.strptime(value, "%Y%m%d").date()
        for value in record["holidays"]
    }
    half_days = {
        datetime.datetime.strptime(value, "%Y%m%d").date()
        for value in record.get("half_days", [])
    }
    # Isolate the readers used by the factories, including captured cached functions.
    monkeypatch.setattr(data, "get_cache_path", lambda: str(tmp_path / "mainland.txt"))
    monkeypatch.setattr(data_hk, "get_cache_path", lambda: str(tmp_path / "hk.txt"))
    monkeypatch.setattr(data, "get_local", lambda **kwargs: holidays)
    monkeypatch.setattr(data_hk, "get_local", lambda **kwargs: holidays | half_days)
    monkeypatch.setattr(
        data_hk, "get_local_with_half_day", lambda **kwargs: (holidays, half_days)
    )
    for reader in (
        data.get_cached,
        data_hk.get_cached,
        data_hk.get_cached_with_half_day,
    ):
        reader.cache_clear()
        request.addfinalizer(reader.cache_clear)
    api = data_hk if is_hk else data
    days = [datetime.date(2027, 1, 1) + datetime.timedelta(days=i) for i in range(365)]
    trading_days = [day for day in days if day.weekday() < 5 and day not in holidays]
    for day in days:
        assert api.is_trading_day(day) == (day in trading_days)
        previous_days = [value for value in trading_days if value < day]
        next_days = [value for value in trading_days if value > day]
        for value in (day, datetime.datetime.combine(day, datetime.time(10))):
            if previous_days:
                assert api.previous_trading_day(value) == previous_days[-1]
            if next_days:
                assert api.next_trading_day(value) == next_days[0]
    assert list(api.trading_days_between(days[0], days[-1])) == trading_days
