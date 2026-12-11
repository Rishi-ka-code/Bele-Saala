"""Harvest-income forecast: crop health (NDVI) + rain -> yield range x price range.

v1 is a transparent rule model so every number can be explained. For registered farmers the
yield prior comes from the trained district model (engines/yield_model.py, DES district data);
`yield_multiplier` (NDVI health + rain) is applied on top. Demo farmers keep the fixed constants.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from belesaala.data.crops import CROPS
from belesaala.models import CropPlan


@dataclass
class Forecast:
    crop: str
    acres: float
    harvest_month: int
    health_index: float        # observed / normal NDVI, 1.0 = normal
    health: str                # good | average | stressed
    yield_q: tuple[float, float, float]     # p10 / p50 / p90 total quintals
    income: tuple[int, int, int]            # p10 / p50 / p90 rupees
    notes: list[str]


def normal_ndvi(crop: str, day: int) -> float:
    """Typical NDVI of a healthy crop `day` days after sowing (rise, plateau, senescence)."""
    c = CROPS[crop]
    L, peak = c["season_days"], c["ndvi_peak"]
    base = 0.2
    rise = 1 / (1 + math.exp(-(day - 0.30 * L) / (0.07 * L)))
    fall = 1 / (1 + math.exp((day - 0.85 * L) / (0.05 * L)))
    return base + (peak - base) * rise * fall


def health_index(crop: str, series: list[tuple[int, float]]) -> float:
    """Mean ratio of observed to normal NDVI over the most recent 45 days of observations."""
    if not series:
        return 1.0
    last_day = max(d for d, _ in series)
    recent = [(d, v) for d, v in series if d >= last_day - 45 and normal_ndvi(crop, d) > 0.25]
    if not recent:
        return 1.0
    return sum(v / normal_ndvi(crop, d) for d, v in recent) / len(recent)


def yield_multiplier(hi: float, rain_ratio: float | None, irrigated: bool) -> float:
    m = 1 + 1.6 * (hi - 1)                      # 10% below normal NDVI -> ~16% less yield
    if rain_ratio is not None and not irrigated and rain_ratio < 0.6:
        m -= 0.10                               # rainfed crop in a deficit season
    return max(0.35, min(1.12, m))


def classify(hi: float) -> str:
    return "good" if hi >= 0.95 else ("average" if hi >= 0.85 else "stressed")


def yield_prior(plan: CropPlan, district: str | None) -> tuple[tuple[float, float, float], str | None]:
    """Bad / likely / good quintals per acre before the season's NDVI + rain adjustment.

    With a district (registered farmers) this is the trained DES district model; otherwise, or when the model
    does not know the district/crop, the fixed CROPS constants (the demo farmers always use these)."""
    if district:
        from belesaala.engines import yield_model
        season = yield_model.season_for(plan.crop, plan.sowing_month)
        dy = yield_model.district_yield(district, plan.crop, season)
        if dy:
            name = yield_model.district_name(district) or district
            return dy, (f"District model (DES 1998-2023): {name} {season.lower()} {plan.crop} likely {dy[1]:g} q/acre "
                        f"(bad year {dy[0]:g}, good year {dy[2]:g})")
    return CROPS[plan.crop]["yield_q_per_acre"], None


def forecast(plan: CropPlan, ndvi_series: list[tuple[int, float]], rain_ratio: float | None = None,
             price_range: tuple[float, float, float] | None = None, draws: int = 4000, seed: int = 7,
             district: str | None = None) -> Forecast:
    c = CROPS[plan.crop]
    hi = health_index(plan.crop, ndvi_series)
    mult = yield_multiplier(hi, rain_ratio, plan.irrigated)
    prior, prior_note = yield_prior(plan, district)
    lo, mid, top = (y * mult * plan.acres for y in prior)
    plo, pmid, ptop = price_range or c["price_per_q"]

    rng = random.Random(seed)
    ys, incs = [], []
    for _ in range(draws):
        y = rng.triangular(lo, top, mid)
        p = rng.triangular(plo, ptop, pmid)
        ys.append(y)
        incs.append(y * p)
    ys.sort(); incs.sort()
    q = lambda xs, f: xs[int(f * (len(xs) - 1))]

    notes = [f"NDVI is {hi:.0%} of a normal {plan.crop} crop at this stage"]
    if prior_note:
        notes.append(prior_note)
    if rain_ratio is not None:
        notes.append(f"season rain so far is {rain_ratio:.0%} of normal")
    return Forecast(
        crop=plan.crop, acres=plan.acres, harvest_month=plan.harvest_month,
        health_index=round(hi, 3), health=classify(hi),
        yield_q=(round(q(ys, .1), 1), round(q(ys, .5), 1), round(q(ys, .9), 1)),
        income=(int(q(incs, .1)), int(q(incs, .5)), int(q(incs, .9))),
        notes=notes,
    )
