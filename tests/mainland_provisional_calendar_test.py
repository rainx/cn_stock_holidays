"""2027 calendar verified against both official exchange notices."""

import datetime
import json
from pathlib import Path

from cn_stock_holidays.common import _get_from_file

ROOT = Path(__file__).resolve().parents[1]


def test_mainland_2027_source_dates() -> None:
    record = json.loads((ROOT / "docs/mainland-calendar-2027.json").read_text())
    assert record["status"] == "confirmed"
    assert {source["exchange"] for source in record["official_sources"]} == {
        "SSE",
        "SZSE",
    }
    assert all(
        source["holidays"] == record["holidays"]
        for source in record["official_sources"]
    )
    expected = {
        datetime.datetime.strptime(value, "%Y%m%d").date()
        for value in record["holidays"]
    }
    actual = _get_from_file(str(ROOT / "cn_stock_holidays/data.txt"))
    assert {day for day in actual if day.year == 2027} == expected
    assert len(expected) == 18
    assert all(day.weekday() < 5 for day in expected)
    assert datetime.date(2027, 2, 5) in expected
    assert datetime.date(2027, 2, 15) not in expected
