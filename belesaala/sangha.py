"""Sangha (ಸಂಘ): the community layer on top of the engines. Group purchases, tasks and per-farmer memory,
reachable from every door: the Telegram bot, the Telegram Mini App, the AI phone call, and the wholesaler's
delivery sheet. Every action is logged in the farmer's memory (db.events) and fed back into the facts the
chat AI and the call agent answer from, so the next conversation knows what he already did and said."""
from __future__ import annotations

import datetime as dt
import hashlib

from belesaala import config, db, hooks, store
from belesaala.channels import telegram
from belesaala.data.catalog import ITEMS, SYNONYMS, item_name, unit_name
from belesaala.engines import pools, reminders, tasks
from belesaala.models import Farmer

# ------------------------------------------------------------------ words
JOINED = {"en": "✅ You joined the {item} group: {qty:g} {unit} at {price} each, {total} in all. You save {save}. "
                "Nothing to pay now: you pay the wholesaler when it reaches you.",
          "hi": "✅ आप {item} समूह में जुड़ गए: {qty:g} {unit}, {price} प्रति, कुल {total}। {save} की बचत। "
                "अभी कुछ नहीं देना: सामान पहुँचने पर थोक विक्रेता को दें।",
          "kn": "✅ ನೀವು {item} ಗುಂಪಿಗೆ ಸೇರಿದ್ದೀರಿ: {qty:g} {unit}, ಒಂದಕ್ಕೆ {price}, ಒಟ್ಟು {total}. {save} ಉಳಿತಾಯ. "
                "ಈಗ ಏನೂ ಕೊಡಬೇಕಿಲ್ಲ: ಸಾಮಾನು ಬಂದಾಗ ಸಗಟು ವ್ಯಾಪಾರಿಗೆ ಕೊಡಿ."}
JOINED_TAIL = {"en": " I will tell you when the group is full.", "hi": " समूह पूरा होने पर बताऊँगा।",
               "kn": " ಗುಂಪು ಪೂರ್ಣವಾದಾಗ ತಿಳಿಸುತ್ತೇನೆ."}
FULL = {"en": "✅ The {item} group purchase is full ({n} farmers). The order has gone to the wholesaler. "
              "Nothing to pay now: keep {amount} ready and pay him when it reaches you (cash or UPI).",
        "hi": "✅ {item} की सामूहिक ख़रीद पूरी हुई ({n} किसान)। ऑर्डर थोक विक्रेता को चला गया। "
              "अभी कुछ नहीं देना: {amount} तैयार रखें, सामान पहुँचने पर उसे दें (नकद या UPI)।",
        "kn": "✅ {item} ಗುಂಪು ಖರೀದಿ ಪೂರ್ಣವಾಯಿತು ({n} ರೈತರು). ಆರ್ಡರ್ ಸಗಟು ವ್ಯಾಪಾರಿಗೆ ಹೋಗಿದೆ. "
              "ಈಗ ಏನೂ ಕೊಡಬೇಕಿಲ್ಲ: {amount} ಸಿದ್ಧವಾಗಿಡಿ, ಸಾಮಾನು ಬಂದಾಗ ಅವರಿಗೆ ಕೊಡಿ (ನಗದು ಅಥವಾ UPI)."}
LEFT = {"en": "You left the {item} group.", "hi": "आप {item} समूह से हट गए।", "kn": "ನೀವು {item} ಗುಂಪಿನಿಂದ ಹೊರಬಂದಿದ್ದೀರಿ."}
PAY_TASK = {"en": "Keep {amount} ready: pay the wholesaler when the {item} ({qty:g} {unit}) reaches you",
            "hi": "{amount} तैयार रखें: {item} ({qty:g} {unit}) पहुँचने पर थोक विक्रेता को दें",
            "kn": "{amount} ಸಿದ್ಧವಾಗಿಡಿ: {item} ({qty:g} {unit}) ಬಂದಾಗ ಸಗಟು ವ್ಯಾಪಾರಿಗೆ ಕೊಡಿ"}
PAID = {"en": "🧾 Received {item} ({qty:g} {unit}). Paid {amount} to {supplier} by {mode}. Saved {save} by buying together.",
        "hi": "🧾 {item} ({qty:g} {unit}) मिल गया। {supplier} को {mode} से {amount} दिए। मिलकर ख़रीदने से {save} बचे।",
        "kn": "🧾 {item} ({qty:g} {unit}) ಬಂದಿದೆ. {supplier} ಅವರಿಗೆ {mode} ಮೂಲಕ {amount} ಕೊಟ್ಟಿದ್ದೀರಿ. ಒಟ್ಟಾಗಿ ಖರೀದಿಸಿ {save} ಉಳಿಯಿತು."}
