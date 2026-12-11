"""One call that runs the whole brain for a farmer: SEE -> FORECAST -> PLAN -> MATCH."""
from __future__ import annotations

import datetime as dt
from dataclasses import asdict

from belesaala.engines.cashflow import build_report
from belesaala.engines.forecast import forecast
from belesaala.engines.plan_coach import coach
from belesaala.models import Farmer
from belesaala.sources import mandi, satellite


def analyse(farmer: Farmer, today: dt.date | None = None, use_weather: bool = False, demo_stress: float = 0.82) -> dict:
    today = today or dt.date.today()
    plot = farmer.plots[0]
    forecasts, sources, advice = [], {}, []
    for plan in farmer.plans:
        live = farmer.live_data
        stress = 1.0 if live or plan.crop != "paddy" else demo_stress      # scripted stress only in the demo story
        series, src = satellite.ndvi_series(plan, plot, today, stress, live=live)
        rain = None
        if use_weather:
            from belesaala.sources import weather
            sow = dt.date(today.year if plan.sowing_month <= today.month else today.year - 1, plan.sowing_month, 1)
            rain = weather.season_rain_ratio(plot.lat, plot.lon, sow, today - dt.timedelta(days=5))
        prices, psrc = mandi.price_range(plan.crop, district=farmer.district, live=live)
        forecasts.append(forecast(plan, series, rain, prices, district=farmer.district if live else None))
        advice.append(coach(plan, plot, cash_needed_before_harvest=True))
        sources[plan.crop] = {"ndvi": src, "price": psrc, "ndvi_points": len(series), "rain_ratio": rain}
    report = build_report(farmer, forecasts, today.month, advice)
    return {"farmer": farmer, "forecasts": forecasts, "advice": advice, "report": report, "sources": sources}


def facts(result: dict) -> dict:
    """Compact, JSON-safe facts for the LLM and the API."""
    r = result["report"]
    return {
        "farmer": result["farmer"].name,
        "crops": [{"crop": f.crop, "health": f.health, "health_index": f.health_index,
                   "income_low": f.income[0], "income_likely": f.income[1], "income_high": f.income[2],
                   "harvest_month": f.harvest_month} for f in result["forecasts"]],
        "debt_trap_meter": r.meter, "level": r.level,
        "shortfall_month": r.shortfall_month, "shortfall_amount": r.shortfall_amount,
        "fixes": [{"key": x.key, "action": _action(x), "saving": x.saving, **x.detail} for x in r.fixes],
        "after_fixes": None if not r.after_fixes else {
            "meter": r.after_fixes.meter, "level": r.after_fixes.level,
            "shortfall_month": r.after_fixes.shortfall_month, "shortfall_amount": r.after_fixes.shortfall_amount},
        "loans": [asdict(l) for l in result["farmer"].loans],
    }


MONTH = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _action(x) -> str:
    """Plain words for each fix, so the AI explains it correctly (it only rephrases these)."""
    d = x.detail
    if x.key == "swap_loan":
        return (f"Close the {d['lender']} loan ({d['rate']:g}% a year) using the 0% cooperative (PACS) crop loan; "
                f"repay that 0% loan in {MONTH[d['repay_month']]}, after the harvest.")
    if x.key == "fertiliser":
        return f"For {d['crop']}, buy the soil-health-card fertiliser dose instead of the planned bags."
    if x.key == "align_emi":
        return f"Ask the lender to move the {MONTH[d['month']]} payment to after the {MONTH[d['harvest_month']]} harvest."
    if x.key == "pmfby":
        return "The crop looks stressed and is insured under PMFBY: report the loss in time to claim."
    return x.key
