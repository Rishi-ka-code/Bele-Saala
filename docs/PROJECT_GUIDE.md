# BELE-SAALA (ಬೆಳೆ-ಸಾಲ): complete project guide

Team Khaos · HACKKSHETRA 3.0 (VVCE Mysuru) · AI for Precision Agriculture

This guide explains what BELE-SAALA does, who uses which screen, how every number is calculated, and which key powers what. Read it before the judges' Q&A. For the pitch itself, see [`demo-script.md`](demo-script.md).

---

## 1. What it is, in one paragraph

BELE-SAALA ("crop-loan" in Kannada) is an AI farm-and-money advisor for small farmers. It reads the health of a farmer's own plot from satellite images, forecasts his harvest income as a range, and runs his cash month by month against every loan he has. From that it scores a **Debt-Trap Meter** (0 to 100), finds the month his money runs out, and tests concrete fixes, such as moving costly loans into the 0% cooperative crop loan. It then tells him in Kannada, Hindi or English: on **Telegram** if he's online, or with an **AI phone call** if he isn't or doesn't read the message. **Code calculates, AI explains**: every number comes from our engines; the AI only rephrases them, and a fact-check blocks any reply with a number that isn't in the facts.

## 2. Who it is for, and who uses which screen

| User | What they use | What they do there |
|---|---|---|
| **Farmer** (small or marginal, 1 to 5 acres, often with informal loans) | **Telegram bot @belesaala_bot**, or a **normal phone call**. No app to install. | Gets his report and reminders; asks questions by text or voice note; adds his crop plan (`/plan`) and loans (`/loan`, or a photo of the loan card); shares his farm location. A farmer with no smartphone just answers the call. |
| **Field agent / FPO / Raitha Samparka Kendra staff** | **Dashboard** (`/dashboard`) and the API (`/docs`) | Registers farmers (`POST /farmers`), sees each farmer's meter, year ahead, crop health and fixes; sends an alert or places a call from the dashboard. |
| **Our team (admin)** | Dashboard demo buttons, API docs, n8n (being set up), AWS, GitHub | Resets the demo, triggers alerts and calls, deploys. |
| **Judges** | Dashboard on the projector, phone on speaker, and the bot on their own phones (self sign-up) | See the full loop live. |

**The two "doors":** a message goes to Telegram if the farmer's chat is linked. If he doesn't press ✅ within `ESCALATE_AFTER_MIN` minutes (120), a 15-minute check turns it into an AI call. A farmer without Telegram gets the call directly. *Status: the check is built (`/alerts/escalate`); running it every 15 minutes with n8n is in progress, so today it is triggered from the dashboard.*

## 3. Start here (new teammate)

1. **Live system**
   - Dashboard: https://16-178-148-109.sslip.io/dashboard
   - API docs: https://16-178-148-109.sslip.io/docs
   - Bot: @belesaala_bot on Telegram
   - Pitch film: `video/renders/same-harvest.mp4` ("Same Harvest. Different Year.", 96 s; the old 66 s film `video/renders/bele-saala-pitch.mp4` is the backup)
   - Pitch deck: [`BELE-SAALA-pitch.pptx`](BELE-SAALA-pitch.pptx) (10 slides; sources in [`deck-sources.md`](deck-sources.md)), used with [`demo-script.md`](demo-script.md) (8½-minute pitch)
2. **Run it on a laptop** (no keys needed; everything falls back to demo data):
   ```bash
   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
   .venv/bin/uvicorn belesaala.api:app --reload      # http://localhost:8000/dashboard
   .venv/bin/python -m pytest -q                     # 24 tests, no network calls
   ```
3. **Read in this order:**
   - [`README.md`](../README.md)
   - this guide
   - [`demo-script.md`](demo-script.md)
   - [`TEAM_PLAN.md`](TEAM_PLAN.md)
   - [`deploy/README.md`](../deploy/README.md)
4. **Keys** live only in `.env` (git-ignored) and `secrets/` (git-ignored). Never put them in git, chat or screenshots.

## 4. How it works (architecture)