MODE = {"cash": {"en": "cash", "hi": "नकद", "kn": "ನಗದು"}, "upi": {"en": "UPI", "hi": "UPI", "kn": "UPI"}}
MARKET_HEAD = {"en": "🛒 Buy together with farmers near you. You pay only when it reaches you.",
               "hi": "🛒 पास के किसानों के साथ मिलकर ख़रीदें। सामान पहुँचने पर ही भुगतान।",
               "kn": "🛒 ಹತ್ತಿರದ ರೈತರ ಜೊತೆ ಒಟ್ಟಾಗಿ ಖರೀದಿಸಿ. ಸಾಮಾನು ಬಂದಾಗ ಮಾತ್ರ ಹಣ ಕೊಡಿ."}
MARKET_NONE = {"en": "No group purchase for your crops right now. Send /plan so I know your crops.",
               "hi": "अभी आपकी फसलों के लिए कोई सामूहिक ख़रीद नहीं है। /plan भेजें ताकि मुझे आपकी फसल पता चले।",
               "kn": "ಈಗ ನಿಮ್ಮ ಬೆಳೆಗೆ ಯಾವ ಗುಂಪು ಖರೀದಿಯೂ ಇಲ್ಲ. ನಿಮ್ಮ ಬೆಳೆ ತಿಳಿಯಲು /plan ಕಳುಹಿಸಿ."}
OPEN_APP = {"en": "🛒 Open market", "hi": "🛒 बाज़ार खोलें", "kn": "🛒 ಮಾರುಕಟ್ಟೆ ತೆರೆಯಿರಿ"}
JOIN_BTN = {"en": "➕ Join: {item}", "hi": "➕ जुड़ें: {item}", "kn": "➕ ಸೇರಿ: {item}"}
TASKS_HEAD = {"en": "📝 Your tasks. Tap ✅ when done, or just tell me (\"EMI paid\").",
              "hi": "📝 आपके काम। हो जाने पर ✅ दबाएँ, या बस बताएँ (\"किस्त भर दी\")।",
              "kn": "📝 ನಿಮ್ಮ ಕೆಲಸಗಳು. ಮುಗಿದಾಗ ✅ ಒತ್ತಿ, ಅಥವಾ ಹೇಳಿ (\"ಕಂತು ಕಟ್ಟಿದೆ\")."}
TASKS_NONE = {"en": "No open tasks. 👍", "hi": "कोई बाकी काम नहीं। 👍", "kn": "ಬಾಕಿ ಕೆಲಸ ಇಲ್ಲ. 👍"}
TASK_DONE = {"en": "✅ Noted: \"{title}\" is done.", "hi": "✅ नोट किया: \"{title}\" हो गया।",
             "kn": "✅ ಗುರುತಿಸಿದೆ: \"{title}\" ಮುಗಿದಿದೆ."}
WHICH_TASK = {"en": "Which one is done? Reply with its number:", "hi": "कौन सा काम हुआ? नंबर भेजें:",
              "kn": "ಯಾವುದು ಮುಗಿಯಿತು? ಅದರ ಸಂಖ್ಯೆ ಕಳುಹಿಸಿ:"}
PAY_BY_WHOLESALER = {"en": "The wholesaler marks this when he delivers and you pay him.",
                     "hi": "डिलीवरी पर भुगतान होते ही थोक विक्रेता इसे दर्ज करेगा।",
                     "kn": "ಡೆಲಿವರಿ ಆಗಿ ನೀವು ಹಣ ಕೊಟ್ಟಾಗ ಸಗಟು ವ್ಯಾಪಾರಿ ಇದನ್ನು ಗುರುತಿಸುತ್ತಾರೆ."}


# ------------------------------------------------------------------ helpers
FPO_FEED = "_fpo"   # events.farmer_id of FPO notices: never part of any farmer's memory


