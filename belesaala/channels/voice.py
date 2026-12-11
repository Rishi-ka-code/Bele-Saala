"""AI phone call through an ElevenLabs conversational agent on a Twilio number.

The agent's prompt (set in the ElevenLabs dashboard) should say: speak in
{{language}}, read {{script}} first, then answer questions using only {{facts}}.
"""
from __future__ import annotations

import json
import urllib.request

from belesaala import net

from belesaala import config

OUTBOUND_URL = "https://api.elevenlabs.io/v1/convai/twilio/outbound-call"   # VERIFY against current ElevenLabs docs


def available() -> bool:
    return bool(config.ELEVENLABS_API_KEY and config.ELEVENLABS_AGENT_ID and config.ELEVENLABS_PHONE_NUMBER_ID)


def call(to_number: str, script: list[str], lang: str, facts: dict | None = None) -> dict:
    body = {
        "agent_id": config.ELEVENLABS_AGENT_ID,
        "agent_phone_number_id": config.ELEVENLABS_PHONE_NUMBER_ID,
        "to_number": to_number,
        "conversation_initiation_client_data": {"dynamic_variables": {
            "language": {"en": "English", "hi": "Hindi", "kn": "Kannada"}.get(lang, "English"),
            "script": " ".join(script),
            "facts": json.dumps(facts or {}, ensure_ascii=False)[:3000],
        }},
    }
    req = urllib.request.Request(OUTBOUND_URL, json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "xi-api-key": config.ELEVENLABS_API_KEY})
    with net.urlopen(req, 30) as r:
        return json.load(r)
