"""Outgoing events for n8n: when N8N_WEBHOOK_URL is set, every event (farmer registered, joined a group,
group order placed, paid at delivery, ...) is POSTed there as JSON, so the FPO can route it in n8n (Telegram,
Google Sheet, email) without touching this server. Fire-and-forget: a slow or broken n8n never blocks a farmer."""
from __future__ import annotations

import json
import threading
import time
import urllib.request

from belesaala import config, net

sent: list[dict] = []   # last events, for tests and /health debugging


def _post(url: str, body: dict) -> None:
    try:
        req = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode(), method="POST",
                                     headers={"Content-Type": "application/json"})
        if config.N8N_WEBHOOK_KEY:
            req.add_header("X-BeleSaala-Key", config.N8N_WEBHOOK_KEY)
        net.urlopen(req, timeout=8).close()
    except Exception as e:  # noqa: BLE001
        print(f"[n8n] event {body['event']} not delivered: {type(e).__name__}")


def emit(event: str, text: str, **data) -> dict:
    body = {"event": event, "at": int(time.time()), "text": text, "data": data}
    sent.append(body); del sent[:-50]
    if config.N8N_WEBHOOK_URL:
        threading.Thread(target=_post, args=(config.N8N_WEBHOOK_URL, body), daemon=True).start()
    return body
