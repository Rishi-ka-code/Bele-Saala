"""Group purchase ("Buy together"): farmers of one district who need the same item in the same month
pool their orders to reach a wholesaler's minimum order and get the wholesale price.

No money moves through BELE-SAALA and nobody pays in advance. Joining a pool is a commitment. When the pool
reaches the wholesaler's minimum order (moq) the order goes straight to the wholesaler ("ordered"). The
wholesaler delivers to each farmer and collects the money at delivery (cash or UPI), marking each one on a
private delivery sheet. When nobody is pending any more the pool is "delivered".
"""
from __future__ import annotations

import datetime as dt
import secrets
import time
import uuid

from belesaala import db
from belesaala.data.catalog import ADVICE, DEMO_POOL_SEED, ITEMS, SUPPLIERS, WHY, item_name, supplier_for, unit_name
from belesaala.data.crops import CROPS
from belesaala.data.crops import crop_name, month_name
from belesaala.models import Farmer

STATUSES = ("open", "ordered", "delivered", "cancelled")
PAY = ("pending", "paid", "refused")
HORIZON_MONTHS = 6          # suggest pools for needs up to 6 months ahead
ORDER_DAYS_BEFORE = 7       # orders close a week before the month the item is needed


def inr(n: float) -> str:
    """₹1,23,456 (Indian grouping, exact rupees)."""
    n = int(round(n))
    s, sign = str(abs(n)), "-" if n < 0 else ""
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        s = ",".join(([head] if head else []) + parts) + "," + tail
    return f"{sign}₹{s}"


def deadline(need_month: str) -> dt.date:
    y, m = map(int, need_month.split("-"))
    return dt.date(y, m, 1) - dt.timedelta(days=ORDER_DAYS_BEFORE)


def _next_need(today: dt.date, month: int) -> str | None:
    """The next 'YYYY-MM' for this month whose order deadline has not passed, within the horizon."""
    for y in (today.year, today.year + 1):
        nm = f"{y}-{month:02d}"
        if deadline(nm) >= today:
            ahead = (y - today.year) * 12 + month - today.month
            return nm if ahead <= HORIZON_MONTHS else None
    return None


def needs(farmer: Farmer, today: dt.date) -> list[dict]:
    """What this farmer will need soon, from his crop plans: [{item, need_month, qty, why}]."""
    out: dict[tuple, dict] = {}
    for plan in farmer.plans:
        for item, it in ITEMS.items():
            if plan.crop not in it["crops"]:
                continue
            month = plan.sowing_month if it["need"] == "sowing" else plan.harvest_month
            nm = _next_need(today, month)
            if not nm:
                continue
            qty = round(it["per_acre"] * plan.acres, 1) if "per_acre" in it else it["per_farmer"]
            why = WHY[it["need"]][farmer.lang].format(crop=crop_name(plan.crop, farmer.lang),
                                                       month=month_name(month, farmer.lang))
            why = why[:1].upper() + why[1:] + ". " + advice(item, plan, farmer.lang)
            k = (item, nm)
            if k in out and "per_acre" in it:
                out[k]["qty"] = round(out[k]["qty"] + qty, 1)
            else:
                out.setdefault(k, {"item": item, "need_month": nm, "qty": qty, "why": why})
    return list(out.values())


def advice(item: str, plan, lang: str) -> str:
    """Why this item helps him, tied to the plan coach's advice (seed rate etc.)."""
    rates = CROPS[plan.crop]["seed_kg_per_acre"] if plan else {}
    rate = rates.get(plan.method) if plan and plan.method in rates else next(iter(rates.values()), "")
    return ADVICE[item][lang].format(rate=rate)


# ------------------------------------------------------------------ pools
def ensure(item: str, district: str, need_month: str) -> dict:
    rows = db.q("SELECT * FROM pools WHERE item=? AND district=? AND need_month=?", (item, district, need_month))
    if not rows:
        seed_qty, seed_members = DEMO_POOL_SEED.get((item, district, need_month), (0, 0))
        db.run("INSERT OR IGNORE INTO pools (id, item, district, need_month, seed_qty, seed_members, created_at) "
               "VALUES (?,?,?,?,?,?,?)", (uuid.uuid4().hex[:8], item, district, need_month, seed_qty, seed_members, time.time()))
        rows = db.q("SELECT * FROM pools WHERE item=? AND district=? AND need_month=?", (item, district, need_month))
    return summary(rows[0])


def reset_demo_pools() -> None:
    """Demo reset: put the seeded demo pools back to their seed (open, the paper-register farmers only),
    e.g. after a rehearsal ordered one or after the catalog's prices / minimum orders changed."""
    for (item, district, month), (qty, n) in DEMO_POOL_SEED.items():
        rows = db.q("SELECT id FROM pools WHERE item=? AND district=? AND need_month=?", (item, district, month))
        if rows:
            db.run("DELETE FROM pool_members WHERE pool_id=?", (rows[0]["id"],))
            db.run("UPDATE pools SET seed_qty=?, seed_members=?, status='open', token=NULL, supplier=NULL, ordered_at=NULL WHERE id=?",
                   (qty, n, rows[0]["id"]))


