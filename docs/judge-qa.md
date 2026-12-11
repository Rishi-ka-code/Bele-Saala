# Judge Q&A: the hardest questions (short, honest answers)

Rule for answering: say what the code does today, then what's next. Don't claim accuracy we haven't measured.
Live: `https://khaosplus.xyz` (backup `https://16-178-148-109.sslip.io`, same server). Model metrics: `https://khaosplus.xyz/model`.

## Forecast and the yield model

**1. How accurate is the income forecast? Have you validated it?**
The yield part is validated at **district level**, not yet on real plots. For registered farmers the starting yield is our
district yield model (`engines/yield_model.py`), trained on DES district crop statistics for Karnataka. We tested it the
honest way, **forward in time, never a random split**: train on 1998-2009, predict 2021-22 and 2022-23. Error (MAPE, all
crops): **district 3-year average 19.1%**, gradient boosting 23.0%, long-run mean + trend 27.9%. When last year's data
exists (2022-23) the error is about **14%**. The bad-year / good-year band covered 73-86% of real outcomes (aim 80%).
On top of that, the farmer's own satellite health and season rain adjust the yield (`yield_multiplier`), and a
Monte-Carlo over yield × price gives a bad / likely / good income. We show a *range* on purpose.

**2. Your ML model lost to a simple average. Why ship the average?**
Because it won on the real test. Gradient boosting was slightly better in 1998-2010 validation (23.1% vs 24.2%) but worse
on 2021-23 (23.0% vs 19.1%): it learned the old drought-year regime and over-corrected, and there is no district data
for 2010-2020 to teach it the change. Rain features added little at district level. So we ship the baseline and keep the
trees in the file; switching mode is one setting. We'd rather show a smaller honest number than a bigger untested one.

**3. What data trains it? What are the caveats?**
2,324 district × crop × season × year rows (rice, ragi, maize, sugarcane; 31 districts) from DES district statistics
1998-2010 and 2021-23, plus NASA POWER daily rain and temperature per district. Caveats: DES gives milled rice, so
paddy = rice × 1.5; no district data 2010-2020; it is a **district** average (irrigated and rainfed together), not a
plot forecast. Example, Mysuru: paddy (kharif) 18.9 q/acre, ragi 6.5, maize 13.9, sugarcane 474. Our old fixed
constants were 22, 10, 22 and 400, so the model made the forecast *more cautious* for three of the four crops.
Training code and full tables: `vvce_hackathon/ml/` (README).

**4. Where does the 1.6 come from?**
The satellite adjustment: yield multiplier = 1 + 1.6 × (health − 1), so 10% below normal NDVI → about 16% less yield.
It is a hand-set sensitivity, not fitted yet. Next step: fit it on real harvests (farmer-reported + CCE crop-cutting data).

**5. Monsoon clouds: Sentinel-2 can't see through them. What happens in July-August?**
We use only scenes where more than 60% of the plot is cloud-free (SCL mask). `satellite.py` also has Sentinel-1 VH
radar, which sees through cloud, but radar is **not yet blended in**. That is the next step. With no clear scene, the
health part has less to say and the district model carries the forecast.

**6. Small plots: 1-2 acres is only ~40-80 Sentinel-2 pixels. Is that enough?**
1 acre ≈ 4,047 m² ≈ 40 pixels at 10 m: enough for a mean NDVI, but edge pixels mix in bunds and trees. That's why the
field agent traces the **real boundary** on the satellite map (or the farmer marks it in Telegram); a GPS pin only gives
a square of his acres around it. Next: buffer the boundary inward by one pixel.

**7. Prices: you use today's mandi price for a harvest months away.**
Yes. For real farmers the price range is the spread (P10 / median / P90) of today's **Agmarknet** modal prices (his
district if it has 3+ records, else Karnataka), falling back to MSP/FRP. It's not a price forecast. Sugarcane uses the
FRP, because most cane goes to factories.

## Demo farmers and real farmers

**8. Is Ramesh real? Are the numbers scripted?**
Ramesh (F001, meter 90 → 49), Lakshmi (F002, 59, watch) and Suresh (F003, 14, safe) are **demo farmers**: they stay on
a fixed date, **20 Sep 2025**, with a scripted crop curve and MSP prices, so the story matches the film every time. The
engines that score them are the same ones every real farmer goes through.