def coordinator(text: str, event: str = "fpo_notice", **data) -> None:
    """Tell the FPO / sangha leader (Telegram if set, else the server log), and send the event to n8n."""
    hooks.emit(event, text, **data)
    db.log(FPO_FEED, "system", event, text, data.get("farmer_id"))   # the FPO page's activity feed (/fpo)
    if config.COORDINATOR_CHAT_ID and telegram.available():
        try:
            telegram.send(int(config.COORDINATOR_CHAT_ID), text); return
        except Exception as e:  # noqa: BLE001
            print(f"[sangha] coordinator telegram failed: {type(e).__name__}")
    print(f"[sangha → FPO] {text}")


def tell(f: Farmer, text: str) -> None:
    """A short update to the farmer on Telegram if he is linked. (No phone call for these: the call agent
    reads them from his memory the next time it talks to him.)"""
    chat = f.telegram_chat_id or store.telegram_chat(f.id)
    if chat and telegram.available():
        try:
            telegram.send(chat, text); return
        except Exception as e:  # noqa: BLE001
            print(f"[sangha] telegram to {f.id} failed: {type(e).__name__}")
    print(f"[sangha → {f.name}] {text}")


def sheet_url(p: dict) -> str:
    return f"{config.PUBLIC_URL.rstrip('/')}/deliver/{p['token']}"


def app_url() -> str:
    return config.MARKET_URL or f"{config.PUBLIC_URL.rstrip('/')}/app"


# ------------------------------------------------------------------ pools
def join_pool(farmer: Farmer, pid: str, qty: float | None, via: str, today: dt.date, get_farmer) -> dict:
    p = pools.get(pid)
    if not p:
        raise KeyError("pool not found")
    if not qty:
        sugg = next((x for x in pools.needs(farmer, today) if x["item"] == p["item"]), None)
        qty = sugg["qty"] if sugg else 1
    res = pools.join(pid, farmer.id, float(qty), via, today)
    p = res["pool"]
    name, unit = item_name(p["item"], farmer.lang), unit_name(p["item"], farmer.lang)
    db.log(farmer.id, via, "joined", f"Joined the {p['name']} group purchase: {qty:g} {p['unit']} "
                                     f"at {pools.inr(p['pool_price'])} per {p['unit']}", pid)
    reply = JOINED[farmer.lang].format(item=name, qty=qty, unit=unit, price=pools.inr(p["pool_price"]),
                                       total=pools.inr(qty * p["pool_price"]), save=pools.inr(qty * p["saving_per_unit"]))
    if res["filled_now"]:   # his quantity completed the order
        reply += "\n\n" + FULL[farmer.lang].format(item=name, n=p["member_count"], amount=pools.inr(qty * p["pool_price"]))
        order_placed(p, get_farmer, skip=farmer.id)
    else:
        reply += JOINED_TAIL[farmer.lang]
        coordinator(f"➕ {farmer.name} ({farmer.village or farmer.district}) joined {p['name']} "
                    f"({p['need_month']}): {qty:g} {p['unit']}. Now {p['total_qty']:g}/{p['moq']:g}, {p['member_count']} farmers.",
                    "pool_joined", farmer_id=farmer.id, farmer=farmer.name, pool=p["id"], item=p["item"],
                    qty=qty, total=p["total_qty"], moq=p["moq"])
    return {"reply": reply, "filled_now": res["filled_now"],
            "pool": pools.personal(p, farmer, qty, None)}


def leave_pool(farmer: Farmer, pid: str, via: str) -> str:
    p = pools.leave(pid, farmer.id)
    db.log(farmer.id, via, "left", f"Left the {p['name']} group purchase", pid)
    return LEFT[farmer.lang].format(item=item_name(p["item"], farmer.lang))


