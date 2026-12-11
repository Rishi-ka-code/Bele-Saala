"""SQLite store for what has to be remembered per farmer: an event log (what he did or said, on which
channel), his tasks, and group purchases (pools). One file next to farmers.json; stdlib only.

Every chat message, voice-agent tool call, task done, pool joined and payment at delivery is logged here,
and the most recent entries go back into the facts for the next chat answer or phone call."""
from __future__ import annotations

import sqlite3
import threading
import time

from belesaala import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, farmer_id TEXT NOT NULL, at REAL NOT NULL,
  via TEXT NOT NULL, kind TEXT NOT NULL, text TEXT NOT NULL, ref TEXT);
CREATE INDEX IF NOT EXISTS events_farmer ON events (farmer_id, at);
CREATE TABLE IF NOT EXISTS tasks (
  id TEXT PRIMARY KEY, farmer_id TEXT NOT NULL, key TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open', created_at REAL, done_at REAL, done_via TEXT, note TEXT,
  sent INTEGER NOT NULL DEFAULT 0,
  UNIQUE (farmer_id, key));
CREATE TABLE IF NOT EXISTS pools (
  id TEXT PRIMARY KEY, item TEXT NOT NULL, district TEXT NOT NULL, need_month TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open',
  seed_qty REAL NOT NULL DEFAULT 0, seed_members INTEGER NOT NULL DEFAULT 0, created_at REAL,
  supplier TEXT, token TEXT, ordered_at REAL,
  UNIQUE (item, district, need_month));
CREATE TABLE IF NOT EXISTS pool_members (
  pool_id TEXT NOT NULL, farmer_id TEXT NOT NULL, qty REAL NOT NULL, joined_at REAL, via TEXT,
  pay_status TEXT NOT NULL DEFAULT 'pending', pay_mode TEXT, amount REAL, delivered_at REAL,
  PRIMARY KEY (pool_id, farmer_id));
"""

_lock = threading.RLock()
_ready: set[str] = set()


def _con() -> sqlite3.Connection:
    path = str(config.DB_FILE)
    con = sqlite3.connect(path, timeout=10)
    con.row_factory = sqlite3.Row
    if path not in _ready:
        con.executescript(SCHEMA)
        _ready.add(path)
    return con


def q(sql: str, args: tuple = ()) -> list[dict]:
    with _lock:
        con = _con()
        try:
            return [dict(r) for r in con.execute(sql, args).fetchall()]
        finally:
            con.close()


def run(sql: str, args: tuple = ()) -> int:
    """Execute a write; returns the number of rows changed."""
    with _lock:
        con = _con()
        try:
            cur = con.execute(sql, args)
            con.commit()
            return cur.rowcount
        finally:
            con.close()


# ------------------------------------------------------------------ memory
def log(farmer_id: str, via: str, kind: str, text: str, ref: str | None = None) -> None:
    """via: telegram | call | app | wholesaler | dashboard | system. kind: said, task_done, joined, paid, ..."""
    run("INSERT INTO events (farmer_id, at, via, kind, text, ref) VALUES (?,?,?,?,?,?)",
        (farmer_id, time.time(), via, kind, (text or "")[:500], ref))


def recent(farmer_id: str, n: int = 10) -> list[dict]:
    return q("SELECT at, via, kind, text FROM events WHERE farmer_id=? ORDER BY at DESC, id DESC LIMIT ?", (farmer_id, n))


# ------------------------------------------------------------------ resets (demo)
def reset() -> None:
    with _lock:
        for t in ("events", "tasks", "pool_members", "pools"):
            run(f"DELETE FROM {t}")
