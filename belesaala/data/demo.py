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


FARMERS = {"F001": ramesh}
