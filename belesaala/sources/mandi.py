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
COMMODITY = {"paddy": "Paddy(Dhan)(Common)", "ragi": "Ragi (Finger Millet)", "maize": "Maize"}


_cache: dict = {}


def price_range(crop: str, state: str = "Karnataka", live: bool = True) -> tuple[tuple[float, float, float], str]:
    hit = _cache.get((crop, state))
    if live and hit and hit[0] > time.time() - 3600:
        return hit[1]
    if live and config.DATA_GOV_API_KEY and crop in COMMODITY:
        try:
            q = {"api-key": config.DATA_GOV_API_KEY, "format": "json", "limit": 200,
                 "filters[state]": state, "filters[commodity]": COMMODITY[crop]}
            url = f"https://api.data.gov.in/resource/{RESOURCE}?{urllib.parse.urlencode(q)}"
            with net.urlopen(url, 20) as r:
                recs = json.load(r).get("records", [])
            modal = sorted(float(x["modal_price"]) for x in recs if x.get("modal_price"))
            if len(modal) >= 3:
                out = (modal[len(modal) // 10], modal[len(modal) // 2], modal[(9 * len(modal)) // 10]), "agmarknet"
                _cache[(crop, state)] = (time.time(), out)
                return out
        except Exception as e:                   # noqa: BLE001
            print(f"[mandi] data.gov.in failed: {e}")
    return CROPS[crop]["price_per_q"], "msp-default"
