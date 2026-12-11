# n8n workflows

n8n is BELE-SAALA's clock. The server decides who gets what and sends it; n8n calls the server on a schedule, with an execution log the FPO can see, pause or change without a programmer. Every request carries the `X-Cron-Key` header (the `CRON_KEY` from the server's `.env`), so nobody else can trigger mass messages or calls.

Server address in the files (and in the live workflows): `https://16-178-148-109.sslip.io`. `https://khaosplus.xyz` reaches the same server and works too.

| File | Status | Trigger | What it does |
|---|---|---|---|
| `daily_alerts.json` | **Active** | Every day, 07:00 IST | `POST /alerts/daily`: report to every farmer whose meter isn't "safe" (Telegram, or an AI call if he has no Telegram; unfinished sign-ups are skipped). Then `POST /reminders/run`: EMI, sowing (with a soil-test shopping list) and spray-before-rain reminders, each sent once as a task. |
| `unread_to_call.json` | **Active** | Every 15 min | `POST /alerts/escalate`: a Telegram alert unopened for 2 hours (`ESCALATE_AFTER_MIN`) becomes an ElevenLabs AI phone call, one per farmer, only with his call consent. |
| `events_to_fpo.json` | Optional, **not used** | Webhook (the server calls it) | Would forward each event (farmer registered, joined a group, order placed, paid, refused) to an FPO Telegram chat. Not needed: the FPO's live feed is the **Activity** panel on [`/fpo`](https://khaosplus.xyz/fpo). |

## Set up (5 minutes)

1. n8n → **Workflows → Import from file** → pick `daily_alerts.json`, then `unread_to_call.json`.
2. In each HTTP Request node, replace `PASTE-CRON_KEY-FROM-.env` in the `X-Cron-Key` header with the server's `CRON_KEY`. Never paste it anywhere else.
3. **Publish / Activate** both workflows.
4. Test safely: in each HTTP node add `?dry_run=true` to the end of the URL, press **Execute workflow**, and check that every node turns green with `1 item` (a `401` means the key is wrong). Then **remove `?dry_run=true`** and publish. Without it, **Execute workflow sends real messages and places real calls.**

## On pitch day

- Leave **daily_alerts** active. If it ran at 07:00, reset the demo farmers before the pitch: `POST /demo/reset?fid=F001` (and `F002`), so no Telegram alert is sitting unread.
- **Pause unread_to_call** (toggle it off) for the length of the pitch, so no call rings on stage. Show it in the editor instead. **Switch it back on afterwards.**
- **Watch the cost:** a farmer *not* linked to Telegram gets reminders as calls, one per reminder. Twilio is a trial: it only calls verified numbers.

## Optional: events_to_fpo

Only if an FPO wants events in a Telegram chat as well as on `/fpo`:

1. Import `events_to_fpo.json`. In "Tell the FPO on Telegram", create a Telegram credential with the bot token, and set the chat id of the coordinator.
2. Copy the Webhook node's **Production URL**, activate the workflow.
3. On the server: add `N8N_WEBHOOK_URL=<that URL>` (optional `N8N_WEBHOOK_KEY`, sent as `X-BeleSaala-Key`) to `/opt/belesaala/.env`, then `docker compose up -d`.

The event the server sends (no phone numbers):

```json
{"event": "farmer_registered", "at": 1797002612,
 "text": "🧑‍🌾 New farmer Manjunath (Hunsur) registered as F004: 2.15 acres, ragi, 2 loan(s).",
 "data": {"farmer_id": "F004", "village": "Hunsur", "acres": 2.15, "lat": 12.3124, "lon": 76.54645,
          "crops": ["ragi"], "loans": 2, "costly_loans": 2, "dashboard": "/dashboard?fid=F004"}}
```

Events: `farmer_registered`, `pool_joined`, `pool_ordered`, `delivery_paid`, `delivery_refused`.