def order_placed(p: dict, get_farmer, skip: str | None = None) -> None:
    """A pool just filled and went to its wholesaler: tell the wholesaler (with the delivery sheet), the FPO,
    and every member (what to keep ready). Each member gets a 'pay at delivery' task."""
    amount = sum(m["amount"] or 0 for m in p["members"])
    order = (f"🛒 New order from BELE-SAALA farmers ({p['district']}): {p['name']}, {p['total_qty']:g} {p['unit']}, "
             f"{p['member_count']} farmers, {pools.inr(p['pool_price'])} per {p['unit']}. Needed {p['need_month']}. "
             f"Deliver to each farmer and collect the money at delivery (cash or UPI). "
             f"App farmers' share: {pools.inr(amount)}. Delivery sheet: {sheet_url(p)}")
    sent = False
    if config.SUPPLIER_CHAT_ID and telegram.available():
        try:
            telegram.send(int(config.SUPPLIER_CHAT_ID), order); sent = True
        except Exception as e:  # noqa: BLE001
            print(f"[sangha] supplier telegram failed: {type(e).__name__}")
    if not sent:
        print(f"[sangha → wholesaler] {order}")
    coordinator(f"📦 {p['name']} ({p['district']}, {p['need_month']}) is FULL: {p['total_qty']:g} {p['unit']}, "
                f"{p['member_count']} farmers. Order sent to {p['supplier_name']}"
                + ("" if sent else f" (no wholesaler chat set: forward this link {sheet_url(p)})") + ".",
                "pool_ordered", pool=p["id"], item=p["item"], district=p["district"], total=p["total_qty"],
                farmers=p["member_count"], supplier=p["supplier_name"], amount=amount, sheet=sheet_url(p))
    for m in p["members"]:
        f = get_farmer(m["farmer_id"])
        if not f:
            continue
        amt = pools.inr(m["amount"] or m["qty"] * p["pool_price"])
        item, unit = item_name(p["item"], f.lang), unit_name(p["item"], f.lang)
        db.log(f.id, "system", "pool_ordered", f"{p['name']} group is full; order sent to {p['supplier_name']}; "
                                               f"pay {amt} at delivery", p["id"])
        tasks.add(f.id, f"pay:{p['id']}", "pay", PAY_TASK[f.lang].format(amount=amt, item=item, qty=m["qty"], unit=unit))
        if f.id != skip:
            tell(f, FULL[f.lang].format(item=item, n=p["member_count"], amount=amt))


def delivery_sheet(token: str, get_farmer) -> dict | None:
    """What the wholesaler sees: who gets how much, what to collect, who has paid."""
    p = pools.by_token(token)
    if not p:
        return None
    rows = []
    for m in p["members"]:
        f = get_farmer(m["farmer_id"])
        rows.append({"farmer_id": m["farmer_id"], "name": f.name if f else m["farmer_id"], "village": f.village if f else "",
                     "phone": f.phone if f else "", "qty": m["qty"], "amount": round(m["amount"] or m["qty"] * p["pool_price"]),
                     "status": m["pay_status"], "pay_mode": m["pay_mode"], "delivered_at": m["delivered_at"]})
    tot = lambda st: [r for r in rows if r["status"] == st]
    return {"supplier": {"name": p["supplier_name"]},
            "pool": {k: p[k] for k in ("id", "name", "item", "unit", "district", "need_month", "pool_price", "total_qty",
                                       "member_count", "status", "moq")},
            "other_farmers": {"count": p["seed_members"], "qty": p["seed_qty"],
                              "note": "Farmers who joined through the FPO's paper register, not the app: see the FPO's list."},
            "rows": rows,
            "totals": {"amount_due": sum(r["amount"] for r in rows),
                       "amount_collected": sum(r["amount"] for r in tot("paid")),
                       "paid": len(tot("paid")), "pending": len(tot("pending")), "refused": len(tot("refused"))}}


def record_delivery(token: str, farmer_id: str, status: str, pay_mode: str | None, get_farmer) -> dict:
    """The wholesaler marks a farmer: paid (cash / UPI) or refused. The farmer gets a receipt, his pay task closes,
    the FPO is told. Undo (pending) reopens the task."""
    p = pools.by_token(token)
    if not p:
        raise KeyError("order not found")
    before = next((m for m in p["members"] if m["farmer_id"] == farmer_id), None)
    p = pools.mark(p["id"], farmer_id, status, pay_mode)
    m = next(x for x in p["members"] if x["farmer_id"] == farmer_id)
    f = get_farmer(farmer_id)
    if f and before and (before["pay_status"], before["pay_mode"]) != (status, pay_mode if status == "paid" else None):
        amt = pools.inr(m["amount"] or m["qty"] * p["pool_price"])
        task = tasks.by_key(f.id, f"pay:{p['id']}")
        if status == "paid":
            db.log(f.id, "wholesaler", "paid", f"Received {p['name']} ({m['qty']:g} {p['unit']}); paid {amt} by "
                                               f"{MODE[pay_mode]['en']} to {p['supplier_name']} at delivery", p["id"])
            if task:
                tasks.complete(task["id"], f.id, "wholesaler", note=f"paid {amt} by {MODE[pay_mode]['en']}")
            tell(f, PAID[f.lang].format(item=item_name(p["item"], f.lang), qty=m["qty"], unit=unit_name(p["item"], f.lang),
                                        amount=amt, supplier=p["supplier_name"], mode=MODE[pay_mode][f.lang],
                                        save=pools.inr(m["qty"] * p["saving_per_unit"])))
            coordinator(f"🧾 {f.name} ({f.village}) received {p['name']} and paid {amt} by {MODE[pay_mode]['en']}.",
                        "delivery_paid", farmer_id=f.id, farmer=f.name, pool=p["id"], amount=m["amount"], mode=pay_mode)
        elif status == "refused":
            db.log(f.id, "wholesaler", "refused", f"Did not take the {p['name']} delivery", p["id"])
            if task:
                tasks.complete(task["id"], f.id, "wholesaler", note="not taken at delivery")
            coordinator(f"⚠️ {f.name} ({f.village}) did not take the {p['name']} delivery.",
                        "delivery_refused", farmer_id=f.id, farmer=f.name, pool=p["id"])
        else:                                   # undo
            tasks.reopen(f.id, f"pay:{p['id']}")
            db.log(f.id, "wholesaler", "undo", f"Delivery of {p['name']} marked not done yet", p["id"])
    return delivery_sheet(token, get_farmer)


