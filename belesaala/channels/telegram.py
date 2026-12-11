"""Telegram Bot API (stand-in for WhatsApp in the demo; same message flow)."""
from __future__ import annotations

import json
import urllib.request

from belesaala import net

from belesaala import config


def _call(method: str, payload: dict) -> dict:
    req = urllib.request.Request(f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/{method}",
                                 json.dumps(payload).encode(), {"Content-Type": "application/json"})
    with net.urlopen(req, 20) as r:
        return json.load(r)


def available() -> bool:
    return bool(config.TELEGRAM_BOT_TOKEN)


def send(chat_id: int, text: str, ack_id: str | None = None, ack_label: str = "✅") -> dict:
    payload = {"chat_id": chat_id, "text": text}
    if ack_id:
        payload["reply_markup"] = {"inline_keyboard": [[{"text": ack_label, "callback_data": f"ack:{ack_id}"}]]}
    return _call("sendMessage", payload)


def ask_contact(chat_id: int, text: str) -> dict:
    return _call("sendMessage", {"chat_id": chat_id, "text": text, "reply_markup": {
        "keyboard": [[{"text": "📱 Share phone number", "request_contact": True}]],
        "one_time_keyboard": True, "resize_keyboard": True}})


def ask_location(chat_id: int, text: str, button: str, later: str) -> dict:
    """Reply keyboard: one tap sends the phone's GPS position (Telegram asks the farmer for permission)."""
    return _call("sendMessage", {"chat_id": chat_id, "text": text, "reply_markup": {
        "keyboard": [[{"text": button, "request_location": True}], [{"text": later}]],
        "one_time_keyboard": True, "resize_keyboard": True}})


def send_clear(chat_id: int, text: str) -> dict:
    """Message that also takes away a reply keyboard (location / phone buttons) once it has been used."""
    return _call("sendMessage", {"chat_id": chat_id, "text": text, "reply_markup": {"remove_keyboard": True}})


def answer_callback(callback_id: str, text: str = "👍") -> dict:
    return _call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text})


def set_webhook(url: str) -> dict:
    body = {"url": url, "allowed_updates": ["message", "callback_query"]}
    if config.TELEGRAM_WEBHOOK_SECRET:   # Telegram then sends it as X-Telegram-Bot-Api-Secret-Token on every update
        body["secret_token"] = config.TELEGRAM_WEBHOOK_SECRET
    return _call("setWebhook", body)


def download(file_id: str) -> bytes:
    path = _call("getFile", {"file_id": file_id})["result"]["file_path"]
    with net.urlopen(f"https://api.telegram.org/file/bot{config.TELEGRAM_BOT_TOKEN}/{path}", 60) as r:
        return r.read()


def send_buttons(chat_id: int, text: str, rows: list[list[dict]]) -> dict:
    """Message with inline buttons. A button is {"text", "callback_data"} or {"text", "web_app": {"url"}}."""
    return _call("sendMessage", {"chat_id": chat_id, "text": text, "reply_markup": {"inline_keyboard": rows}})


def set_menu_button(url: str, text: str = "🛒 Market") -> dict:
    """The bot's menu button opens the Mini App (needs an https URL)."""
    return _call("setChatMenuButton", {"menu_button": {"type": "web_app", "text": text, "web_app": {"url": url}}})
