# Judge Q&A: the 10 hardest questions (short, honest answers)

Rule for answering: say what the code does today, then what's next. Don't claim accuracy we haven't measured.

## Forecast

**1. How accurate is the income forecast? Have you validated it?**
Not yet against real harvests. v1 is a transparent rule model (`engines/forecast.py`): health index = observed NDVI ÷ the
normal NDVI curve for that crop and stage; yield multiplier = 1 + 1.6 × (health − 1); then a Monte-Carlo over the yield
range × price range gives P10 / P50 / P90. We show a *range* on purpose. Next step: label plots with real harvests
(farmer-reported + CCE crop-cutting data) and replace `yield_multiplier` with a trained model. The rest of the pipeline stays the same.

**2. Where does the 1.6 come from?**
It's a hand-set sensitivity: roughly, 10% below normal NDVI → ~16% less yield. It's a placeholder to be fitted, not a
measured coefficient. It's in one line of code so that it's easy to explain and easy to replace.

**3. Monsoon clouds: Sentinel-2 can't see through them. What happens in July–August?**
We use only scenes where more than 60% of the plot is cloud-free (SCL mask). `satellite.py` also has Sentinel-1 VH radar,
which sees through cloud, but radar is **not yet blended into the health index**. Say that plainly. Known gap: with no
clear scenes at all, `ndvi_series()` falls back to the demo curve (source shown as "demo" on the dashboard). For a real
farmer it should say "no satellite reading yet" instead, and use radar.

**4. Small plots: 1–2 acres is only ~40–80 Sentinel-2 pixels. Is that enough?**
1 acre ≈ 4,047 m² ≈ 40 pixels at 10 m. That's enough for a mean NDVI, but edge pixels mix in bunds, trees and neighbours.
Fix: use the real field boundary (not the GPS-pin square, which is the fallback) and buffer inward by one pixel.

**5. Prices: you use today's mandi price for a harvest months away.**
Yes. The price range is the spread (P10 / median / P90) of today's Agmarknet modal prices across Karnataka markets (or
Mysuru when it has 3+ records), falling back to MSP/FRP. It's not a price forecast. For sugarcane the FRP is the realistic
price, because most cane is sold to factories, not mandis. Yield and price are drawn independently, which ignores correlation.

## Debt-Trap Meter

**6. What exactly is the score? Who chose the weights?**
0–100 = 40% debt-service ratio (loan payments ÷ expected income, saturating at 60%) + 25% share of high-cost loans
(e.g. moneylender) + 35% depth of the worst cash shortfall vs a 3-month household cushion (likely scenario 70%, bad 30%).
Below 35 = safe, 35–64 = watch, 65+ = trap. **We chose the weights**, guided by the common lending rule of thumb that
debt service above ~40–60% of income is unsafe. They aren't calibrated on default data. Every input is shown, so a bank
officer or NGO can challenge it.

**7. Could this push a farmer into a wrong decision, e.g. swapping a loan?**
The fixes (swap costly informal/MFI debt into the 0% cooperative crop loan within its cap, soil-test fertiliser dose,
ask the lender to align the EMI with the harvest month, report crop loss under PMFBY) are suggestions with the rupee saving
shown, and the cash flow is re-simulated after them. The app never takes a loan or moves money. Language is non-shaming, and
any mention of hopelessness gets the Tele-MANAS 14416 helpline.

**8. "Code calculates, AI explains": how do you stop the LLM inventing numbers?**
Granite only gets the engine's facts JSON. `numbers_ok()` then checks **every number in the reply**: Kannada and Devanagari
digits, ₹ / Rs / ರೂ / रु / rupees / ರೂಪಾಯಿ / रुपये, %, ಶೇಕಡಾ / प्रतिशत, lakh / crore. Each must be within 2% of a number in
the facts. Small counts 1–12 are allowed, but not when they're money or a percentage. If the check fails, the reply is
dropped and the farmer gets the template message. This is tested in Kannada, Hindi and English (`tests/test_engines.py`).
Limit: it checks numbers, not meaning. A wrong sentence built from a correct number would pass.

## Data and privacy

**9. What data do you hold, where, and who sees it?**
Today (prototype): farmer name, phone, village/district, GPS pin/boundary, crops and loans, in JSON files on our one
server (`var/`). The facts for a question (name, crop incomes, loan amounts) are sent to IBM watsonx to phrase the answer.
Messages go through Telegram / ElevenLabs+Twilio. Honest gaps: no login on the API endpoints yet, no encryption at
rest, no delete-my-data command, no written consent step. Before any real pilot: explicit consent in the farmer's language
(as India's DPDP Act 2023 requires), a delete command, API auth, and sending anonymised facts to the LLM (no name or phone).

**10. Why would a farmer trust this, and who pays?**
Trust: it talks in Kannada/Hindi by voice, explains every number, and never asks for money or OTPs. Payment: the cost per
farmer is small (free satellite data, a few LLM calls per season), so it suits FPOs, cooperative banks and NGOs who want
fewer defaults. We haven't validated a business model. Say so if asked.

---
*Numbers in this sheet come from the code (`engines/forecast.py`, `engines/cashflow.py`, `messages/llm.py`).
Re-check them if the code changes before the demo.*