# ------------------------------------------------------------------ tasks
def _key(kind: str, line: str, today: dt.date) -> str:
    period = today.isoformat() if kind == "rain" else today.strftime("%Y-%m")   # EMI etc.: once a month
    return f"{kind}:{period}:{hashlib.sha1(line.encode()).hexdigest()[:8]}"


def sync_tasks(farmer: Farmer, today: dt.date, rain_days=None) -> list[dict]:
    """Turn this month's reminders into tasks. Returns the tasks not yet sent to him (new or never delivered)."""
    unsent = []
    for kind, line in reminders.due(farmer, today, rain_days):
        key = _key(kind, line, today)
        t = tasks.add(farmer.id, key, kind, line) or tasks.by_key(farmer.id, key)
        if t and not t["sent"] and t["status"] == "open":
            unsent.append(t)
    return unsent


def complete_task(farmer: Farmer, tid: str, via: str, note: str | None = None) -> dict:
    t = tasks.get(tid)
    if not t or t["farmer_id"] != farmer.id:
        raise KeyError("task not found")
    if t["kind"] in tasks.FARMER_CANNOT_CLOSE:
        raise ValueError(PAY_BY_WHOLESALER[farmer.lang])
    if t["status"] != "done":
        t = tasks.complete(tid, farmer.id, via, note)
        db.log(farmer.id, via, "task_done", f"Done: {t['title']}" + (f" ({note})" if note else ""), tid)
    return t


def done_from_words(farmer: Farmer, text: str, via: str) -> str | None:
    """He said something like 'EMI kattide' / 'ho gaya': close the task he means. None = not about a task."""
    if not tasks.says_done(text):
        return None
    t, cands = tasks.match(farmer.id, text)
    if t:
        complete_task(farmer, t["id"], via, note=f"he said: {text[:120]}")
        return TASK_DONE[farmer.lang].format(title=t["title"])
    if cands:   # numbered like /tasks, so "/done 2" means the same task everywhere
        order = [x["id"] for x in tasks.open_for(farmer.id)]
        return WHICH_TASK[farmer.lang] + "\n" + "\n".join(f"/done {order.index(c['id']) + 1} → {c['title']}" for c in cands)
    return None


def done_by_number(farmer: Farmer, n: int, via: str) -> str:
    open_ = tasks.open_for(farmer.id)
    if not 1 <= n <= len(open_):
        return tasks_text(farmer)[0]
    try:
        t = complete_task(farmer, open_[n - 1]["id"], via)
    except ValueError as e:
        return str(e)
    return TASK_DONE[farmer.lang].format(title=t["title"])


def tasks_text(farmer: Farmer) -> tuple[str, list[dict]]:
    open_ = tasks.open_for(farmer.id)
    if not open_:
        return TASKS_NONE[farmer.lang], []
    return TASKS_HEAD[farmer.lang] + "\n\n" + "\n".join(f"{i + 1}. {t['title']}" for i, t in enumerate(open_)), open_


def market_text(farmer: Farmer, today: dt.date) -> tuple[str, list[dict]]:
    ps = [p for p in pools.for_farmer(farmer, today) if p["status"] != "cancelled"]
    if not ps:
        return MARKET_NONE[farmer.lang], []
    return MARKET_HEAD[farmer.lang] + "\n\n" + "\n\n".join(f"{i + 1}. {pools.line(p, farmer.lang)}"
                                                          for i, p in enumerate(ps)), ps


