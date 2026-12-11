# BELE-SAALA (ಬೆಳೆ-ಸಾಲ) — Team Khaos

AI farm-and-money advisor: satellite crop health → harvest-income range → matched against
every loan → Debt-Trap Meter + Farm Plan Coach → message on Telegram, a market app inside Telegram, or an AI phone call.
Farmers can also **buy together** (pay the wholesaler only at delivery), keep a to-do list, and the system remembers what they said.
**Code calculates, AI explains**: every number comes from the engines; the LLM only phrases and
answers questions, and a fact-check rejects any reply with a number not in the facts.

## Run it (no accounts needed)
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn belesaala.api:app --reload   # dashboard: http://localhost:8000/dashboard · API docs: /docs
.venv/bin/python scripts/demo.py kn            # terminal version; en / hi; --weather for live rain
.venv/bin/python scripts/telegram_poll.py       # talk to the bot from a laptop (no public URL needed)
.venv/bin/python -m pytest -q                  # 50 tests incl. full Telegram chat flows and Buy together
```
Fill `.env` (copy `.env.example`) as accounts arrive; the dashboard's status pills turn cyan when a service is connected.
**Complete guide (users, algorithm, keys): `docs/PROJECT_GUIDE.md`** · 9-min pitch script: `docs/demo-script.md` · Judge Q&A: `docs/judge-qa.md` · Owner runbook: `docs/OWNER_GUIDE.md` · Field-agent guide: `docs/FARMER_ONBOARDING.md` · Team plan: `docs/TEAM_PLAN.md` · Voice agent setup: `docs/elevenlabs-agent.md` · AWS: `deploy/README.md`
Missing keys never break the demo: satellite → synthetic NDVI curve, prices → MSP, channels → printed.

## Layout
| Path | What |
|---|---|
| `belesaala/engines/forecast.py` | NDVI health index → yield multiplier → Monte-Carlo income P10/P50/P90 |
| `belesaala/engines/cashflow.py` | 12-month cash simulation (bad/likely/good), Debt-Trap Meter, fixes, re-simulation |
| `belesaala/engines/plan_coach.py` | Soil-Health-Card fertiliser dose, seed rate, selling time, schemes |
| `belesaala/sources/` | `satellite.py` (Earth Engine S2 NDVI + S1 radar), `weather.py` (Open-Meteo), `mandi.py` (Agmarknet) |
| `belesaala/messages/` | `compose.py` kn/hi/en templates, `llm.py` Claude (default) or IBM Granite (watsonx) + number fact-check in kn/hi/en |
| `belesaala/channels/` | `telegram.py`, `voice.py` (two-way ElevenLabs agent on Twilio, per-call language), `router.py` (message or call + escalation), `webapp.py` (Mini App sign-in check) |
| `belesaala/api.py` | FastAPI: dashboard data, farmers, alerts, reminders, escalation, voice-agent tools, Telegram webhook, Mini App, delivery sheet, FPO pools |
| `belesaala/sangha.py` | Buy together, tasks and memory on every door: join, order to wholesaler, delivery, receipts, offers, facts |
| `belesaala/engines/pools.py`, `engines/tasks.py` | Group purchases (district + month, minimum order, pay at delivery); to-do list (sent once) |
| `belesaala/data/catalog.py` | Market items, demo prices (VERIFY), demo wholesalers, demo pool seed |
| `belesaala/db.py` | SQLite (`var/belesaala.db`): memory log, tasks, pools, pool members |
| `belesaala/web/app.html`, `web/deliver.html` | Telegram Mini App (farmer's market) and the wholesaler's delivery sheet |
| `belesaala/web/index.html` | Dashboard (map, Debt-Trap Meter, cash flow, crop health, what he hears, live demo buttons) |
| `belesaala/channels/intake.py` | Step-by-step plan / loan questions in kn·hi·en (Telegram; same checklist for the voice agent) |
| `belesaala/channels/speech.py` | Voice note → text (ElevenLabs Scribe) |
| `belesaala/sources/loan_card.py` | Loan-card photo → OCR (RapidOCR) → draft loan the farmer confirms |
| `belesaala/engines/reminders.py` | EMI, sowing shopping list, spray-before-rain |
| `belesaala/registry.py`, `store.py` | Farmers, alerts, chat sessions (JSON files in `var/`) |
| `scripts/check_services.py`, `scripts/voice_agent.py` | Check LLM / mandi / Earth Engine keys; check and fix the ElevenLabs agent, read call transcripts |
| `n8n/*.json` | Import into n8n cloud: daily alerts + reminders, unread → call every 15 min (they send `X-Cron-Key`). **Status: not switched on yet; endpoints are live.** |
| `Dockerfile`, `docker-compose.yml`, `deploy/` | One EC2 server: API + Caddy HTTPS (n8n runs in n8n cloud) |
| `belesaala/data/` | `crops.py` reference numbers (**check every `VERIFY`**), `demo.py` demo farmer |

## API (used by n8n, Telegram, ElevenLabs, dashboard)
- `GET  /farmers/{id}/report?lang=kn` — facts, messages, cash-flow before/after fixes
- `POST /farmers/{id}/alert` — push report via the farmer's channel (`dry_run=true` to test)
- `POST /alerts/escalate` — n8n cron every 15 min: unacknowledged chat alerts → AI call
- `POST /plan/check?fid=F001` — body: a `CropPlan` → Farm Plan Coach advice
- `POST /ask?fid=F001&question=...` — AI answer grounded on engine facts (+ memory, market suggestions)
- `POST /telegram/webhook` — set with `telegram.set_webhook("https://<host>/telegram/webhook")`
- `POST /alerts/daily`, `POST /reminders/run` — n8n, every morning
- `POST /farmers/{id}/call` — AI call now · `POST /demo/unread-to-call` — live demo of the fallback
- `POST /voice/tools/report`, `/plan`, `/market`, `/join`, `/task_done`, `/note` — ElevenLabs agent tools
- `GET /app` (Mini App), `GET /app/me`, `POST /app/pools/{pid}/join`, `/leave`, `POST /app/tasks/{tid}/done` — signed Telegram initData (or `?fid=` for demo farmers in a browser)
- `GET /deliver/{token}`, `GET /deliver/{token}/sheet`, `POST /deliver/{token}/rows/{fid}` — wholesaler's delivery sheet (the token is the key)
- `GET /pools` — FPO view of every group purchase, with the delivery-sheet link once ordered (admin key)
- `POST /farmers`, `/farmers/{id}/plans`, `/farmers/{id}/loans` — register a farmer and his data
- `POST /demo/reset?fid=F001` — put Ramesh back to the demo data before you present: clears his alerts, tasks and memory, takes him out of every pool and reopens a pool he had filled (phone links stay; no `fid` wipes everything). Needs `X-Admin-Key` when `ADMIN_KEY` is set.

## Telegram bot commands
`/start` (share phone to link) · `/report` · `/plan` (crop plan check) · `/loan` (add a loan) · `/market` · `/tasks` · `/done N` · `/lang kn|hi|en` ·
send a **photo** of a loan card · send a **voice note** · say "I want a sprayer" or "EMI paid" · or just ask a question (answered by the AI on the facts).


## Before the demo
- Replace `data/demo.py` with a real team-member farm (GPS pin/boundary, crop plan, loans).
- Verify every `VERIFY` number in `data/crops.py` (UAS Bangalore package of practices, Agmarknet).
- Have a native speaker check the Kannada and Hindi lines in `messages/compose.py`.

## Buy together (farmers' market)

Farmers of one district who need the same thing in the same month (seed, zinc, sprayer, tarpaulin, harvester hire)
pool their orders and get the wholesale price. **Nobody pays in advance and BELE-SAALA never handles money:** when a
group reaches the wholesaler's minimum order, the order goes straight to the wholesaler, who delivers and collects
from each farmer at delivery (cash or UPI), marking each one on a private delivery sheet.

- **Telegram bot:** `/market` (offers + ➕ Join buttons + 🛒 Open market Mini App), `/tasks`, or just say it:
  "ನನಗೆ ಟಾರ್ಪಾಲಿನ್ ಬೇಕು" / "बीज चाहिए" / "I want a sprayer" → what's available, how full the group is, "reply YES".
  After `/report` and plan advice the bot offers the inputs he will need ("reply YES").
- **AI call:** tools `get_market` (optional `want`), `join_group`, `task_done`, `remember` (see `docs/elevenlabs-agent.md`).
  The call facts include `market_suggestions` and `memory`.
- **Mini App:** `GET /app` (`https://market.<host>/app` too). Telegram's signed initData says who he is.
- **Wholesaler:** `GET /deliver/<token>` (link sent with the order). **FPO:** `GET /pools` (admin key).
- **Memory:** every chat, voice note, call note, task done, join and payment is logged per farmer (SQLite,
  `var/belesaala.db`) and fed back into the facts for the next chat answer or call.
- Server `.env` (optional): `SUPPLIER_CHAT_ID` (demo wholesaler's Telegram chat), `COORDINATOR_CHAT_ID` (FPO),
  `MARKET_URL` (e.g. `https://market.<host>/app` for the bot's button; default `PUBLIC_URL/app`), `APP_BROWSER_DEMO`
  (default `true`: `/app?fid=F001` opens the demo farmers' market in a plain browser), `DB_FILE` (default
  `var/belesaala.db`). Items and demo prices: `belesaala/data/catalog.py` (VERIFY with the FPO's real quotes).
- **Not pooled:** urea, DAP and MOP (fixed MRP, so no group discount; the plan coach saves on them by advising fewer bags).
- **Demo:** combine harvester hire, Mysuru, December: 28.5 of 30 acres booked by 13 farmers (paper register). Ramesh's
  1.5 acres fill it: ₹3,000 → ₹2,300 an acre, he saves ₹1,050 and pays ₹3,450 at delivery. Prices are indicative.

**Status (11 Dec 2026, live server):** `/health` shows every service live; Ramesh shows 90 → 49. **Still to do:**
`ADMIN_KEY` and `TELEGRAM_WEBHOOK_SECRET` are not set on the server yet, so the admin routes (alerts, calls, reset,
`/pools`) do not ask for a key. Rohan: add both to `/opt/belesaala/.env`, run `docker compose up -d`, then re-run
`set_webhook` (`deploy/README.md` §4), or the bot goes silent.