**9. And a farmer who registers today?**
He is **dynamic**: assessed on **today's real date**, with live Sentinel-2 NDVI of his own traced field, live mandi or
MSP prices, and the district yield model as the starting yield. Someone who hasn't finished sign-up (no crop yet) gets a
"send /plan" nudge, not a warning. You can try it: register on `https://khaosplus.xyz/onboard` or with @belesaala_bot.

**10. How does a farmer register?**
Two ways, same farmer record:
- **Field agent, web** (`/onboard`): farmer details, his field traced on a satellite map (tap the corners → acres and
  centre coordinates) or a GPS pin / pasted coordinates, soil card, crop plan, all loans, household money, and consent.
  Registered at once; it opens his dashboard. "Fill a sample farmer" is for demos.
- **Telegram, himself**: `/start` → share his own phone number → language → 5 questions → "📍 Send my field location"
  (Telegram's GPS button) or "🗺️ Mark my field on the map" (a Mini App where he traces the corners) → crop questions.
  `/field` redoes the field. The location buttons work in the Telegram phone app, not on desktop.

## Debt-Trap Meter and the AI

**11. What exactly is the score? Who chose the weights?**
0-100 = 40% debt-service ratio (loan payments ÷ expected income, saturating at 60%) + 25% share of high-cost loans + 35%
depth of the worst cash shortfall vs a 3-month household cushion. Below 35 safe, 35-64 watch, 65+ trap. **We chose the
weights**, guided by the common rule that debt service above ~40-60% of income is unsafe. Not calibrated on default
data. Every input is shown, so a bank officer or NGO can challenge it.

**12. Could this push a farmer into a wrong decision?**
The fixes (move costly debt into the 0% cooperative crop loan within its cap, soil-test fertiliser dose, ask to align the
EMI with the harvest, PMFBY claim) are suggestions with the rupee saving shown, each proven by re-running his year. The
app never takes a loan or moves money. Language is non-shaming, and distress gets the Tele-MANAS 14416 helpline.

**13. "Code calculates, AI explains": how do you stop the LLM inventing numbers?**
The AI (Claude Haiku by default, IBM Granite as the alternative) gets only the engine's facts JSON. `numbers_ok()` checks
**every number in the reply** (Kannada and Devanagari digits, ₹ / Rs / ರೂ / रु, %, lakh / crore): each must be within 2%
of a number in the facts, or the reply is dropped and the farmer gets the template. Tested in three languages. Limit: it
checks numbers, not meaning.

## Data sources: what's real, what's demo

**14. Which data is real?**

| Data | Source | Status |
|---|---|---|
| Crop health | Sentinel-2 surface reflectance via Google Earth Engine, his own field | **Live** for registered farmers; scripted curve for the 3 demo farmers |
| Crop prices | Agmarknet daily prices (data.gov.in); MSP / FRP 2025-26 | **Live**, MSP as fallback; demo farmers use MSP |
| District yields | DES district crop statistics, Karnataka 1998-2010 + 2021-23 | **Real**, trained and tested (Q1-3) |
| Rain, temperature | NASA POWER (training); Open-Meteo (season rain, spray-before-rain) | **Real** |
| Market prices (Buy together) | Retail vs bulk (B2B) listings seen 11 Dec 2026, source on each card | **Real listings**, except ragi seed (demo: no reliable certified GPU-28 price online). Bulk prices often exclude GST and freight. |
| Wholesalers | Three demo names (seed, equipment, hiring centre) | **Demo**; an FPO puts in its own |
| Debt statistics on slide 2 | NSO SAS / AIDIS 2019, NCRB 2024 | Real, linked in `deck-sources.md` |

**15. Which prices exactly?** Alone → together: harvester hire ₹2,500 → ₹2,000 an acre (Mandya district-fixed hire
rates 2024-25, about 1 hour an acre; group from 20 acres); certified paddy seed ₹61 → ₹40/kg (200 kg); maize seed
DKC-9144 ₹460 → ₹407/kg (20 kg); zinc sulphate 33% ₹159 → ₹105/kg (250 kg); 16 L battery sprayer ₹2,749 → ₹1,670 (20);
tarpaulin 24 × 18 ft ₹2,159 → ₹1,605 (10); ragi seed ₹90 → ₹70 (demo). Full URLs: `data/pool_prices.csv`.

## Buy together (the market)

**16. Who holds the money?**
Nobody, in advance. Joining is a promise, not a payment. When the group reaches the wholesaler's minimum order, the
order goes straight to him; he delivers, collects from each farmer at delivery (cash or UPI) and taps Paid on a private
delivery sheet. The farmer gets a Telegram receipt. BELE-SAALA never takes, holds or moves money.

**17. The demo pool?**
Harvester hire, Mysuru, December: 9 farmers (seeded as if from the FPO's paper register) have 18.5 of 20 acres. Ramesh
joins with 1.5 acres → 20/20 → order. He saves **₹750** (1.5 × ₹500) and pays **₹3,000** at delivery.

**18. Why no urea, DAP or potash?** Fixed MRP, so a group gets no discount. We save on them by advising fewer bags
(₹4,913 for Ramesh's paddy).

**19. What if a farmer refuses at delivery, or the group never fills?**
Refuses: the wholesaler taps **Not taken**; the FPO is told. Never fills: no order, nobody paid, nothing to refund.
Gap: the app doesn't yet close a group automatically at its order date; the FPO sees every group in `/pools`.

## Automation: why n8n

**20. What does n8n do, and is it needed?**
Two **active** schedules on Subhash's n8n call our server with an `X-Cron-Key` header: every day at **07:00 IST**,
`/alerts/daily` (a report to every farmer who isn't "safe": Telegram, or an AI call if he has no Telegram) and
`/reminders/run` (EMI, sowing, spray-before-rain, saved as tasks, sent once); and every **15 minutes**,
`/alerts/escalate` (a Telegram alert unopened for 2 hours becomes an ElevenLabs AI call, one per farmer, only with
consent). The server decides and sends; n8n is the clock. Honest answer to "needed?": **a cron job could do it**. n8n
makes the schedule an FPO decision: visible, pausable and changeable without a programmer, with an execution log. An
optional events webhook (`N8N_WEBHOOK_URL`) exists but isn't used; the `/fpo` page is the FPO's live feed.

## Security, privacy and consent

**21. Is it secure? Anyone can open your admin pages.**
Today, yes, on purpose: **no `ADMIN_KEY` and no `TELEGRAM_WEBHOOK_SECRET` are set**, so judges can open everything
(reset, `/fpo`, `/pools`). The code is ready: set `ADMIN_KEY` and every write route, `/fpo` data and `/pools` need the
`X-Admin-Key` header (the pages ask once); set `TELEGRAM_WEBHOOK_SECRET` and re-run `set_webhook`, and only Telegram can
post to the webhook. That's one `.env` line each, our first production step. The schedule endpoints already need
`CRON_KEY`. Keys are only in `.env`, never in git.

**22. What data do you hold, and what about consent (DPDP Act 2023)?**
Name, phone, village, field boundary, crops, loans, household money, and a memory log (chat, call notes, tasks, group
buys, payments), on our one server (JSON files + SQLite). **Consent:** the field agent reads a consent sentence in the
farmer's language and must tick it before registering (keep data only to warn and advise, not shared with lenders,
deletable); separate ticks for AI calls and for telling a family member. Calls happen only with call consent. **Phone
numbers are masked** on every public page and API answer. **Delete:** the FPO can delete a registered farmer and
everything kept about him from `/fpo`. A wholesaler sees only his own order's farmers, on a private link. The AI gets only
the facts needed for the answer. Gaps: no encryption at rest, no delete command in the bot yet, no written consent record
beyond the tick.

**23. Why would a farmer trust it?**
It speaks his language, explains every number, uses his own cooperative's 0% loan and his soil card, and never asks for
money or OTPs.

## Scale and cost

**24. What does it cost, and can it scale?**
A Telegram message is free; a 2-minute AI call about ₹20 (Twilio trial today, an Indian number next); an AI answer a few
paise; satellite and price data are free. One small AWS server (t3.small) runs it. For thousands of farmers: move JSON
files to a database (Postgres), run the satellite reads as a nightly batch per district, and keep calls only for
farmers who don't read. Business model not validated: FPOs, cooperatives and NBFCs that want fewer defaults would pay
per farmer served; we take no cut of the farmer's payment.

---
*Numbers in this sheet come from the code (`engines/forecast.py`, `engines/yield_model.py`, `engines/cashflow.py`,
`messages/llm.py`, `data/catalog.py`) and `ml/README.md`. Re-check them if the code changes before the demo.*
