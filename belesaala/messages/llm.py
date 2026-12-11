"""AI layer: answers the farmer's free questions, grounded on engine facts.
Claude (Anthropic API) when ANTHROPIC_API_KEY is set, otherwise IBM Granite on watsonx.ai. A fact-check rejects any reply
containing a rupee amount or percentage that is not in the facts."""
from __future__ import annotations

import json
import re
import time
import urllib.request

from belesaala import net

from belesaala import config

_token: dict = {}


def _iam_token() -> str:
    if _token.get("exp", 0) > time.time() + 60:
        return _token["v"]
    body = f"grant_type=urn:ibm:params:oauth:grant-type:apikey&apikey={config.WATSONX_API_KEY}".encode()
    req = urllib.request.Request("https://iam.cloud.ibm.com/identity/token", body,
                                 {"Content-Type": "application/x-www-form-urlencoded"})
    with net.urlopen(req, 20) as r:
        d = json.load(r)
    _token.update(v=d["access_token"], exp=d["expiration"])
    return d["access_token"]


def _watsonx() -> bool:
    return bool(config.WATSONX_API_KEY and config.WATSONX_PROJECT_ID)


def provider() -> str | None:
    """LLM_PROVIDER picks one; 'auto' prefers Claude. A provider without its keys counts as off."""
    want = config.LLM_PROVIDER
    if want == "claude":
        return "claude" if config.ANTHROPIC_API_KEY else None
    if want == "watsonx":
        return "watsonx" if _watsonx() else None
    return "claude" if config.ANTHROPIC_API_KEY else "watsonx" if _watsonx() else None


def available() -> bool:
    return provider() is not None


SYSTEM = ("You are BELE-SAALA, a kind farm and money advisor for small farmers in Karnataka. "
          "Answer in {lang_name}, in at most 3 short sentences a farmer can understand when spoken aloud. "
          "Use ONLY numbers from FACTS. If FACTS do not cover the question, say you will check and get back. "
          "Never shame the farmer. If he talks about hopelessness or self-harm, gently give Tele-MANAS 14416.")
LANG_NAME = {"en": "simple English", "hi": "simple Hindi", "kn": "simple Kannada"}


def ask(question: str, facts: dict, lang: str) -> str | None:
    p = provider()
    if p is None:
        return None
    system = SYSTEM.format(lang_name=LANG_NAME.get(lang, "English"))
    user = f"FACTS: {json.dumps(facts, ensure_ascii=False)}\n\nQUESTION: {question}"
    text = _claude(system, user) if p == "claude" else _granite(system, user)
    return text if text and numbers_ok(text, facts) else None


def _claude(system: str, user: str) -> str | None:
    import anthropic
    try:
        client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY, timeout=30.0)
        # Server-side refusal fallback exists for Opus/Sonnet/Fable, not Haiku.
        fb = {} if "haiku" in config.ANTHROPIC_MODEL else {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}
        r = client.beta.messages.create(
            model=config.ANTHROPIC_MODEL, max_tokens=2000,
            output_config={"effort": "low"},            # short spoken answers: keep it fast
            system=system, messages=[{"role": "user", "content": user}], **fb)
    except anthropic.APIError as e:
        print(f"[llm] claude failed: {e}")
        return None
    if r.stop_reason == "refusal":
        return None
    return "".join(b.text for b in r.content if b.type == "text").strip() or None


def _granite(system: str, user: str) -> str | None:
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    body = json.dumps({"model_id": config.WATSONX_MODEL, "project_id": config.WATSONX_PROJECT_ID,
                       "messages": msgs, "max_tokens": 250, "temperature": 0.2}).encode()
    req = urllib.request.Request(f"{config.WATSONX_URL}/ml/v1/text/chat?version=2024-10-08", body,
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {_iam_token()}"})
    try:
        with net.urlopen(req, 30) as r:
            text = json.load(r)["choices"][0]["message"]["content"].strip()
    except Exception as e:                       # noqa: BLE001
        print(f"[llm] watsonx failed: {e}")
        return None
    return text


_NUM = re.compile(r"(?:₹|rs\.?\s?)\s?([\d,]+)|(\d+(?:\.\d+)?)\s?%", re.I)


def numbers_ok(text: str, facts: dict) -> bool:
    """Every rupee amount / percentage in the reply must be (close to) a number in the facts."""
    known = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", json.dumps(facts))]
    for m in _NUM.finditer(text):
        pct = m.group(1) is None
        v = float((m.group(1) or m.group(2)).replace(",", ""))
        tol = (lambda k: 0.5) if pct else (lambda k: max(100, 0.02 * k))
        if not any(abs(v - k) <= tol(k) for k in known):
            return False
    return True
