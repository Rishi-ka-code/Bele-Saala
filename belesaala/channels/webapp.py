"""Telegram Mini App sign-in. Telegram signs the user's data (initData) with the bot token, so the server
knows which Telegram user opened the page without any password.
https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
import urllib.parse

MAX_AGE = 24 * 3600


def verify(init_data: str, bot_token: str, now: float | None = None) -> dict | None:
    """The Telegram user ({"id", "first_name", ...}) if init_data is genuine and fresh, else None."""
    if not init_data or not bot_token:
        return None
    pairs = dict(urllib.parse.parse_qsl(init_data, keep_blank_values=True))
    got = pairs.pop("hash", "")
    check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    want = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(want, got):
        return None
    if (now or time.time()) - int(pairs.get("auth_date", "0") or 0) > MAX_AGE:
        return None
    try:
        return json.loads(pairs.get("user", "null"))
    except ValueError:
        return None


def sign(fields: dict, bot_token: str) -> str:
    """Build valid initData (tests and local checks)."""
    check = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    return urllib.parse.urlencode({**fields, "hash": hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()})
