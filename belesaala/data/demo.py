"""Demo farmer 'Ramesh' (illustrative, matches the pitch deck). Replace with a real
team-member farm before the demo: plot pin, crop plan, and (anonymised) loans."""
from belesaala import config
from belesaala.models import CropPlan, Farmer, Loan, Plot


def ramesh() -> Farmer:
    return Farmer(
        id="F001",
        name="Ramesh",
        phone=config.DEMO_PHONE,          # set DEMO_PHONE in .env (kept out of git)
        lang="kn",
        village="K.R. Nagar",
        district="Mysuru",
        cash_in_hand=35000,
        household_monthly_expense=8000,
        other_monthly_income=10500,      # dairy milk + farm wages
        pmfby_enrolled=True,
        has_internet=False,
        loans=[
            Loan("PACS crop loan", "coop_crop", 60000, 0.0, "bullet", due_month=3),
            Loan("Microfinance (JLG)", "mfi", 50000, 24.0, "monthly", emi=4700, months_left=12),
            Loan("Village moneylender", "moneylender", 50000, 36.0, "interest_only", due_month=1),
        ],
        plans=[
            CropPlan("paddy", 1.5, sowing_month=8, harvest_month=12, urea_bags=3, dap_bags=2, mop_bags=1,
                     seed_kg=30, method="transplanted", labour_cost=18000, other_cost=9000),
            CropPlan("sugarcane", 0.5, sowing_month=3, harvest_month=3, urea_bags=6, dap_bags=3, mop_bags=3,
                     labour_cost=12000, other_cost=8000),
        ],
        plots=[
            Plot("P1", "123/4", "K.R. Nagar", 12.4552, 76.3567, 2.0, soil_n="medium", soil_p="high", soil_k="medium"),
        ],
    )


def lakshmi() -> Farmer:
    """Watch: no shortfall, but a costly microfinance loan worth swapping. Hindi."""
    return Farmer(
        id="F002", name="Lakshmi", phone=config.DEMO_PHONE_2, lang="hi", village="Hunsur", district="Mysuru",
        cash_in_hand=20000, household_monthly_expense=7000, other_monthly_income=6000,   # tailoring
        loans=[
            Loan("Canara Bank KCC", "kcc", 80000, 7.0, "bullet", due_month=6),
            Loan("Stree Shakti SHG", "shg", 30000, 12.0, "monthly", emi=2800, months_left=11),
            Loan("Microfinance (JLG)", "mfi", 20000, 26.0, "monthly", emi=1950, months_left=12),
        ],
        plans=[
            CropPlan("ragi", 2.0, sowing_month=7, harvest_month=11, irrigated=False, urea_bags=1, dap_bags=1, mop_bags=0.5,
                     seed_kg=4, labour_cost=14000, other_cost=6000),
            CropPlan("maize", 1.0, sowing_month=6, harvest_month=10, urea_bags=2, dap_bags=1, mop_bags=1, seed_kg=8,
                     labour_cost=9000, other_cost=5000),
        ],
        plots=[Plot("P1", "56/2", "Hunsur", 12.3089, 76.2856, 3.0, soil_n="low", soil_p="medium", soil_k="medium")],
    )


def suresh() -> Farmer:
    """Safe: one cheap KCC loan, insured, internet. English."""
    return Farmer(
        id="F003", name="Suresh", phone=config.DEMO_PHONE_3, lang="en", village="Srirangapatna", district="Mandya",
        cash_in_hand=60000, household_monthly_expense=12000, other_monthly_income=15000,   # dairy
        pmfby_enrolled=True, has_internet=True,
        loans=[Loan("SBI KCC", "kcc", 100000, 7.0, "bullet", due_month=3)],
        plans=[
            CropPlan("sugarcane", 2.0, sowing_month=2, harvest_month=2, urea_bags=6, dap_bags=3, mop_bags=3,
                     labour_cost=30000, other_cost=15000),
            CropPlan("paddy", 1.0, sowing_month=7, harvest_month=11, urea_bags=2, dap_bags=1, mop_bags=1, seed_kg=25,
                     method="transplanted", labour_cost=12000, other_cost=6000),
        ],
        plots=[Plot("P1", "211/1", "Srirangapatna", 12.4216, 76.6932, 3.0, soil_n="medium", soil_p="medium", soil_k="high")],
    )


FARMERS = {"F001": ramesh, "F002": lakshmi, "F003": suresh}
