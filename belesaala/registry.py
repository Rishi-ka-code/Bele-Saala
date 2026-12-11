"""Farmer registry: JSON file (one per deployment). Seeded with the demo farmer."""
from __future__ import annotations

import json
import threading
from dataclasses import asdict

from belesaala import config
from belesaala.data.demo import FARMERS as DEMO
from belesaala.models import CropPlan, Farmer, Loan, Plot

_lock = threading.Lock()


def from_dict(d: dict) -> Farmer:
    d = dict(d)
    d["loans"] = [Loan(**x) for x in d.get("loans", [])]
    d["plans"] = [CropPlan(**x) for x in d.get("plans", [])]
    d["plots"] = [Plot(**{**x, "polygon": [tuple(p) for p in x["polygon"]] if x.get("polygon") else None})
                  for x in d.get("plots", [])]
    return Farmer(**d)


def _load() -> dict[str, dict]:
    if not config.FARMERS_FILE.exists():
        seed = {fid: asdict(make()) for fid, make in DEMO.items()}
        config.FARMERS_FILE.write_text(json.dumps(seed, ensure_ascii=False, indent=1))
    return json.loads(config.FARMERS_FILE.read_text())


def _save(data: dict) -> None:
    config.FARMERS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=1))


def all_farmers() -> list[Farmer]:
    return [from_dict(d) for d in _load().values()]


def get(fid: str) -> Farmer | None:
    d = _load().get(fid)
    return from_dict(d) if d else None


def by_phone(phone: str) -> Farmer | None:
    tail = "".join(c for c in phone if c.isdigit())[-10:]
    return next((f for f in all_farmers() if "".join(c for c in f.phone if c.isdigit()).endswith(tail)), None)


def save(f: Farmer) -> Farmer:
    with _lock:
        data = _load(); data[f.id] = asdict(f); _save(data)
    return f


def new_id() -> str:
    ids = [int(k[1:]) for k in _load() if k[1:].isdigit()]
    return f"F{(max(ids) + 1) if ids else 1:03d}"


def reset_demo() -> None:
    with _lock:
        if config.FARMERS_FILE.exists():
            config.FARMERS_FILE.unlink()
        _load()


def reset_one(fid: str) -> Farmer | None:
    """Put one demo farmer (F001-F003) back to its seed data; every other farmer is untouched."""
    make = DEMO.get(fid)
    if not make:
        return None
    f = make()
    with _lock:
        data = _load(); data[fid] = asdict(f); _save(data)
    return f


def delete(fid: str) -> bool:
    """Remove a farmer (not the demo farmers): used to clear test registrations."""
    if fid in DEMO:
        return False
    with _lock:
        data = _load()
        if fid not in data:
            return False
        del data[fid]; _save(data)
    return True
