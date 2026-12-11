import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from belesaala.data.demo import ramesh
from belesaala.engines.cashflow import _loan_payment, build_report
from belesaala.engines.forecast import forecast, health_index, normal_ndvi
from belesaala.engines.plan_coach import recommended_bags_per_acre
from belesaala.messages.compose import report_messages
from belesaala.messages.llm import numbers_ok
from belesaala.models import CropPlan, Loan, Plot
from belesaala.pipeline import analyse

DAY = dt.date(2025, 9, 20)


def test_normal_curve_rises_then_falls():
    assert normal_ndvi("paddy", 10) < normal_ndvi("paddy", 70) > normal_ndvi("paddy", 128)


def test_healthy_crop_index_is_one():
    series = [(d, normal_ndvi("paddy", d)) for d in range(20, 80, 5)]
    assert abs(health_index("paddy", series) - 1) < 1e-9


def test_stress_lowers_income_range():
    plan = CropPlan("paddy", 1.0, 8, 12)
    ok = forecast(plan, [(d, normal_ndvi("paddy", d)) for d in range(20, 80, 5)])
    bad = forecast(plan, [(d, 0.75 * normal_ndvi("paddy", d)) for d in range(20, 80, 5)])
    assert bad.income[1] < ok.income[1]
    assert ok.income[0] <= ok.income[1] <= ok.income[2]
    assert bad.health == "stressed"


def test_loan_schedules():
    assert _loan_payment(Loan("m", "mfi", 50000, 24, "monthly", emi=4700, months_left=2), 1, 5) == 4700
    assert _loan_payment(Loan("m", "mfi", 50000, 24, "monthly", emi=4700, months_left=2), 2, 6) == 0
    assert _loan_payment(Loan("p", "coop_crop", 60000, 0, "bullet", due_month=3), 0, 3) == 60000
    assert _loan_payment(Loan("ml", "moneylender", 50000, 36, "interest_only", due_month=1), 0, 12) == 1500
    assert _loan_payment(Loan("ml", "moneylender", 50000, 36, "interest_only", due_month=1), 0, 1) == 51500


def test_high_soil_p_cuts_dap():
    med = recommended_bags_per_acre("paddy", Plot("x", "1", "v", 0, 0, 1, soil_p="medium"))
    high = recommended_bags_per_acre("paddy", Plot("x", "1", "v", 0, 0, 1, soil_p="high"))
    assert high["dap"] <= med["dap"]


def test_demo_story_fixes_help():
    res = analyse(ramesh(), DAY)
    r = res["report"]
    assert r.shortfall_month is not None                  # Ramesh is heading into a shortfall
    assert {f.key for f in r.fixes} >= {"swap_loan", "fertiliser"}
    assert r.after_fixes.meter < r.meter                  # fixes lower the Debt-Trap Meter
    assert r.after_fixes.shortfall_amount < r.shortfall_amount


def test_messages_all_languages():
    res = analyse(ramesh(), DAY)
    for lang in ("en", "hi", "kn"):
        lines = report_messages(res["farmer"], res["forecasts"], res["report"], lang)
        assert len(lines) >= 4 and all("{" not in l for l in lines)


def test_fact_check_blocks_invented_numbers():
    facts = {"shortfall_amount": 17768, "rate": 36}
    assert numbers_ok("You may be ₹17,800 short. Interest is 36%.", facts)
    assert not numbers_ok("You may be ₹50,000 short.", facts)
    assert not numbers_ok("Interest is 12%.", facts)


def test_llm_provider_switch(monkeypatch):
    from belesaala import config
    from belesaala.messages import llm
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "k")
    monkeypatch.setattr(config, "WATSONX_API_KEY", "w"); monkeypatch.setattr(config, "WATSONX_PROJECT_ID", "p")
    for want, got in (("auto", "claude"), ("claude", "claude"), ("watsonx", "watsonx")):
        monkeypatch.setattr(config, "LLM_PROVIDER", want); assert llm.provider() == got
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "")
    monkeypatch.setattr(config, "LLM_PROVIDER", "claude"); assert llm.provider() is None
    monkeypatch.setattr(config, "LLM_PROVIDER", "auto"); assert llm.provider() == "watsonx"


def test_live_data_only_for_real_farmers(monkeypatch):
    """Demo farmers keep their scripted story even with live keys set; real (signed-up) farmers use live sources."""
    from belesaala import config, net
    from belesaala.pipeline import analyse
    from belesaala.sources import mandi
    tried = []
    def fake_urlopen(req, timeout=20):
        tried.append(req); raise OSError("offline in tests")
    monkeypatch.setattr(net, "urlopen", fake_urlopen)
    monkeypatch.setattr(mandi, "_cache", {})
    monkeypatch.setattr(config, "DATA_GOV_API_KEY", "k")
    demo = ramesh()
    assert demo.live_data is False
    res = analyse(demo, DAY)
    assert not tried and res["sources"]["paddy"]["price"] == "msp-default"
    assert res["report"].shortfall_month is not None                    # story intact
    real = ramesh(); real.live_data = True
    analyse(real, DAY)
    assert tried                                                         # live prices were requested


def test_fact_check_all_languages_and_units():
    facts = {"income_likely": 64558, "shortfall_amount": 16426, "rate": 36.0, "health_index": 0.909}
    # true replies pass, in any language / unit spelling
    for ok in ("You may be short by 16,426 rupees.", "ನಿಮಗೆ ಸುಮಾರು ರೂ 64,600 ಸಿಗಬಹುದು.",
               "ब्याज 36 प्रतिशत है।", "Crop health is 91%.", "Pay in 3 months. Call 14416.",
               "ನಿಮಗೆ ₹೬೪೫೫೮ ಸಿಗಬಹುದು."):
        assert numbers_ok(ok, facts), ok
    # invented numbers are rejected, in any language / unit spelling
    for bad in ("You will earn 999999 rupees.", "ನಿಮಗೆ ರೂ 999999 ಸಿಗುತ್ತದೆ.", "ನಿಮಗೆ 999999 ರೂಪಾಯಿ.",
                "आपको 999999 रुपये मिलेंगे।", "आपको रु 999999 मिलेंगे।", "फसल 73 प्रतिशत स्वस्थ है।",
                "You will earn ₹9 lakh.", "You will get 99 quintals per acre.", "Interest is 12%.",
                "ಬಡ್ಡಿ ಶೇ 12.", "ನಿಮಗೆ ₹೯೯೯೯೯೯ ಸಿಗುತ್ತದೆ."):
        assert not numbers_ok(bad, facts), bad


def test_mandi_parses_agmarknet_records():
    from belesaala.sources.mandi import parse_range
    recs = [{"modal_price": p} for p in ("2200", "2300", "2350", "2400", "NA", "")]   # shape of data.gov.in records
    assert parse_range(recs) == (2200.0, 2350.0, 2400.0)
    assert parse_range(recs[:2]) is None