```
                 ┌──────────────── SOURCES ────────────────┐
 Sentinel-2 ───► │ satellite.py  NDVI of the plot (Earth Engine)
 Agmarknet  ───► │ mandi.py      mandi price range (data.gov.in)
 Open-Meteo ───► │ weather.py    rain (rainfed penalty, spray reminders)
                 └──────────────────┬──────────────────────┘
                                    ▼
   ┌─────────── ENGINES (pure Python, deterministic) ───────────┐
   │ forecast.py   health index → yield range → income P10/50/90 │
   │ plan_coach.py soil-card fertiliser dose, seed rate, selling │
   │ cashflow.py   12-month cash sim × 3 scenarios → Debt-Trap   │
   │               Meter → fixes → re-simulation                 │
   └──────────────────┬─────────────────────────────────────────┘
                      ▼  facts (JSON)
   ┌──── MESSAGES ────────────────┐   ┌──── AI (explains only) ─────┐
   │ compose.py  kn/hi/en templates│   │ llm.py  Claude Haiku 5.5    │
   └──────────────┬───────────────┘   │ (or IBM Granite) + fact-check│
                  ▼                   └──────────────┬───────────────┘
   ┌──── CHANNELS (router.py: two doors) ────────────┴───────────────┐
   │ Telegram bot  ·  ElevenLabs voice agent on Twilio  ·  Scribe STT │
   │ loan-card OCR (RapidOCR)  ·  sign-up / plan / loan chat flows    │
   └──────────────────────────────────────────────────────────────────┘
        ▲ schedules (IN PROGRESS): n8n cloud → /alerts/daily, /reminders/run (7 AM), /alerts/escalate (every 15 min)
```

Everything runs in **one FastAPI server** (`belesaala/api.py`) on AWS EC2, behind Caddy for HTTPS.

## 5. The prediction algorithm, step by step

All the code is in `belesaala/engines/`. Reference numbers (yields, prices, fertiliser doses) are in `belesaala/data/crops.py`, the only place to change them. The worked example uses Ramesh (demo farmer F001) as of 20 Sep 2025.

### Step 1: See (crop health from space): `sources/satellite.py`

