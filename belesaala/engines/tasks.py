"""A farmer's to-do list: EMI due, sowing coming, pay the wholesaler at delivery...
He can close a task from any channel: ✅ in the Mini App or Telegram, or by saying it ("EMI kattide",
"ho gaya", "done") in a chat, a voice note or on the AI call. Each one is logged in his memory."""
from __future__ import annotations

import time
import uuid

from belesaala import db

FARMER_CANNOT_CLOSE = ("pay",)   # the wholesaler confirms these at delivery

DONE_WORDS = ("done", "paid", "finished", "completed", "did it", "ok done",
              "ಆಯ್ತು", "ಆಯಿತು", "ಮುಗಿ", "ಕಟ್ಟಿದ", "ಕಟ್ಟಿದೆ", "ಕಟ್ಟಿದ್ದೇನೆ", "ಮಾಡಿದ", "ಕೊಟ್ಟಿದ", "ಬಿತ್ತಿದ",
              "हो गया", "हो गई", "कर दिया", "कर दी", "चुका", "भर दिया", "भर दी", "दे दिया", "जमा कर")
KIND_WORDS = {
    "emi": ("emi", "instal", "loan", "kanthu", "ಕಂತು", "ಸಾಲ", "किस्त", "कर्ज", "क़र्ज़", "लोन"),
    "emi_soon": ("loan", "ಸಾಲ", "कर्ज", "क़र्ज़", "लोन"),
    "sowing": ("sow", "seed", "fertili", "ಬಿತ್ತ", "ಬೀಜ", "ಗೊಬ್ಬರ", "बुव", "बीज", "खाद"),
    "rain": ("spray", "ಸಿಂಪ", "ಔಷಧ", "छिड़क", "स्प्रे", "दवा"),
}


def add(farmer_id: str, key: str, kind: str, title: str) -> dict | None:
    """New task, or None if he already has one with this key (so a daily run never repeats it)."""
    tid = uuid.uuid4().hex[:8]
    n = db.run("INSERT OR IGNORE INTO tasks (id, farmer_id, key, kind, title, created_at) VALUES (?,?,?,?,?,?)",
               (tid, farmer_id, key, kind, title, time.time()))
    return get(tid) if n else None


def by_key(farmer_id: str, key: str) -> dict | None:
    rows = db.q("SELECT * FROM tasks WHERE farmer_id=? AND key=?", (farmer_id, key))
    return rows[0] if rows else None


def get(tid: str) -> dict | None:
    rows = db.q("SELECT * FROM tasks WHERE id=?", (tid,))
    return rows[0] if rows else None


def for_farmer(farmer_id: str, limit: int = 20) -> list[dict]:
    return db.q("SELECT * FROM tasks WHERE farmer_id=? ORDER BY status='done', created_at DESC LIMIT ?", (farmer_id, limit))


def open_for(farmer_id: str) -> list[dict]:
    return db.q("SELECT * FROM tasks WHERE farmer_id=? AND status='open' ORDER BY created_at", (farmer_id,))


def mark_sent(tid: str) -> None:
    db.run("UPDATE tasks SET sent=1 WHERE id=?", (tid,))


def complete(tid: str, farmer_id: str, via: str, note: str | None = None) -> dict | None:
    db.run("UPDATE tasks SET status='done', done_at=?, done_via=?, note=? WHERE id=? AND farmer_id=?",
           (time.time(), via, note, tid, farmer_id))
    return get(tid)


def reopen(farmer_id: str, key: str) -> None:
    db.run("UPDATE tasks SET status='open', done_at=NULL, done_via=NULL, note=NULL WHERE farmer_id=? AND key=?",
           (farmer_id, key))


def says_done(text: str) -> bool:
    t = (text or "").lower()
    return any(w in t for w in DONE_WORDS)


def match(farmer_id: str, text: str) -> tuple[dict | None, list[dict]]:
    """Which open task is he talking about? (task, []) if clear; (None, candidates) if not."""
    cands = [t for t in open_for(farmer_id) if t["kind"] not in FARMER_CANNOT_CLOSE]
    if not cands:
        return None, []
    low = (text or "").lower()
    hits = [t for t in cands if any(w in low for w in KIND_WORDS.get(t["kind"], ()))
            or any(len(w) > 3 and w.lower() in low for w in t["title"].split())]
    if len(hits) == 1:
        return hits[0], []
    if len(cands) == 1:
        return cands[0], []
    return None, hits or cands
