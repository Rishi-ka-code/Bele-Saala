# n8n workflows

Three workflows, all for n8n cloud. The server URL is already filled in: `https://16-178-148-109.sslip.io`.

| File | Trigger | What it does |
|---|---|---|
| `events_to_fpo.json` | Webhook (BELE-SAALA calls it) | Every event (new farmer registered, farmer joined a group, group order placed, paid at delivery, refused) becomes a Telegram message to the FPO coordinator, with dashboard, map and delivery-sheet links. |
| `daily_alerts.json` | Every day 7 AM IST | `POST /alerts/daily` (report to every farmer not "safe"), then `POST /reminders/run` (EMI, sowing, rain reminders). |
| `unread_to_call.json` | Every 15 min | `POST /alerts/escalate`: a Telegram alert nobody opened becomes an AI phone call. |

## Set up (10 minutes)

1. n8n → **Workflows → Import from file** → pick each JSON.
2. **events_to_fpo**
   - Open the "Tell the FPO on Telegram" node → Credential → **Create new** → paste the bot token (`TELEGRAM_BOT_TOKEN` from the server `.env`).
   - Chat ID: the coordinator's Telegram chat id (send any message to the bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` and read `chat.id`).
   - Open the "BELE-SAALA event" Webhook node and copy the **Production URL** (`https://<you>.app.n8n.cloud/webhook/belesaala`).
   - Activate the workflow.
   - On the server (Rohan): add `N8N_WEBHOOK_URL=<that production URL>` to `/opt/belesaala/.env`, then `docker compose up -d`.
3. **daily_alerts / unread_to_call**: replace `PASTE-CRON_KEY-FROM-.env` with `CRON_KEY` from the server `.env` (if `CRON_KEY` is empty the header is ignored). Activate.

## On demo day

- Activate **events_to_fpo** any time: it only reacts to what you do.
- Do **not** activate **unread_to_call** before the pitch: it turns unread alerts into real calls to the demo phones every 15 minutes. Show it in the editor and press **Execute workflow** once instead.
- If **daily_alerts** ran at 7 AM, reset Ramesh before the pitch: `POST /demo/reset?fid=F001`.

## The event the server sends

```json
{"event": "farmer_registered", "at": 1797002612,
 "text": "🧑‍🌾 New farmer Manjunath (Hunsur) registered as F004: 2.15 acres, ragi, 2 loan(s).",
 "data": {"farmer_id": "F004", "village": "Hunsur", "acres": 2.15, "lat": 12.3124, "lon": 76.54645,
          "crops": ["ragi"], "loans": 2, "costly_loans": 2, "dashboard": "/dashboard?fid=F004"}}
```

Events: `farmer_registered`, `pool_joined`, `pool_ordered`, `delivery_paid`, `delivery_refused`. No phone numbers are sent. Optional: set `N8N_WEBHOOK_KEY` on the server; it is sent as the `X-BeleSaala-Key` header, and an IF node in n8n can check it.
