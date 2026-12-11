# BELE-SAALA (ಬೆಳೆ-ಸಾಲ) · Team Khaos

**An AI farm-and-money advisor for small farmers.** BELE-SAALA reads the health of a farmer's own plot from satellite images, forecasts his harvest income as a range, and runs his cash month by month against every loan he has. From that it scores a **Debt-Trap Meter** (0 to 100), finds the month his money runs out, and tests concrete fixes, such as moving a 36% moneylender loan into the 0% cooperative crop loan. It then tells him in **Kannada, Hindi or English**: on **Telegram** if he's online, or with a two-way **AI phone call** if he isn't or doesn't read the message.

Farmers of one district can also **buy together** (seed, tarpaulin, harvester hire) at the wholesale price and pay the wholesaler only at delivery. They can keep a to-do list, and BELE-SAALA **remembers** what each farmer said and did.

> **Code calculates, AI explains.** Every number comes from our deterministic engines. The AI only rephrases them, and a fact-check blocks any reply that contains a number not found in the facts.

HACKKSHETRA 3.0 (VVCE Mysuru) · AI for Precision Agriculture · Team Khaos: Subhash, Chaithanya, Rishi, Rohan

![Dashboard: Ramesh's money runs out in April; Debt-Trap Meter 90 → 49 after fixes](docs/screenshots/dashboard.png)

---

## Contents

1. [Live links: where every dashboard is](#1-live-links-where-every-dashboard-is)
2. [Who uses what](#2-who-uses-what)
3. [Screenshots](#3-screenshots)
4. [Architecture](#4-architecture)
5. [How the prediction works](#5-how-the-prediction-works)
6. [Automation with n8n](#6-automation-with-n8n)
7. [Tech stack](#7-tech-stack)
8. [Run it on your own computer](#8-run-it-on-your-own-computer)
9. [How to use it](#9-how-to-use-it)
10. [Configuration (`.env`)](#10-configuration-env)
11. [Deploy and CI/CD](#11-deploy-and-cicd)
12. [Repo map](#12-repo-map)
13. [API reference](#13-api-reference)
14. [Privacy, security and honest limits](#14-privacy-security-and-honest-limits)
15. [Documentation](#15-documentation)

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

Try it yourself: [@belesaala_bot](https://t.me/belesaala_bot). The commands are in [§9](#9-how-to-use-it).

| Self sign-up (`/start`) | Report (`/report`) | Crop plan check (`/plan`) |
|---|---|---|
| <img src="docs/screenshots/telegram-signup.jpg" width="250" alt="Sign-up: share phone, choose language, village, acres, household spending"> | <img src="docs/screenshots/telegram-report.jpg" width="250" alt="Suresh's report: income range per crop, money lasts the year, soil-test fertiliser savings, inputs to buy together"> | <img src="docs/screenshots/telegram-plan.jpg" width="250" alt="Plan check: the bot asks crop and acres step by step"> |

**Buy together inside Telegram** (the market Mini App, opened from the bot's 🛒 **Open market** button):

| Choose how much | Joined: pay only at delivery | Harvester hire, tasks and updates |
|---|---|---|
| <img src="docs/screenshots/telegram-market-join.jpg" width="250" alt="Tarpaulin group: ₹2,159 → ₹1,605, 4 pieces, save ₹2,216, pay ₹6,420 when it comes"> | <img src="docs/screenshots/telegram-market-joined.jpg" width="250" alt="Joined the tarpaulin group: nothing to pay now, pay the wholesaler on delivery"> | <img src="docs/screenshots/telegram-market-harvester.jpg" width="250" alt="Combine harvester hire per acre, My tasks, My updates showing the join"> |

### n8n schedules

See [§6](#6-automation-with-n8n).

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
        ▲ schedules: n8n → daily 07:00 IST + every 15 min (§6)
```

Everything runs in **one FastAPI server** (`belesaala/api.py`) on AWS EC2, behind Caddy for HTTPS. Caddy serves `khaosplus.xyz` and the sslip.io backup address. It also serves `market.khaosplus.xyz`, which answers only the Mini App (`/app`) and the delivery sheet (`/deliver/…`).

**Every key is optional.** When a key is missing, that part falls back and the rest keeps working: no satellite key means a synthetic crop-health curve, no price key means MSP price ranges, and no channel keys means messages are printed. That is why it runs offline with no accounts.

## 5. How the prediction works

1. **Expected yield.** For registered farmers, the starting point is our **district yield model** (`engines/yield_model.py`). It was trained on DES district crop statistics for Karnataka plus NASA POWER weather, and tested **forward in time**: trained on 1998–2009, then used to predict 2021–23. Error (MAPE, all crops): the **district 3-year average scores 19.1%**, gradient boosting 23.0%, and long-run mean + trend 27.9%. The simple model won, so the simple model ships. Metrics: [`/model`](https://khaosplus.xyz/model).
2. **Crop health.** The yield is scaled by the plot's Sentinel-2 **NDVI** compared with a healthy curve for that crop and week, with a rain penalty for rainfed crops.
3. **Income range.** A Monte-Carlo run over yield and mandi price (Agmarknet) gives **P10 / P50 / P90** income.
4. **Cash flow.** `cashflow.py` simulates 12 months for a bad, likely and good year: harvest income, household spending, other income and every EMI and lump-sum loan payment.
5. **Debt-Trap Meter (0 to 100)** combines how deep and how long the shortfall is, the share of costly loans, and the month the money runs out. The bands are **Safe**, **Watch** and **Trap risk**.
6. **Fixes.** The engine tries each fix (swap a costly loan into the 0% PACS crop loan, a soil-test fertiliser dose, a better selling month, schemes, buying together) and **re-runs the same simulation**. Ramesh goes from **90 → 49**.
7. **Explain.** Templates (kn/hi/en) and the LLM turn the facts into words, and the fact-check rejects any number that isn't in the facts.

Full step-by-step with formulas: [`docs/PROJECT_GUIDE.md` §5](docs/PROJECT_GUIDE.md).

## 6. Automation with n8n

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

## 7. Tech stack

| Layer | Technology |
|---|---|
| Language and API | Python 3.11, FastAPI, Uvicorn |
| Engines | Pure Python (dataclasses, Monte Carlo). The yield model is trained offline with scikit-learn and read from JSON, so the server needs no ML libraries. |
| Web pages | One HTML file per page, plain JavaScript, Leaflet with Esri World Imagery tiles, Telegram Web App SDK in the Mini Apps |
| Satellite | Google Earth Engine, Sentinel-2 SR NDVI (Sentinel-1 radar function ready) |
| Prices / weather / yields | data.gov.in Agmarknet · Open-Meteo · DES district statistics + NASA POWER (training) |
| AI | Claude Haiku 5.5 (Anthropic SDK), switchable to IBM watsonx Granite 3 8B; number fact-check in kn/hi/en |
| Voice | ElevenLabs Agents on a Twilio number (two-way, language set per call) · ElevenLabs Scribe for voice notes |
| OCR | RapidOCR (ONNX, CPU) for loan-card photos |
| Messaging | Telegram Bot API (webhook) + Telegram Mini Apps |
| Schedules | n8n (07:00 IST daily, every 15 min) |
| Storage | JSON files (`farmers.json`, `state.json`) + SQLite (`belesaala.db`: memory, tasks, pools) |
| Hosting | AWS EC2 t3.small (Mumbai), Docker Compose, Caddy (automatic HTTPS) |
| CI/CD | GitHub Actions: tests on every push/PR → on `main`, rsync to EC2 → rebuild → health check |
| Tests | pytest, **74 tests**. External services are blanked out, so tests never call real APIs. |

## 8. Run it on your own computer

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

**Add real services one at a time.** Copy `.env.example` to `.env` and fill in only what you have (see [§10](#10-configuration-env)). The status pills at the bottom of the dashboard sidebar (Telegram, AI call, Satellite, AI answers) show "demo" until that service is connected. For real satellite data, also run `pip install earthengine-api` and put the service-account key in `secrets/gee-key.json`.

**With Docker** (same as the server):

```bash
cp .env.example .env
docker compose up --build     # API + Caddy; set DOMAIN in .env for HTTPS
```

**Reset the demo** (puts Ramesh back to the start): `curl -X POST "http://localhost:8000/demo/reset?fid=F001"`

## 9. How to use it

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

## 10. Configuration (`.env`)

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

## 11. Deploy and CI/CD

- **One EC2 server** (t3.small, Mumbai) runs `docker compose`: the API container plus Caddy, which gets HTTPS certificates automatically for `khaosplus.xyz`, `market.khaosplus.xyz` and the sslip.io backup.
- **Push to `main`** → GitHub Actions runs the tests → copies the code to `/opt/belesaala` → rebuilds → checks that `/dashboard` returns 200. It takes about 5 minutes. A deploy never touches the server's `.env` or `secrets/`.
- Repo secrets: `EC2_HOST`, `EC2_SSH_KEY`. Until both are set, only the tests run.
- Step-by-step (Windows and Mac): [`deploy/README.md`](deploy/README.md). Day-to-day runbook: [`docs/OWNER_GUIDE.md`](docs/OWNER_GUIDE.md).

## 12. Repo map

| Path | What |
|---|---|
| `belesaala/api.py` | FastAPI: every route (dashboard data, farmers, alerts, n8n, voice tools, Telegram webhook, Mini Apps, delivery sheet) |
| `belesaala/engines/forecast.py` | District yield prior × NDVI health and rain → Monte-Carlo income P10/P50/P90 |
| `belesaala/engines/yield_model.py`, `data/yield_model.json` | District yield model (trained offline, tested forward in time) |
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
| `n8n/` | The two live workflows (+ an optional events workflow) |
| `scripts/` | `demo.py`, `telegram_poll.py`, `check_services.py`, `voice_agent.py` |
| `tests/` | 74 pytest tests: engines, Telegram flows, onboarding, field, market, voice, yield model |
| `Dockerfile`, `docker-compose.yml`, `deploy/` | Container, Caddy config, EC2 first-boot script |
| `docs/` | Guides, pitch deck, PDFs, screenshots |

## 13. API reference

Interactive docs: https://khaosplus.xyz/docs. The main routes:

- `GET /farmers/{id}/view?lang=kn`: facts, messages, and cash flow before and after the fixes
- `GET /onboard`, `POST /onboard`: field-agent registration · `GET /fpo`, `GET /registry`, `GET /activity`, `DELETE /farmers/{id}`: FPO register
- `POST /alerts/daily`, `POST /reminders/run`: n8n, 07:00 IST · `POST /alerts/escalate`: n8n, every 15 min
- `POST /farmers/{id}/alert` (`dry_run=true` to test) · `POST /farmers/{id}/call` · `POST /demo/unread-to-call`
- `POST /plan/check?fid=F001`: Farm Plan Coach · `POST /ask?fid=F001&question=...`: AI answer grounded on the facts
- `POST /telegram/webhook` · `GET /app`, `GET /app/me`, `POST /app/pools/{pid}/join`, `/leave`, `POST /app/tasks/{tid}/done` · `GET|POST /app/field`
- `POST /voice/tools/report`, `/plan`, `/market`, `/join`, `/task_done`, `/note`: ElevenLabs agent tools
- `GET /deliver/{token}`, `/sheet`, `POST /deliver/{token}/rows/{fid}`: wholesaler's delivery sheet · `GET /pools`: FPO view
- `POST /farmers`, `/farmers/{id}/plans`, `/farmers/{id}/loans` · `GET /model` · `GET /health`
- `POST /demo/reset?fid=F001`: put a demo farmer back to the start (no `fid` resets everything)

## 14. Privacy, security and honest limits

- Only the farmer's **own** phone number links his Telegram, and calls happen only with his consent. Phone numbers are masked in the FPO register and are never sent to n8n.
- Secrets live only in `.env` and `secrets/`, which are git-ignored and never copied by a deploy. n8n authenticates with `X-Cron-Key`.
- `ADMIN_KEY` and `TELEGRAM_WEBHOOK_SECRET` are **left unset during the judging** so judges can try everything. They get switched on afterwards ([`docs/OWNER_GUIDE.md`](docs/OWNER_GUIDE.md) §4).
- **Limits.** The yield model works at district level and isn't validated on real plots yet. About 10 reference numbers in `crops.py` are marked `VERIFY`. Calls use a Twilio trial (US number, verified phones only). Sentinel-1 radar is written but not yet used. JSON + SQLite storage is fine for a pilot, not for thousands of farmers. Market prices are real listings, not negotiated quotes.
- **Next.** Radar for monsoon weeks, a plot-level yield model fitted on real harvests, an Indian calling number, and an FPO pilot with agreed wholesaler quotes.

## 15. Documentation

| Doc | For | Contents |
|---|---|---|
| [`docs/PROJECT_GUIDE.md`](docs/PROJECT_GUIDE.md) · [PDF](docs/pdf/PROJECT_GUIDE.pdf) | Judges, new teammates | Everything: users, architecture, algorithm, keys, bot, n8n, stack, deploy, limits |
| [`docs/OWNER_GUIDE.md`](docs/OWNER_GUIDE.md) · [PDF](docs/pdf/OWNER_GUIDE.pdf) | Owner, developers | Consoles, `.env`, runbook, costs, security checklist, troubleshooting |
| [`docs/FARMER_ONBOARDING.md`](docs/FARMER_ONBOARDING.md) · [PDF](docs/pdf/FARMER_ONBOARDING.pdf) | Farmers, field agents | How to join, how the satellite sees the field, what you get, FAQ |
| [`docs/demo-script.md`](docs/demo-script.md) · [PDF](docs/pdf/demo-script.pdf) | Team | 7-minute pitch and demo run sheet |
| [`docs/judge-qa.md`](docs/judge-qa.md) · [PDF](docs/pdf/judge-qa.pdf) | Team | Hardest judge questions, honest answers |
| [`docs/BELE-SAALA-pitch.pptx`](docs/BELE-SAALA-pitch.pptx) | Judges | 12-slide pitch deck |
| [`docs/elevenlabs-agent.md`](docs/elevenlabs-agent.md) · [`n8n/README.md`](n8n/README.md) · [`deploy/README.md`](deploy/README.md) | Developers | Voice agent, schedules, AWS setup |