# ------------------------------------------------------------------ "I want a sprayer": market by conversation
WANT = ("want", "need", "buy", "purchase", "get me", "looking for", "price of", "available", "order",
        "ಬೇಕು", "ಖರೀದಿ", "ಕೊಳ್ಳ", "ತಗೊಳ್ಳ", "ಸಿಗುತ್ತ", "ಬೆಲೆ", "चाहिए", "खरीद", "ख़रीद", "लेना", "मिलेगा", "दाम", "कीमत")
MARKET = ("market", "group buy", "buy together", "together", "pool", "ಮಾರುಕಟ್ಟೆ", "ಒಟ್ಟಾಗಿ", "ಗುಂಪು ಖರೀದಿ",
          "बाज़ार", "बाजार", "मिलकर", "सामूहिक")
GENERIC_SEED = ("seed", "ಬೀಜ", "बीज", "beeja", "beej")
YES = ("yes", "y", "ok", "okay", "haan", "ha", "han", "हाँ", "हां", "हा", "ಹೌದು", "ಹೂ", "ಹು", "sari", "ಸರಿ", "join", "ಸೇರಿಸಿ")
NO = ("no", "n", "nahi", "nahin", "नहीं", "ना", "ಬೇಡ", "ಇಲ್ಲ", "illa", "beda")
OFFER = {"en": "🛒 To do this well you will need: {items}. I can get these cheaper together with farmers near you; "
               "you pay only when it reaches you. Reply YES to see the offers.",
         "hi": "🛒 इसके लिए आपको चाहिए: {items}। पास के किसानों के साथ मिलकर यह सस्ता मिल सकता है; "
               "सामान पहुँचने पर ही पैसा। ऑफ़र देखने के लिए हाँ भेजें।",
         "kn": "🛒 ಇದಕ್ಕೆ ನಿಮಗೆ ಬೇಕಾಗುವುದು: {items}. ಹತ್ತಿರದ ರೈತರ ಜೊತೆ ಒಟ್ಟಾಗಿ ಇವು ಕಡಿಮೆ ಬೆಲೆಗೆ ಸಿಗುತ್ತವೆ; "
               "ಸಾಮಾನು ಬಂದಾಗ ಮಾತ್ರ ಹಣ. ಆಫರ್ ನೋಡಲು ಹೌದು ಎಂದು ಕಳುಹಿಸಿ."}
PICK = {"en": "Reply with a number to join (you pay only at delivery), or NO.",
        "hi": "जुड़ने के लिए नंबर भेजें (भुगतान सिर्फ़ डिलीवरी पर), या नहीं।",
        "kn": "ಸೇರಲು ಸಂಖ್ಯೆ ಕಳುಹಿಸಿ (ಹಣ ಡೆಲಿವರಿ ಆದಾಗ ಮಾತ್ರ), ಅಥವಾ ಬೇಡ."}
ONE = {"en": "Reply YES to join with {qty:g} {unit}, or send another number of {unit}.",
       "hi": "{qty:g} {unit} के साथ जुड़ने के लिए हाँ भेजें, या दूसरी संख्या भेजें।",
       "kn": "{qty:g} {unit} ಗೆ ಸೇರಲು ಹೌದು ಎಂದು ಕಳುಹಿಸಿ, ಅಥವಾ ಬೇರೆ ಸಂಖ್ಯೆ ಕಳುಹಿಸಿ."}
ALREADY = {"en": "You are already in this group.", "hi": "आप पहले से इस समूह में हैं।", "kn": "ನೀವು ಈಗಾಗಲೇ ಈ ಗುಂಪಿನಲ್ಲಿದ್ದೀರಿ."}
CLOSED = {"en": "This group has already gone to the wholesaler.", "hi": "यह समूह ऑर्डर हो चुका है।",
          "kn": "ಈ ಗುಂಪಿನ ಆರ್ಡರ್ ಈಗಾಗಲೇ ಹೋಗಿದೆ."}
OK_NO = {"en": "Okay. Send /market any time.", "hi": "ठीक है। कभी भी /market भेजें।", "kn": "ಸರಿ. ಯಾವಾಗ ಬೇಕಾದರೂ /market ಕಳುಹಿಸಿ."}


