"""Loan card / passbook photo -> draft loan. OCR (RapidOCR, runs on CPU) + simple field rules.
The farmer always confirms the draft before it is saved."""
from __future__ import annotations

import re

LENDER_HINTS = [("microfin", "mfi"), ("micro fin", "mfi"), ("spandana", "mfi"), ("ujjivan", "mfi"), ("credit access", "mfi"),
                ("grameen", "mfi"), ("sangha", "coop_crop"), ("pacs", "coop_crop"), ("co-op", "coop_crop"),
                ("cooperative", "coop_crop"), ("kisan credit", "kcc"), ("kcc", "kcc"), ("bank", "bank_term"), ("shg", "shg")]


def ocr(image_path: str) -> str | None:
    try:
        from rapidocr_onnxruntime import RapidOCR    # pip install rapidocr_onnxruntime
    except ImportError:
        return None
    result, _ = RapidOCR()(image_path)
    return "\n".join(r[1] for r in (result or []))


def _amount_after(text: str, words: tuple[str, ...]) -> int | None:
    for line in text.lower().splitlines():
        if any(w in line for w in words):
            nums = [n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", line)]
            nums = [float(n) for n in nums if float(n) >= 100]
            if nums:
                return int(max(nums))
    return None


def parse(text: str) -> dict:
    low = text.lower()
    kind = next((k for hint, k in LENDER_HINTS if hint in low), "other")
    lender = next((l.strip() for l in text.splitlines() if l.strip() and not re.search(r"\d{3}", l)), "Lender")[:40]
    rate = None
    m = re.search(r"(?:roi|rate|interest)[^\d]{0,25}(\d{1,2}(?:\.\d+)?)\s*%", low) or re.search(r"(\d{1,2}(?:\.\d+)?)\s*%", low)
    if m:
        rate = float(m.group(1))
    principal = _amount_after(text, ("loan amount", "sanction", "disburs", "principal", "amount"))
    emi = _amount_after(text, ("emi", "instal", "installment", "weekly", "monthly"))
    tenure = re.search(r"(\d{1,3})\s*(?:months|month|emis|instal)", low)
    return {"lender": lender, "kind": kind, "principal": principal, "annual_rate": rate, "emi": emi,
            "months": int(tenure.group(1)) if tenure else None,
            "schedule": "monthly" if emi else "bullet"}
