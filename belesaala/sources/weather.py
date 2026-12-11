"""Rainfall from Open-Meteo (free, no key). Ratio of this season's rain to the
same window averaged over the previous 10 years."""
from __future__ import annotations

import datetime as dt
import json
import urllib.parse
import urllib.request

from belesaala import net

ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
FORECAST = "https://api.open-meteo.com/v1/forecast"


def _get(url: str, params: dict) -> dict:
    with net.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=20) as r:
        return json.load(r)


def rain_total(lat: float, lon: float, start: dt.date, end: dt.date) -> float:
    d = _get(ARCHIVE, {"latitude": lat, "longitude": lon, "start_date": start, "end_date": end,
                       "daily": "precipitation_sum", "timezone": "Asia/Kolkata"})
    return sum(x or 0 for x in d["daily"]["precipitation_sum"])


def season_rain_ratio(lat: float, lon: float, start: dt.date, end: dt.date, years: int = 10) -> float | None:
    try:
        now = rain_total(lat, lon, start, end)
        past = [rain_total(lat, lon, start.replace(year=start.year - k), end.replace(year=end.year - k))
                for k in range(1, years + 1)]
        normal = sum(past) / len(past)
        return round(now / normal, 2) if normal else None
    except Exception as e:                       # noqa: BLE001
        print(f"[weather] Open-Meteo failed: {e}")
        return None


def rain_next_days(lat: float, lon: float, days: int = 3) -> list[tuple[str, float]]:
    """For 'spray before rain' reminders."""
    try:
        d = _get(FORECAST, {"latitude": lat, "longitude": lon, "daily": "precipitation_sum",
                            "forecast_days": days, "timezone": "Asia/Kolkata"})
        return list(zip(d["daily"]["time"], d["daily"]["precipitation_sum"]))
    except Exception as e:                       # noqa: BLE001
        print(f"[weather] forecast failed: {e}")
        return []
