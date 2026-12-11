# BELE-SAALA (ಬೆಳೆ-ಸಾಲ): complete project guide

Team Khaos · HACKKSHETRA 3.0 (VVCE Mysuru) · AI for Precision Agriculture

This guide explains what BELE-SAALA does, who uses which screen, how every number is calculated, and which key powers what. Read it before the judges' Q&A. For the pitch itself, see [`demo-script.md`](demo-script.md).

---

## 1. What it is, in one paragraph

BELE-SAALA ("crop-loan" in Kannada) is an AI farm-and-money advisor for small farmers. It reads the health of a farmer's own plot from satellite images, forecasts his harvest income as a range, and runs his cash month by month against every loan he has. From that it scores a **Debt-Trap Meter** (0 to 100), finds the month his money runs out, and tests concrete fixes, such as moving costly loans into the 0% cooperative crop loan. It then tells him in Kannada, Hindi or English: on **Telegram** if he's online, or with a two-way **AI phone call** if he isn't or doesn't read the message. He can also **buy together** with farmers of his district (seed, tools, harvester hire) at the wholesale price, paying the wholesaler only at delivery; keep a to-do list; and BELE-SAALA **remembers** what he said and did. **Code calculates, AI explains**: every number comes from our engines; the AI only rephrases them, and a fact-check blocks any reply with a number that isn't in the facts.

## 2. Who it is for, and who uses which screen

| User | What they use | What they do there |
|---|---|---|
| **Farmer** (small or marginal, 1 to 5 acres, often with informal loans) | **Telegram bot @belesaala_bot**, the **market Mini App** inside Telegram, or a **normal phone call**. No app to install. | Gets his report and reminders; asks questions by text or voice note; adds his crop plan (`/plan`) and loans (`/loan`, or a photo of the loan card); shares his farm location; joins group purchases (`/market`) and ticks off tasks (`/tasks`). A farmer with no smartphone just answers the call. |
| **Wholesaler** (seed and input dealer, equipment dealer, custom hiring centre) | A private **delivery sheet** link (`/deliver/<token>`), sent when a group fills | Delivers to each farmer, collects at delivery (cash or UPI), taps **Paid cash**, **Paid UPI** or **Not taken**. |
| **Field agent / FPO / Raitha Samparka Kendra staff** | **Registration page** (`/onboard`), **FPO register** (`/fpo`), **Dashboard** (`/dashboard`), `GET /pools`, the API (`/docs`) | Registers a farmer in one form, with his field traced on the satellite map (`/onboard`); sees every farmer, every field on one map coloured by risk, costly loans, group buys and a live activity feed (`/fpo`); sees each farmer's meter, year ahead, crop health and fixes; sends an alert or places a call; opens a farmer's market; deletes test farmers. |
| **Our team (admin)** | Dashboard demo buttons, API docs, n8n (two active schedules), AWS, GitHub | Resets the demo, triggers alerts and calls, edits the schedules, deploys. |
| **Judges** | Dashboard on the projector, phone on speaker, and the bot on their own phones (self sign-up) | See the full loop live. |

**The three "doors":** (1) the **Telegram chat**, (2) the **Telegram Mini App** (the market, his tasks and his updates), (3) the **AI phone call**. Everything works on every door and lands in the same memory. A report goes to Telegram if the farmer's chat is linked. If he doesn't press ✅ within `ESCALATE_AFTER_MIN` minutes (120), a 15-minute check turns it into an AI call. A farmer without Telegram gets the call directly. *Status: live. n8n runs the daily report at 07:00 IST and the unread check every 15 minutes (§9).*

## 3. Start here (new teammate)

1. **Live system**
   - Main address: https://khaosplus.xyz (backup, same server: https://16-178-148-109.sslip.io; the Telegram webhook, n8n and the ElevenLabs tools use the backup address)
   - Dashboard: https://khaosplus.xyz/dashboard · API docs: https://khaosplus.xyz/docs
   - Register a farmer (field agent): https://khaosplus.xyz/onboard · FPO register: https://khaosplus.xyz/fpo · Yield-model metrics: https://khaosplus.xyz/model
   - Bot: @belesaala_bot on Telegram
   - Farmer's market (Mini App): `/market` in the bot → **🛒 Open market**; in a browser https://khaosplus.xyz/app?fid=F001 (demo farmers only); its own address https://market.khaosplus.xyz
   - Pitch film: `video/renders/same-harvest.mp4` ("Same harvest. Different year.", 96 s). Don't use `same-harvest-together.mp4`: it still shows the old harvester numbers.
   - Pitch deck: [`BELE-SAALA-pitch.pptx`](BELE-SAALA-pitch.pptx) (12 slides; slide 6 Buy together, slide 10 real data and the yield model; sources in [`deck-sources.md`](deck-sources.md)), used with [`demo-script.md`](demo-script.md) (strict 7-minute pitch); hard questions in [`judge-qa.md`](judge-qa.md)
2. **Run it on a laptop** (no keys needed; everything falls back to demo data):
   ```bash
   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
   .venv/bin/uvicorn belesaala.api:app --reload      # http://localhost:8000/dashboard
   .venv/bin/python -m pytest -q                     # 74 tests, no network calls
   ```
3. **Read in this order:**
   - [`README.md`](../README.md)
   - this guide
   - [`demo-script.md`](demo-script.md) and [`judge-qa.md`](judge-qa.md)
   - [`OWNER_GUIDE.md`](OWNER_GUIDE.md) (runbook) and [`FARMER_ONBOARDING.md`](FARMER_ONBOARDING.md) (for field agents)
   - [`TEAM_PLAN.md`](TEAM_PLAN.md)
   - [`deploy/README.md`](../deploy/README.md)
