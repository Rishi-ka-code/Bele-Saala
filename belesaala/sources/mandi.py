"""Mandi prices from Agmarknet via data.gov.in. Falls back to the MSP-based range."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request

from belesaala import net

from belesaala import config
from belesaala.data.crops import CROPS

RESOURCE = "9ef84268-d588-465a-a308-a864a43d0070"   # "Current daily price of various commodities"
COMMODITY = {"paddy": "Paddy(Dhan)(Common)", "ragi": "Ragi (Finger Millet)", "maize": "Maize",
             "sugarcane": "Sugarcane"}   # most cane goes to factories at FRP: mandi records may be empty


_cache: dict = {}


def fetch_records(crop: str, state: str = "Karnataka", district: str | None = None) -> list[dict]:
    q = {"api-key": config.DATA_GOV_API_KEY, "format": "json", "limit": 500,
         "filters[state]": state, "filters[commodity]": COMMODITY[crop]}
    if district:
        q["filters[district]"] = district
    url = f"https://api.data.gov.in/resource/{RESOURCE}?{urllib.parse.urlencode(q)}"
    with net.urlopen(url, 20) as r:
        return json.load(r).get("records", [])


def parse_range(recs: list[dict]) -> tuple[float, float, float] | None:
    """P10 / median / P90 of modal prices (Rs per quintal); None if fewer than 3 records."""
    modal = sorted(float(x["modal_price"]) for x in recs if x.get("modal_price") not in (None, "", "NA"))
    if len(modal) < 3:
        return None
    return modal[len(modal) // 10], modal[len(modal) // 2], modal[(9 * len(modal)) // 10]


def price_range(crop: str, state: str = "Karnataka", district: str | None = None,
                live: bool = True) -> tuple[tuple[float, float, float], str]:
    """District prices if it has 3+ records today, else state-wide, else MSP/FRP default.
    live=False (demo farmers) always uses the MSP/FRP default. Live results are cached for an hour."""
    hit = _cache.get((crop, state, district))
    if live and hit and hit[0] > time.time() - 3600:
        return hit[1]
    if live and config.DATA_GOV_API_KEY and crop in COMMODITY:
        try:
            for d in ([district] if district else []) + [None]:
                rng = parse_range(fetch_records(crop, state, d))
                if rng:
                    out = rng, f"agmarknet-{d}" if d else "agmarknet"
                    _cache[(crop, state, district)] = (time.time(), out)
                    return out
        except Exception as e:                   # noqa: BLE001
            print(f"[mandi] data.gov.in failed: {type(e).__name__}")   # not e: the URL holds the key
    return CROPS[crop]["price_per_q"], "msp-default"