def summary(p: dict) -> dict:
    it = ITEMS[p["item"]]
    members = db.q("SELECT farmer_id, qty, via, joined_at, pay_status, pay_mode, amount, delivered_at FROM pool_members "
                   "WHERE pool_id=? ORDER BY joined_at", (p["id"],))
    total = round(p["seed_qty"] + sum(m["qty"] for m in members), 2)
    return {**p, "members": members, "total_qty": total, "member_count": p["seed_members"] + len(members),
            "moq": it["moq"], "fill": min(1.0, round(total / it["moq"], 3)), "unit": it["unit"],
            "mrp": it["mrp"], "pool_price": it["pool"], "saving_per_unit": it["mrp"] - it["pool"], "price_source": it.get("source"),
            "name": it["names"]["en"], "deadline": str(deadline(p["need_month"])),
            "supplier_name": SUPPLIERS[p["supplier"]]["name"] if p.get("supplier") in SUPPLIERS else None}


def get(pid: str) -> dict | None:
    rows = db.q("SELECT * FROM pools WHERE id=?", (pid,))
    return summary(rows[0]) if rows else None


def all_pools() -> list[dict]:
    return [summary(r) for r in db.q("SELECT * FROM pools ORDER BY need_month, item")]


def joined_by(farmer_id: str) -> list[dict]:
    return [summary(r) for r in db.q("SELECT p.* FROM pools p JOIN pool_members m ON m.pool_id=p.id "
                                     "WHERE m.farmer_id=? ORDER BY p.need_month", (farmer_id,))]


def for_farmer(farmer: Farmer, today: dt.date) -> list[dict]:
    """Pools he could join (from his crop plans) plus every pool he is in, with his own numbers."""
    out, seen = [], set()
    for n in needs(farmer, today):
        p = ensure(n["item"], farmer.district, n["need_month"])
        seen.add(p["id"])
        out.append(personal(p, farmer, n["qty"], n["why"]))
    for p in joined_by(farmer.id):
        if p["id"] not in seen:
            mine = next(m for m in p["members"] if m["farmer_id"] == farmer.id)
            out.append(personal(p, farmer, mine["qty"], None))
    return out


def personal(p: dict, farmer: Farmer, suggested: float, why: str | None) -> dict:
    mine = next((m for m in p["members"] if m["farmer_id"] == farmer.id), None)
    qty = mine["qty"] if mine else suggested
    d = None
    if mine and p["status"] in ("ordered", "delivered"):
        d = {"status": mine["pay_status"], "pay_mode": mine["pay_mode"],
             "amount": round(mine["amount"] if mine["amount"] is not None else mine["qty"] * p["pool_price"])}
    pub = {k: v for k, v in p.items() if k not in ("members", "token", "seed_qty", "seed_members")}
    return {**pub, "label": item_name(p["item"], farmer.lang), "unit_label": unit_name(p["item"], farmer.lang),
            "suggested_qty": suggested, "my_qty": mine["qty"] if mine else 0, "joined": bool(mine), "why": why,
            "my_saving": round(qty * p["saving_per_unit"]), "my_cost": round(qty * p["pool_price"]),
            "my_delivery": d, "supplier": {"name": p["supplier_name"]} if p.get("supplier_name") else None}


def join(pid: str, farmer_id: str, qty: float, via: str, today: dt.date) -> dict:
    p = get(pid)
    if not p:
        raise KeyError("pool not found")
    if p["status"] != "open":
        raise ValueError("this group order is already closed")
    if today > deadline(p["need_month"]):
        raise ValueError("the order date for this group has passed")
    if not qty or qty <= 0:
        raise ValueError("quantity must be more than 0")
    db.run("INSERT INTO pool_members (pool_id, farmer_id, qty, joined_at, via) VALUES (?,?,?,?,?) "
           "ON CONFLICT (pool_id, farmer_id) DO UPDATE SET qty=excluded.qty, via=excluded.via",
           (pid, farmer_id, float(qty), time.time(), via))
    after = get(pid)
    filled_now = after["total_qty"] >= after["moq"]
    if filled_now:
        after = place_order(pid)          # full: the order goes straight to the wholesaler
    return {"pool": after, "filled_now": filled_now}


def leave(pid: str, farmer_id: str) -> dict:
    p = get(pid)
    if not p:
        raise KeyError("pool not found")
    if p["status"] != "open":
        raise ValueError("the order is already with the wholesaler")
    db.run("DELETE FROM pool_members WHERE pool_id=? AND farmer_id=?", (pid, farmer_id))
    return get(pid)


