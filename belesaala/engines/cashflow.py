"""Cash-flow engine + Debt-Trap Meter.

Simulates the farmer's cash month by month for 12 months under bad / likely / good
harvests, finds the first month money runs out, scores the debt trap, and tests
concrete fixes (0% crop loan swap, soil-test fertiliser) by re-running the simulation.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field

from belesaala.engines.forecast import Forecast
from belesaala.engines.plan_coach import PlanAdvice
from belesaala.models import Farmer, Loan

SCENARIOS = ("bad", "likely", "good")
COOP_ZERO_INTEREST_LIMIT = 500_000      # Karnataka 0% short-term crop loan cap, Rs


@dataclass
class MonthRow:
    month: int
    inflow: dict[str, int]
    outflow: dict[str, int]
    balance: dict[str, int]
    loan_payments: list[tuple[str, int]]


@dataclass
class Fix:
    key: str              # swap_loan | fertiliser | align_emi | pmfby | storage_loan
    saving: int
    detail: dict


@dataclass
class DebtReport:
    start_month: int
    rows: list[MonthRow]
    shortfall_month: int | None       # first month the LIKELY balance goes negative
    shortfall_amount: int             # deepest LIKELY deficit (positive number)
    bad_shortfall_month: int | None
    meter: int                        # 0-100
    level: str                        # safe | watch | trap
    debt_service_ratio: float
    high_cost_share: float
    worst_month: int | None = None    # month of the deepest LIKELY deficit
    fixes: list[Fix] = field(default_factory=list)
    after_fixes: "DebtReport | None" = None


def _months(start: int) -> list[int]:
    return [((start - 1 + i) % 12) + 1 for i in range(12)]


def _loan_payment(loan: Loan, idx: int, month: int) -> int:
    if loan.schedule == "monthly":
        return loan.emi if idx < loan.months_left else 0
    if loan.schedule == "bullet":
        return int(loan.principal * (1 + loan.annual_rate / 100)) if month == loan.due_month else 0
    if loan.schedule == "interest_only":
        pay = int(loan.principal * loan.annual_rate / 1200)
        return pay + (loan.principal if month == loan.due_month else 0)
    raise ValueError(f"unknown schedule {loan.schedule}")


def _input_costs(farmer: Farmer, months: list[int], fert_cost: dict[str, int]) -> dict[int, int]:
    """This season's costs, spread 40/30/30 over the sowing month and the two after it.
    Costs falling after the crop's harvest belong to next season and are left out."""
    out = {m: 0 for m in months}
    for plan in farmer.plans:
        total = plan.labour_cost + plan.other_cost + fert_cost.get(plan.crop, 0)
        h_idx = months.index(plan.harvest_month)
        for k, share in enumerate((0.4, 0.3, 0.3)):
            m = ((plan.sowing_month - 1 + k) % 12) + 1
            if months.index(m) <= h_idx:
                out[m] += int(total * share)
    return out


def simulate(farmer: Farmer, forecasts: list[Forecast], start_month: int,
             fert_cost: dict[str, int]) -> list[MonthRow]:
    months = _months(start_month)
    costs = _input_costs(farmer, months, fert_cost)
    bal = {s: farmer.cash_in_hand for s in SCENARIOS}
    rows = []
    for idx, m in enumerate(months):
        pays = [(l.lender, _loan_payment(l, idx, m)) for l in farmer.loans]
        pays = [(n, p) for n, p in pays if p]
        loan_out = sum(p for _, p in pays)
        inflow, outflow = {}, {}
        for si, s in enumerate(SCENARIOS):
            harvest = sum(f.income[si] for f in forecasts if f.harvest_month == m)
            inflow[s] = farmer.other_monthly_income + harvest
            outflow[s] = farmer.household_monthly_expense + costs[m] + loan_out
            bal[s] += inflow[s] - outflow[s]
        rows.append(MonthRow(m, inflow, outflow, dict(bal), pays))
    return rows


def _worst(rows: list[MonthRow]) -> int | None:
    r = min(rows, key=lambda r: r.balance["likely"])
    return r.month if r.balance["likely"] < 0 else None


def _first_negative(rows: list[MonthRow], s: str) -> int | None:
    return next((r.month for r in rows if r.balance[s] < 0), None)


def _score(farmer: Farmer, rows: list[MonthRow], forecasts: list[Forecast]) -> tuple[int, str, float, float]:
    annual_income = sum(f.income[1] for f in forecasts) + farmer.other_monthly_income * 12
    annual_debt = sum(p for r in rows for _, p in r.loan_payments)
    dsr = annual_debt / max(1, annual_income)
    total = sum(l.principal for l in farmer.loans) or 1
    hc = sum(l.principal for l in farmer.loans if l.high_cost) / total
    worst = min(min(r.balance["likely"] for r in rows), 0)
    worst_bad = min(min(r.balance["bad"] for r in rows), 0)
    cushion = farmer.household_monthly_expense * 3
    sev = min(1.0, (-worst / cushion) * 0.7 + (-worst_bad / cushion) * 0.3)
    score = round(100 * (0.40 * min(dsr / 0.6, 1) + 0.25 * hc + 0.35 * sev))
    level = "safe" if score < 35 else ("watch" if score < 65 else "trap")
    return score, level, round(dsr, 2), round(hc, 2)


