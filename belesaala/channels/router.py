"""One brain, two doors: Telegram/WhatsApp if the farmer is online, AI call if not.
An online alert that is not acknowledged within ESCALATE_AFTER_MIN becomes a call."""
from __future__ import annotations

import time

from belesaala import config, store
from belesaala.channels import telegram, voice
from belesaala.messages.compose import t


def deliver(farmer, kind: str, lines: list[str], facts: dict | None = None, dry_run: bool = False) -> dict:
    chat = farmer.telegram_chat_id or store.telegram_chat(farmer.id)
    channel = "telegram" if chat else ("call" if farmer.consent_calls else "none")
    alert = store.new_alert(farmer.id, kind, lines, channel)
    if dry_run:
        return {**alert, "dry_run": True}
    if channel == "telegram" and telegram.available():
        telegram.send(chat, "\n\n".join(lines) + "\n\n" + t("ack", farmer.lang), ack_id=alert["id"])
    elif channel == "call" and voice.available():
        res = voice.call(farmer.phone, lines, farmer.lang, facts, name=farmer.name, farmer_id=farmer.id)
        store.update_alert(alert["id"], call=res)
    else:
        store.update_alert(alert["id"], note=f"{channel} not configured; printed only")
        print(f"[router] ({channel} not configured) would send to {farmer.name}:\n  " + "\n  ".join(lines))
    return alert


def escalate(get_farmer, now: float | None = None, dry_run: bool = False, get_facts=None) -> list[dict]:
    """Called on a schedule (n8n cron): unacknowledged chat alerts -> phone call."""
    now = now or time.time()
    done = []
    called = set()  # one call per farmer per run: several unread alerts must not ring his phone several times
    for a in sorted(store.alerts(), key=lambda x: -x["sent_at"]):
        if a["channel"] == "telegram" and not a["acked"] and not a["escalated"] \
                and now - a["sent_at"] > config.ESCALATE_AFTER_MIN * 60:
            farmer = get_farmer(a["farmer_id"])
            if farmer and farmer.consent_calls:
                if a["farmer_id"] in called:
                    store.update_alert(a["id"], escalated=True, escalated_at=now)
                    continue
                called.add(a["farmer_id"])
                if not dry_run and voice.available():
                    # the agent needs the facts too, so it can answer his questions on the call
                    call = voice.call(farmer.phone, a["lines"], farmer.lang, get_facts(farmer) if get_facts else None,
                                      name=farmer.name, farmer_id=farmer.id)
                    store.update_alert(a["id"], call=call)
                store.update_alert(a["id"], escalated=True, escalated_at=now)
                done.append(a)
    return done
