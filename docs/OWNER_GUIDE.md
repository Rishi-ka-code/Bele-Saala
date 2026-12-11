# BELE-SAALA: owner and developer guide

Team Khaos · HACKKSHETRA 3.0 · December 2026

This guide covers where everything lives, what you see in each console, and what to do when something breaks.
For how the forecast works and what the farmer sees, read `docs/PROJECT_GUIDE.md`.

> **Never copy a secret into this file, a chat, a screenshot or git.** That covers API keys, tokens, `CRON_KEY`, the SSH key and phone numbers. This guide names the variables only.

**Live server:** https://khaosplus.xyz (`/dashboard`, `/onboard`, `/fpo`, `/model`, `/docs`, `/health`); market https://market.khaosplus.xyz. **Backup address**, same server: https://16-178-148-109.sslip.io. The Telegram webhook, the n8n schedules and the ElevenLabs tools point at the backup address; that is fine, both names reach the same Caddy.
**Repo:** https://github.com/Rishi-ka-code/Bele-Saala (branch `main`)

| Person | Owns |
|---|---|
| Subhash | Telegram bot, n8n, GitHub Actions CI/CD, integration |
| Rohan | AWS EC2 server (the AWS account is Rohan's) |
| Rishi | ElevenLabs voice agent, Twilio number |
| Chaithanya | watsonx, Earth Engine, data.gov.in, `VERIFY` numbers, dashboard design |

---

## 1. Map of everything

### 1.1 The big picture

```
 laptop (repo)  --git push main-->  GitHub: Rishi-ka-code/Bele-Saala
                                        |
                                        v
                       GitHub Actions "CI/CD" (.github/workflows/deploy.yml)
                       job test:   pip install + pytest (74 tests)
                       job deploy: rsync -> EC2, docker compose up -d --build,
                                   caddy validates the new Caddyfile, then is recreated,
                                   then check that /dashboard returns 200
                                        |  SSH as ubuntu (secrets EC2_HOST, EC2_SSH_KEY)
                                        v
 +------------------ AWS EC2 t3.small, ap-south-1 (Mumbai), Rohan's account -----------+
 |  /opt/belesaala   code, .env (keys), secrets/gee-key.json (read-only mount)        |
 |                                                                                    |
 |  [caddy]  ports 80/443, automatic HTTPS for khaosplus.xyz (+ www) and the sslip.io |
 |           backup; market.khaosplus.xyz serves only /app and /deliver/*             |
 |     |  reverse_proxy                                                               |
 |     v                                                                              |
 |  [api]  FastAPI/uvicorn :8000  ->  Docker volume api-data at /data                 |
 |                                    (farmers.json, state.json, belesaala.db)        |
 +------------------------------------------------------------------------------------+
        ^ webhook + Mini App  ^ tool webhooks            ^ X-Cron-Key (live)       
        |                     |                          |
   Telegram Bot API     ElevenLabs agent <-> Twilio    n8n schedules (07:00, 15 min)
   @belesaala_bot       (two-way calls)
        ^ /deliver/<token> (private link): the wholesaler's phone browser

 Outbound calls from api:  Telegram sendMessage · ElevenLabs outbound call + Scribe STT ·
   Anthropic (Claude Haiku) or IBM watsonx (Granite) · Google Earth Engine (Sentinel-2) ·
   data.gov.in Agmarknet · Open-Meteo weather (no key)
```

### 1.2 Where it lives

| What | Where | Notes |
|---|---|---|
| Source code | `belesaala/` in the repo | Python package, described below |
| Dashboard page | `belesaala/web/index.html` | One file. Served at `/dashboard`. Loads the Leaflet map from unpkg. Sidebar links to **📍 Register a farmer** and **📋 FPO register**. |
| Registration, FPO register | `belesaala/web/onboard.html`, `belesaala/web/fpo.html` | Served at `/onboard` and `/fpo` |
| Field-tracing Mini App | `belesaala/web/field.html` | Served at `/app/field` (Telegram sign-up and `/field`) |
| Yield model | `belesaala/data/yield_model.json`, `engines/yield_model.py` | Trained outside the repo in `vvce_hackathon/ml/`; metrics at `/model` |
| Mini App, delivery sheet | `belesaala/web/app.html`, `belesaala/web/deliver.html` | Served at `/app` and `/deliver/<token>`. `/app?mock=1` shows sample data with no server. |
| Tests | `tests/` | `conftest.py` blanks every external key, so tests never call a real service |
| Local helpers | `scripts/demo.py`, `scripts/telegram_poll.py` | Terminal demo; poll the bot from a laptop. Polling **deletes the webhook**. |
| Service checks | `scripts/check_services.py`, `scripts/voice_agent.py` | Check the LLM, mandi and Earth Engine keys (never prints a key); `voice_agent.py` (`check`, `fix`, `calls`) checks and fixes the phone agent and shows what recent calls heard |
| Container | `Dockerfile`, `docker-compose.yml` | Two services, `api` and `caddy`. Sets `VAR_DIR=/data`. |
| HTTPS config | `deploy/Caddyfile` | `{$DOMAIN}` reverse-proxies to `api:8000`. `market.{$DOMAIN}` serves only `/app`, `/app/*` and `/deliver/*`; anything else redirects to `/app`. |
| First-boot script | `deploy/user-data.sh` | Installs Docker and creates `/opt/belesaala` |
| Server setup | `deploy/README.md` | Launch, keys, deploy, webhook, tear-down |
| CI/CD | `.github/workflows/deploy.yml` | Runs tests, then deploys `main` |
| Schedules | `n8n/daily_alerts.json`, `n8n/unread_to_call.json`, `n8n/events_to_fpo.json` | The first two are **active** on Subhash's n8n Pro. The events workflow is optional and not used. |
| Settings template | `.env.example` | Names only. The real `.env` is git-ignored. |
| Local data | `var/farmers.json`, `var/state.json`, `var/belesaala.db` | Git-ignored. Created on first run. |
| Server code | `/opt/belesaala` on EC2 | Overwritten on every deploy, except `.env`, `var`, `secrets` |
| Server keys | `/opt/belesaala/.env` | Edit with `nano`. Deploys never touch it. |
| Earth Engine key | `/opt/belesaala/secrets/gee-key.json` | Mounted read-only at `/app/secrets` |
| Server data | Docker volume `api-data`, at `/data` inside `api` | `farmers.json`, `state.json`, `belesaala.db` (SQLite). It survives rebuilds. |
| HTTPS certificates | Docker volume `caddy-data` | Caddy renews them itself |
| Docs | `docs/` | `PROJECT_GUIDE`, `TEAM_PLAN`, `elevenlabs-agent`, `demo-script`, `judge-qa`, `FARMER_ONBOARDING`, `deck-sources`, this file. PDFs are in `docs/pdf/`. |
| Pitch deck | `docs/BELE-SAALA-pitch.pptx` | 12 slides; slide 6 Buy together, slide 10 real data and the yield model |
| Design notes | `DESIGN.md`, `PRODUCT.md` (repo root) | Dashboard design system |
| Video | `../../video/` (sibling of `project/`) | HyperFrames project. The pitch film is `renders/same-harvest.mp4` (96 s). Don't use `renders/same-harvest-together.mp4`: it still shows the old harvester numbers. |

### 1.3 Code modules

| Module | Does |
|---|---|
| `api.py` | Every HTTP route (§2.2). Telegram chat logic is in `_handle_text` and `telegram_webhook`. `facts()` adds memory and market suggestions to the engine facts. |
| `sangha.py` | Buy together, tasks and memory on every door: join, order to the wholesaler, delivery sheet, receipts, offers, "I want…", "EMI paid", messages to the wholesaler and the FPO |
| `engines/pools.py` | Group purchases: needs from the crop plan, one pool per item + district + month, join/leave, full → order, mark paid/refused |
| `engines/tasks.py` | To-do list: reminders as tasks, sent once; done from any door |
| `db.py` | SQLite (`DB_FILE`): `events` (memory log), `tasks`, `pools`, `pool_members` |
| `data/catalog.py` | Market items with real retail vs bulk prices and their sources (ragi seed still demo), demo wholesalers, demo pool seed, words farmers use for each item |
| `onboard.py` | Field-agent registration: form checks, field area from traced corners, builds the farmer |
| `engines/yield_model.py` | District yield prior for registered farmers (reads `data/yield_model.json`) |
| `hooks.py` | Optional events to `N8N_WEBHOOK_URL` (not used today) |
| `channels/webapp.py` | Checks Telegram's signed Mini App initData (HMAC with the bot token, max 24 h old) |
| `config.py` | Reads `.env` and the environment. Normalises demo phones to the +91 format. |
| `pipeline.py` | `analyse()` runs forecast, cash flow and coach. `facts()` is the only number source for the AI. |
| `engines/forecast.py` | District yield prior (registered farmers) or fixed constants (demo) × NDVI health and rain → Monte-Carlo income P10/P50/P90 |
| `engines/cashflow.py` | 12-month cash simulation, Debt-Trap Meter, fixes, re-simulation |
| `engines/plan_coach.py` | Fertiliser, seed, selling time, schemes |
| `engines/reminders.py` | EMI, EMI-soon, sowing, spray-before-rain lines |
| `sources/satellite.py` | Earth Engine Sentinel-2 NDVI (S1 radar code is present but unused). Falls back to a synthetic curve. |
| `sources/mandi.py` | data.gov.in Agmarknet prices: the farmer's district if it has 3+ records, else Karnataka-wide, else MSP/FRP. Cached for 1 hour. |
| `sources/weather.py` | Open-Meteo rain (no key) |
| `sources/loan_card.py` | Reads a loan-card photo with RapidOCR |
| `messages/compose.py` | kn/hi/en message templates |
| `messages/llm.py` | Picks Claude or watsonx. A fact-check rejects any number not in the facts. |
| `channels/router.py` | `deliver()` sends by Telegram if linked, otherwise by call. `escalate()` turns unread alerts into calls. |
| `channels/telegram.py` | Bot API: send, contact button, callback, `set_webhook`, download |
| `channels/voice.py` | ElevenLabs outbound call through Twilio, with the farmer's language set per call (so the agent listens in it). Holds the agent prompt (`PROMPT`, `FIRST_MESSAGE`). |
| `channels/speech.py` | Voice note → text (ElevenLabs Scribe) |
| `channels/intake.py` | Step-by-step `/plan`, `/loan` and sign-up questions, and the field step (📍 GPS button or 🗺️ map, `/field`) |
| `registry.py` | Farmers in `farmers.json`. Seeds the 3 demo farmers. |
| `store.py` | Alerts, Telegram links and chat sessions in `state.json` |
| `net.py` | HTTPS with certifi CA bundle. Sends `User-Agent: BELE-SAALA/1.0`. |
| `data/crops.py`, `data/demo.py` | Reference numbers (check every `VERIFY`). Demo farmers F001–F003. |

---

## 2. What the owner sees, console by console

### 2.1 Dashboard: `/dashboard`

| Part | What you see | What it means |
|---|---|---|
| Sidebar: Farmer, As of | Drop-down of all farmers and a date | The date defaults to `DEMO_DATE` (2025-09-20, mid-season story) |
| Sidebar: status pills | Telegram · AI call · Satellite · AI answers, each **live** or **demo** | Comes from `/health`. "demo" means that key is missing. |
| Overview | Verdict, Debt-Trap Meter 0–100 | Safe, watch or danger for this farmer |
| The year ahead | 12-month calendar: crops, loan payments, cash bars and whiskers | Hatched red means short of money. The ringed month is when money runs out. |
| What changes | Fixes and "Saved this year" | Calculated by code and re-simulated. No AI. |
| Crop health from space | NDVI of the plot against a healthy crop | The note says "Demo curve" or "Sentinel-2". Demo farmers always show the demo curve (`live_data=false`). |
| Loans | Lender, repayment, owed, interest | Above 12% a year is marked high cost |
| Plot | Map and facts | Illustrative location for demo farmers |
| What he hears | Message lines in ಕನ್ನಡ / हिंदी / EN | The exact text sent or spoken |
| Sent to the farmer | Alert log | The farmer's last 12 alerts |
| Sidebar: **🛒 Farmer's market** | Link that opens this farmer's Mini App in a new tab (`/app?fid=…`) | Works in a browser for the demo farmers (`APP_BROWSER_DEMO`). **Join there is real**: it can fill a pool and send the order. |
| Sidebar: **📍 Register a farmer**, **📋 FPO register** | Links to `/onboard` and `/fpo` | See §2.1a |
| As of | Demo farmers F001-F003 | Always 20 Sep 2025. Registered farmers are assessed on today's real date. |

**The three buttons are real. They send real messages and place real calls.**

| Button | Calls | What actually happens |
|---|---|---|
| Send alert | `POST /farmers/{id}/alert` | Linked on Telegram: a Telegram message with a ✅ button. **Not linked: an AI phone call** (`consent_calls` is on by default). |
| Place AI call | `POST /farmers/{id}/call` | Rings the farmer's phone through ElevenLabs and Twilio at once |
| Simulate unread → auto-call | `POST /demo/unread-to-call` | Back-dates that farmer's unacknowledged Telegram alerts, then escalates them. That is one real call. It shows "No unread alert…" if nothing was sent first. |

### 2.1a Registration `/onboard` and FPO register `/fpo`

| Page | What you see | Notes |
|---|---|---|
| `/onboard` | One form: farmer, his field on a satellite map (paste coordinates or a Maps link, **Use my GPS**, then tap the corners: acres and centre appear; or **Just a pin**), survey number, soil card, crop, loans, household money, consent | **Fill a sample farmer** fills everything except the phone and the field. **Register farmer** saves at once (`POST /onboard`) and offers **Open his dashboard**. A phone can register only once (409). |
| `/fpo` | Every farmer: village, acres, crops, Debt-Trap Meter, channel (Telegram or call), costly loans, group buys, open tasks; all fields on one satellite map coloured by risk; **Activity** feed (registrations, joins, orders, payments, fields saved, tasks done), refreshed every 8 s | **Delete** removes a test farmer and everything kept about him (not F001-F003). Phones are masked. |
| `/model` | JSON: the yield model's method, metrics against the baselines, data sources, training date | For judges |

### 2.2 API docs `/docs`, health `/health`, alerts `/alerts`

`/docs` is Swagger, where every route can be tried. **"Try it out" runs the route for real**, so a call route places a real call.

| Route | Who calls it | Key? |
|---|---|---|
| `GET /`, `/dashboard`, `/health`, `/model`, `/farmers`, `/farmers/{id}/view`, `/alerts`, `/onboard`, `/onboard/options`, `/fpo` | Pages, you | none |
| `POST /plan/check`, `/ask` | Field agent, tests | none |
| `POST /farmers`, `POST /onboard`, `DELETE /farmers/{id}`, `/farmers/{id}/plans`, `/farmers/{id}/loans`, `/farmers/{id}/alert`, `/farmers/{id}/call`, `/demo/unread-to-call`, `/demo/reset`, `/alerts/{aid}/ack`, `GET /registry`, `GET /activity` | Dashboard buttons, field agent, FPO page, demo | `X-Admin-Key` (if `ADMIN_KEY` is set). The pages ask for it once and remember it in that browser. **Not set, on purpose for the judging: these routes are open.** |
| `POST /alerts/daily`, `/reminders/run`, `/alerts/escalate` | n8n | `X-Cron-Key` (if `CRON_KEY` is set) |
| `POST /voice/tools/report`, `/plan`, `/market`, `/join`, `/task_done`, `/note` | ElevenLabs agent tools | none |
| `GET /app`, `GET /app/field` | Mini App pages | none |
| `GET /app/field/data`, `POST /app/field` | Field-tracing Mini App | Telegram signed initData |
| `GET /app/me`, `POST /app/pools/{pid}/join`, `/app/pools/{pid}/leave`, `/app/tasks/{tid}/done` | Mini App | Telegram signed initData; in a browser `?fid=` for demo farmers, or `X-Admin-Key` |
| `GET /deliver/{token}`, `/deliver/{token}/sheet`, `POST /deliver/{token}/rows/{fid}` | Wholesaler | The private token in the link |
| `GET /pools` | FPO, you | `X-Admin-Key` (if `ADMIN_KEY` is set) |
| `POST /telegram/webhook` | Telegram | `X-Telegram-Bot-Api-Secret-Token` (if `TELEGRAM_WEBHOOK_SECRET` is set; re-run `set_webhook` after setting it) |

`/health` returns JSON:

| Flag | True when | If false |
|---|---|---|
| `ok` | Always, if the app runs | No answer at all means the site is down (§7) |
| `telegram` | `TELEGRAM_BOT_TOKEN` is set | Messages are only printed to logs |
| `call` | `ELEVENLABS_API_KEY`, `ELEVENLABS_AGENT_ID` and `ELEVENLABS_PHONE_NUMBER_ID` are all set | No calls; alerts get the note "printed only" |
| `stt` | `ELEVENLABS_API_KEY` is set | Voice notes get the help text back |
| `llm` | The chosen provider has its key (§3) | Free questions get the help text |
| `satellite` | `GEE_PROJECT` is set | Demo NDVI curve. It does **not** test the key file; see logs for `[satellite] Earth Engine failed`. |
| `demo_date` | Shows `DEMO_DATE` | |

`/alerts` lists every alert, newest first. The fields to read are `farmer_id`, `kind` (report, emi, sowing…), `channel` (telegram, call, none), `acked`, `escalated`, `call` (ElevenLabs response, including the conversation id) and `note` ("not configured; printed only").

### 2.3 GitHub

| Where | Look at |
|---|---|
| **Actions → CI/CD** | Every push gets a run. **Green** means tests passed, and on `main` the site was redeployed and `/dashboard` returned 200. **Red** means open the run, click the red step and read the log. |
| Red at `pytest` | A test failed. Nothing was deployed; the old version is still live. |
| Red at Copy code / Rebuild | SSH or Docker problem on the server (§7) |
| Red at Health check | Built, but `/dashboard` is not 200. Check `docker compose logs api`. |
| Yellow warning "skipping deploy" | `EC2_HOST` or `EC2_SSH_KEY` is not set |
| **Settings → Secrets and variables → Actions** | `EC2_HOST` (server IP) and `EC2_SSH_KEY` (full `.pem` contents). Values are hidden; you can only replace them. |
| Actions → CI/CD → Run workflow | Redeploy `main` by hand |

### 2.4 AWS Console (Rohan's account, region **Mumbai ap-south-1**)

| Where | Look at | Meaning |
|---|---|---|
| EC2 → Instances → `belesaala` | **Instance state** Running; status checks 2/2 | Stopped means the site is down. Restarting gives a **new IP** unless an Elastic IP is attached. |
| Same page | **Public IPv4** | Must match `EC2_HOST` and the sslip.io name (dots → dashes) |
| Security tab → security group | Inbound 22, 80, 443 from 0.0.0.0/0 | 22 for GitHub Actions SSH; 80/443 for Caddy and HTTPS |
| Monitoring tab (CloudWatch basic) | CPU %, network, status checks, 5-minute points | CPU near 100% for long periods means t3.small credits are running out |
| Billing → Credits / Bills / Free tier | Remaining credits, month-to-date cost | t3.small costs about ₹2.5 an hour. Running counts; terminated stops the cost. |

### 2.5 On the server (SSH)

```bash
ssh -i ~/.ssh/belesaala.pem ubuntu@<EC2_HOST>
cd /opt/belesaala
docker compose ps                     # api and caddy both "Up"
docker compose logs -f api            # live app log (Ctrl+C to leave)
docker compose logs --tail 100 caddy  # HTTPS / certificate problems
nano .env                             # keys; then: docker compose up -d --force-recreate api
docker compose exec api cat /data/farmers.json   # farmers
docker compose exec api cat /data/state.json     # alerts, Telegram links, sessions
docker compose exec api python -c "import sqlite3;c=sqlite3.connect('/data/belesaala.db');print(c.execute('select item,district,need_month,status from pools').fetchall())"   # pools
```

Useful log lines: `[sangha → wholesaler] …` (an order, with the delivery-sheet link, when no wholesaler chat is set) · `[sangha → FPO] …` · `[voice] language override refused…` (run `scripts/voice_agent.py fix`) · `[router] (call not configured) would send…` · `[satellite] Earth Engine failed…` · `[mandi] data.gov.in failed…` · uvicorn access lines show every request and its status code.

### 2.6 Service consoles

| Console | Where | Look at |
|---|---|---|
| **Telegram** | @BotFather → `/mybots` → @belesaala_bot | Token (revoke or regenerate here), name, commands |
| Telegram webhook | Open `https://api.telegram.org/bot<TOKEN>/getWebhookInfo` in your own browser (never paste it anywhere) | `url` must be the backup address `…sslip.io/telegram/webhook` (or the main address; either works). Read `last_error_message` and `pending_update_count`. |
| **ElevenLabs** | Agents → **BELE-SAALA** → Conversations | One row per call: duration, status, full **transcript**, audio, and the error if it failed. The call's id is also in `/alerts` (`call`). |
| | Agent settings | Set by `scripts/voice_agent.py fix` (on the server): voice model `eleven_v4_turbo` (speaks Kannada), per-call **Language** override on, first message `{{opening}}`, prompt from `channels/voice.py`, `end_call`. Variables `opening`, `script`, `facts`, `language`, `farmer_id`, `farmer_name`. Tools `get_report`, `check_plan`, `get_market`, `join_group`, `task_done`, `remember` (see `docs/elevenlabs-agent.md`). Edit the prompt in code, not in the dashboard: `fix` overwrites it. |
| | Phone numbers | The imported Twilio number. Its id is `ELEVENLABS_PHONE_NUMBER_ID`. |
| | Usage / Subscription | Credits used by calls and by Scribe speech-to-text |
| **Twilio** (trial) | Monitor → Logs → **Calls** | Each call: status (completed, busy, no-answer, failed), duration and error code |
| | Phone Numbers → **Verified Caller IDs** | Trial calls reach **only** these numbers. Every demo phone must be on the list. |
| | Voice → Settings → **Geo permissions** | **India** must be ticked, or calls to +91 fail |
| | Balance (top bar) | Trial credit. Trial calls start with a short trial notice before the agent speaks. |
| **Anthropic Console** | platform.claude.com → Usage / Billing / API Keys | Cost per day, and the key behind `ANTHROPIC_API_KEY` (revoke here) |
| **Google Cloud / Earth Engine** | Cloud console → project `GEE_PROJECT` → IAM → Service accounts | The account in `gee-key.json`. It needs Earth Engine access and the EE API enabled. Keys are managed here. |
| **data.gov.in** | My account → API key | The key behind `DATA_GOV_API_KEY` |
| **IBM watsonx** | Project → Manage | `WATSONX_PROJECT_ID`; API key in IBM Cloud IAM |
| **n8n** (Subhash's n8n Pro, live) | Workflows → Executions | Two active workflows: daily 07:00 IST and every 15 min. Each run is green or red. Open one to see the HTTP status (401 means a wrong `X-Cron-Key`) and the JSON answer (`sent`, `escalated`). Toggle **Active** to pause. |

---

## 3. Configuration (`.env`)

The app reads `.env` from the repo root (locally) or through `env_file` (Docker). Missing keys never crash the app; that feature falls back to demo data or "printed only".

| Variable | What it does | Where to get it | If missing |
|---|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Bot sends, receives and downloads files | @BotFather | No Telegram; alerts printed |
| `ELEVENLABS_API_KEY` | Outbound calls and voice-note STT | ElevenLabs → API keys | No calls, no voice notes |
| `ELEVENLABS_AGENT_ID` | Which agent speaks | Agent page | No calls |
| `ELEVENLABS_PHONE_NUMBER_ID` | Twilio number imported into ElevenLabs | Agents → Phone numbers | No calls |
| `LLM_PROVIDER` | `claude`, `watsonx` or `auto` (Claude if its key is set, else watsonx) | — | `auto` |
| `ANTHROPIC_API_KEY` | Claude answers free questions | platform.claude.com → API Keys | Uses watsonx, or the help text |
| `ANTHROPIC_MODEL` | Model id | — | `claude-haiku-5-5` |
| `WATSONX_API_KEY`, `WATSONX_PROJECT_ID` | IBM Granite answers | IBM Cloud / watsonx project | watsonx off |
| `WATSONX_URL`, `WATSONX_MODEL` | Region, model | — | us-south, `ibm/granite-3-8b-instruct` |
| `GEE_PROJECT` | Earth Engine Cloud project id | Cloud console | Demo NDVI curve |
| `GEE_KEY_FILE` | Service-account JSON path | — | `secrets/gee-key.json`. Without the file, the app tries a personal `earthengine authenticate` login. |
| `DATA_GOV_API_KEY` | Agmarknet mandi prices | data.gov.in | MSP price range |
| `DEMO_PHONE`, `_2`, `_3` | Phones of Ramesh (kn), Lakshmi (hi), Suresh (en). Sharing one in Telegram links that farmer; calls ring it. | Team phones, each verified in Twilio | Placeholder numbers; nobody can link or be called |
| `OPEN_SIGNUP` | Unknown numbers can register in Telegram | — | `true` |
| `ESCALATE_AFTER_MIN` | Minutes before an unread Telegram alert becomes a call | — | `120` |
| `ADMIN_KEY` | Shared secret for the admin routes (§2.2) and `GET /pools`, sent as `X-Admin-Key` | `python3 -c "import secrets;print(secrets.token_urlsafe(24))"` | **Admin routes are open to anyone.** Not set on the server yet. |
| `TELEGRAM_WEBHOOK_SECRET` | Telegram must send it on every update (`set_webhook` passes it as `secret_token`) | Same command (letters, digits, `_` and `-` only) | Anyone can post to `/telegram/webhook`. Not set on the server yet. |
| `SUPPLIER_CHAT_ID` | Demo wholesaler's Telegram chat: gets each full pool's order and the delivery-sheet link | The chat id of the wholesaler's (or a team member's) Telegram | Order printed in the log; the FPO chat gets the link |
| `COORDINATOR_CHAT_ID` | FPO's Telegram chat: told on join, full, paid, not taken | Chat id | Printed in the log |
| `MARKET_URL` | The bot's **🛒 Open market** button | e.g. `https://market.<DOMAIN>/app` | `PUBLIC_URL/app` (must be https, or the button is left out) |
| `APP_BROWSER_DEMO` | `/app?fid=F001` opens a demo farmer's market in a plain browser | — | `true` |
| `DB_FILE` | SQLite file: memory, tasks, pools | — | `var/belesaala.db` (`/data/belesaala.db` in Docker) |
| `CRON_KEY` | Shared secret for the 3 schedule endpoints | `python3 -c "import secrets;print(secrets.token_urlsafe(24))"` | **Schedule endpoints are open to anyone** |
| `DOMAIN` | Caddy site name, e.g. `<ip-with-dashes>.sslip.io`. `khaosplus.xyz` and `market.khaosplus.xyz` are written in `deploy/Caddyfile` (DNS A records point at the server IP). | Server IP | Caddy cannot get a certificate |
| `N8N_WEBHOOK_URL`, `N8N_WEBHOOK_KEY` | Optional: events POSTed to an n8n Webhook node | n8n | Not used today; events stay on `/fpo` |
| `TELEGRAM_BOT_USERNAME` | Bot name for the `t.me/…` link on `/onboard` | — | `belesaala_bot` |
| `PUBLIC_URL` | `https://<DOMAIN>`, used to set the webhook | — | `http://localhost:8000` |
| `DEMO_DATE` | Dashboard "today"; empty means the real date | — | `2025-09-20` |
| `VAR_DIR`, `STATE_FILE`, `FARMERS_FILE` | Data location | Docker sets `VAR_DIR=/data` | `var/` |

`.env.example` does not list `GEE_KEY_FILE`, `DOMAIN`, `PUBLIC_URL`, `DEMO_DATE`, `VAR_DIR`, `STATE_FILE`, `FARMERS_FILE`, `DB_FILE`, `SUPPLIER_CHAT_ID`, `COORDINATOR_CHAT_ID`, `MARKET_URL` or `APP_BROWSER_DEMO`. On the server, add `DOMAIN` and `PUBLIC_URL` yourself.

---

## 4. Runbook: common operations

**Deploy.** Push or merge to `main`. Watch Actions → CI/CD go green (about 1–5 minutes), then open `/health`.

**Roll back.** Never force-push. Run `git revert <bad-commit>` and `git push origin main`; the pipeline redeploys the old code. A `.env` change is not in git: undo it by hand on the server.

**Edit server `.env`.** SSH in, `cd /opt/belesaala && nano .env`, then run `docker compose up -d --force-recreate api`. A plain restart does not re-read `env_file`.

**Rotate a key** (example: `CRON_KEY`):

1. Make a new value.
2. Put it in the server `.env` and recreate `api`.
3. Update the `X-Cron-Key` header in both n8n workflows.
4. Run one n8n execution; expect 200, not 401.

For a provider key, revoke the old one in that provider's console first, then repeat steps 2–4.

**Switch on the admin key and webhook secret (after the judging, Rohan).** Today neither `ADMIN_KEY` nor `TELEGRAM_WEBHOOK_SECRET` is set, on purpose, so judges can open every page and route. It is the first production step.

1. Make two values: `python3 -c "import secrets;print(secrets.token_urlsafe(24))"` (twice).
2. SSH in, `cd /opt/belesaala && nano .env`, add `ADMIN_KEY=…` and `TELEGRAM_WEBHOOK_SECRET=…`.
3. `docker compose up -d` (it recreates `api` because `.env` changed; use `docker compose up -d --force-recreate api` if it doesn't).
4. Re-run `set_webhook` (`deploy/README.md` §4). **Without this step the bot goes silent**, because Telegram doesn't yet send the new secret.
5. Check: send `/report` to the bot (it answers); `GET /pools` without the key now answers 401; the dashboard asks for the key on **Send alert**, and `/fpo` asks for it on load. Give the admin key to the demo laptop and the FPO only.

**Fix Ramesh only (use this one).** `curl -X POST "https://khaosplus.xyz/demo/reset?fid=F001"` (add `-H "X-Admin-Key: …"` once the key is set). It puts Ramesh back to the seed data (meter 90 → 49), clears his alerts, tasks and memory log, takes him out of every group purchase and gives the demo pools back (harvester 18.5 of 20 acres, 9 farmers; tarpaulin 6 of 10); an old delivery-sheet link stops working. Sign-ups and every phone link stay, so nothing needs re-linking. `F002`/`F003` do the same for Lakshmi and Suresh.

**Reset everything and re-link phones.** `POST /demo/reset` with no `fid`. It deletes `farmers.json` and re-seeds F001–F003, **which also deletes every farmer who signed up**. It also clears all alerts, sessions, **Telegram links**, and the whole SQLite store (memory, tasks, pools; the demo pools are re-made on the next view). Then, on each demo phone: open @belesaala_bot → `/start` → "Share phone number". Ramesh's phone links to F001, and so on.

**Register a farmer.** Use `/onboard` (one form, field traced on the map, consent; see §2.1a) or the farmer signs up himself in Telegram. Delete test farmers on `/fpo`.

**Add a farmer through the API** (`POST /farmers`; `name`, `phone`, `lat`, `lon` are required):
```json
{"name": "Manju", "phone": "+91XXXXXXXXXX", "lang": "kn", "village": "Hunsur",
 "district": "Mysuru", "lat": 12.31, "lon": 76.29, "acres": 2, "live_data": true}
```
The answer contains the new id with the phone masked. Then add a plan (`POST /farmers/{id}/plans`) and loans (`POST /farmers/{id}/loans`). The fields are in `models.py` (`CropPlan`, `Loan`).

**Why didn't a call answer?** Check these in order:

1. `/alerts`: is there a `call` field, or the note "printed only"?
2. ElevenLabs → Conversations: the transcript and the failure reason.
3. Twilio → Monitor → Calls: the status and error code.
4. Is the number in Verified Caller IDs? Is India allowed in Geo permissions?

**Run Buy together.**

- See every pool: `GET /pools` (admin key). Each shows status, members, and `sheet` (the delivery-sheet link) once ordered.
- Lost the delivery-sheet link? It is in `GET /pools`, in the wholesaler's or FPO's Telegram, or in the log line `[sangha → wholesaler]`.
- Give the wholesaler his link only. Anyone with the link can mark payments for that order.
- Change items, prices, minimum orders or wholesalers in `belesaala/data/catalog.py` (real listings seen 11 Dec 2026, with sources; ragi seed is still demo; replace with the FPO's agreed quotes), then deploy.
- A pool that never fills is not closed automatically; nobody has paid, so nothing to refund. Tell its members yourself.

**Check costs.** Look at Anthropic Usage, ElevenLabs Usage, Twilio balance, AWS Billing and CloudWatch CPU.

**Switch the LLM.** Set `LLM_PROVIDER=claude|watsonx|auto` in `.env`, recreate `api`, and check `/health` `llm`. This changes only the bot's free answers. **The phone agent's LLM is set separately**, in the ElevenLabs agent settings.

**n8n (live).** Both schedules are active on Subhash's n8n Pro: `daily_alerts` (07:00 IST, `/alerts/daily` then `/reminders/run`) and `unread_to_call` (every 15 min, `/alerts/escalate`), each with the `X-Cron-Key` header and timezone `Asia/Kolkata`. To set them up again: n8n → Import from file → set the `X-Cron-Key` value to `CRON_KEY` → test once with `?dry_run=true` → Activate. To pause one (for example `unread_to_call` during the pitch), toggle **Active** off, and back on afterwards. Read the warning below before testing.

> **What `dry_run` really does** (`api.py`, `router.py`):
>
> - `/alerts/daily` and `/reminders/run`: it skips sending but **still saves the alert** in `state.json`. A Telegram-linked alert saved this way stays unacknowledged, so a later real `/alerts/escalate` **will call** that farmer after `ESCALATE_AFTER_MIN`.
> - `/alerts/escalate`: it skips the call but **still marks the alerts `escalated`**, so they will never be called later.
>
> After testing, run `/demo/reset` before the real schedule starts. Also note: farmers who are not linked get **calls** from `/alerts/daily` and `/reminders/run`, one per reminder line, every day.

**Run it locally:**
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn belesaala.api:app --reload      # http://localhost:8000/dashboard
.venv/bin/python -m pytest -q                     # 74 tests, no real services
```
A local `.env` with real keys makes the local buttons send real messages too. Don't run `scripts/telegram_poll.py` against the live bot; it deletes the server webhook.

---

## 5. Costs and limits

| Item | Cost |
|---|---|
| Telegram | Free |
| AI phone call | About ₹20 per 2-minute call (Twilio and ElevenLabs together) |
| Claude Haiku 5.5 | A few paise per answer |
| EC2 t3.small, Mumbai | About ₹2.5 an hour, paid from Rohan's credits. It runs until **terminated**. |
| Earth Engine | Free for non-commercial use |
| data.gov.in, Open-Meteo | Free |

**Known limits**

- Storage is two JSON files with a process lock plus one SQLite file. That is fine for a demo, but there is no backup. Copy `/data` out of the volume if you need it kept.
- Market prices are real listings, not agreed quotes (bulk often excludes GST and freight; ragi seed is demo); wholesalers are demo names. Pools that never fill are not closed automatically.
- `ADMIN_KEY` and `TELEGRAM_WEBHOOK_SECRET` are not set, on purpose for the judging (§4).
- The yield model is district-level (19.1% error on 2021-23), not plot-level.
- Twilio trial: a US number, calls only to verified numbers, and a short trial notice at the start of each call.
- The `VERIFY` numbers in `data/crops.py` still need checking against sources.
- Sentinel-1 radar code exists but is not used. Demo farmers always use the scripted NDVI curve.
- The ElevenLabs outbound URL is marked `VERIFY` in `voice.py`.
- `earthengine-api` is installed only in the Docker image, so a laptop falls back to the demo curve.

---

## 6. Security and privacy checklist

| Check | How |
|---|---|
| Secrets never in git | `.gitignore` covers `.env`, `secrets/`, `*.json.key`, `gee-key*.json`, `var/`. Before a commit, run `git status` and make sure none of these appear. |
| Deploy never copies secrets | rsync excludes `.env`, `secrets`, `var`, `.git`, `.github`, `.venv` |
| Phones masked | `/farmers/{id}/view`, `/registry` (FPO page) and the registration answers show `+91•••••••43`-style masking |
| Consent | `/onboard` refuses to register until the consent tick is set (DPDP Act 2023); separate ticks for AI calls and for telling a family member. Calls only with call consent. |
| Delete | `/fpo` → **Delete** removes a registered farmer and his memory, tasks and pool places. No delete command in the bot yet. |
| Own-number linking | Telegram accepts a contact only if its `user_id` is the sender's. A forwarded contact card is refused. |
| Schedule endpoints | Protected by `X-Cron-Key` **only when `CRON_KEY` is set**. Keep it set on the server. |
| Admin key | Alert, call, unread-to-call, reset, register, `/onboard`, delete, plans, loans, ack, `/registry`, `/activity` and `GET /pools` need `X-Admin-Key` **only when `ADMIN_KEY` is set**. Viewing the dashboard stays open. **[ ] Not set, on purpose for the judging: switch on afterwards (§4).** |
| Webhook secret | `/telegram/webhook` accepts only Telegram's calls **when `TELEGRAM_WEBHOOK_SECRET` is set** and `set_webhook` was re-run. **[ ] Not set yet: switch on after the judging (§4).** |
| Mini App sign-in | Inside Telegram the server checks the signed initData with the bot token (max 24 h old) and needs a linked chat. In a browser, `?fid=` works for the demo farmers only (`APP_BROWSER_DEMO=true`); set it to `false` after the event. |
| Delivery sheet | Reached only by a random token (`secrets.token_urlsafe(16)`). It shows the wholesaler his own order's farmers **with full phone numbers** (he must reach them), so send the link only to him and the FPO. |
| No money | The app never takes or holds money. Farmers pay the wholesaler at delivery. |
| Memory log | Every chat message is stored per farmer in SQLite. Deleted with the farmer on `/fpo`. |
| Still open | `/voice/tools/*` (ElevenLabs tools; `plan` saves a plan, `join` joins a pool, `task_done` closes a task, `note` writes to memory), `/ask` and `/plan/check` (cost LLM calls). |
| SSH key | `belesaala.pem` lives in `~/.ssh` with permission 600, plus the GitHub secret. It is never in chat or git. |
| Earth Engine key file | `chmod 600`, in `/opt/belesaala/secrets`, mounted read-only |

**If a key leaks:**

1. Revoke it in the provider's console now.
2. Make a new one and put it in the server `.env`.
3. Recreate `api`.
4. Update n8n or GitHub if they use that key.
5. If it reached git, rewriting history is not enough: the key is already public, so treat it as burnt.
6. For a leaked SSH key: delete the key pair in EC2, create a new one, put it on the server (`~/.ssh/authorized_keys`), and replace `EC2_SSH_KEY`.

---

## 7. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Actions red at `pytest` | A test failed | Run `pytest -q` locally, fix it, push. The live site is unchanged. |
| Actions red at SSH / Copy code | Instance stopped, the IP changed, or the key is wrong | Check the EC2 state and IP; update `EC2_HOST` or `EC2_SSH_KEY` |
| Actions red at Health check | Container crashed or Caddy has no certificate | `docker compose logs api` / `caddy`; check `DOMAIN` in `.env` |
| Site down (no answer) | Instance stopped, or containers down | Start the instance; `docker compose up -d`. A new IP means updating secrets, `DOMAIN`, the khaosplus.xyz DNS A records, the sslip.io names in the Caddyfile, the webhook and n8n. |
| `khaosplus.xyz` doesn't answer but the sslip.io address does | DNS or certificate for the domain | Use the backup address; check the DNS A records and `docker compose logs caddy` |
| Telegram bot silent | Webhook missing or wrong (often after `telegram_poll.py`), or the token is not set | `getWebhookInfo`; re-run the `set_webhook` command from `deploy/README.md` §4 |
| Bot answers only with the help text | `/health` `llm` is false, or the fact-check rejected the reply | Set the provider key; check the logs |
| "Place AI call" does nothing | `/health` `call` is false; the alert says "printed only" | Set all 3 `ELEVENLABS_*` variables; recreate `api` |
| Call placed but the phone never rings | Twilio trial: number not verified, or India not in Geo permissions | Twilio console: Verified Caller IDs, Geo permissions |
| Call rings, agent silent or odd | Agent LLM or first-message setting; several calls at once | Check the agent settings and transcript. The code now makes one call per farmer per escalation run. |
| Demo numbers look wrong | Someone ran `/plan` or `/loan` while linked as Ramesh, which saved a new plan | `POST /demo/reset?fid=F001` (no re-linking needed) |
| Mandi shows `msp-default` | data.gov.in timed out, or no key | The key must be set. The app already sends `User-Agent: BELE-SAALA/1.0`; read `[mandi]` in the logs. |
| Satellite pill live but the curve is "Demo" | Demo farmer (`live_data=false`), or Earth Engine failed | Use a live farmer; check `secrets/gee-key.json`, `GEE_PROJECT`, the service account's EE access, and the logs |
| `SSL: CERTIFICATE_VERIFY_FAILED` locally | python.org macOS build has no CA bundle | `pip install -r requirements.txt` (certifi). `net.py` uses it. |
| n8n run returns 401 | Wrong or missing `X-Cron-Key` | Paste the current `CRON_KEY` |
| Bot silent right after setting `TELEGRAM_WEBHOOK_SECRET` | The webhook was not set again, so Telegram's calls get 401 | Re-run `set_webhook` (`deploy/README.md` §4); check `getWebhookInfo` |
| No **🛒 Open market** button under `/market` | The market URL is not https (`MARKET_URL`, else `PUBLIC_URL/app`) | Set `MARKET_URL=https://market.<DOMAIN>/app` or an https `PUBLIC_URL`; recreate `api`. Farmers can still use the ➕ Join buttons. |
| Mini App says "open this page from the bot" or "send /start" | Opened outside Telegram, initData too old, or his chat isn't linked | Open it from `/market`; the farmer shares his phone with `/start` first |
| Join says "already closed" or "order date has passed" | The pool is already ordered, or today is after the order-by date (a week before the month) | `GET /pools` to see it. For the demo: `POST /demo/reset?fid=F001` |
| No delivery-sheet link arrived | `SUPPLIER_CHAT_ID` not set | Get it from `GET /pools` (`sheet`) or the log; set `SUPPLIER_CHAT_ID` |
| Receipt didn't reach the farmer | He isn't linked on Telegram, or `TELEGRAM_BOT_TOKEN` is missing | It is still in his log (Mini App **My updates**) and the next call's facts |
| Agent listens in English on a Kannada call | Per-call language override not enabled on the agent | `python scripts/voice_agent.py check`, then `fix` |
| Disk full or build fails | Old images | `docker system prune -f` on the server |
