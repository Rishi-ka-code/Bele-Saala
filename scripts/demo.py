"""Run the full brain for the demo farmer and print what he would hear.

    python scripts/demo.py            # Kannada (farmer's language)
    python scripts/demo.py en         # English
    python scripts/demo.py hi --weather
"""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from belesaala.data.crops import month_name  # noqa: E402
from belesaala.data.demo import ramesh  # noqa: E402
from belesaala.messages.compose import report_messages  # noqa: E402
from belesaala.pipeline import analyse  # noqa: E402

lang = next((a for a in sys.argv[1:] if a in ("en", "hi", "kn")), None)
res = analyse(ramesh(), today=dt.date(2025, 9, 20), use_weather="--weather" in sys.argv)
rep = res["report"]

print("\n== FORECAST ==")
for f in res["forecasts"]:
    print(f"  {f.crop:<10} health {f.health:<9} ({f.health_index:.2f})  income P10/P50/P90: "
          f"{f.income[0]:>8,} / {f.income[1]:>8,} / {f.income[2]:>8,}   harvest {month_name(f.harvest_month, 'en')}")
print("  sources:", res["sources"])

print("\n== CASH FLOW (likely)  today -> with fixes ==")
after = rep.after_fixes.rows if rep.after_fixes else rep.rows
for r, a in zip(rep.rows, after):
    pays = ", ".join(f"{n} {p:,}" for n, p in r.loan_payments)
    print(f"  {month_name(r.month, 'en')}: {r.balance['likely']:>9,}  -> {a.balance['likely']:>9,}   bad {r.balance['bad']:>9,}   | {pays}")

print(f"\n== DEBT-TRAP METER: {rep.meter}/100 ({rep.level})   DSR {rep.debt_service_ratio}  high-cost share {rep.high_cost_share}")
print(f"   shortfall: {month_name(rep.shortfall_month, 'en') if rep.shortfall_month else 'none'}  Rs {rep.shortfall_amount:,}")
if rep.after_fixes:
    af = rep.after_fixes
    print(f"   after fixes: {af.meter}/100 ({af.level}), shortfall "
          f"{month_name(af.shortfall_month, 'en') if af.shortfall_month else 'none'} Rs {af.shortfall_amount:,}")
print("   fixes:", [(x.key, x.saving) for x in rep.fixes])

print(f"\n== WHAT {res['farmer'].name.upper()} HEARS ({lang or res['farmer'].lang}) ==")
for line in report_messages(res["farmer"], res["forecasts"], rep, lang):
    print("  •", line)
