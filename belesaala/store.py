"""Tiny JSON-file store for alerts and Telegram links (swap for PostgreSQL later)."""
from __future__ import annotations

import json
import threading
import time
import uuid

from belesaala import config

_lock = threading.Lock()


def _load() -> dict:
    if config.STATE_FILE.exists():
        return json.loads(config.STATE_FILE.read_text())
    return {"alerts": {}, "telegram": {}, "sessions": {}}


def _save(s: dict) -> None:
    config.STATE_FILE.write_text(json.dumps(s, ensure_ascii=False, indent=1))


def link_telegram(farmer_id: str, chat_id: int) -> None:
    with _lock:
        s = _load(); s["telegram"][farmer_id] = chat_id; _save(s)


def telegram_chat(farmer_id: str) -> int | None:
    return _load()["telegram"].get(farmer_id)


def new_alert(farmer_id: str, kind: str, lines: list[str], channel: str) -> dict:
    a = {"id": uuid.uuid4().hex[:10], "farmer_id": farmer_id, "kind": kind, "lines": lines,
         "channel": channel, "sent_at": time.time(), "acked": False, "escalated": False}
    with _lock:
        s = _load(); s["alerts"][a["id"]] = a; _save(s)
    return a


def update_alert(alert_id: str, **kw) -> dict | None:
    with _lock:
        s = _load(); a = s["alerts"].get(alert_id)
        if a:
            a.update(kw); _save(s)
        return a


def alerts() -> list[dict]:
    return list(_load()["alerts"].values())


def set_session(chat_id: int, sess: dict | None) -> None:
    with _lock:
        s = _load(); s.setdefault("sessions", {})
        if sess is None:
            s["sessions"].pop(str(chat_id), None)
        else:
            s["sessions"][str(chat_id)] = sess
        _save(s)


def get_session(chat_id: int) -> dict | None:
    return _load().get("sessions", {}).get(str(chat_id))


def chat_farmer(chat_id: int) -> str | None:
    return next((fid for fid, c in _load()["telegram"].items() if c == chat_id), None)


def reset() -> None:
    with _lock:
        _save({"alerts": {}, "telegram": {}, "sessions": {}})


def reset_farmer(farmer_id: str) -> None:
    """Drop one farmer's alerts and chat session (half-finished /plan or /loan); keep the Telegram link."""
    with _lock:
        s = _load()
        s["alerts"] = {k: a for k, a in s["alerts"].items() if a["farmer_id"] != farmer_id}
        chat = s["telegram"].get(farmer_id)
        if chat is not None:
            s.setdefault("sessions", {}).pop(str(chat), None)
        _save(s)


def forget_farmer(farmer_id: str) -> None:
    """Drop everything kept about one farmer: alerts, chat session and the Telegram link."""
    reset_farmer(farmer_id)
    with _lock:
        s = _load(); s["telegram"].pop(farmer_id, None); _save(s)