def build_report(farmer: Farmer, forecasts: list[Forecast], start_month: int,
                 advice: list[PlanAdvice] | None = None, apply_fixes: bool = True) -> DebtReport:
    fert = {a.crop: a.fertiliser.cost_planned for a in (advice or [])}
    rows = simulate(farmer, forecasts, start_month, fert)
    score, level, dsr, hc = _score(farmer, rows, forecasts)
    neg = [r.balance["likely"] for r in rows if r.balance["likely"] < 0]
    rep = DebtReport(start_month, rows, _first_negative(rows, "likely"), -min(neg) if neg else 0,
                     _first_negative(rows, "bad"), score, level, dsr, hc, worst_month=_worst(rows))
    if apply_fixes:
        rep.fixes, fixed_farmer, fixed_fert = find_fixes(farmer, forecasts, rep, advice or [])
        if rep.fixes:
            rep.after_fixes = build_report(fixed_farmer, forecasts, start_month, None, apply_fixes=False)
            # re-simulate with the cheaper fertiliser plan
            rep.after_fixes.rows = simulate(fixed_farmer, forecasts, start_month, fixed_fert)
            s2, l2, d2, h2 = _score(fixed_farmer, rep.after_fixes.rows, forecasts)
            neg2 = [r.balance["likely"] for r in rep.after_fixes.rows if r.balance["likely"] < 0]
            rep.after_fixes.meter, rep.after_fixes.level = s2, l2
            rep.after_fixes.debt_service_ratio, rep.after_fixes.high_cost_share = d2, h2
            rep.after_fixes.shortfall_month = _first_negative(rep.after_fixes.rows, "likely")
            rep.after_fixes.shortfall_amount = -min(neg2) if neg2 else 0
            rep.after_fixes.worst_month = _worst(rep.after_fixes.rows)
            rep.after_fixes.bad_shortfall_month = _first_negative(rep.after_fixes.rows, "bad")
    return rep


def find_fixes(farmer: Farmer, forecasts: list[Forecast], rep: DebtReport,
               advice: list[PlanAdvice]) -> tuple[list[Fix], Farmer, dict[str, int]]:
    fixes: list[Fix] = []
    f2 = copy.deepcopy(farmer)
    order = [((rep.start_month - 1 + i) % 12) + 1 for i in range(12)]
    last_harvest = max((f.harvest_month for f in forecasts), key=order.index, default=rep.start_month)
    repay_month = (last_harvest % 12) + 1      # 0% loan repaid the month after the last harvest

    # 1. Swap costly informal / MFI debt into the 0% cooperative crop loan, within the cap.
    headroom = COOP_ZERO_INTEREST_LIMIT - sum(l.principal for l in farmer.loans if l.kind == "coop_crop")
    for loan in sorted([l for l in f2.loans if l.high_cost], key=lambda l: -l.annual_rate):
        if loan.principal > headroom:
            continue
        if loan.schedule == "monthly":
            outstanding = int(loan.emi * loan.months_left / (1 + loan.annual_rate / 100 * loan.months_left / 24))
            saving = loan.emi * loan.months_left - outstanding
        else:
            outstanding = loan.principal
            saving = int(loan.principal * loan.annual_rate / 100)
        headroom -= outstanding
        f2.loans.remove(loan)
        f2.loans.append(Loan(f"0% crop loan (replaces {loan.lender})", "coop_crop", outstanding, 0.0,
                             "bullet", due_month=repay_month))
        fixes.append(Fix("swap_loan", saving, {"lender": loan.lender, "rate": loan.annual_rate,
                                                "amount": outstanding, "repay_month": repay_month}))

    # 2. Soil-test fertiliser dose.
    fert = {}
    for a in advice:
        fert[a.crop] = a.fertiliser.cost_recommended
        if a.fertiliser.saving > 0:
            fixes.append(Fix("fertiliser", a.fertiliser.saving, {"crop": a.crop,
                                                                   "recommended": a.fertiliser.recommended_bags,
                                                                   "planned": a.fertiliser.planned_bags}))

    # 3. Shortfall before the harvest arrives -> ask lender to align EMI with harvest month.
    if rep.shortfall_month:
        later = [f.harvest_month for f in forecasts if order.index(f.harvest_month) > order.index(rep.shortfall_month)]
        if later:
            fixes.append(Fix("align_emi", 0, {"month": rep.shortfall_month,
                                               "harvest_month": min(later, key=order.index)}))

    # 4. Stressed crop + insured -> report loss in time.
    if farmer.pmfby_enrolled and any(f.health == "stressed" for f in forecasts):
        fixes.append(Fix("pmfby", 0, {"crops": [f.crop for f in forecasts if f.health == "stressed"]}))
    return fixes, f2, fert
