"""Plain data models. Money is always in whole rupees, months are 1-12."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

LANGS = ("en", "hi", "kn")
HIGH_COST_RATE = 12.0  # % per year; above this a loan is "costly"


@dataclass
class Loan:
    lender: str                 # what the farmer calls it, e.g. "Spandana MFI"
    kind: str                   # coop_crop | kcc | bank_term | mfi | moneylender | shg
    principal: int
    annual_rate: float          # % per year
    schedule: str               # monthly | bullet | interest_only
    emi: int = 0                # monthly instalment (schedule=monthly)
    due_month: Optional[int] = None   # month the principal is due (bullet / interest_only)
    months_left: int = 12       # remaining instalments (schedule=monthly)

    @property
    def high_cost(self) -> bool:
        return self.annual_rate > HIGH_COST_RATE


@dataclass
class CropPlan:
    crop: str                   # key into data.crops.CROPS
    acres: float
    sowing_month: int
    harvest_month: int
    irrigated: bool = True
    # what the farmer told us he will use, per acre
    urea_bags: float = 0.0      # 45 kg bags
    dap_bags: float = 0.0       # 50 kg bags
    mop_bags: float = 0.0       # 50 kg bags
    seed_kg: float = 0.0
    method: str = ""            # e.g. "transplanted", "SRI", "DSR"
    labour_cost: int = 0        # whole season, whole plot
    other_cost: int = 0         # seed, pesticide, water, hire... whole season, whole plot
    sell_at_harvest: bool = True


@dataclass
class Plot:
    id: str
    survey_no: str
    village: str
    lat: float
    lon: float
    acres: float
    polygon: Optional[list[tuple[float, float]]] = None   # [(lon, lat), ...]
    soil_n: str = "medium"      # Soil Health Card rating: low | medium | high
    soil_p: str = "medium"
    soil_k: str = "medium"


@dataclass
class Farmer:
    id: str
    name: str
    phone: str
    lang: str
    village: str
    district: str
    cash_in_hand: int
    household_monthly_expense: int
    other_monthly_income: int        # wages, dairy, pension...
    loans: list[Loan] = field(default_factory=list)
    plans: list[CropPlan] = field(default_factory=list)
    plots: list[Plot] = field(default_factory=list)
    pmfby_enrolled: bool = False
    telegram_chat_id: Optional[int] = None
    has_internet: bool = False
    consent_calls: bool = True       # DPDP: farmer opted in to calls
    consent_family_alert: bool = False
    live_data: bool = False          # True: real satellite + mandi data. Demo farmers keep their scripted story.
