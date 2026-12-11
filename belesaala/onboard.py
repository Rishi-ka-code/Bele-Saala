"""Field-agent onboarding: one form (web page /onboard) registers a farmer with his field boundary, crop plan
and loans in one step. The same Farmer the Telegram sign-up builds, just filled in by the FPO / RSK agent."""
from __future__ import annotations

import math
import re

from belesaala import registry
from belesaala.data.crops import CROPS
from belesaala.models import LANGS, CropPlan, Farmer, Loan, Plot

LOAN_KINDS = {  # kind -> (label, usual % per year)
    "coop_crop": ("Cooperative / PACS crop loan", 0.0),
    "kcc": ("Kisan Credit Card (bank)", 7.0),
    "bank_term": ("Bank term loan", 10.0),
    "shg": ("Self-help group", 12.0),
    "mfi": ("Microfinance", 24.0),
    "moneylender": ("Moneylender", 36.0),
    "other": ("Other", 18.0),
}
SCHEDULES = ("monthly", "bullet", "interest_only")
SOIL = ("low", "medium", "high")
SQ_M_PER_ACRE = 4046.86


def polygon_acres(poly: list[list[float]]) -> float:
    """Area of a [lon, lat] ring in acres (equirectangular projection around its centre: fine for a farm)."""
    if len(poly) < 3:
        return 0.0
    lat0 = math.radians(sum(p[1] for p in poly) / len(poly))
    pts = [(math.radians(p[0]) * 6_371_000 * math.cos(lat0), math.radians(p[1]) * 6_371_000) for p in poly]
    a = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))
    return abs(a) / 2 / SQ_M_PER_ACRE


def _num(d: dict, k: str, default=0.0, lo=0.0, hi=1e9) -> float:
    v = d.get(k, default)
    try:
        v = float(default if v in (None, "") else v)
    except (TypeError, ValueError):
        raise ValueError(f"{k}: not a number")
    if not lo <= v <= hi:
        raise ValueError(f"{k}: must be between {lo:g} and {hi:g}")
    return v


def phone_e164(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 10:
        digits = "91" + digits
    if len(digits) < 11:
        raise ValueError("phone: give a 10-digit mobile number")
    return "+" + digits


def build(body: dict) -> Farmer:
    """Validate the onboarding form and build the Farmer (not saved). Raises ValueError with a readable reason."""
    name = (body.get("name") or "").strip()
    if not name:
        raise ValueError("name: required")
    lang = body.get("lang", "kn")
    if lang not in LANGS:
        raise ValueError("lang: kn, hi or en")
    poly = body.get("polygon") or None
    if poly:
        if len(poly) < 3:
            raise ValueError("polygon: mark at least 3 corners")
        poly = [(round(float(p[0]), 6), round(float(p[1]), 6)) for p in poly]
        lon, lat = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("polygon: corners are [lon, lat]")
    else:
        if body.get("lat") in (None, "") or body.get("lon") in (None, ""):
            raise ValueError("field: mark it on the map (GPS, a pin or its corners)")
        lat, lon = _num(body, "lat", None, -90, 90), _num(body, "lon", None, -180, 180)
    acres = round(_num(body, "acres", polygon_acres(poly) if poly else 1, 0.05, 500), 2)
    soil = {k: body.get(k, "medium") if body.get(k, "medium") in SOIL else "medium" for k in ("soil_n", "soil_p", "soil_k")}
    village = (body.get("village") or "").strip()
    plot = Plot("P1", (body.get("survey_no") or "").strip(), village, round(lat, 6), round(lon, 6), acres,
                polygon=poly, **soil)

    plans = []
    p = body.get("plan") or {}
    if p.get("crop"):
        if p["crop"] not in CROPS:
            raise ValueError(f"crop: one of {', '.join(CROPS)}")
        sow = int(_num(p, "sowing_month", None, 1, 12))
        plans.append(CropPlan(
            p["crop"], round(_num(p, "acres", acres, 0.05, 500), 2), sow,
            ((sow - 1 + round(CROPS[p["crop"]]["season_days"] / 30)) % 12) + 1,
            irrigated=bool(p.get("irrigated", True)),
            urea_bags=_num(p, "urea_bags", 0, 0, 20), dap_bags=_num(p, "dap_bags", 0, 0, 20),
            mop_bags=_num(p, "mop_bags", 0, 0, 20), seed_kg=_num(p, "seed_kg", 0, 0, 500),
            method="transplanted" if p["crop"] == "paddy" else "",
            labour_cost=int(_num(p, "labour_cost", 0, 0, 10_000_000))))

    loans = []
    for i, x in enumerate(body.get("loans") or [], 1):
        kind = x.get("kind", "other")
        if kind not in LOAN_KINDS:
            raise ValueError(f"loan {i}: unknown kind")
        sched = x.get("schedule", "monthly")
        if sched not in SCHEDULES:
            raise ValueError(f"loan {i}: schedule is monthly, bullet or interest_only")
        principal = int(_num(x, "principal", None, 1, 100_000_000))
        emi = int(_num(x, "emi", 0, 0, 10_000_000)) if sched == "monthly" else 0
        if sched == "monthly" and not emi:
            raise ValueError(f"loan {i}: monthly instalment amount needed")
        loans.append(Loan(
            (x.get("lender") or LOAN_KINDS[kind][0]).strip()[:60], kind, principal,
            _num(x, "annual_rate", LOAN_KINDS[kind][1], 0, 200), sched, emi=emi,
            due_month=None if sched == "monthly" else int(_num(x, "due_month", None, 1, 12)),
            months_left=max(1, math.ceil(principal / emi)) if emi else 12))

    return Farmer(
        id="", name=name[:60], phone=phone_e164(body.get("phone", "")), lang=lang, village=village,
        district=(body.get("district") or "Mysuru").strip(),
        cash_in_hand=int(_num(body, "cash_in_hand", 0)),
        household_monthly_expense=int(_num(body, "household_monthly_expense", 8000)),
        other_monthly_income=int(_num(body, "other_monthly_income", 0)),
        loans=loans, plans=plans, plots=[plot],
        pmfby_enrolled=bool(body.get("pmfby_enrolled", False)),
        has_internet=bool(body.get("has_telegram", False)),
        consent_calls=bool(body.get("consent_calls", True)),
        consent_family_alert=bool(body.get("consent_family_alert", False)),
        live_data=True)


def register(body: dict) -> Farmer:
    f = build(body)
    if not body.get("consent"):
        raise ValueError("consent: the farmer must agree before his data is saved")
    if registry.by_phone(f.phone):
        raise LookupError(f"this phone is already registered ({registry.by_phone(f.phone).id})")
    f.id = registry.new_id()
    return registry.save(f)