def remove_member(farmer_id: str) -> None:
    """Demo reset of one farmer: drop him from every pool; a pool that is no longer full reopens."""
    for p in joined_by(farmer_id):
        db.run("DELETE FROM pool_members WHERE pool_id=? AND farmer_id=?", (p["id"], farmer_id))
        after = get(p["id"])
        if after["total_qty"] < after["moq"]:
            db.run("UPDATE pools SET status='open', token=NULL, supplier=NULL, ordered_at=NULL WHERE id=?", (p["id"],))
            db.run("UPDATE pool_members SET pay_status='pending', pay_mode=NULL, amount=NULL, delivered_at=NULL "
                   "WHERE pool_id=?", (p["id"],))


def place_order(pid: str) -> dict:
    """Lock the pool and hand it to its wholesaler: price fixed, each member's amount fixed, a private sheet link."""
    p = get(pid)
    token = p.get("token") or secrets.token_urlsafe(16)
    db.run("UPDATE pools SET status='ordered', supplier=?, token=?, ordered_at=? WHERE id=?",
           (supplier_for(p["item"]), token, time.time(), pid))
    db.run("UPDATE pool_members SET amount = qty * ?, pay_status='pending' WHERE pool_id=?", (p["pool_price"], pid))
    return get(pid)


def by_token(token: str) -> dict | None:
    rows = db.q("SELECT * FROM pools WHERE token=?", (token,)) if token else []
    return summary(rows[0]) if rows else None


def mark(pid: str, farmer_id: str, pay_status: str, pay_mode: str | None) -> dict:
    """The wholesaler marks one farmer at delivery: paid (cash / upi), refused, or back to pending.
    When nobody is pending any more, the pool is delivered."""
    if pay_status not in PAY:
        raise ValueError(f"status must be one of {PAY}")
    if pay_status == "paid" and pay_mode not in ("cash", "upi"):
        raise ValueError("pay_mode must be cash or upi")
    n = db.run("UPDATE pool_members SET pay_status=?, pay_mode=?, delivered_at=? WHERE pool_id=? AND farmer_id=?",
               (pay_status, pay_mode if pay_status == "paid" else None,
                time.time() if pay_status != "pending" else None, pid, farmer_id))
    if not n:
        raise KeyError("farmer not in this order")
    p = get(pid)
    pending = any(m["pay_status"] == "pending" for m in p["members"])
    if not pending and p["status"] == "ordered":
        db.run("UPDATE pools SET status='delivered' WHERE id=?", (pid,))
    elif pending and p["status"] == "delivered":
        db.run("UPDATE pools SET status='ordered' WHERE id=?", (pid,))
    return get(pid)


# ------------------------------------------------------------------ words
STATUS_TAIL = {
    "open": {"en": "", "hi": "", "kn": ""},
    "ordered": {"en": " 🚚 Ordered from the wholesaler: pay him at delivery (cash or UPI).",
                "hi": " 🚚 थोक विक्रेता को ऑर्डर गया: डिलीवरी पर उसे भुगतान करें (नकद या UPI)।",
                "kn": " 🚚 ಸಗಟು ವ್ಯಾಪಾರಿಗೆ ಆರ್ಡರ್ ಹೋಗಿದೆ: ಡೆಲಿವರಿ ಆದಾಗ ಅವರಿಗೆ ಹಣ ಕೊಡಿ (ನಗದು ಅಥವಾ UPI)."},
    "delivered": {"en": " 📦 Delivered.", "hi": " 📦 डिलीवर हो गया।", "kn": " 📦 ಡೆಲಿವರಿ ಆಗಿದೆ."},
    "cancelled": {"en": " Cancelled.", "hi": " रद्द।", "kn": " ರದ್ದಾಗಿದೆ."},
}
LINE = {
    "en": "{label}: {pool} per {unit} together (alone {mrp}). {total:g} of {moq:g} {unit} · {n} farmers. "
          "Your {qty:g} {unit}: you save {save}. Order by {deadline}.",
    "hi": "{label}: मिलकर {pool} प्रति {unit} (अकेले {mrp})। {moq:g} में से {total:g} {unit} · {n} किसान। "
          "आपके {qty:g} {unit}: {save} बचत। {deadline} तक जुड़ें।",
    "kn": "{label}: ಒಟ್ಟಾಗಿ ಒಂದು {unit} ಗೆ {pool} (ಒಬ್ಬರೇ ಆದರೆ {mrp}). {moq:g} ರಲ್ಲಿ {total:g} {unit} · {n} ರೈತರು. "
          "ನಿಮ್ಮ {qty:g} {unit}: {save} ಉಳಿತಾಯ. {deadline} ರೊಳಗೆ ಸೇರಿ.",
}


def line(p: dict, lang: str) -> str:
    """One pool, as personal() returns it, in one sentence for chat or voice."""
    qty = p["my_qty"] or p["suggested_qty"]
    d = dt.date.fromisoformat(p["deadline"])
    return LINE[lang].format(label=p["label"], pool=inr(p["pool_price"]), mrp=inr(p["mrp"]), unit=p["unit_label"],
                             total=p["total_qty"], moq=p["moq"], n=p["member_count"], qty=qty,
                             save=inr(qty * p["saving_per_unit"]),
                             deadline=f"{d.day} {month_name(d.month, lang)}") + STATUS_TAIL[p["status"]][lang]