4. **Keys** live only in `.env` (git-ignored) and `secrets/` (git-ignored). Never put them in git, chat or screenshots.

## 4. How it works (architecture)

```
                 ┌──────────────── SOURCES ────────────────┐
 Sentinel-2 ───► │ satellite.py  NDVI of the plot (Earth Engine)
 Agmarknet  ───► │ mandi.py      mandi price range (data.gov.in)
 Open-Meteo ───► │ weather.py    rain (rainfed penalty, spray reminders)
 DES + NASA ───► │ yield_model.json  district yield prior (trained in ml/)
                 └──────────────────┬──────────────────────┘
                                    ▼
   ┌─────────── ENGINES (pure Python, deterministic) ───────────┐
   │ forecast.py   district prior × health → income P10/50/90    │
   │ plan_coach.py soil-card fertiliser dose, seed rate, selling │
   │ cashflow.py   12-month cash sim × 3 scenarios → Debt-Trap   │
   │               Meter → fixes → re-simulation                 │
   └──────────────────┬─────────────────────────────────────────┘
                      ▼  facts (JSON)
   ┌──── MESSAGES ────────────────┐   ┌──── AI (explains only) ─────┐
   │ compose.py  kn/hi/en templates│   │ llm.py  Claude Haiku 5.5    │
   └──────────────┬───────────────┘   │ (or IBM Granite) + fact-check│
                  ▼                   └──────────────┬───────────────┘
   ┌──── CHANNELS (three doors) ─────────────────────┴───────────────┐
   │ Telegram bot  ·  Telegram Mini App (market)  ·  ElevenLabs voice │
   │ agent on Twilio (two-way, per-call language)  ·  Scribe STT      │
   │ loan-card OCR (RapidOCR)  ·  sign-up / plan / loan chat flows    │
   └──────────────────┬───────────────────────────────────────────────┘
                      ▼
   ┌──── SANGHA (sangha.py: community layer, same on every door) ─────┐
   │ pools.py  buy together: district + month, minimum order, order   │
   │           straight to the wholesaler, pay at delivery            │
   │ tasks.py  to-do list (reminders sent once)  ·  db.py memory log  │
   │ wholesaler delivery sheet  ·  FPO view /pools                    │
   └──────────────────────────────────────────────────────────────────┘
   ┌──── ONBOARDING + FPO ────────────────────────────────────────────┐
   │ /onboard  field agent: farmer, field traced on satellite map,    │
   │           soil card, plan, loans, consent → registered at once   │
   │ Telegram  sign-up → GPS location button or map Mini App          │
   │ /fpo      every farmer + field on one map, meters, live feed     │
   └──────────────────────────────────────────────────────────────────┘
        ▲ schedules (LIVE): n8n → daily 07:00 IST + every 15 min (§9)
```

Everything runs in **one FastAPI server** (`belesaala/api.py`) on AWS EC2, behind Caddy for HTTPS, at `khaosplus.xyz` (and the backup sslip.io address). Caddy also serves `market.khaosplus.xyz` (and `market.<DOMAIN>`), which answers only the Mini App (`/app`) and the delivery sheet (`/deliver/…`).

## 5. The prediction algorithm, step by step

All the code is in `belesaala/engines/`. Reference numbers (fixed yields, prices, fertiliser doses) are in `belesaala/data/crops.py`; the trained district yields are in `belesaala/data/yield_model.json`. The worked example uses Ramesh (demo farmer F001) as of 20 Sep 2025, so it uses the fixed constants; registered farmers use the district model (Step 3).

### Step 1: See (crop health from space): `sources/satellite.py`

1. Take the plot boundary: traced on the satellite map by a field agent (`/onboard`) or by the farmer in Telegram (`/app/field`). If we only have a GPS pin, draw a square of the plot's area around it.
2. From Google Earth Engine, read **Sentinel-2 surface reflectance** (`COPERNICUS/S2_SR_HARMONIZED`) for the plot, from sowing date to today.
3. For each image:
   - Mask cloud, cloud shadow and cirrus using the scene-classification band (SCL classes 3, 8, 9, 10).
   - Compute **NDVI = (NIR − Red) / (NIR + Red)**, i.e. bands B8 and B4.
   - Average NDVI inside the plot.
4. Keep only images where **more than 60% of the plot is cloud-free**.
5. Fallback, used for demo farmers and when Earth Engine is off: a synthetic curve, a normal crop curve times a stress factor. Ramesh's paddy uses 0.82 for the story.

*Verified live:* 14 cloud-free readings for Ramesh's real plot, Aug to Dec 2026.

### Step 2: Compare with a normal crop: `forecast.py`

A healthy crop's NDVI over its season is modelled as a rise, a plateau and senescence:

```
normal_ndvi(day) = 0.2 + (peak − 0.2) × rise(day) × fall(day)
rise(day) = 1 / (1 + e^−(day − 0.30·L) / (0.07·L))
fall(day) = 1 / (1 + e^ (day − 0.85·L) / (0.05·L))
```

Here `L` is the season length in days and `peak` is the crop's peak NDVI, for example paddy L = 130 and peak = 0.75.

**Health index** = the average of `observed NDVI / normal NDVI` over the **last 45 days** of observations (skipping the very early days, when normal NDVI is below 0.25).

| Health index | Label |
|---|---|
| ≥ 0.95 | good |
| 0.85 to 0.95 | average |
| < 0.85 | stressed |