def find_item(farmer: Farmer, text: str, today: dt.date) -> str | None:
    """The item he is asking for (longest matching word wins; plain 'seed' means the seed for his own crop)."""
    low = (text or "").lower()
    best, best_len = None, 0
    for item, words in SYNONYMS.items():
        for w in words:
            if w in low and len(w) > best_len:
                best, best_len = item, len(w)
    if best and any(g in low for g in GENERIC_SEED) and best_len <= max(len(g) for g in GENERIC_SEED):
        from belesaala.data.crops import CROPS
        named = [c for c, v in CROPS.items() if f"{c}_seed" in ITEMS
                 and any(n.lower() in low for n in list(v["names"].values()) + [c])]
        mine = [n["item"] for n in pools.needs(farmer, today) if n["item"].endswith("_seed")]
        crops = [p.crop for p in farmer.plans]
        best = f"{named[0]}_seed" if named else mine[0] if mine else \
            next((f"{c}_seed" for c in crops if f"{c}_seed" in ITEMS), "paddy_seed")
    return best


def pool_for_item(farmer: Farmer, item: str, today: dt.date) -> dict:
    """His pool for this item (from his crops), else the nearest open one in his district, else start one."""
    mine = [p for p in pools.for_farmer(farmer, today) if p["item"] == item]
    if mine:
        return sorted(mine, key=lambda p: (p["status"] != "open", p["need_month"]))[0]
    for ahead in range(1, pools.HORIZON_MONTHS + 1):
        nm = pools._next_need(today, (today.month - 1 + ahead) % 12 + 1)
        if nm:
            p = pools.ensure(item, farmer.district, nm)
            if p["status"] == "open":
                it = ITEMS[item]
                qty = it.get("per_farmer") or round(it["per_acre"] * (farmer.plots[0].acres if farmer.plots else 1), 1)
                return pools.personal(p, farmer, qty, pools.advice(item, None, farmer.lang) if item != "paddy_seed" else None)
    raise KeyError("no group for this item")


def market_intent(farmer: Farmer, text: str, today: dt.date) -> tuple[str, list[str]] | None:
    """'I want a tarpaulin' / 'ನನಗೆ ಸ್ಪ್ರೇಯರ್ ಬೇಕು' / 'बीज चाहिए' / 'market': (reply, pool ids offered) or None."""
    low = (text or "").lower()
    want = any(w in low for w in WANT)
    market = any(w in low for w in MARKET)
    item = find_item(farmer, text, today)
    if item and (want or market or len(low.split()) <= 3):
        try:
            p = pool_for_item(farmer, item, today)
        except KeyError:
            return MARKET_NONE[farmer.lang], []
        head = pools.line(p, farmer.lang) + (f"\n💡 {p['why']}" if p.get("why") else "")
        if p["joined"]:
            return head + "\n\n" + ALREADY[farmer.lang], []
        if p["status"] != "open":
            return head + "\n\n" + CLOSED[farmer.lang], []
        return head + "\n\n" + ONE[farmer.lang].format(qty=p["suggested_qty"], unit=p["unit_label"]), [p["id"]]
    if market or (want and not item and len(low.split()) <= 6):
        text, ps = market_text(farmer, today)
        open_ = [p for p in ps if p["status"] == "open" and not p["joined"]]
        return (text + ("\n\n" + PICK[farmer.lang] if open_ else "")), [p["id"] for p in ps if p["status"] == "open"]
    return None


def offer_after_advice(farmer: Farmer, today: dt.date) -> tuple[str, list[str]] | None:
    """After his report or plan advice: 'to do this you will need X, Y; reply YES and I'll find them cheaper'."""
    ps = [p for p in pools.for_farmer(farmer, today) if p["status"] == "open" and not p["joined"]]
    if not ps:
        return None
    items = ", ".join(f"{p['label']} ({p['suggested_qty']:g} {p['unit_label']}, {pools.inr(p['my_saving'])} "
                      + {"en": "less", "hi": "कम", "kn": "ಕಡಿಮೆ"}[farmer.lang] + ")" for p in ps)
    return OFFER[farmer.lang].format(items=items), [p["id"] for p in ps]


