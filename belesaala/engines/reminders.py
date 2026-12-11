"""Scheduled reminders: EMI coming, sowing coming (with soil-test shopping list), rain before spraying."""
from __future__ import annotations

import datetime as dt

from belesaala.data.crops import crop_name
from belesaala.engines.plan_coach import recommended_bags_per_acre
from belesaala.messages.compose import rs, t
from belesaala.models import Farmer


def due(farmer: Farmer, today: dt.date, rain_days: list[tuple[str, float]] | None = None) -> list[tuple[str, str]]:
    lang, out = farmer.lang, []
    nxt = today.month % 12 + 1
    for loan in farmer.loans:
        if loan.schedule == "monthly" and loan.months_left > 0:
            out.append(("emi", t("emi_reminder", lang, amount=rs(loan.emi), lender=loan.lender)))
        if loan.due_month == nxt:
            amt = loan.principal * (1 + loan.annual_rate / 100) if loan.schedule == "bullet" else loan.principal
            out.append(("emi_soon", t("emi_soon", lang, lender=loan.lender, amount=rs(amt))))
    for plan in farmer.plans:
        if plan.sowing_month == nxt and farmer.plots:
            r = recommended_bags_per_acre(plan.crop, farmer.plots[0])
            out.append(("sowing", t("sowing_soon", lang, crop=crop_name(plan.crop, lang),
                                    urea=f"{r['urea']:g}", dap=f"{r['dap']:g}", mop=f"{r['mop']:g}")))
    in_season = any(0 <= (today.month - p.sowing_month) % 12 <= 2 for p in farmer.plans)
    wet = next((d for d, mm in (rain_days or []) if (mm or 0) >= 5), None)
    if in_season and wet:
        day = dt.date.fromisoformat(wet)
        out.append(("rain", t("spray_rain", lang, day=day.strftime("%d-%m"))))
    return out