*Ramesh:* paddy **0.909, average** (the film's "91% of normal"); sugarcane **0.993, good**.

### Step 3: Yield range

```
multiplier = 1 + 1.6 × (health_index − 1)        # 10% below normal NDVI → about 16% less yield
if rainfed and season rain < 60% of normal: multiplier −= 0.10
multiplier is kept between 0.35 and 1.12
yield (bad, likely, good) = starting yield per acre (bad, likely, good) × multiplier × acres
```

**Starting yield per acre.** Registered farmers: the **district yield model** (`engines/yield_model.py`) for his district, crop and season. Demo farmers, or a district/crop the model doesn't know: the fixed constants in `crops.py`.

| Crop | Fixed constants (demo farmers), bad / likely / good q/acre | District model, Mysuru, likely q/acre |
|---|---|---|
| Paddy | 14 / 22 / 28 | 18.9 (kharif) |
| Sugarcane | 300 / 400 / 500 | 474 |
| Ragi | 6 / 10 / 14 | 6.5 |
| Maize | 15 / 22 / 30 | 13.9 |

**The district yield model** (trained in `vvce_hackathon/ml/`, metrics at `/model`):
- Data: DES district crop statistics for Karnataka, 1998-2010 and 2021-23, 2,324 rows (rice → paddy × 1.5, ragi, maize, sugarcane), plus NASA POWER rain and temperature for 31 districts.
- Validation: **forward in time, never a random split**. Real test: train on 1998-2009, predict 2021-23. Error (MAPE, all crops): **district 3-year average 19.1%** (shipped), gradient boosting 23.0%, long-run mean + trend 27.9%. About **14%** when last year's data exists (2022-23).
- The gradient-boosting model lost on the real test, so the simple district average ships. The bad / good-year band covered 73-86% of real outcomes.
- Caveats: milled rice converted to paddy (× 1.5); no district data 2010-2020; it is a district average, not a plot forecast, which is why his own satellite health and rain adjust it.

### Step 4: Price range

- **Real farmers:** live **Agmarknet** modal prices (data.gov.in) for the crop in **his district's** mandis if there are at least 3 records, otherwise across Karnataka. The range is the **10th, 50th and 90th percentile** of today's markets, cached for an hour.
- **Demo farmers**, or when the key is missing: the 2025-26 **MSP** (paddy ₹2,369 a quintal, ragi ₹4,886, maize ₹2,400) and sugarcane **FRP** (₹355 a quintal), with a range around each.

### Step 5: Income range (Monte Carlo)

Run **4,000 simulated seasons**. In each, draw a yield from a triangular distribution (bad, likely, good) and a price from a triangular distribution (low, mid, high), and multiply them. Sort the results; **P10 / P50 / P90** are the bad, likely and good incomes. The seed is fixed, so the same inputs always give the same answer.

*Ramesh:*
- Paddy: **₹51,700 to ₹76,300** (likely ₹64,600), harvested in December.
- Sugarcane: **₹59,600 to ₹79,500** (likely ₹69,400), harvested in March.

### Step 6: Cash-flow simulation (12 months × 3 scenarios): `cashflow.py`

Starting with his cash in hand, for each of the next 12 months and each scenario (bad, likely, good):

```
balance += other monthly income + harvest income (if this is a harvest month)
         − household spending − input costs − every loan payment due this month
```

- **Input costs** = labour + other costs + fertiliser, spread **40% / 30% / 30%** over the sowing month and the two months after it. Costs falling after the harvest belong to next season and are left out.
- **Loan payments** by schedule:
  - `monthly`: the EMI, while instalments remain.
  - `bullet`: principal × (1 + rate) in the due month.
  - `interest_only`: principal × rate / 12 every month, plus the principal in the due month.
- **Shortfall month** = the first month the *likely* balance goes negative. **Shortfall amount** = the deepest *likely* deficit.

*Ramesh (likely case):* cash goes ₹20,860 (Sep) → ₹63,878 (Dec, paddy harvest) → ₹2,074 (Mar). It turns **negative in April (−₹1,626)** and reaches **−₹16,426 by August**. The big drains are the moneylender's ₹51,500 in January (₹50,000 principal plus interest) and the PACS ₹60,000 in March.

### Step 7: Debt-Trap Meter (0 to 100)

```
DSR       = loan payments over the year / (likely harvest income + other income over the year)
high_cost = share of loan principal above 12% a year
severity  = min(1, 0.7 × deepest likely deficit / cushion + 0.3 × deepest bad-case deficit / cushion)
            where cushion = 3 months of household spending
meter     = round(100 × (0.40 × min(DSR / 0.6, 1) + 0.25 × high_cost + 0.35 × severity))
```

| Meter | Level |
|---|---|
| < 35 | safe |
| 35 to 64 | watch |
| ≥ 65 | trap |

*Ramesh:* DSR 0.71, high-cost share 0.62 (the ₹1 lakh at 24% and 36%, out of ₹1.6 lakh), deep deficit → **90, trap**.

### Step 8: Fixes, and proof by re-simulation

Each fix is tested by changing a copy of the farmer and **re-running Steps 6 and 7**:

1. **Swap costly loans into the 0% cooperative crop loan**, most expensive first, within the ₹5 lakh 0% limit. The 0% loan is repaid the month after his last harvest.
   - Saving on a bullet or interest-only loan = principal × rate.
   - Saving on a monthly loan = remaining EMIs − outstanding principal.
2. **Soil-test fertiliser dose** (`plan_coach.py`):
   - Take the crop's recommended N-P-K per hectare.
   - Adjust each nutrient by **±25%** for a Soil Health Card rating of low or high.
   - Convert to DAP (for P, crediting its N), then urea (for the remaining N), then MOP (for K), in half bags.
   - Saving = the cost of his planned bags − the cost of the recommended bags.
3. **Align an EMI** with the harvest, when the shortfall comes before a harvest. No saving is claimed; it's a request to the lender.
4. **PMFBY claim**, when the crop is stressed and insured.

*Ramesh:*

| Fix | Saving |
|---|---|
| Close the 36% moneylender loan with the 0% crop loan | ₹18,000 |
| Close the 24% microfinance loan with the 0% crop loan | ₹6,043 |
| Paddy fertiliser: 1.5/0.5/0.5 bags per acre instead of 3/2/1 | ₹4,913 |
| Sugarcane fertiliser | ₹1,976 |
| **Total** | **₹30,932** |

After the fixes: **no shortfall, meter 90 → 49 (watch).**

### Step 9: Say it (messages and AI)

- **Reports** are fixed templates in Kannada, Hindi and English (`messages/compose.py`). The numbers are filled in from the engines.
- **Free questions** go to the AI (`messages/llm.py`) with the facts as JSON: the meter, the shortfall, the incomes, the loans, each fix with a plain-language "action", his **memory** (recent updates, open tasks, group buys) and **market suggestions**. The AI must answer in at most 3 short sentences, using only those facts. The phone agent gets the same facts.
- **Fact-check:** every rupee amount in the reply must be within max(₹100, 2%) of a number in the facts, and every percentage within 0.5 points, in Kannada, Hindi or English number words and digits. Otherwise the reply is thrown away and the farmer gets the help text.

### Demo farmers vs real farmers

| | Ramesh (F001) | Lakshmi (F002) | Suresh (F003) | Anyone who registers |
|---|---|---|---|---|
| Language | Kannada | Hindi | English | His choice |
| Story | Trap (90 → 49) | Watch (59 → 53) | Safe (14) | Real |
| Assessed on | 20 Sep 2025 (fixed) | 20 Sep 2025 | 20 Sep 2025 | **Today's real date** |
| Satellite data | Scripted | Scripted | Scripted | **Live Sentinel-2 of his traced field** |
| Mandi prices | MSP | MSP | MSP | **Live Agmarknet** (MSP fallback) |
| Starting yield | Fixed constants | Fixed constants | Fixed constants | **District yield model** |

Demo farmers have `live_data = false`, so the story always matches the film. Real farmers have `live_data = true`. A farmer who hasn't finished sign-up (no crop yet) is skipped by the daily report and nudged to send `/plan` instead.

## 6. Which key powers what

All keys live in `.env` (and the Earth Engine key file in `secrets/`). Every one is optional: if it's missing, that part falls back and the rest keeps working.

| Key in `.env` | Service | What it powers | Where in the code | Without it |
|---|---|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Telegram Bot API (@belesaala_bot) | Messages, ✅ read receipts, sign-up, plan/loan chats, photos, voice notes, location | `channels/telegram.py`, `api.py` (`/telegram/webhook`) | Messages are printed, not sent |
| `ELEVENLABS_API_KEY` | ElevenLabs | (1) placing the AI call; (2) **Scribe** speech-to-text for voice notes | `channels/voice.py`, `channels/speech.py` | No calls; voice notes get the help text |
| `ELEVENLABS_AGENT_ID` | ElevenLabs agent "BELE-SAALA" | The voice, the prompt (kept in `channels/voice.py`, pushed by `scripts/voice_agent.py fix`) and the per-call variables `opening`, `script`, `facts`, `language`, `farmer_id`, `farmer_name`. Each call sets the farmer's language, so the agent also *listens* in it. | `channels/voice.py` | No calls |
| `ELEVENLABS_PHONE_NUMBER_ID` | The Twilio US number imported into ElevenLabs | Which number the call comes from. Twilio is a trial account, so calls go **only to verified numbers**. | `channels/voice.py` | No calls |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | Claude (Anthropic API), default `claude-haiku-5-5` | Answers farmers' free questions | `messages/llm.py` | Questions get the help text |
| `LLM_PROVIDER` | Switch: `claude` / `watsonx` / `auto` | Picks which AI answers | `messages/llm.py` | `auto` = Claude if its key is set |
| `WATSONX_API_KEY`, `WATSONX_PROJECT_ID`, `WATSONX_URL`, `WATSONX_MODEL` | IBM watsonx.ai, Granite 3 8B | Alternative AI for questions | `messages/llm.py` | Unused while `LLM_PROVIDER=claude` |
| `GEE_PROJECT` + `secrets/gee-key.json` | Google Earth Engine (non-commercial, free tier) via a service account | Real Sentinel-2 NDVI for real farmers | `sources/satellite.py` | Synthetic crop-health curve |
| `DATA_GOV_API_KEY` | data.gov.in, Agmarknet daily prices | Live mandi prices for real farmers | `sources/mandi.py` | MSP/FRP price ranges |
| *(no key)* | Open-Meteo | Rain: rainfed yield penalty, spray-before-rain reminders | `sources/weather.py` | n/a |
| `ADMIN_KEY` | Our own shared secret | Sent as `X-Admin-Key` for the routes that send messages, place calls or change data (alert, call, unread-to-call, reset, register, `/onboard`, delete, plans, loans, ack) and for the FPO data (`/registry`, `/activity`, `GET /pools`). The pages ask for it once. **Not set on purpose for the judging, so judges can open everything.** | `api.py` (`_admin_key`) | Those routes are open to anyone |
| `TELEGRAM_WEBHOOK_SECRET` | Our own shared secret, given to Telegram by `set_webhook` | Telegram sends it on every update; other callers of `/telegram/webhook` are refused. **Not set yet.** Re-run `set_webhook` after setting it. | `api.py`, `channels/telegram.py` | Anyone can post fake updates to the webhook |
| `SUPPLIER_CHAT_ID` | Telegram chat of the demo wholesaler | Gets each full group's order with the delivery-sheet link | `sangha.py` | Order printed in the server log; the FPO chat gets the link |
| `COORDINATOR_CHAT_ID` | Telegram chat of the FPO / sangha leader | Told when someone joins, a group fills, a farmer pays or refuses | `sangha.py` | Printed in the server log |
| `MARKET_URL` | e.g. `https://market.<DOMAIN>/app` | The bot's **🛒 Open market** button (Mini Apps need https) | `sangha.py` | `PUBLIC_URL/app` |
| `APP_BROWSER_DEMO` | Setting (`true`) | `/app?fid=F001` opens a demo farmer's market in a plain browser (the dashboard link uses it) | `api.py` | `false`: browser needs the admin key |
| `DB_FILE` | Path | SQLite file for memory, tasks and pools | `db.py` | `var/belesaala.db` |
| `CRON_KEY` | Our own shared secret | n8n sends it as the `X-Cron-Key` header to `/alerts/daily`, `/reminders/run` and `/alerts/escalate`. Without it, anyone could trigger mass messages or calls. | `api.py` (`_cron_key`) | If unset, the endpoints are open (local testing only) |
| `N8N_WEBHOOK_URL`, `N8N_WEBHOOK_KEY` | Optional n8n Webhook node | Every event (registered, joined, ordered, paid) is also POSTed there. **Not used today**: the `/fpo` page is the FPO's feed. | `hooks.py` | Events stay in the database and on `/fpo` |
| `TELEGRAM_BOT_USERNAME` | Setting (`belesaala_bot`) | The `t.me/…` link shown after registering on `/onboard` | `config.py` | `belesaala_bot` |
| `ESCALATE_AFTER_MIN` | Setting (120) | Minutes an alert may stay unread before it becomes a call | `channels/router.py` | Default 120 |
| `DEMO_PHONE`, `DEMO_PHONE_2`, `DEMO_PHONE_3` | Phone numbers of Ramesh, Lakshmi and Suresh | Sharing that number in Telegram links to the farmer; the AI call rings it | `data/demo.py`, `config.py` | Placeholders `+910000000000`, `…02`, `…03` |
| `OPEN_SIGNUP` | Setting (`true`) | Unknown numbers can register themselves in Telegram | `api.py`, `channels/intake.py` | `false` = "not registered" |
| `DOMAIN`, `PUBLIC_URL` | The server's backup address (`<ip-with-dashes>.sslip.io`); `khaosplus.xyz` is added in the Caddyfile | Caddy HTTPS certificate; Telegram webhook URL, delivery-sheet and field-map links | `docker-compose.yml`, `deploy/Caddyfile` | Server only |

**Outside `.env`:**
- The `EC2_HOST` and `EC2_SSH_KEY` GitHub secrets, which let GitHub Actions deploy.
- The Twilio Account SID and Auth Token, entered once into ElevenLabs when importing the number.
- Rohan's AWS account.

## 7. Telegram bot: what a farmer can do

| He sends | What happens |
|---|---|
| `/start` then **Share phone number** | Links his chat to his farmer record. Only his *own* number is accepted, not a forwarded contact. An unknown number starts **sign-up**: language → village → acres → monthly spending → other income → cash in hand → **his field** (📍 GPS button or 🗺️ map) → crop plan. |
| `/report` | His forecast, shortfall warning and fixes, in his language |
| `/plan` | Step-by-step crop plan (crop, acres, sowing month, urea/DAP/potash bags, seed, costs) → fertiliser and seed advice with the rupee saving |
| `/loan` | Step-by-step loan entry (lender, amount, interest, repayment type, EMI or due month) |
| A **photo** of a loan card | OCR reads the lender, amount, rate and EMI, then asks him to confirm |
| A **voice note** | Turned into text with ElevenLabs Scribe, then answered |
| `/field` (or `/location`) | Asks for his field again: **📍 Send my field location** (Telegram's GPS button, phone app only) or **🗺️ Mark my field on the map** (Mini App `/app/field`: tap the corners → boundary and acres saved). **Later** skips it. |
| 📍 **Location** (any time) | Saves his field's GPS pin, so the satellite looks at his plot |
| `/lang kn`, `/lang hi`, `/lang en` | Changes his language |
| `/market` | Group purchases for his crops, each with ➕ **Join**, plus **🛒 Open market** (the Mini App) |
| `/tasks`, `/done 2` | His to-do list with ✅ buttons; `/done N` closes task N |
| "I want a sprayer", "ಟಾರ್ಪಾಲಿನ್ ಬೇಕು", "बीज चाहिए" (text or voice note) | That group purchase, how full it is, his saving; reply **YES** (or a quantity) to join |
| "EMI paid", "ಕಂತು ಕಟ್ಟಿದೆ", "किस्त भर दी" | Closes the matching task (asks which one if unclear) |
| *(after `/report` or plan advice)* | The bot offers the inputs he will need, bought together: "reply YES" |
| Anything else | Saved in his memory, then the AI answers from his own facts (fact-checked) |

## 8. Buy together, tasks and memory (`sangha.py`)

### Buy together: the flow

1. **Needs come from his crop plan** (`engines/pools.py`, `needs`). Each market item is tied to crops and to the sowing or harvest month. Only needs up to 6 months ahead are offered (`HORIZON_MONTHS`), and only while the order date is open: a week before the month (`ORDER_DAYS_BEFORE` = 7).
2. **One pool per item, district and month.** Farmers of the same district who need the same item in the same month join the same pool.
3. **Join = a promise, not a payment.** He joins with his quantity (per acre from his plan, or one piece). He can leave while the pool is open.
4. **Full = ordered.** When the pool reaches the wholesaler's minimum order (`moq`), the order goes **straight to the wholesaler** (`place_order`): status `ordered`, each member's amount fixed, a private delivery-sheet link made. The wholesaler's Telegram (`SUPPLIER_CHAT_ID`) gets the order and the link; the FPO is told; every member gets "keep ₹… ready" and a *pay at delivery* task.
5. **Delivery.** The wholesaler delivers and **collects from each farmer at delivery (cash or UPI)**. On the sheet he taps **💵 Paid cash**, **📱 Paid UPI** or **Not taken** (with **Undo**). The farmer gets a 🧾 receipt on Telegram; his pay task closes; the FPO is told. When nobody is pending, the pool is `delivered`.

**Nobody pays in advance, and BELE-SAALA never handles money.**

**Items** (`data/catalog.py`): real retail (alone) vs bulk B2B (together) listings seen on 11 Dec 2026; each card shows its source, and the full URLs are in `vvce_hackathon/data/pool_prices.csv`. Bulk listings often exclude GST and freight, so the real saving can be a little smaller.

| Item | Alone | Together | Minimum order | For | Source |
|---|---|---|---|---|---|
| Certified paddy seed | ₹61 / kg | ₹40 / kg | 200 kg | paddy, sowing | NSC retail packs; IndiaMART / TradeIndia traders |
| Ragi seed (GPU-28) | ₹90 / kg | ₹70 / kg | 100 kg | ragi, sowing | **Demo**: no reliable certified price online |
| Hybrid maize seed (DKC-9144) | ₹460 / kg | ₹407 / kg | 20 kg | maize, sowing | KisanShop, AgriBegri |
| Zinc sulphate 33% | ₹159 / kg | ₹105 / kg | 250 kg | paddy, sowing | KisanShop, Kemfree; IndiaMART median |
| Battery sprayer, 16 L | ₹2,749 | ₹1,670 | 20 pieces | paddy, ragi, maize, sowing | Moglix; IndiaMART median |
| Tarpaulin 24 × 18 ft | ₹2,159 | ₹1,605 | 10 pieces | paddy, ragi, maize, harvest | BigHaat; IndiaMART |
| Combine harvester hire | ₹2,500 / acre | ₹2,000 / acre | 20 acres | paddy, ragi, harvest | Mandya district-fixed hire rates 2024-25, about 1 hour an acre |

**Urea, DAP and MOP are not pooled:** they sell at a fixed MRP, so a group gets no discount. The plan coach saves on them by advising fewer bags.

**Wholesalers** (demo names): a Mysuru seed and input wholesaler (seeds, zinc), a Mysuru farm equipment wholesaler (sprayer, tarpaulin), a custom hiring centre (harvester).

**The demo pool:** combine harvester hire, Mysuru, December 2025. 9 farmers from the FPO's paper register have booked 18.5 of 20 acres (`DEMO_POOL_SEED`). Ramesh's 1.5 acres of paddy fill it: 20/20 → order to the wholesaler at ₹2,000 instead of ₹2,500 an acre; he **saves ₹750** (1.5 × ₹500) and **pays ₹3,000 at delivery**, cash or UPI. The tarpaulin pool stands at 6 of 10. `POST /demo/reset?fid=F001` takes him out again and gives the demo pools back. The delivery-sheet link is in `GET /pools` (field `sheet`), because no wholesaler chat is set.

### The three doors

| Door | See offers | Join | Tasks |
|---|---|---|---|
| **Telegram chat** | `/market`; "I want a sprayer" in text or a voice note; an offer after `/report` and plan advice | ➕ **Join** button, or reply YES / a quantity / a number | `/tasks`, ✅ buttons, `/done N`, or "EMI paid" |
| **Telegram Mini App** (`/app`) | One card per pool: price alone and together, how full, his saving, order-by date | **Less / More**, then **Join**; **Leave** while open | **My tasks** with ✅ **Done**; **My updates** shows his log |
| **AI call** | Tool `get_market` (optional `want`) | Tool `join_group` | Tool `task_done`; tool `remember` saves a note |

**Mini App sign-in:** inside Telegram, the page sends Telegram's **signed initData**; the server checks the signature with the bot token (`channels/webapp.py`, max 24 hours old) and finds the farmer by his linked chat. If his chat isn't linked, it asks him to `/start` and share his phone. In a plain browser, `?fid=` works only for the demo farmers (`APP_BROWSER_DEMO`) or with the admin key. `?mock=1` shows sample data with no server.

**The pay task** cannot be closed by the farmer: only the wholesaler's sheet closes it.

### Tasks

Reminders (EMI, EMI soon, sowing, spray before rain) become tasks (`engines/tasks.py`) and are **sent once**: EMI and sowing once a month, rain once a day. A daily `/reminders/run` never repeats them. He closes a task from any door; it is logged.

### Memory

Every chat message, voice note, call note (`remember`), task done, group joined, order placed and payment at delivery is logged per farmer in SQLite (`db.py`, table `events`). The most recent entries, his open tasks and his group buys go into the **facts** (`memory`) for the next chat answer or call, with `market_suggestions` tied to his advice. So the agent knows he already paid the EMI or joined the harvester group.

### Database (`var/belesaala.db`, SQLite)

| Table | Holds |
|---|---|
| `events` | Memory log: farmer, time, door (`telegram`, `call`, `app`, `wholesaler`, `system`…), kind (`said`, `joined`, `task_done`, `paid`…), text |
| `tasks` | To-do items: kind, title, open/done, done via, sent once (unique per farmer and key) |
| `pools` | One row per item + district + month: status (`open`, `ordered`, `delivered`, `cancelled`), seeded paper-register quantity, wholesaler, private token |
| `pool_members` | Who joined with how much, through which door; pay status (`pending`, `paid`, `refused`), cash/UPI, amount |

Farmers, alerts, Telegram links and chat sessions stay in JSON (`farmers.json`, `state.json`).

### Routes

| Route | Who | Key |
|---|---|---|
| `GET /app` | Mini App page | none |
| `GET /app/me`, `POST /app/pools/{pid}/join`, `POST /app/pools/{pid}/leave`, `POST /app/tasks/{tid}/done` | Mini App | Telegram initData (or `?fid=` demo / admin key) |
| `GET /deliver/{token}`, `GET /deliver/{token}/sheet`, `POST /deliver/{token}/rows/{fid}` | Wholesaler | The private token in the link |
| `GET /pools` | FPO: every pool, members, `sheet` link once ordered | `X-Admin-Key` (when set) |
| `GET /onboard`, `GET /onboard/options`, `POST /onboard` | Field-agent registration page and its one-step registration | `POST` needs `X-Admin-Key` (when set) |
| `GET /fpo`, `GET /registry`, `GET /activity`, `DELETE /farmers/{id}` | FPO register page, its farmer list, its activity feed, delete a test farmer (not F001-F003) | Data routes need `X-Admin-Key` (when set) |
| `GET /app/field`, `GET /app/field/data`, `POST /app/field` | Telegram Mini App to trace his field | Telegram initData |
| `GET /model` | Yield-model metrics, data sources, training date (JSON) | none |
| `POST /voice/tools/market`, `/join`, `/task_done`, `/note` | ElevenLabs agent | none |

## 9. Schedules (n8n): live

**Status:** two schedules are **active** on Subhash's n8n Pro and call the server with the `X-Cron-Key` header. The server decides who gets what and sends it; n8n is the visible, editable clock with an execution log. The dashboard buttons (**Send alert**, **Simulate unread alert → auto-call**) still do the same by hand for the demo.

| Workflow | When | Calls | Does |
|---|---|---|---|
| `n8n/daily_alerts.json` | Every day, 07:00 IST | `POST /alerts/daily`, `POST /reminders/run` | Report to every farmer whose meter isn't "safe" (Telegram, or an AI call if he has no Telegram; unfinished sign-ups are skipped); EMI, sowing (with a soil-test shopping list) and spray-before-rain reminders, each sent once as a task |
| `n8n/unread_to_call.json` | Every 15 min | `POST /alerts/escalate` | A Telegram alert unopened for 2 hours becomes an ElevenLabs AI call: one per farmer, only with his call consent |

**Why n8n, not a cron job?** A cron job could do it. n8n makes the schedule an FPO decision: they can see each run, pause it, change the time or add a step without a programmer. An optional events webhook (`N8N_WEBHOOK_URL`, workflow `n8n/events_to_fpo.json`) exists but is not used: the `/fpo` page is the FPO's live feed.

**On pitch day:** pause `unread_to_call` during the pitch so no call rings mid-pitch, and switch it back on afterwards.

**Watch the cost:** a farmer *not* linked to Telegram gets reminders as calls, one per reminder. Keep the demo phones linked, or test with `?dry_run=true`.

## 10. Tech stack

| Layer | Technology |
|---|---|
| Language and API | Python 3.11, FastAPI, Uvicorn |
| Engines | Pure Python (dataclasses, Monte Carlo with `random`); the district yield model is trained offline with scikit-learn (`vvce_hackathon/ml/`) and read from JSON by a pure-Python engine, so the server needs no ML libraries |
| Dashboard, registration, FPO register, Mini Apps, delivery sheet | One HTML file each, plain JavaScript; Leaflet map with Esri World Imagery tiles (field tracing on `/onboard` and `/app/field`); Telegram Web App script in the Mini Apps |
| Satellite | Google Earth Engine Python API, Sentinel-2 SR (Sentinel-1 radar function ready) |
| Prices / weather / yields | data.gov.in Agmarknet API; Open-Meteo; DES district statistics and NASA POWER (training data) |
| AI | Claude Haiku 5.5 via the Anthropic SDK (switchable to IBM watsonx Granite) |
| Voice | ElevenLabs Agents on a Twilio number, two-way, language set per call (`scripts/voice_agent.py fix` sets `eleven_v4_turbo`, which speaks Kannada); ElevenLabs Scribe for speech-to-text |
| OCR | RapidOCR (ONNX, runs on CPU) |
| Messaging | Telegram Bot API (webhook) |
| Schedules | n8n (two active schedules: 07:00 IST daily, every 15 min) |
| Hosting | AWS EC2 t3.small (Mumbai, ap-south-1), Docker Compose, Caddy (automatic HTTPS on `khaosplus.xyz` and the backup sslip.io address, plus `market.khaosplus.xyz` for the market) |
| CI/CD | GitHub Actions: tests on every push and PR; on `main`, rsync to EC2 → `docker compose up --build` → the running Caddy validates the new Caddyfile before it is recreated → health check |
| Storage | JSON files (`farmers.json`, `state.json`) and SQLite (`belesaala.db`: memory, tasks, pools) in a Docker volume |
| Tests | pytest, 74 tests; external services are blanked, so tests never call real APIs |

## 11. Deploy and CI/CD

- **Push to `main`** → GitHub Actions runs the tests → copies the code to `/opt/belesaala` → rebuilds and restarts → checks that `/dashboard` returns 200. About 5 minutes.
- Deploys never touch the server's `.env` or `secrets/`. To change a key, edit `/opt/belesaala/.env` on the server, then run `docker compose up -d --force-recreate api`.
- **After the judging:** `ADMIN_KEY` and `TELEGRAM_WEBHOOK_SECRET` are left unset on purpose so judges can open everything. To switch them on, Rohan adds both to `/opt/belesaala/.env`, runs `docker compose up -d`, then re-runs `set_webhook` (`deploy/README.md` §4), or the bot goes silent. See [`OWNER_GUIDE.md`](OWNER_GUIDE.md) §4.
- Full steps: [`deploy/README.md`](../deploy/README.md). After the event: terminate the EC2 instance, then delete the security group, the key pair and the GitHub secrets.

## 12. Repo map

| Path | What |
|---|---|
| `belesaala/api.py` | All HTTP endpoints: dashboard data, farmers, onboarding, FPO register, alerts, schedules, voice-agent tools, Telegram webhook, Mini Apps, delivery sheet, `/pools`, `/model` |
| `belesaala/onboard.py` | Field-agent registration: checks the form, field area from the traced corners, builds the farmer |
| `belesaala/hooks.py` | Optional events to an n8n webhook (not used today) |
| `belesaala/sangha.py` | Buy together, tasks and memory on every door; the words sent to farmers, wholesaler and FPO |
| `belesaala/db.py` | SQLite: memory log, tasks, pools, pool members |
| `belesaala/pipeline.py` | `analyse()` runs see → forecast → plan → match; `facts()` builds the AI's facts |
| `belesaala/engines/` | `forecast.py`, `yield_model.py` (district yield prior), `cashflow.py`, `plan_coach.py`, `reminders.py`, `pools.py` (group purchases), `tasks.py` (to-do list) |
| `belesaala/sources/` | `satellite.py`, `mandi.py`, `weather.py`, `loan_card.py` |
| `belesaala/channels/` | `telegram.py`, `voice.py` (agent prompt + per-call language), `speech.py`, `router.py`, `intake.py`, `webapp.py` (Mini App sign-in) |
| `belesaala/messages/` | `compose.py` (templates), `llm.py` (AI and fact-check), `parse.py` (numbers and months in any script) |
| `belesaala/data/` | `crops.py` (reference numbers), `demo.py` (Ramesh, Lakshmi, Suresh), `catalog.py` (market items, real prices with sources, demo wholesalers, demo pools), `yield_model.json` (trained district model) |
| `belesaala/web/index.html`, `onboard.html`, `fpo.html`, `app.html`, `field.html`, `deliver.html` | The dashboard, registration page, FPO register, market Mini App, field-tracing Mini App, delivery sheet |
| `scripts/check_services.py`, `scripts/voice_agent.py` | Check the LLM, mandi and Earth Engine keys; check and fix the phone agent, read call transcripts |
| `n8n/` | The two schedule workflows (active) and the optional events workflow |
| `deploy/`, `Dockerfile`, `docker-compose.yml`, `.github/workflows/deploy.yml` | Server and CI/CD |
| `tests/` | Engine, full-chat-flow, onboarding, field, market and yield-model tests |
| `vvce_hackathon/ml/` (outside the repo) | Yield-model training: data cleaning, validation, export (`README.md` has every table) |

## 13. Privacy and safety

- **Consent (DPDP Act 2023):** on `/onboard` the field agent reads a consent sentence to the farmer and must tick it before registering; separate ticks for AI calls and for telling a family member. Calls only if `consent_calls` is true.
- **Delete:** the FPO deletes a registered farmer, and everything kept about him, from `/fpo` (demo farmers can't be deleted).
- **Own number only:** a forwarded contact card is refused, so nobody can read another farmer's loans.
- **Masked phones:** numbers show as `+91••••••••78` on the dashboard, the FPO register and the API.
- **Protected schedules:** the endpoints need `CRON_KEY`.
- **Admin key and webhook secret:** the write routes and FPO data need `ADMIN_KEY` and the webhook needs `TELEGRAM_WEBHOOK_SECRET`, **once they are set. Neither is set today, on purpose, so judges can open everything**; switching them on is the first production step.
- **Mini App:** signed by Telegram (initData), checked on the server; only a linked chat sees its own market.
- **Delivery sheet:** only on a random private link; it shows a wholesaler only his own order's farmers (name, village, phone, quantity, amount).
- **No money:** BELE-SAALA never takes or holds money; farmers pay the wholesaler at delivery.
- **Keys:** only in `.env` and `secrets/`, both git-ignored.
- **Distress:** if a farmer sounds hopeless, the agent and Claude give **Tele-MANAS 14416**.

## 14. Honest limits (say these if asked)

- The yield model is a **district** model (DES statistics), tested forward in time at 19.1% error; machine learning lost to the simple district average, so the average ships. It is not validated on real plots yet, and the satellite sensitivity (1.6) is hand-set. Next: fit both on real harvests (farmer-reported and CCE crop-cutting data).
- About 10 reference numbers in `crops.py` are marked **VERIFY** (yields, NPK doses, fertiliser prices). Know their sources before the Q&A.
- Calls use a **Twilio trial**: a US number, verified phones only, and a short trial notice. In production: an Indian number or an Indian provider such as Exotel.
- Sentinel-1 radar (for cloudy monsoon weeks) is written but not yet used in the forecast.
- Storage is JSON files plus one SQLite file: fine for a pilot, not for thousands of farmers.
- **Market prices are real listings**, not negotiated quotes: bulk prices often exclude GST and freight, ragi seed is still a demo price, and the wholesalers are demo names. An FPO puts in its own agreed quotes.
- A pool that never fills is not closed automatically at the order date, and members aren't told; the FPO sees it in `/pools`.
- The memory log keeps what he typed; the FPO can delete a farmer, but there is no delete command in the bot yet.
- `ADMIN_KEY` and `TELEGRAM_WEBHOOK_SECRET` are not set (on purpose for the judging).