def answer_offer(farmer: Farmer, sess: dict, text: str, today: dt.date, get_farmer) -> tuple[str | None, dict | None]:
    """He replied to an offer. Returns (reply, next session); reply None = not an answer, handle normally."""
    ans, pids, lang = (text or "").strip().lower().rstrip(".!"), sess["pids"], farmer.lang
    num = ans.replace(",", ".")
    if ans in NO:
        return OK_NO[lang], None
    if len(pids) == 1 and (ans in YES or _isnum(num)):
        qty = float(num) if _isnum(num) else None
        try:
            return join_pool(farmer, pids[0], qty, sess.get("via", "telegram"), today, get_farmer)["reply"], None
        except (KeyError, ValueError) as e:
            return str(e), None
    if ans in YES:                     # several offers: show them numbered
        need = {n["item"]: n["qty"] for n in pools.needs(farmer, today)}
        ps = [pools.personal(p, farmer, need.get(p["item"], 1), None) for p in map(pools.get, pids) if p]
        listing = "\n\n".join(f"{i + 1}. {pools.line(p, lang)}" for i, p in enumerate(ps))
        return listing + "\n\n" + PICK[lang], {**sess, "stage": "pick"}
    if ans.isdigit() and 1 <= int(ans) <= len(pids):
        try:
            return join_pool(farmer, pids[int(ans) - 1], None, sess.get("via", "telegram"), today, get_farmer)["reply"], None
        except (KeyError, ValueError) as e:
            return str(e), None
    return None, None


def _isnum(s: str) -> bool:
    try:
        return float(s) > 0
    except ValueError:
        return False


def suggestions(farmer: Farmer, today: dt.date) -> dict:
    """Group buys to suggest, for the chat AI and the call agent (they offer these; the farmer decides)."""
    return {"market_suggestions": [
        {"number": i + 1, "item": p["name"], "why": p.get("why"), "qty": p["my_qty"] or p["suggested_qty"], "unit": p["unit"],
         "price_together": p["pool_price"], "price_alone": p["mrp"], "his_saving": p["my_saving"],
         "group": f"{p['total_qty']:g}/{p['moq']:g} {p['unit']}, {p['member_count']} farmers", "status": p["status"],
         "joined": p["joined"], "order_by": p["deadline"]}
        for i, p in enumerate(pools.for_farmer(farmer, today))]}


# ------------------------------------------------------------------ memory → facts
def memory(farmer: Farmer, n: int = 8) -> dict:
    """What the chat AI and the call agent should remember about him, newest first."""
    ev = db.recent(farmer.id, n)
    mine = [pools.personal(p, farmer, 0, None) for p in pools.joined_by(farmer.id)]
    return {"memory": {
        "recent_updates": [{"date": dt.datetime.fromtimestamp(e["at"]).strftime("%d %b"), "via": e["via"], "what": e["text"]}
                           for e in ev],
        "open_tasks": [t["title"] for t in tasks.open_for(farmer.id)],
        "group_buys": [{"item": p["name"], "qty": p["my_qty"], "unit": p["unit"], "status": p["status"],
                        "pay_at_delivery": p["my_delivery"]["amount"] if p["my_delivery"] else round(p["my_qty"] * p["pool_price"]),
                        "paid": bool(p["my_delivery"] and p["my_delivery"]["status"] == "paid")} for p in mine],
    }}


def app_me(farmer: Farmer, today: dt.date) -> dict:
    ps = pools.for_farmer(farmer, today)
    sync_tasks(farmer, today)
    joined = [p for p in ps if p["joined"]]
    return {"farmer": {"id": farmer.id, "name": farmer.name, "lang": farmer.lang, "village": farmer.village,
                       "district": farmer.district},
            "pools": ps,
            "tasks": [{"id": t["id"], "title": t["title"], "status": t["status"], "kind": t["kind"]}
                      for t in tasks.for_farmer(farmer.id)],
            "log": [{"at": e["at"], "via": e["via"], "kind": e["kind"], "text": e["text"]} for e in db.recent(farmer.id, 12)],
            "totals": {"saving_joined": sum(p["my_saving"] for p in joined),
                       "to_pay_on_delivery": sum((p["my_delivery"] or {}).get("amount", p["my_cost"]) for p in joined
                                                 if not (p["my_delivery"] and p["my_delivery"]["status"] != "pending"))}}


def reset_farmer(farmer_id: str) -> None:
    pools.remove_member(farmer_id)
    db.run("DELETE FROM events WHERE farmer_id=?", (farmer_id,))
    db.run("DELETE FROM events WHERE farmer_id=? AND ref=?", (FPO_FEED, farmer_id))   # his lines in the FPO feed
    db.run("DELETE FROM tasks WHERE farmer_id=?", (farmer_id,))
