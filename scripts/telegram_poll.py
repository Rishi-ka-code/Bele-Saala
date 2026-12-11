"""Local Telegram bridge: long-poll Telegram and forward every update to the local server's webhook.

Use it when the server has no public HTTPS URL (laptop dev, or as the demo fallback if AWS is down).
Telegram allows either a webhook or polling, never both, so this deletes the webhook first;
re-run set_webhook after you go back to the deployed server.

    .venv/bin/uvicorn belesaala.api:app --port 8000      # terminal 1
    .venv/bin/python scripts/telegram_poll.py              # terminal 2
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from belesaala import config  # noqa: E402
from belesaala.channels import telegram  # noqa: E402

LOCAL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/telegram/webhook"


def forward(update: dict) -> None:
    headers = {"Content-Type": "application/json"}
    if config.TELEGRAM_WEBHOOK_SECRET:   # the local server checks it like the deployed one
        headers["X-Telegram-Bot-Api-Secret-Token"] = config.TELEGRAM_WEBHOOK_SECRET
    req = urllib.request.Request(LOCAL, json.dumps(update).encode(), headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        r.read()


def main() -> None:
    if not telegram.available():
        sys.exit("TELEGRAM_BOT_TOKEN is not set in .env")
    telegram._call("deleteWebhook", {"drop_pending_updates": False})
    me = telegram._call("getMe", {})["result"]
    print(f"Polling @{me['username']} -> {LOCAL}  (Ctrl+C to stop)", flush=True)
    offset = 0
    while True:
        try:
            ups = telegram._call("getUpdates", {"offset": offset, "timeout": 15})["result"]
        except Exception as e:  # network blips: wait and retry
            print("poll error:", e, flush=True)
            time.sleep(3)
            continue
        for u in ups:
            offset = u["update_id"] + 1
            kind = "callback" if "callback_query" in u else "message"
            text = (u.get("message") or {}).get("text", "")
            print(f"<- {kind} {text[:40]!r}", flush=True)
            try:
                forward(u)
            except Exception as e:
                print("forward error:", e, flush=True)


if __name__ == "__main__":
    main()
