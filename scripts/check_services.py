"""Check each external service with the keys in .env. Never prints a key.
    .venv/bin/python scripts/check_services.py            # all
    .venv/bin/python scripts/check_services.py llm mandi gee
"""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from belesaala import config
from belesaala.data.demo import ramesh
from belesaala.pipeline import analyse, facts


def check_llm():
    from belesaala.messages import llm
    if not llm.available():
        return print("[llm] SKIP: WATSONX_API_KEY / WATSONX_PROJECT_ID not set in .env")
    print(f"[llm] model={config.WATSONX_MODEL} url={config.WATSONX_URL}")
    fx = facts(analyse(ramesh(), dt.date(2025, 9, 20)))
    for lang, q in [("kn", "ನನ್ನ ಭತ್ತದಿಂದ ಎಷ್ಟು ಹಣ ಬರುತ್ತದೆ?"), ("hi", "मेरे धान से कितना पैसा आएगा?"),
                    ("en", "How much money will my paddy bring, and when will I be short of cash?")]:
        ans = llm.ask(q, fx, lang)
        print(f"[llm:{lang}] {'REJECTED by fact-check or failed' if ans is None else ans}")
    # fact-check must reject an invented number even if Granite produced it
    assert not llm.numbers_ok("ನಿಮಗೆ ರೂ 999999 ಸಿಗುತ್ತದೆ.", fx) and not llm.numbers_ok("आपको 999999 रुपये मिलेंगे।", fx)
    print("[llm] fact-check rejects invented kn/hi numbers: OK")


def check_mandi():
    from belesaala.sources import mandi
    if not config.DATA_GOV_API_KEY:
        return print("[mandi] SKIP: DATA_GOV_API_KEY not set in .env")
    for crop in ("paddy", "sugarcane"):
        for district in ("Mysuru", "Mysore", None):
            recs = mandi.fetch_records(crop, "Karnataka", district)
            markets = sorted({r.get("market", "?") for r in recs})
            print(f"[mandi] {crop:9} district={district or 'ALL':7} records={len(recs):3} "
                  f"range={mandi.parse_range(recs)} markets={markets[:6]}")
        print(f"[mandi] {crop:9} price_range() -> {mandi.price_range(crop, district='Mysuru')}")


def check_gee():
    from belesaala.sources import satellite
    if not config.GEE_PROJECT:
        return print("[gee] SKIP: GEE_PROJECT not set in .env")
    f = ramesh()
    plan, plot = f.plans[0], f.plots[0]
    end = dt.date.today()
    pts = satellite.gee_ndvi(plot, end - dt.timedelta(days=120), end)
    print(f"[gee] {plan.crop} plot at {plot.lat:.4f},{plot.lon:.4f}: {len(pts)} clear Sentinel-2 scenes")
    for d, v in pts:
        print(f"[gee]   {d}  NDVI {v}")


if __name__ == "__main__":
    want = sys.argv[1:] or ["llm", "mandi", "gee"]
    for name in want:
        try:
            {"llm": check_llm, "mandi": check_mandi, "gee": check_gee}[name]()
        except Exception as e:                       # noqa: BLE001
            print(f"[{name}] FAILED: {type(e).__name__}: {str(e)[:200]}")
