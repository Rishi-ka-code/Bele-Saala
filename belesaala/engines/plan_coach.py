"""Farm Plan Coach: compare the farmer's own plan with soil-test based practice.

Deterministic: every saving shown to the farmer is computed here, not by the LLM.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from belesaala.data.crops import CROPS, FERTILISER, HA_PER_ACRE, SOIL_ADJUST
from belesaala.models import CropPlan, Plot


@dataclass
class FertiliserAdvice:
    recommended_bags: dict[str, float]      # per acre
    planned_bags: dict[str, float]          # per acre
    cost_planned: int                       # whole plot
    cost_recommended: int                   # whole plot
    saving: int                             # whole plot (negative = should spend more)
    flags: list[str]


@dataclass
class PlanAdvice:
    crop: str
    fertiliser: FertiliserAdvice
    tips: list[dict] = field(default_factory=list)   # {"key", "saving", "detail"}
    total_saving: int = 0


def recommended_bags_per_acre(crop: str, plot: Plot) -> dict[str, float]:
    n, p, k = CROPS[crop]["npk_kg_per_ha"]
    n *= SOIL_ADJUST[plot.soil_n] * HA_PER_ACRE
    p *= SOIL_ADJUST[plot.soil_p] * HA_PER_ACRE
    k *= SOIL_ADJUST[plot.soil_k] * HA_PER_ACRE
    dap_kg = p / FERTILISER["dap"]["P"]
    urea_kg = max(0.0, n - dap_kg * FERTILISER["dap"]["N"]) / FERTILISER["urea"]["N"]
    mop_kg = k / FERTILISER["mop"]["K"]
    half = lambda x: round(x * 2) / 2          # farmers buy in half bags at best
    return {
        "urea": half(urea_kg / FERTILISER["urea"]["bag_kg"]),
        "dap": half(dap_kg / FERTILISER["dap"]["bag_kg"]),
        "mop": half(mop_kg / FERTILISER["mop"]["bag_kg"]),
    }


def fertiliser_advice(plan: CropPlan, plot: Plot) -> FertiliserAdvice:
    rec = recommended_bags_per_acre(plan.crop, plot)
    planned = {"urea": plan.urea_bags, "dap": plan.dap_bags, "mop": plan.mop_bags}
    cost = lambda bags: int(sum(bags[f] * FERTILISER[f]["price"] for f in bags) * plan.acres)
    flags = []
    for f in rec:
        if planned[f] > rec[f] + 0.5:
            flags.append(f"too_much_{f}")
        elif planned[f] < rec[f] - 0.5:
            flags.append(f"too_little_{f}")
    c_plan, c_rec = cost(planned), cost(rec)
    return FertiliserAdvice(rec, planned, c_plan, c_rec, c_plan - c_rec, flags)


def coach(plan: CropPlan, plot: Plot, cash_needed_before_harvest: bool = False) -> PlanAdvice:
    crop = CROPS[plan.crop]
    fert = fertiliser_advice(plan, plot)
    advice = PlanAdvice(plan.crop, fert)
    if fert.saving > 0:
        advice.tips.append({"key": "fertiliser", "saving": fert.saving,
                            "detail": f"soil-test dose instead of {plan.urea_bags}/{plan.dap_bags}/{plan.mop_bags} bags"})

    # Seed rate: big saving for paddy if the farmer over-seeds a nursery.
    rates = crop["seed_kg_per_acre"]
    if plan.method in rates and plan.seed_kg > rates[plan.method] * 1.15:
        extra_kg = (plan.seed_kg - rates[plan.method]) * plan.acres
        advice.tips.append({"key": "seed_rate", "saving": int(extra_kg * 40),     # ~Rs 40/kg certified seed, VERIFY
                            "detail": f"{rates[plan.method]} kg/acre is enough for {plan.method}"})
    if plan.crop == "paddy" and plan.method == "transplanted":
        advice.tips.append({"key": "sri_dsr", "saving": 0,
                            "detail": "SRI or direct-seeded rice: less seed, water and labour; ask Raitha Samparka Kendra"})

    # Selling time: storable crop + no cash pressure -> do not sell in the harvest glut.
    if crop["storable"] and plan.sell_at_harvest:
        advice.tips.append({"key": "storage_loan", "saving": 0,
                            "detail": "store in a registered warehouse and take a pledge loan (e-NWR) instead of selling at harvest-time prices"
                            if cash_needed_before_harvest else "hold part of the harvest; prices are usually lowest right after harvest"})

    advice.tips.append({"key": "schemes", "saving": 0,
                        "detail": "PM-KISAN Rs 6,000/yr, free Soil Health Card test, PMFBY crop insurance, drip/sprinkler subsidy (PMKSY)"})
    advice.total_saving = sum(t["saving"] for t in advice.tips)
    return advice
