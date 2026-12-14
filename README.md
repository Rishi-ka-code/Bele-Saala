# BELE-SAALA (ಬೆಳೆ-ಸಾಲ) · Team Khaos

**An AI farm-and-money advisor for small farmers.** BELE-SAALA reads the health of a farmer's own plot from satellite images, forecasts his harvest income as a range, and runs his cash month by month against every loan he has. From that it scores a **Debt-Trap Meter** (0 to 100), finds the month his money runs out, and tests concrete fixes, such as moving a 36% moneylender loan into the 0% cooperative crop loan. It then tells him in **Kannada, Hindi or English**: on **Telegram** if he's online, or with a two-way **AI phone call** if he isn't or doesn't read the message.

Farmers of one district can also **buy together** (seed, tarpaulin, harvester hire) at the wholesale price and pay the wholesaler only at delivery. They can keep a to-do list, and BELE-SAALA **remembers** what each farmer said and did.

> **Code calculates, AI explains.** Every number comes from our deterministic engines. The AI only rephrases them, and a fact-check blocks any reply that contains a number not found in the facts.

HACKKSHETRA 3.0 (VVCE Mysuru) · AI for Precision Agriculture · **Team Khaos:** Chaithanya R, Rishi Shetty, Rohan N Karadigudd, Subhash Kashyap K H

