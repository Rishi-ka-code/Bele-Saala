# BELE-SAALA (ಬೆಳೆ-ಸಾಲ) — Team Khaos

AI farm-and-money advisor: satellite crop health → harvest-income range → matched against
every loan → Debt-Trap Meter + Farm Plan Coach → message on Telegram/WhatsApp, or an AI phone call.
**Code calculates, AI explains**: every number comes from the engines; the LLM only phrases and
answers questions, and a fact-check rejects any reply with a number not in the facts.

## Run it (no accounts needed)
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn belesaala.api:app --reload   # dashboard: http://localhost:8000/dashboard · API docs: /docs
.venv/bin/python scripts/demo.py kn            # terminal version; en / hi; --weather for live rain
.venv/bin/python scripts/telegram_poll.py       # talk to the bot from a laptop (no public URL needed)
.venv/bin/python -m pytest -q                  # 24 tests incl. full Telegram chat flows
```
Fill `.env` (copy `.env.example`) as accounts arrive; the dashboard's status pills turn cyan when a service is connected.
**Complete guide (users, algorithm, keys): `docs/PROJECT_GUIDE.md`** · 8½-min pitch script: `docs/demo-script.md` · Team plan: `docs/TEAM_PLAN.md` · Voice agent setup: `docs/elevenlabs-agent.md` · AWS: `deploy/README.md`
Missing keys never break the demo: satellite → synthetic NDVI curve, prices → MSP, channels → printed.

## Layout
| Path | What |
|---|---|
| `belesaala/engines/forecast.py` | NDVI health index → yield multiplier → Monte-Carlo income P10/P50/P90 |
| `belesaala/engines/cashflow.py` | 12-month cash simulation (bad/likely/good), Debt-Trap Meter, fixes, re-simulation |
| `belesaala/engines/plan_coach.py` | Soil-Health-Card fertiliser dose, seed rate, selling time, schemes |
| `belesaala/sources/` | `satellite.py` (Earth Engine S2 NDVI + S1 radar), `weather.py` (Open-Meteo), `mandi.py` (Agmarknet) |
| `belesaala/messages/` | `compose.py` kn/hi/en templates, `llm.py` IBM Granite (watsonx) + number fact-check |
| `belesaala/channels/` | `telegram.py`, `voice.py` (ElevenLabs agent on Twilio), `router.py` (two doors + escalation) |
| `belesaala/api.py` | FastAPI: dashboard data, farmers, alerts, reminders, escalation, voice-agent tools, Telegram webhook |
| `belesaala/web/index.html` | Dashboard (map, Debt-Trap Meter, cash flow, crop health, what he hears, live demo buttons) |
| `belesaala/channels/intake.py` | Step-by-step plan / loan questions in kn·hi·en (Telegram; same checklist for the voice agent) |
| `belesaala/channels/speech.py` | Voice note → text (ElevenLabs Scribe) |
| `belesaala/sources/loan_card.py` | Loan-card photo → OCR (RapidOCR) → draft loan the farmer confirms |
| `belesaala/engines/reminders.py` | EMI, sowing shopping list, spray-before-rain |
| `belesaala/registry.py`, `store.py` | Farmers, alerts, chat sessions (JSON files in `var/`) |
| `n8n/*.json` | Import into n8n cloud: daily alerts + reminders, unread → call every 15 min (they send `X-Cron-Key`). **Status: not switched on yet; endpoints are live.** |
| `Dockerfile`, `docker-compose.yml`, `deploy/` | One EC2 server: API + Caddy HTTPS (n8n runs in n8n cloud) |
| `belesaala/data/` | `crops.py` reference numbers (**check every `VERIFY`**), `demo.py` demo farmer |

## API (used by n8n, Telegram, ElevenLabs, dashboard)
- `GET  /farmers/{id}/report?lang=kn` — facts, messages, cash-flow before/after fixes
- `POST /farmers/{id}/alert` — push report via the farmer's channel (`dry_run=true` to test)
- `POST /alerts/escalate` — n8n cron every 15 min: unacknowledged chat alerts → AI call
- `POST /plan/check?fid=F001` — body: a `CropPlan` → Farm Plan Coach advice
- `POST /ask?fid=F001&question=...` — Granite answer grounded on engine facts
- `POST /telegram/webhook` — set with `telegram.set_webhook("https://<host>/telegram/webhook")`
- `POST /alerts/daily`, `POST /reminders/run` — n8n, every morning
- `POST /farmers/{id}/call` — AI call now · `POST /demo/unread-to-call` — live demo of the fallback
- `POST /voice/tools/report`, `POST /voice/tools/plan` — ElevenLabs agent tools
- `POST /farmers`, `/farmers/{id}/plans`, `/farmers/{id}/loans` — register a farmer and his data
- `POST /demo/reset?fid=F001` — put Ramesh back to the demo data before you present (phone links stay; no `fid` wipes everything). Needs `X-Admin-Key` when `ADMIN_KEY` is set.

## Telegram bot commands
`/start` (share phone to link) · `/report` · `/plan` (crop plan check) · `/loan` (add a loan) · `/lang kn|hi|en` ·
send a **photo** of a loan card · send a **voice note** · or just ask a question (answered by Granite on the facts).


## Before the demo
- Replace `data/demo.py` with a real team-member farm (GPS pin/boundary, crop plan, loans).
- Verify every `VERIFY` number in `data/crops.py` (UAS Bangalore package of practices, Agmarknet).
- Have a native speaker check the Kannada and Hindi lines in `messages/compose.py`.