1. Take the plot boundary. If we only have a GPS pin, draw a square of the plot's area around it.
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
yield (bad, likely, good) = reference yield per acre (bad, likely, good) × multiplier × acres
```

Reference yields per acre (from `crops.py`, marked VERIFY):

| Crop | Bad / likely / good, quintals per acre |
|---|---|
| Paddy | 14 / 22 / 28 |
| Sugarcane | 300 / 400 / 500 |
| Ragi | 6 / 10 / 14 |
| Maize | 15 / 22 / 30 |

### Step 4: Price range

- **Real farmers:** live **Agmarknet** modal prices for the crop across Karnataka mandis (data.gov.in). The range is the **10th, 50th and 90th percentile** of today's markets, cached for an hour.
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
- **Free questions** go to the AI (`messages/llm.py`) with the facts as JSON: the meter, the shortfall, the incomes, the loans, and each fix with a plain-language "action". The AI must answer in at most 3 short sentences, using only those facts.
- **Fact-check:** every rupee amount in the reply must be within max(₹100, 2%) of a number in the facts, and every percentage within 0.5 points. Otherwise the reply is thrown away and the farmer gets the help text.

### Demo farmers vs real farmers

| | Ramesh (F001) | Lakshmi (F002) | Suresh (F003) | Anyone who signs up |
|---|---|---|---|---|
| Language | Kannada | Hindi | English | His choice |
| Story | Trap (90 → 49) | Watch (59 → 53) | Safe (14) | Real |
| Satellite data | Scripted | Scripted | Scripted | **Live Sentinel-2** |
| Mandi prices | MSP | MSP | MSP | **Live Agmarknet** |

Demo farmers have `live_data = false`, so the story always matches the film. Real farmers have `live_data = true`.

## 6. Which key powers what

All keys live in `.env` (and the Earth Engine key file in `secrets/`). Every one is optional: if it's missing, that part falls back and the rest keeps working.

| Key in `.env` | Service | What it powers | Where in the code | Without it |
|---|---|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Telegram Bot API (@belesaala_bot) | Messages, ✅ read receipts, sign-up, plan/loan chats, photos, voice notes, location | `channels/telegram.py`, `api.py` (`/telegram/webhook`) | Messages are printed, not sent |
| `ELEVENLABS_API_KEY` | ElevenLabs | (1) placing the AI call; (2) **Scribe** speech-to-text for voice notes | `channels/voice.py`, `channels/speech.py` | No calls; voice notes get the help text |
| `ELEVENLABS_AGENT_ID` | ElevenLabs agent "BELE-SAALA" (Kannada, `eleven_v3_conversational`) | The voice, the prompt and the variables `{{script}}`, `{{language}}`, `{{facts}}` | `channels/voice.py` | No calls |
| `ELEVENLABS_PHONE_NUMBER_ID` | The Twilio US number imported into ElevenLabs | Which number the call comes from. Twilio is a trial account, so calls go **only to verified numbers**. | `channels/voice.py` | No calls |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | Claude (Anthropic API), default `claude-haiku-5-5` | Answers farmers' free questions | `messages/llm.py` | Questions get the help text |
| `LLM_PROVIDER` | Switch: `claude` / `watsonx` / `auto` | Picks which AI answers | `messages/llm.py` | `auto` = Claude if its key is set |
| `WATSONX_API_KEY`, `WATSONX_PROJECT_ID`, `WATSONX_URL`, `WATSONX_MODEL` | IBM watsonx.ai, Granite 3 8B | Alternative AI for questions | `messages/llm.py` | Unused while `LLM_PROVIDER=claude` |
| `GEE_PROJECT` + `secrets/gee-key.json` | Google Earth Engine (non-commercial, free tier) via a service account | Real Sentinel-2 NDVI for real farmers | `sources/satellite.py` | Synthetic crop-health curve |
| `DATA_GOV_API_KEY` | data.gov.in, Agmarknet daily prices | Live mandi prices for real farmers | `sources/mandi.py` | MSP/FRP price ranges |
| *(no key)* | Open-Meteo | Rain: rainfed yield penalty, spray-before-rain reminders | `sources/weather.py` | n/a |
| `CRON_KEY` | Our own shared secret | n8n must send it as the `X-Cron-Key` header to `/alerts/daily`, `/reminders/run` and `/alerts/escalate`. Without it, anyone could trigger mass messages or calls. | `api.py` (`_cron_key`) | If unset, the endpoints are open (local testing only) |
| `ESCALATE_AFTER_MIN` | Setting (120) | Minutes an alert may stay unread before it becomes a call | `channels/router.py` | Default 120 |
| `DEMO_PHONE`, `DEMO_PHONE_2`, `DEMO_PHONE_3` | Phone numbers of Ramesh, Lakshmi and Suresh | Sharing that number in Telegram links to the farmer; the AI call rings it | `data/demo.py`, `config.py` | Placeholders `+910000000000`, `…02`, `…03` |
| `OPEN_SIGNUP` | Setting (`true`) | Unknown numbers can register themselves in Telegram | `api.py`, `channels/intake.py` | `false` = "not registered" |
| `DOMAIN`, `PUBLIC_URL` | The server's address (`<ip-with-dashes>.sslip.io`) | Caddy HTTPS certificate; Telegram webhook URL | `docker-compose.yml`, `deploy/Caddyfile` | Server only |

**Outside `.env`:**
- The `EC2_HOST` and `EC2_SSH_KEY` GitHub secrets, which let GitHub Actions deploy.
- The Twilio Account SID and Auth Token, entered once into ElevenLabs when importing the number.
- Rohan's AWS account.

## 7. Telegram bot: what a farmer can do

| He sends | What happens |
|---|---|
| `/start` then **Share phone number** | Links his chat to his farmer record. Only his *own* number is accepted, not a forwarded contact. An unknown number starts **sign-up**: language → village → acres → monthly spending → other income → cash in hand → crop plan. |
| `/report` | His forecast, shortfall warning and fixes, in his language |
| `/plan` | Step-by-step crop plan (crop, acres, sowing month, urea/DAP/potash bags, seed, costs) → fertiliser and seed advice with the rupee saving |
| `/loan` | Step-by-step loan entry (lender, amount, interest, repayment type, EMI or due month) |
| A **photo** of a loan card | OCR reads the lender, amount, rate and EMI, then asks him to confirm |
| A **voice note** | Turned into text with ElevenLabs Scribe, then answered |
| 📍 **Location** | Saves his farm's GPS, so the satellite looks at his plot |
| `/lang kn`, `/lang hi`, `/lang en` | Changes his language |
| Anything else | Claude answers from his own facts (fact-checked) |

## 8. Schedules (n8n cloud): in progress

**Status:** the three endpoints are built, protected by `CRON_KEY`, and live on the server. The two n8n workflow files are in `n8n/`. They are **not switched on yet**: until they are, the same actions are triggered from the dashboard (**Send alert**, **Simulate unread alert → auto-call**).

| Workflow | When | Calls | Does |
|---|---|---|---|
| `n8n/daily_alerts.json` | Every day, 7 AM | `POST /alerts/daily`, `POST /reminders/run` | Report to every farmer whose meter isn't "safe"; EMI, sowing (with a soil-test shopping list) and spray-before-rain reminders |
| `n8n/unread_to_call.json` | Every 15 min | `POST /alerts/escalate` | Telegram alerts unread for over 120 min become AI calls |

All three send `X-Cron-Key: <CRON_KEY>`.

**Watch the cost:** a farmer *not* linked to Telegram gets reminders as calls, one per reminder. Keep the demo phones linked, or test with `?dry_run=true`.

## 9. Tech stack

| Layer | Technology |
|---|---|
| Language and API | Python 3.11, FastAPI, Uvicorn |
| Engines | Pure Python (dataclasses, Monte Carlo with `random`); no ML libraries needed in v1 |
| Dashboard | One HTML file with plain JavaScript; Leaflet map with Esri World Imagery tiles |
| Satellite | Google Earth Engine Python API, Sentinel-2 SR (Sentinel-1 radar function ready) |
| Prices / weather | data.gov.in Agmarknet API; Open-Meteo |
| AI | Claude Haiku 5.5 via the Anthropic SDK (switchable to IBM watsonx Granite) |
| Voice | ElevenLabs Agents (`eleven_v3_conversational`, Kannada) on a Twilio number; ElevenLabs Scribe for speech-to-text |
| OCR | RapidOCR (ONNX, runs on CPU) |
| Messaging | Telegram Bot API (webhook) |
| Schedules | n8n cloud (being connected; endpoints are live) |
| Hosting | AWS EC2 t3.small (Mumbai, ap-south-1), Docker Compose, Caddy (automatic HTTPS on sslip.io) |
| CI/CD | GitHub Actions: tests on every push and PR; on `main`, rsync to EC2 → `docker compose up --build` → health check |
| Storage | JSON files in a Docker volume (`farmers.json`, `state.json`) |
| Tests | pytest, 24 tests; external services are blanked, so tests never call real APIs |

## 10. Deploy and CI/CD

- **Push to `main`** → GitHub Actions runs the tests → copies the code to `/opt/belesaala` → rebuilds and restarts → checks that `/dashboard` returns 200. About 5 minutes.
- Deploys never touch the server's `.env` or `secrets/`. To change a key, edit `/opt/belesaala/.env` on the server, then run `docker compose up -d --force-recreate api`.
- Full steps: [`deploy/README.md`](../deploy/README.md). After the event: terminate the EC2 instance, then delete the security group, the key pair and the GitHub secrets.

## 11. Repo map

| Path | What |
|---|---|
| `belesaala/api.py` | All HTTP endpoints: dashboard data, farmers, alerts, schedules, voice-agent tools, Telegram webhook |
| `belesaala/pipeline.py` | `analyse()` runs see → forecast → plan → match; `facts()` builds the AI's facts |
| `belesaala/engines/` | `forecast.py`, `cashflow.py`, `plan_coach.py`, `reminders.py` |
| `belesaala/sources/` | `satellite.py`, `mandi.py`, `weather.py`, `loan_card.py` |
| `belesaala/channels/` | `telegram.py`, `voice.py`, `speech.py`, `router.py`, `intake.py` |
| `belesaala/messages/` | `compose.py` (templates), `llm.py` (AI and fact-check), `parse.py` (numbers and months in any script) |
| `belesaala/data/` | `crops.py` (reference numbers), `demo.py` (Ramesh, Lakshmi, Suresh) |
| `belesaala/web/index.html` | The dashboard |
| `n8n/` | The two schedule workflows |
| `deploy/`, `Dockerfile`, `docker-compose.yml`, `.github/workflows/deploy.yml` | Server and CI/CD |
| `tests/` | Engine and full-chat-flow tests |

## 12. Privacy and safety

- **Consent:** calls only if `consent_calls` is true.
- **Own number only:** a forwarded contact card is refused, so nobody can read another farmer's loans.
- **Masked phones:** numbers show as `+91••••••••78` on the public dashboard and API.
- **Protected schedules:** the endpoints need `CRON_KEY`.
- **Keys:** only in `.env` and `secrets/`, both git-ignored.
- **Distress:** if a farmer sounds hopeless, the agent and Claude give **Tele-MANAS 14416**.

## 13. Honest limits (say these if asked)

- The yield model is a **transparent rule model**, not trained ML yet. Swapping in a trained model (e.g. LightGBM on labelled plots) replaces one function, `yield_multiplier`.
- About 10 reference numbers in `crops.py` are marked **VERIFY** (yields, NPK doses, fertiliser prices). Know their sources before the Q&A.
- Calls use a **Twilio trial**: a US number, verified phones only, and a short trial notice. In production: an Indian number or an Indian provider such as Exotel.
- **Schedules are not automatic yet.** Daily alerts, reminders and unread-to-call are built as endpoints; the n8n workflows that run them on a clock are being connected. Today they are triggered from the dashboard.
- Sentinel-1 radar (for cloudy monsoon weeks) is written but not yet used in the forecast.
- Storage is JSON files: fine for a pilot, not for thousands of farmers.
