"""District yield model (DES district data): loads, sane for Mysuru, used only for registered (live_data) farmers."""
import dataclasses
import datetime as dt

from test_flows import client  # noqa: F401  (fixture)

from belesaala.data.crops import CROPS
from belesaala.data.demo import ramesh
from belesaala.engines import yield_model as ym
from belesaala.engines.forecast import forecast, normal_ndvi
from belesaala.models import CropPlan
from belesaala.pipeline import analyse, facts

DAY = dt.date(2025, 9, 20)
HEALTHY = [(d, normal_ndvi("ragi", d)) for d in range(20, 80, 5)]


def test_model_file_loads_and_is_small():
    m = ym.load()
    assert m is not None and m["features"] and m["history"] and m["metrics"]["chosen"]
    assert ym.MODEL_FILE.stat().st_size < 1_000_000


def test_mysuru_predictions_in_sane_range():
    for crop, season, lo, hi in [("paddy", "Kharif", 10, 35), ("ragi", "Kharif", 3, 16), ("maize", "Kharif", 8, 35),
                                 ("sugarcane", "Whole Year", 250, 650)]:
        for name in ("Mysuru", "Mysore", "MYSORE"):
            p10, p50, p90 = ym.district_yield(name, crop, season)
            assert p10 < p50 < p90 and lo <= p50 <= hi, (crop, p50)


def test_unknown_inputs_return_none():
    assert ym.district_yield("Atlantis", "ragi", "Kharif") is None
    assert ym.district_yield("Mysuru", "banana", "Kharif") is None


def test_deterministic_and_new_districts():
    assert ym.district_yield("Mandya", "paddy", "Kharif") == ym.district_yield("Mandya", "paddy", "Kharif")
    assert ym.district_yield("Vijayanagara", "maize", "Kharif") is not None       # formed 2021: uses its own 2021-23 data
    assert ym.season_for("ragi", 7) == "Kharif" and ym.season_for("ragi", 11) == "Rabi"
    assert ym.season_for("maize", 3) == "Summer" and ym.season_for("sugarcane", 7) == "Whole Year"


def test_registered_farmer_uses_district_model():
    plan = CropPlan("ragi", 1.0, 7, 11)
    with_model = forecast(plan, HEALTHY, district="Mysuru")
    constants = forecast(plan, HEALTHY)
    assert any(n.startswith("District model (DES") for n in with_model.notes)
    assert not any(n.startswith("District model") for n in constants.notes)
    assert with_model.yield_q != constants.yield_q
    assert forecast(plan, HEALTHY, district="Atlantis").yield_q == constants.yield_q   # unknown -> constants


def test_live_farmer_pipeline_uses_model_demo_does_not():
    live = dataclasses.replace(ramesh(), id="F099", live_data=True)
    res = analyse(live, DAY)
    assert any("District model" in n for f in res["forecasts"] for n in f.notes)
    demo = analyse(ramesh(), DAY)
    assert not any("District model" in n for f in demo["forecasts"] for n in f.notes)


def test_ramesh_story_unchanged():
    """Ramesh (demo, live_data False) must keep the numbers in the video, deck and script: meter 90 -> 49."""
    assert CROPS["paddy"]["yield_q_per_acre"] == (14, 22, 28)
    f = facts(analyse(ramesh(), DAY))
    assert f["debt_trap_meter"] == 90 and f["after_fixes"]["meter"] == 49


def test_model_route(client):
    r = client.get("/model")
    assert r.status_code == 200
    d = r.json()
    assert d["metrics"]["test_2021_23_trained_on_1998_2009"]["B1_trailing3"]["Rice"]["MAE"] > 0
    assert d["sources"] and d["trained_at"] and "trees" not in d and "history" not in d