🎬 **Watch the pitch film** (94 s): [*The call came in September*](https://drive.google.com/file/d/1JYllHDpo6Ht8Z0YDQdbKrIyVD-sARLZ_/view?usp=sharing), Ramesh's story from the debt trap to the fix.

![Dashboard: Ramesh's money runs out in April; Debt-Trap Meter 90 → 49 after fixes](docs/screenshots/dashboard.png)

---

## Contents

1. [Live links: where every dashboard is](#1-live-links-where-every-dashboard-is)
2. [Who uses what](#2-who-uses-what)
3. [Screenshots](#3-screenshots)
4. [Architecture](#4-architecture)
5. [How the prediction works](#5-how-the-prediction-works)
6. [The yield model: data, training and metrics](#6-the-yield-model-data-training-and-metrics)
7. [The AI phone call](#7-the-ai-phone-call)
8. [Automation with n8n](#8-automation-with-n8n)
9. [Tech stack](#9-tech-stack)
10. [Run it on your own computer](#10-run-it-on-your-own-computer)
11. [How to use it](#11-how-to-use-it)
12. [Configuration (`.env`)](#12-configuration-env)
13. [Deploy and CI/CD](#13-deploy-and-cicd)
14. [Repo map](#14-repo-map)
15. [API reference](#15-api-reference)
16. [Privacy, security and honest limits](#16-privacy-security-and-honest-limits)
17. [Documentation](#17-documentation)
18. [Team Khaos](#18-team-khaos)

---

## 1. Live links: where every dashboard is

| What | Link | Who it's for |
|---|---|---|
| **Dashboard** | https://khaosplus.xyz/dashboard | FPO staff, judges: one farmer's meter, year ahead, fixes, crop health, what he hears |
| **Register a farmer** | https://khaosplus.xyz/onboard | Field agents: farmer, field traced on the satellite map, soil card, crop plan, loans, consent |
| **FPO register** | https://khaosplus.xyz/fpo | FPO: every farmer and field on one map, coloured by risk, plus a live activity feed |
| **Farmer's market** (Telegram Mini App) | https://market.khaosplus.xyz/app (in a browser: https://khaosplus.xyz/app?fid=F001) | Farmers: buy together, tasks, updates |
| **Field map** (Telegram Mini App) | https://khaosplus.xyz/app/field | Farmers: tap the corners of the field |
| **Yield model metrics** | https://khaosplus.xyz/model | Judges: how the district yield model was tested (JSON) |
| **API docs** (Swagger) | https://khaosplus.xyz/docs | Developers |
| **Health check** | https://khaosplus.xyz/health | Shows which services are connected |
| **Telegram bot** | [@belesaala_bot](https://t.me/belesaala_bot) | Farmers |
| **Backup address** (same server) | https://16-178-148-109.sslip.io | The Telegram webhook, n8n and the ElevenLabs tools call this one |
| **Pitch film** (94 s) | [Google Drive](https://drive.google.com/file/d/1JYllHDpo6Ht8Z0YDQdbKrIyVD-sARLZ_/view?usp=sharing) | Everyone: Ramesh's story in 94 seconds |
| **Repo** | https://github.com/Rishi-ka-code/Bele-Saala (branch `main`) | |

The three demo farmers are illustrative: **Ramesh** (F001, Kannada, trap risk), **Lakshmi** (F002, Hindi, watch) and **Suresh** (F003, English, safe). Pick them from the dashboard's farmer menu. Farmers who register themselves are assessed on today's date, and demo farmers stay on 20 Sep 2025.

## 2. Who uses what

| User | Uses | Does |
|---|---|---|
| **Farmer** (1 to 5 acres, often with informal loans) | Telegram bot, the market Mini App inside Telegram, or a normal phone call. **No app to install.** | Gets his report and reminders, asks questions by text or voice note, adds his crop plan and loans (or a photo of the loan card), shares his field, joins group purchases, ticks off tasks. A farmer without a smartphone just answers the call. |
| **Field agent / FPO / Raitha Samparka Kendra staff** | `/onboard`, `/fpo`, `/dashboard` | Registers farmers, watches every field and meter, sends an alert or places a call, sees group buys. |
| **Wholesaler** | A private delivery-sheet link (`/deliver/<token>`), sent when a group fills | Delivers, collects cash or UPI from each farmer, and marks each one **Paid** or **Not taken**. |
| **Admin (our team)** | Dashboard demo buttons, n8n, AWS, GitHub | Resets the demo, edits the schedules, deploys. |

**The three doors.** A farmer can reach BELE-SAALA through (1) the **Telegram chat**, (2) the **Telegram Mini App**, or (3) the **AI phone call**. Every feature works on every door, and everything lands in the same memory. If he doesn't open a Telegram alert within 2 hours, it becomes an AI call.

## 3. Screenshots

### Web (FPO and field agent)

| FPO register (`/fpo`) | Register a farmer (`/onboard`) |
|---|---|
| ![FPO register: every farmer with meter, loans and channel; fields on a satellite map; live activity](docs/screenshots/fpo.png) | ![Registration form with the field traced on the satellite map, soil card, crop plan and loans](docs/screenshots/onboard.png) |

### Telegram Mini Apps (farmer)

| Farmer's market (`/app`) | Mark my field (`/app/field`) |
|---|---|
| <img src="docs/screenshots/market.png" width="320" alt="Market Mini App in Kannada: tarpaulin group, 6 of 10 joined, ₹2,159 → ₹1,605, pay at delivery"> | <img src="docs/screenshots/field.png" width="320" alt="Field Mini App: satellite map, tap each corner of the field"> |

### Telegram bot

Try it yourself: [@belesaala_bot](https://t.me/belesaala_bot). The commands are in [§11](#11-how-to-use-it).

| Self sign-up (`/start`) | Report (`/report`) | Crop plan check (`/plan`) |
|---|---|---|
| <img src="docs/screenshots/telegram-signup.jpg" width="250" alt="Sign-up: share phone, choose language, village, acres, household spending"> | <img src="docs/screenshots/telegram-report.jpg" width="250" alt="Suresh's report: income range per crop, money lasts the year, soil-test fertiliser savings, inputs to buy together"> | <img src="docs/screenshots/telegram-plan.jpg" width="250" alt="Plan check: the bot asks crop and acres step by step"> |

**Buy together inside Telegram** (the market Mini App, opened from the bot's 🛒 **Open market** button):

| Choose how much | Joined: pay only at delivery | Harvester hire, tasks and updates |
|---|---|---|
| <img src="docs/screenshots/telegram-market-join.jpg" width="250" alt="Tarpaulin group: ₹2,159 → ₹1,605, 4 pieces, save ₹2,216, pay ₹6,420 when it comes"> | <img src="docs/screenshots/telegram-market-joined.jpg" width="250" alt="Joined the tarpaulin group: nothing to pay now, pay the wholesaler on delivery"> | <img src="docs/screenshots/telegram-market-harvester.jpg" width="250" alt="Combine harvester hire per acre, My tasks, My updates showing the join"> |

### n8n schedules

See [§8](#8-automation-with-n8n).

## 4. Architecture

```
                 ┌──────────────── SOURCES ────────────────┐
 Sentinel-2 ───► │ satellite.py  NDVI of the plot (Earth Engine)
 Agmarknet  ───► │ mandi.py      mandi price range (data.gov.in)
 Open-Meteo ───► │ weather.py    rain (rainfed penalty, spray reminders)
 DES + NASA ───► │ yield_model.json  district yield prior (trained offline)
                 └──────────────────┬──────────────────────┘
                                    ▼
   ┌─────────── ENGINES (pure Python, deterministic) ───────────┐
   │ forecast.py   district prior × crop health → income P10/50/90│
   │ plan_coach.py soil-card fertiliser dose, seed rate, selling │
   │ cashflow.py   12-month cash sim × 3 scenarios → Debt-Trap   │
   │               Meter → fixes → re-simulation                 │
   └──────────────────┬─────────────────────────────────────────┘
                      ▼  facts (JSON)
   ┌──── MESSAGES ────────────────┐   ┌──── AI (explains only) ──────┐
   │ compose.py  kn/hi/en templates│   │ llm.py  Claude Haiku 5.5     │
   └──────────────┬───────────────┘   │ (or IBM Granite) + fact-check │
                  ▼                   └──────────────┬────────────────┘
   ┌──── CHANNELS (three doors) ─────────────────────┴───────────────┐
   │ Telegram bot  ·  Telegram Mini App (market)  ·  ElevenLabs voice │
   │ agent on Twilio (two-way, per-call language)  ·  Scribe STT      │
   │ loan-card OCR (RapidOCR)  ·  sign-up / plan / loan chat flows    │
   └──────────────────┬───────────────────────────────────────────────┘
                      ▼
   ┌──── SANGHA (community layer, same on every door) ────────────────┐
   │ pools.py  buy together: district + month, minimum order, order   │
   │           straight to the wholesaler, pay at delivery            │
   │ tasks.py  to-do list (reminders sent once)  ·  db.py memory log  │
   │ wholesaler delivery sheet  ·  FPO view /pools                    │
   └──────────────────────────────────────────────────────────────────┘
   ┌──── ONBOARDING + FPO ────────────────────────────────────────────┐
   │ /onboard  field agent registers a farmer with his field traced   │
   │ Telegram  self sign-up → GPS location button or map Mini App     │
   │ /fpo      every farmer + field on one map, meters, live feed     │
   └──────────────────────────────────────────────────────────────────┘
        ▲ schedules: n8n → daily 07:00 IST + every 15 min (§8)
```

Everything runs in **one FastAPI server** (`belesaala/api.py`) on AWS EC2, behind Caddy for HTTPS. Caddy serves `khaosplus.xyz` and the sslip.io backup address. It also serves `market.khaosplus.xyz`, which answers only the Mini App (`/app`) and the delivery sheet (`/deliver/…`).

**Every key is optional.** When a key is missing, that part falls back and the rest keeps working: no satellite key means a synthetic crop-health curve, no price key means MSP price ranges, and no channel keys means messages are printed. That is why it runs offline with no accounts.

## 5. How the prediction works

1. **Expected yield.** For registered farmers, the starting point is our **district yield model** (`engines/yield_model.py`). It was trained on DES district crop statistics for Karnataka plus NASA POWER weather, and tested **forward in time**: trained on 1998–2009, then used to predict 2021–23. Error (MAPE, all crops): the **district 3-year average scores 19.1%**, gradient boosting 23.0%, and long-run mean + trend 27.9%. The simple model won, so the simple model ships. Full details in [§6](#6-the-yield-model-data-training-and-metrics); live metrics: [`/model`](https://khaosplus.xyz/model).
2. **Crop health.** The yield is scaled by the plot's Sentinel-2 **NDVI** compared with a healthy curve for that crop and week, with a rain penalty for rainfed crops.
3. **Income range.** A Monte-Carlo run over yield and mandi price (Agmarknet) gives **P10 / P50 / P90** income.
4. **Cash flow.** `cashflow.py` simulates 12 months for a bad, likely and good year: harvest income, household spending, other income and every EMI and lump-sum loan payment.
5. **Debt-Trap Meter (0 to 100)** combines how deep and how long the shortfall is, the share of costly loans, and the month the money runs out. The bands are **Safe**, **Watch** and **Trap risk**.
6. **Fixes.** The engine tries each fix (swap a costly loan into the 0% PACS crop loan, a soil-test fertiliser dose, a better selling month, schemes, buying together) and **re-runs the same simulation**. Ramesh goes from **90 → 49**.
7. **Explain.** Templates (kn/hi/en) and the LLM turn the facts into words, and the fact-check rejects any number that isn't in the facts.

Full step-by-step with formulas: [`docs/PROJECT_GUIDE.md` §5](docs/PROJECT_GUIDE.md).

## 6. The yield model: data, training and metrics

Before BELE-SAALA can forecast a farmer's income, it needs to know how much his field is likely to produce. The **district yield model** gives every registered farmer a yield range (low P10 / likely P50 / high P90, in quintals per acre) for **paddy, ragi, maize or sugarcane** in his **district and season** (Kharif, Rabi, Summer, Whole Year). His own satellite crop health and rain then move that range up or down ([§5](#5-how-the-prediction-works)). The full write-up is in [`docs/ML_MODEL.md`](docs/ML_MODEL.md) ([PDF](docs/pdf/ML_MODEL.pdf)).

### Datasets

| Source | Years | What it gives | Used for |
|---|---|---|---|
| **DES district-wise crop statistics** (Directorate of Economics and Statistics, Ministry of Agriculture) | 1998-99 to 2009-10 | Area and production per district, crop and season | Training |
| **DES district report, Karnataka** | 2021-22, 2022-23 | The same, for recent years | **The test** (then added to training for the final model) |
| **DES state-wise estimates** | 2021-22 to 2025-26 | State totals | Cross-check of the district numbers |
| **NASA POWER** daily weather | 1998 to 2023 | Daily rainfall and maximum temperature at each district's centre | Weather features |

**Cleaning.**
- Yield is production ÷ area.
- Removed: "Total" rows, district-seasons under 100 ha (their yields jump around), and 6 impossible values.
- Old district names are mapped to new ones (Mysore → Mysuru, Gulbarga → Kalaburagi…).
- Newer districts borrow their parent district's history (Yadgir ← Kalaburagi, Vijayanagara ← Ballari, Chikkaballapur ← Kolar, Ramanagara ← Bengaluru Rural).
- **2,833 raw rows → 2,324 clean records** across Karnataka's 31 districts: rice 797, maize 801, ragi 483, sugarcane 243.

**Features.**
- **History:** last year's yield, the 3-year average, the long-run average, the trend, years since the last record, number of years of history.
- **Crop and time:** crop, season, year.
- **Weather:** June–September rain (normal and this year's anomaly), dry spells (10+ days under 2.5 mm in the monsoon), October–January and February–May rain anomalies, maximum-temperature anomaly.

### Algorithms compared

| Method | What it is |
|---|---|
| **B1: 3-year district average** | Average yield of that district, crop and season over its last 3 available years |
| B2: long-run average + trend | The district's long-term average plus a linear yearly trend |
| **HGB: gradient boosting** | scikit-learn `HistGradientBoostingRegressor`: 150 trees, depth 3, learning rate 0.05, at least 40 records per leaf, L2 regularisation 5. It predicts log(yield ÷ 3-year average) from all the features. |
| B1 + rain adjustment | The 3-year average, moved by the trees only when the season's weather is unusual |

### How it was trained and tested

1. **Tuning, with rolling-origin validation.** Train on every year before *t*, predict *t*, for each *t* from 2003 to 2009. Two tree settings (depth 3 and depth 4) were compared, and depth 3 won.
2. **The real test.** Train on **1998–2009 only**, then predict **2021-22 and 2022-23**: 289 district × crop × season records, 12 years after the training data.
3. **Never a random split.** A random split leaks the future into training and makes a model look better than it is. We only predict forward in time, as in real use.
4. **Pick the winner** on that test (lowest all-crop error), then **refit on all years** so predictions from 2023 onward use the newest data.
5. **Export** to `belesaala/data/yield_model.json`: the method, the district averages, the trees and every score.
6. **Check the server matches training.** The server's pure-Python engine reproduces scikit-learn exactly: **zero difference on 300 rows**, plus end-to-end checks for Mysuru.

**Re-run it yourself.** All the training code and data are in [`ml/`](ml/). The run takes about 11 seconds and gives back the same model; [`ml/training_log.txt`](ml/training_log.txt) is the output of a full run.

```bash
cd ml
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # scikit-learn, pandas, numpy
.venv/bin/python train.py      # clean → validate → test → refit → export ../belesaala/data/yield_model.json
.venv/bin/python show.py       # print the metric tables
```

### Results

**The real test: trained on 1998–2009, predicting 2021–23.** The numbers are MAPE, so lower is better.

| Crop | Records | **3-year average (shipped)** | Gradient boosting | Average + rain | Long-run + trend |
|---|---|---|---|---|---|
| Rice (paddy) | 78 | **16.1%** | 16.8% | 15.9% | 18.3% |
| Ragi | 57 | **24.3%** | 27.1% | 27.9% | 48.5% |
| Maize | 106 | **18.6%** | 25.6% | 19.1% | 23.4% |
| Sugarcane | 48 | **18.9%** | 22.4% | 20.3% | 29.1% |
| **All crops** | **289** | **19.1%** | 23.0% | 20.2% | 27.9% |

- **By year.** The error is 24.7% in 2021-22, which is 12 years past the training data. In 2022-23 it is **14.0%**, because by then 2021-22 is known, as in real use.
- **Old data vs new years.** On the old data (rolling 2003–2009), gradient boosting was slightly ahead: 23.1% against 24.2%. It learned the drought-heavy 1998–2010 years and over-corrected on 2021–23. **We ship the method that works on new years, not the one that looks best on old ones.** The trees stay in the JSON, and one field (`mode`) switches the engine to them.
- **The range is honest.** The P10–P90 band should contain the real yield 80% of the time. On the test it did for **86% of rice, 82% of ragi, 80% of maize and 73% of sugarcane** records.
- **Weather adds little at district level.** By permutation importance, the strongest weather features (Oct–Jan and Feb–May rain) each change the error by under half a percentage point. That is why rain and satellite crop health are applied **per field** on top.
- **State cross-check.** Area-weighted district predictions land close to the official state figures, e.g. Kharif rice 2022-23: model 3.12 t/ha vs actual 3.34.

**Compared with before.** The app used to use one fixed yield per crop for all of Karnataka. On the same test records (the 268 with earlier history):

| Crop | Old fixed yields | **Trained model** | Error cut by |
|---|---|---|---|
| Rice (paddy) | 46.3% | **15.5%** | 67% |
| Ragi | 91.4% | **24.4%** | 73% |
| Maize | 71.0% | **19.0%** | 73% |
| Sugarcane | 22.1% | **18.5%** | 16% |
| **All crops** | **60.1%** | **19.0%** | **68%, about 3× more accurate** |

**Example: Mysuru, quintals per acre (P10 / P50 / P90).**

| Crop and season | Yield (P10 / P50 / P90) |
|---|---|
| Paddy, Kharif | 14.2 / **18.9** / 27.3 |
| Ragi, Kharif | 4.2 / **6.5** / 10.4 |
| Maize, Kharif | 9.9 / **13.9** / 19.4 |
| Sugarcane, whole year | 358.7 / **473.5** / 585.1 |

**Where it runs.** `belesaala/engines/yield_model.py` reads the JSON in pure Python, so the server needs no ML libraries. `forecast.py` uses it for every registered farmer. The demo farmers keep fixed numbers so the demo story never changes.

**Limits.**
- It predicts the **district average**, not one plot.
- The plot-level step (satellite health and rain) isn't validated on real harvests yet.
- There is no district data for 2010–2020.
- NASA POWER weather is on a ~50 km grid.

**Next step:** use farmer-reported harvests and the government's crop-cutting experiments to fit the plot-level step.

## 7. The AI phone call

A farmer without a smartphone, or one who doesn't open Telegram, still gets his update, as a **two-way conversation** in his language. The call uses an **ElevenLabs conversational agent** on a **Twilio** number. ElevenLabs carries the audio both ways (speech recognition → LLM → voice) and handles turn-taking and interruptions.

**What a call sounds like**
1. **Greeting first:** *"ನಮಸ್ಕಾರ ರಮೇಶ್, ನಾನು ಬೆಳೆ-ಸಾಲದಿಂದ ಮಾತಾಡ್ತಿದ್ದೀನಿ… ಈಗ ಎರಡು ನಿಮಿಷ ಮಾತಾಡಬಹುದಾ?"* ("Namaskara Ramesh, this is BELE-SAALA… is this a good time to talk for two minutes?"). Then the agent waits.
2. If it's a bad time, it asks when to call back and ends the call.
3. Otherwise it gives the update **one point at a time** and checks he understood before the next point. It answers whatever he asks.
4. If he interrupts, it stops and responds. It never restarts from the beginning.
5. It uses **only the numbers in his facts**. If he asks something they don't cover, it says it will check.
6. When he has no more questions, it says goodbye and **hangs up by itself** (`end_call`).
7. If he sounds hopeless, it gently gives the **Tele-MANAS helpline 14416**.

**How a call starts.** Every call starts from the server:
- the **Place AI call** button on the dashboard (`POST /farmers/{id}/call`);
- an **unread Telegram alert**, escalated after 2 hours by n8n;
- the **daily report** to an at-risk farmer who has no Telegram but agreed to calls.

**What each call carries.** The server sends:
- `opening`: the greeting in his language;
- `script`: the update, numbered;
- `facts`: the only numbers the agent may say;
- his `language`, `farmer_id` and `farmer_name`.

The language is set **per call**, so the agent *listens* in Kannada, Hindi or English, not only speaks it.

**Configuration lives in code.** The prompt and first message live in `belesaala/channels/voice.py`.
- `python scripts/voice_agent.py check` shows what's wrong with the live agent and transcribes the last calls.
- `python scripts/voice_agent.py fix` backs up the agent's config and applies ours: greeting first, per-call language, patient turn-taking, interruptions and `end_call`.

Setup: [`docs/elevenlabs-agent.md`](docs/elevenlabs-agent.md).

## 8. Automation with n8n

Two n8n workflows are **live**. They are BELE-SAALA's clock: farmers get help **every morning without anyone pressing a button**, and nobody falls through the cracks just because he didn't open Telegram.

| Daily alerts and reminders | Unread alert → AI call |
|---|---|
| ![n8n: Schedule Trigger → Push report to farmers at risk → EMI / sowing / rain reminders](docs/screenshots/n8n-daily-alerts.png) | ![n8n: Schedule Trigger → Escalate unread alerts](docs/screenshots/n8n-unread-to-call.png) |

| Workflow | When | Calls | What it does |
|---|---|---|---|
| [`n8n/daily_alerts.json`](n8n/daily_alerts.json) | Every day, **07:00 IST** | `POST /alerts/daily` → `POST /reminders/run` | Sends the report to every farmer whose meter isn't "Safe" (on Telegram, or as an AI call if he has no Telegram). Then sends EMI-due, sowing (with a soil-test shopping list) and spray-before-rain reminders, each sent once and saved as a task. |
| [`n8n/unread_to_call.json`](n8n/unread_to_call.json) | Every **15 min** | `POST /alerts/escalate` | Turns a Telegram alert left unopened for **2 hours** into an **ElevenLabs AI phone call** in his language. One call per farmer, and only with his call consent. |

**Why it matters.** The whole idea depends on reaching the farmer **before** his money runs out, and most at-risk farmers won't open an app to check. n8n makes it proactive: the 7 AM run finds who is at risk today, and the 15-minute check makes sure a warning nobody read becomes a phone call that nobody can miss.

**Why n8n and not a cron job?** The server decides who gets what, and n8n is the visible, editable clock with an execution log. An FPO can see every run, pause it, change the time or add a step without a programmer. Each request carries an `X-Cron-Key` header, so nobody else can trigger mass messages or calls.

Import: n8n → **Workflows → Import from file** → replace `PASTE-CRON_KEY-FROM-.env` with your `CRON_KEY` → Activate. Details: [`n8n/README.md`](n8n/README.md). (`events_to_fpo.json` is optional and not used, because the `/fpo` page is the FPO's live feed.)

## 9. Tech stack

| Layer | Technology |
|---|---|
| Language and API | Python 3.11, FastAPI, Uvicorn |
| Engines | Pure Python (dataclasses, Monte Carlo). The yield model is trained offline with scikit-learn and read from JSON, so the server needs no ML libraries. |
| Web pages | One HTML file per page, plain JavaScript, Leaflet with Esri World Imagery tiles, Telegram Web App SDK in the Mini Apps |
| Satellite | Google Earth Engine, Sentinel-2 SR NDVI (Sentinel-1 radar function ready) |
| Prices / weather / yields | data.gov.in Agmarknet · Open-Meteo · DES district statistics + NASA POWER (training) |
| Yield model training | scikit-learn `HistogramGradientBoostingRegressor`, pandas; rolling-origin validation + a forward-in-time test ([§6](#6-the-yield-model-data-training-and-metrics)) |
| AI | Claude Haiku 5.5 (Anthropic SDK), switchable to IBM watsonx Granite 3 8B; number fact-check in kn/hi/en |
| Voice | ElevenLabs conversational agent on a Twilio number (two-way, greeting first, language set per call, hangs up by itself) · ElevenLabs Scribe for voice notes |
| OCR | RapidOCR (ONNX, CPU) for loan-card photos |
| Messaging | Telegram Bot API (webhook) + Telegram Mini Apps |
| Schedules | n8n (07:00 IST daily, every 15 min) |
| Storage | JSON files (`farmers.json`, `state.json`) + SQLite (`belesaala.db`: memory, tasks, pools) |
| Hosting | AWS EC2 t3.small (Mumbai), Docker Compose, Caddy (automatic HTTPS) |
| CI/CD | GitHub Actions: tests on every push/PR → on `main`, rsync to EC2 → rebuild → health check |
| Tests | pytest, **74 tests**. External services are blanked out, so tests never call real APIs. |

## 10. Run it on your own computer

You don't need any accounts or keys. With no keys, BELE-SAALA uses demo data and prints messages instead of sending them.

**Needs:** Python 3.11+ and git.

```bash
git clone https://github.com/Rishi-ka-code/Bele-Saala.git
cd Bele-Saala
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt        # Windows: .venv\Scripts\pip install -r requirements.txt

.venv/bin/uvicorn belesaala.api:app --reload      # start the server
```

Then open:

| Page | Local link |
|---|---|
| Dashboard | http://localhost:8000/dashboard |
| Register a farmer | http://localhost:8000/onboard |
| FPO register | http://localhost:8000/fpo |
| Farmer's market (as Ramesh) | http://localhost:8000/app?fid=F001 |
| API docs | http://localhost:8000/docs |

Other things you can run:

```bash
.venv/bin/python -m pytest -q                  # 74 tests
.venv/bin/python scripts/demo.py kn            # the whole pipeline in the terminal (kn / hi / en; --weather for live rain)
.venv/bin/python scripts/telegram_poll.py       # talk to your own bot from a laptop, no public URL needed (needs TELEGRAM_BOT_TOKEN)
.venv/bin/python scripts/check_services.py     # check which keys work
```

**Add real services one at a time.** Copy `.env.example` to `.env` and fill in only what you have (see [§12](#12-configuration-env)). The status pills at the bottom of the dashboard sidebar (Telegram, AI call, Satellite, AI answers) show "demo" until that service is connected. For real satellite data, also run `pip install earthengine-api` and put the service-account key in `secrets/gee-key.json`.

**With Docker** (same as the server):

```bash
cp .env.example .env
docker compose up --build     # API + Caddy; set DOMAIN in .env for HTTPS
```

**Reset the demo** (puts Ramesh back to the start): `curl -X POST "http://localhost:8000/demo/reset?fid=F001"`

## 11. How to use it

### As a farmer, on Telegram ([@belesaala_bot](https://t.me/belesaala_bot))

| Send | What happens |
|---|---|
| `/start` → **Share phone number** | Links your chat. A new number starts sign-up: language → village → acres → spending → income → cash → **your field** (📍 GPS or 🗺️ map) → crop plan |
| `/report` | Your forecast, the month money runs short, and the fixes, in your language |
| `/plan` | Step-by-step crop plan → fertiliser and seed advice with the rupee saving |
| `/loan`, or a **photo of a loan card** | Adds a loan (the photo is read by OCR, then you confirm it) |
| `/field` | Mark your field again (GPS pin or tap the corners on the map) |
| `/market` | Group purchases for your crops: ➕ **Join**, or 🛒 **Open market** |
| `/tasks`, `/done 2` | Your to-do list |
| `/lang kn` · `/lang hi` · `/lang en` | Change language |
| "I want a sprayer" / "ಟಾರ್ಪಾಲಿನ್ ಬೇಕು" / "बीज चाहिए" | The matching group buy; reply **YES** to join |
| "EMI paid" / "ಕಂತು ಕಟ್ಟಿದೆ" | Closes the matching task |
| A **voice note** or any question | Turned into text (Scribe), then answered by the AI from your own facts |

### As a field agent or FPO

1. Open **`/onboard`**, fill in the farmer, tap **Use my GPS** or find the field on the satellite map, then tap its corners. Add the soil card, crop plan and loans, tick consent, and register. You get his meter straight away, plus a `t.me` link for his Telegram.
2. Open **`/fpo`** to see every farmer, sorted by risk, with their fields on one map and a live activity feed. **Open** takes you to that farmer's dashboard.
3. On the **dashboard**: pick a farmer and see *The year ahead*, *What changes* (each fix with its rupee value), *What he hears* (in kn/hi/en), crop health, loans and the plot. The buttons send an alert, place an AI call, or demo **unread alert → auto-call**.

### As a wholesaler

When a group fills, the order arrives with a private link, `/deliver/<token>`. Deliver, collect cash or UPI, and mark each farmer **Paid cash**, **Paid UPI** or **Not taken**. **BELE-SAALA never handles money.**

## 12. Configuration (`.env`)

Copy `.env.example` to `.env`. **Every key is optional.** Never commit `.env` or `secrets/`.

| Key | Powers | Without it |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Telegram bot, read receipts, sign-up, photos, voice notes | Messages are printed |
| `ELEVENLABS_API_KEY`, `ELEVENLABS_AGENT_ID`, `ELEVENLABS_PHONE_NUMBER_ID` | AI phone calls + Scribe speech-to-text | No calls |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | Claude answers free questions | Help text |
| `LLM_PROVIDER`, `WATSONX_*` | Switch to IBM Granite | `auto` = Claude if its key is set |
| `GEE_PROJECT` + `secrets/gee-key.json` | Real Sentinel-2 NDVI | Synthetic crop-health curve |
| `DATA_GOV_API_KEY` | Live Agmarknet mandi prices | MSP/FRP ranges |
| `CRON_KEY` | Secret that n8n sends as `X-Cron-Key` | Schedule endpoints open (local only) |
| `ADMIN_KEY` | Locks routes that send, call or change data (`X-Admin-Key`) | Those routes are open |
| `TELEGRAM_WEBHOOK_SECRET` | Refuses fake webhook posts | Anyone can post updates |
| `SUPPLIER_CHAT_ID`, `COORDINATOR_CHAT_ID` | Wholesaler / FPO Telegram notifications | Printed in the log |
| `MARKET_URL`, `APP_BROWSER_DEMO`, `DB_FILE` | Market button URL, browser demo of the Mini App, SQLite path | Sensible defaults |
| `DEMO_PHONE`, `DEMO_PHONE_2`, `DEMO_PHONE_3` | Phones of the demo farmers | Placeholders |
| `OPEN_SIGNUP`, `ESCALATE_AFTER_MIN` | Self sign-up on Telegram (`true`), minutes before an unread alert becomes a call (`120`) | Defaults |
| `DOMAIN`, `PUBLIC_URL`, `CUSTOM_DOMAIN` | HTTPS and links on the server | Server only |

Full table with code locations: [`docs/PROJECT_GUIDE.md` §6](docs/PROJECT_GUIDE.md).

## 13. Deploy and CI/CD

- **One EC2 server** (t3.small, Mumbai) runs `docker compose`: the API container plus Caddy, which gets HTTPS certificates automatically for `khaosplus.xyz`, `market.khaosplus.xyz` and the sslip.io backup.
- **Push to `main`** → GitHub Actions runs the tests → copies the code to `/opt/belesaala` → rebuilds → checks that `/dashboard` returns 200. It takes about 5 minutes. A deploy never touches the server's `.env` or `secrets/`.
- Repo secrets: `EC2_HOST`, `EC2_SSH_KEY`. Until both are set, only the tests run.
- Step-by-step (Windows and Mac): [`deploy/README.md`](deploy/README.md). Day-to-day runbook: [`docs/OWNER_GUIDE.md`](docs/OWNER_GUIDE.md).

## 14. Repo map

| Path | What |
|---|---|
| `belesaala/api.py` | FastAPI: every route (dashboard data, farmers, alerts, n8n, voice tools, Telegram webhook, Mini Apps, delivery sheet) |
| `belesaala/engines/forecast.py` | District yield prior × NDVI health and rain → Monte-Carlo income P10/P50/P90 |
| `belesaala/engines/yield_model.py`, `data/yield_model.json` | District yield model: pure-Python engine + the trained model, district averages, trees and all test scores ([§6](#6-the-yield-model-data-training-and-metrics)) |
| `belesaala/engines/cashflow.py` | 12-month cash simulation, Debt-Trap Meter, fixes, re-simulation |
| `belesaala/engines/plan_coach.py` | Soil-Health-Card fertiliser dose, seed rate, selling time, schemes |
| `belesaala/engines/pools.py`, `tasks.py`, `reminders.py` | Group purchases, to-do list, EMI / sowing / spray-before-rain reminders |
| `belesaala/sources/` | `satellite.py` (Earth Engine), `weather.py` (Open-Meteo), `mandi.py` (Agmarknet), `loan_card.py` (OCR) |
| `belesaala/messages/` | `compose.py` kn/hi/en templates · `llm.py` Claude / Granite + number fact-check |
| `belesaala/channels/` | `telegram.py`, `voice.py` (ElevenLabs agent), `speech.py` (Scribe), `router.py` (message or call + escalation), `intake.py` (sign-up, plan and loan chats), `webapp.py` (Mini App sign-in check) |
| `belesaala/sangha.py` | Buy together, tasks and memory on every door |
| `belesaala/onboard.py` | Field-agent registration |
| `belesaala/web/` | `index.html` dashboard · `onboard.html` · `fpo.html` · `app.html` market · `field.html` field map · `deliver.html` delivery sheet |
| `belesaala/data/` | `crops.py` reference numbers · `demo.py` demo farmers · `catalog.py` market items with real prices and sources |
| `belesaala/db.py`, `registry.py`, `store.py` | SQLite (memory, tasks, pools) and JSON (farmers, alerts, chat sessions) |
| `ml/` | Yield-model training: `prep.py` (cleaning, features), `train.py` (validation, test, export), `data/` (DES + NASA POWER datasets), `results.json`, `training_log.txt` |
| `n8n/` | The two live workflows (+ an optional events workflow) |
| `scripts/` | `demo.py` (pipeline in the terminal), `telegram_poll.py` (bot without a public URL), `check_services.py` (which keys work), `voice_agent.py` (`check` / `fix` / `calls` for the live voice agent) |
| `tests/` | 74 pytest tests: engines, Telegram flows, onboarding, field, market, voice, yield model |
| `Dockerfile`, `docker-compose.yml`, `deploy/` | Container, Caddy config, EC2 first-boot script |
| `docs/` | Guides, ML model write-up, pitch deck, PDFs, screenshots |

## 15. API reference

Interactive docs: https://khaosplus.xyz/docs. The main routes:

- `GET /farmers`, `GET /farmers/{id}/view?lang=kn`: facts, messages, and cash flow before and after the fixes
- `GET /onboard`, `GET /onboard/options`, `POST /onboard`: field-agent registration · `GET /fpo`, `GET /registry`, `GET /activity`, `DELETE /farmers/{id}`: FPO register
- `POST /alerts/daily`, `POST /reminders/run`: n8n, 07:00 IST · `POST /alerts/escalate`: n8n, every 15 min
- `POST /farmers/{id}/alert` (`dry_run=true` to test) · `POST /farmers/{id}/call` · `POST /demo/unread-to-call`
- `GET /alerts`: every alert sent · `POST /alerts/{id}/ack`: mark an alert read
- `POST /plan/check?fid=F001`: Farm Plan Coach · `POST /ask?fid=F001&question=...`: AI answer grounded on the facts
- `POST /telegram/webhook` · `GET /app`, `GET /app/me`, `POST /app/pools/{pid}/join`, `/leave`, `POST /app/tasks/{tid}/done` · `GET|POST /app/field`, `GET /app/field/data`
- `POST /voice/tools/report`, `/plan`, `/market`, `/join`, `/task_done`, `/note`: ElevenLabs agent tools
- `GET /deliver/{token}`, `/sheet`, `POST /deliver/{token}/rows/{fid}`: wholesaler's delivery sheet · `GET /pools`: FPO view
- `POST /farmers`, `/farmers/{id}/plans`, `/farmers/{id}/loans` · `GET /model`: yield-model metrics · `GET /health`
- `POST /demo/reset?fid=F001`: put a demo farmer back to the start (no `fid` resets everything)

## 16. Privacy, security and honest limits

- Only the farmer's **own** phone number links his Telegram, and calls happen only with his consent. Phone numbers are masked in the FPO register and are never sent to n8n.
- Secrets live only in `.env` and `secrets/`, which are git-ignored and never copied by a deploy. n8n authenticates with `X-Cron-Key`.
- `ADMIN_KEY` and `TELEGRAM_WEBHOOK_SECRET` are **left unset during the judging** so judges can try everything. They get switched on afterwards ([`docs/OWNER_GUIDE.md`](docs/OWNER_GUIDE.md) §4).
- **Limits.** The yield model works at district level and isn't validated on real plots yet. About 10 reference numbers in `crops.py` are marked `VERIFY`. Calls use a Twilio trial (US number, verified phones only). The voice agent's server tools (`/voice/tools/*`: market, join, tasks, memory) are built and tested but not yet connected on the live agent, so a call talks from the facts it is given. Incoming calls are handled in code (the caller is found by phone number) but not yet tested on the trial number. Sentinel-1 radar is written but not yet used. JSON + SQLite storage is fine for a pilot, not for thousands of farmers. Market prices are real listings, not negotiated quotes.
- **Next.** Radar for monsoon weeks, farmer-reported harvests to fit a plot-level yield model, the voice agent's tools connected, an Indian calling number, and an FPO pilot with agreed wholesaler quotes.

## 17. Documentation

| Doc | For | Contents |
|---|---|---|
| [`docs/PROJECT_GUIDE.md`](docs/PROJECT_GUIDE.md) · [PDF](docs/pdf/PROJECT_GUIDE.pdf) | Judges, new teammates | Everything: users, architecture, algorithm, keys, bot, n8n, stack, deploy, limits |
| [`docs/OWNER_GUIDE.md`](docs/OWNER_GUIDE.md) · [PDF](docs/pdf/OWNER_GUIDE.pdf) | Owner, developers | Consoles, `.env`, runbook, costs, security checklist, troubleshooting |
| [`docs/ML_MODEL.md`](docs/ML_MODEL.md) · [PDF](docs/pdf/ML_MODEL.pdf) | Judges, data scientists | The yield model: datasets, cleaning, features, algorithms, training, metrics, limits |
| [`docs/FARMER_ONBOARDING.md`](docs/FARMER_ONBOARDING.md) · [PDF](docs/pdf/FARMER_ONBOARDING.pdf) | Farmers, field agents | How to join, how the satellite sees the field, what you get, FAQ |
| [`docs/demo-script.md`](docs/demo-script.md) · [PDF](docs/pdf/demo-script.pdf) | Team | 7-minute pitch and demo run sheet |
| [`docs/judge-qa.md`](docs/judge-qa.md) · [PDF](docs/pdf/judge-qa.pdf) | Team | Hardest judge questions, honest answers |
| [`docs/BELE-SAALA-pitch.pptx`](docs/BELE-SAALA-pitch.pptx) | Judges | 12-slide pitch deck |
| [`docs/elevenlabs-agent.md`](docs/elevenlabs-agent.md) · [`n8n/README.md`](n8n/README.md) · [`deploy/README.md`](deploy/README.md) | Developers | Voice agent, schedules, AWS setup |

## 18. Team Khaos

BELE-SAALA was built together by Team Khaos for HACKKSHETRA 3.0 (VVCE Mysuru):

- **Chaithanya R**
- **Rishi Shetty**
- **Rohan N Karadigudd**
- **Subhash Kashyap K H**
