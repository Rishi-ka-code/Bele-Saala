"""Understanding short farmer replies: numbers in any script, crop and month names."""
from __future__ import annotations

import re

from belesaala.data.crops import CROPS, MONTHS

_DIGITS = str.maketrans("೦೧೨೩೪೫೬೭೮೯०१२३४५६७८९", "01234567890123456789")
_WORDS = {"half": 0.5, "ardha": 0.5, "ಅರ್ಧ": 0.5, "आधा": 0.5, "one": 1, "ondu": 1, "ಒಂದು": 1, "एक": 1,
          "two": 2, "eradu": 2, "ಎರಡು": 2, "दो": 2, "three": 3, "mooru": 3, "ಮೂರು": 3, "तीन": 3,
          "four": 4, "naalku": 4, "ನಾಲ್ಕು": 4, "चार": 4, "five": 5, "aidu": 5, "ಐದು": 5, "पांच": 5, "पाँच": 5,
          "zero": 0, "none": 0, "no": 0, "illa": 0, "ಇಲ್ಲ": 0, "नहीं": 0, "nahi": 0}
_MULT = {"lakh": 100000, "lac": 100000, "ಲಕ್ಷ": 100000, "लाख": 100000, "k": 1000, "thousand": 1000,
         "saavira": 1000, "ಸಾವಿರ": 1000, "हज़ार": 1000, "हजार": 1000}

CROP_ALIASES = {"rice": "paddy", "bhatta": "paddy", "dhan": "paddy", "kabbu": "sugarcane", "ganna": "sugarcane",
                "cane": "sugarcane", "jola": "maize", "makka": "maize", "corn": "maize", "finger millet": "ragi"}


def number(text: str) -> float | None:
    s = text.lower().translate(_DIGITS).replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*([a-zಅ-ೞऀ-ॿ]+)?", s)
    if m:
        v = float(m.group(1))
        unit = (m.group(2) or "").strip()
        for k, mult in _MULT.items():
            if unit.startswith(k):
                v *= mult
        return v
    for w, v in _WORDS.items():
        if re.search(rf"(^|\s){re.escape(w)}($|\s)", s):
            for k, mult in _MULT.items():
                if k in s:
                    return v * mult
            return float(v)
    return None


def crop(text: str) -> str | None:
    s = text.strip().lower()
    for key, c in CROPS.items():
        if s == key or any(s == n.lower() for n in c["names"].values()) or key in s:
            return key
    for alias, key in CROP_ALIASES.items():
        if alias in s:
            return key
    return None


def month(text: str) -> int | None:
    s = text.strip().lower()
    for names in MONTHS.values():
        for i, n in enumerate(names):
            if s.startswith(n.lower()[:3]) and len(s) >= 3 or s == n.lower():
                return i + 1
    v = number(s)
    return int(v) if v and 1 <= v <= 12 else None
