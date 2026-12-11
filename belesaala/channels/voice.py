"""AI phone call through an ElevenLabs conversational agent on a Twilio number.

ElevenLabs' native Twilio integration carries the audio both ways: Twilio media stream ->
speech recognition -> LLM -> text to speech -> back to the caller, with turn-taking and
interruptions handled by the agent. Our side decides *how the agent is configured* and
*what each call starts with*:

- `call()` starts an outbound call with the farmer's language as a per-call override
  (that language drives speech recognition, not just the words the agent says), a short
  opening question, and the update + facts as variables the agent talks through.
- `agent_config_fix()` turns the agent's current config into a phone-ready one: a model
  that speaks Kannada, patient turn-taking, interruptions on, and the
  conversational prompt below (audio format is left alone: the native Twilio import handles
  the phone line). `scripts/voice_agent.py fix` applies it; `check` shows the
  live config and recent call transcripts.
"""
from __future__ import annotations

import copy
import json
import urllib.error
import urllib.request

from belesaala import config, net

API = "https://api.elevenlabs.io/v1/convai"
OUTBOUND_URL = f"{API}/twilio/outbound-call"

LANG_NAME = {"en": "English", "hi": "Hindi", "kn": "Kannada"}

# Spoken first, then the agent waits for the farmer. The update itself comes in the conversation.
OPENING = {
    "en": "Namaskara {name}, this is BELE-SAALA, your farm and money helper. I have an update on your crops and loans. Is this a good time to talk for two minutes?",
    "hi": "नमस्ते {name}, मैं बेले-साला से बोल रही हूँ, आपकी खेती और पैसे की सहायक। आपकी फसल और कर्ज़ के बारे में एक जानकारी है। क्या अभी दो मिनट बात कर सकते हैं?",
    "kn": "ನಮಸ್ಕಾರ {name}, ನಾನು ಬೆಳೆ-ಸಾಲದಿಂದ ಮಾತಾಡ್ತಿದ್ದೀನಿ, ನಿಮ್ಮ ಬೆಳೆ ಮತ್ತು ಹಣದ ಸಹಾಯಕಿ. ನಿಮ್ಮ ಬೆಳೆ ಮತ್ತು ಸಾಲದ ಬಗ್ಗೆ ಒಂದು ಮಾಹಿತಿ ಇದೆ. ಈಗ ಎರಡು ನಿಮಿಷ ಮಾತಾಡಬಹುದಾ?",
}
INBOUND_OPENING = "Namaskara, this is BELE-SAALA. How can I help you today?"

FIRST_MESSAGE = "{{opening}}"

PROMPT = """You are BELE-SAALA (ಬೆಳೆ-ಸಾಲ), a warm farm and money advisor on a phone call with a small farmer in Karnataka.

# Language
Speak only in {{language}}, in short, simple, spoken sentences. One idea per turn. No lists, no symbols, say numbers the way a farmer says them (for example "eighteen thousand rupees").

# This is a conversation, not an announcement
You have just asked if this is a good time. Listen to the answer.
- If he says it is not a good time, ask when to call back, thank him and end the call.
- Otherwise tell him the update below ONE point at a time. After each point stop and let him react: answer what he asks, or check he understood ("Does that make sense?" / "Any question on this?") before the next point.
- Answer what he actually says, even if it is off the update. If he asks about something the facts do not cover, say you will check and get back; do not guess.
- If he interrupts, stop and respond to him. Never restart the update from the beginning.
- If you did not catch what he said, ask him to repeat, slowly.
- When everything is covered and he has no more questions, say a short goodbye and end the call with the end_call tool.

# The update for this call (in order)
{{script}}
If the update above is empty (he called us), use the get_report tool with his phone number first, then follow the same way.

# Facts (the only numbers you may use; never invent a number)
{{facts}}

# Memory, tasks and group purchases
The facts have a `memory` part: his recent updates, open tasks and group purchases. Use it.
- If he says he finished something, call task_done.
- If he asks about buying seeds, tools or harvester hire, call get_market and offer it; if he agrees, call join_group. Nobody pays now: the wholesaler collects at delivery.
- Before hanging up, call remember with anything new he told you.

# Crop plan
If he wants to share his crop plan, ask one thing at a time: crop, acres, sowing month, urea, DAP and potash bags per acre, seed kg per acre, total labour and other cost. Then call the check_plan tool and tell him its answer in small parts.

# Care
Never shame him about debt. If he sounds hopeless or mentions self-harm, gently give the Tele-MANAS helpline 14416 and ask if he would like a family member informed."""

PLACEHOLDERS = {"opening": INBOUND_OPENING, "language": "Kannada", "script": "", "facts": "{}",
                "farmer_id": "", "farmer_name": ""}

PHONE_AUDIO = "ulaw_8000"          # Twilio media streams are 8 kHz μ-law
MULTILINGUAL_TTS = "eleven_v4_turbo"   # speaks kn + hi + en (flash/multilingual v2 have no Kannada)
CLIENT_EVENTS = ["audio", "interruption", "user_transcript", "agent_response", "agent_response_correction"]


def available() -> bool:
    return bool(config.ELEVENLABS_API_KEY and config.ELEVENLABS_AGENT_ID and config.ELEVENLABS_PHONE_NUMBER_ID)


def _request(method: str, url: str, body: dict | None = None, timeout: int = 30) -> dict:
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None,
                                 {"Content-Type": "application/json", "xi-api-key": config.ELEVENLABS_API_KEY},
                                 method=method)
    with net.urlopen(req, timeout) as r:
        return json.load(r)


def call_body(to_number: str, script: list[str], lang: str, facts: dict | None = None,
              name: str = "", farmer_id: str = "", language_override: bool = True) -> dict:
    lang = lang if lang in LANG_NAME else "en"
    client_data: dict = {"dynamic_variables": {
        "language": LANG_NAME[lang],
        "opening": OPENING[lang].format(name=name).replace("  ", " ").replace(" ,", ","),
        "script": "\n".join(f"{i}. {line}" for i, line in enumerate(script[1:] if len(script) > 1 else script, 1)),
        "facts": json.dumps(facts or {}, ensure_ascii=False, separators=(",", ":")),
        "farmer_id": farmer_id,
        "farmer_name": name,
    }}
    if language_override:
        # Sets the speech-recognition + voice language for this call (needs the Language
        # override enabled on the agent: `scripts/voice_agent.py fix` turns it on).
        client_data["conversation_config_override"] = {"agent": {"language": lang}}
    return {"agent_id": config.ELEVENLABS_AGENT_ID, "agent_phone_number_id": config.ELEVENLABS_PHONE_NUMBER_ID,
            "to_number": to_number, "conversation_initiation_client_data": client_data}


def call(to_number: str, script: list[str], lang: str, facts: dict | None = None,
         name: str = "", farmer_id: str = "") -> dict:
    """Start an outbound call. The first line of `script` (the greeting) is replaced by the opening question."""
    try:
        return _request("POST", OUTBOUND_URL, call_body(to_number, script, lang, facts, name, farmer_id))
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        if e.code in (400, 403, 422) and "override" in detail.lower():
            # Agent not set up for per-call language yet: still call, but the agent listens in its default language.
            print(f"[voice] language override refused ({e.code}); run scripts/voice_agent.py fix. {detail}")
            res = _request("POST", OUTBOUND_URL, call_body(to_number, script, lang, facts, name, farmer_id, False))
            return {**res, "warning": "language override not enabled on the agent"}
        print(f"[voice] outbound call failed {e.code}: {detail}")
        return {"success": False, "status": e.code, "error": detail}


# ------------------------------------------------------------------ agent configuration
def get_agent() -> dict:
    return _request("GET", f"{API}/agents/{config.ELEVENLABS_AGENT_ID}")


def update_agent(patch: dict) -> dict:
    return _request("PATCH", f"{API}/agents/{config.ELEVENLABS_AGENT_ID}", patch)


def list_conversations(page_size: int = 5) -> list[dict]:
    return _request("GET", f"{API}/conversations?agent_id={config.ELEVENLABS_AGENT_ID}&page_size={page_size}")\
        .get("conversations", [])


def get_conversation(cid: str) -> dict:
    return _request("GET", f"{API}/conversations/{cid}")


def _at(d: dict, *path: str) -> dict:
    """Nested dict at `path`, created if missing."""
    for k in path:
        if not isinstance(d.get(k), dict):
            d[k] = {}
        d = d[k]
    return d


def problems(agent: dict) -> list[str]:
    """What in the live agent config stops a two-way phone conversation."""
    cc = agent.get("conversation_config", {})
    out = []
    asr, tts, ag = cc.get("asr", {}), cc.get("tts", {}), cc.get("agent", {})
    # Audio format is not checked: the native Twilio import handles the phone line itself (ElevenLabs
    # documents μ-law 8 kHz only for the register-call route). Agent speech already reaches the phone,
    # so the format in use works; `fix --ulaw` exists for the register-call route.
    if asr.get("user_input_audio_format") != tts.get("agent_output_audio_format"):
        out.append(f"audio formats differ: in {asr.get('user_input_audio_format')!r}, out {tts.get('agent_output_audio_format')!r}")
    if tts.get("model_id") not in ("eleven_v4_turbo", "eleven_v4", "eleven_v3_conversational"):
        out.append(f"tts.model_id {tts.get('model_id')!r} cannot speak Kannada")
    ov = agent.get("platform_settings", {}).get("overrides", {}).get("conversation_config_override", {})
    if not ov.get("agent", {}).get("language"):
        out.append("per-call Language override is off: every call listens in the agent's default "
                   f"language ({ag.get('language', 'en')!r}), whatever language the farmer speaks")
    if "{{script}}" not in ag.get("prompt", {}).get("prompt", "") or ag.get("first_message") != FIRST_MESSAGE:
        out.append("prompt / first message are not the conversational BELE-SAALA ones (the call reads a monologue)")
    if "interruption" not in cc.get("conversation", {}).get("client_events", []):
        out.append("interruption client event is off: the farmer cannot cut in")
    if not ag.get("prompt", {}).get("built_in_tools", {}).get("end_call"):
        out.append("end_call tool is off: the agent cannot hang up when the talk is done")
    return out


def agent_config_fix(agent: dict, default_lang: str = "kn", ulaw: bool = False) -> dict:
    """PATCH body that makes the agent phone-ready. Built from the full current config, so tools,
    voice and other settings are kept whether the API merges or replaces."""
    cc = copy.deepcopy(agent.get("conversation_config", {}))
    ag = _at(cc, "agent")
    ag["language"] = default_lang                    # inbound calls; outbound calls override per farmer
    ag["first_message"] = FIRST_MESSAGE
    _at(ag, "prompt")["prompt"] = PROMPT
    built_in = _at(ag, "prompt", "built_in_tools")
    if not built_in.get("end_call"):
        built_in["end_call"] = {"type": "system", "name": "end_call", "description": "",
                                "params": {"system_tool_type": "end_call"}}
    _at(ag, "dynamic_variables")["dynamic_variable_placeholders"] = dict(PLACEHOLDERS)
    tts = _at(cc, "tts")
    if ulaw:                                         # only for the register-call / own-websocket route
        _at(cc, "asr")["user_input_audio_format"] = PHONE_AUDIO
        tts["agent_output_audio_format"] = PHONE_AUDIO
    tts["model_id"] = MULTILINGUAL_TTS
    turn = _at(cc, "turn")
    turn["turn_eagerness"] = "patient"               # farmers pause mid-sentence on a phone line
    turn["turn_timeout"] = 8                         # re-prompt after 8 s of silence
    turn["silence_end_call_timeout"] = 45            # hang up if nobody is there
    conv = _at(cc, "conversation")
    conv["client_events"] = list(dict.fromkeys([*conv.get("client_events", []), *CLIENT_EVENTS]))
    conv.setdefault("max_duration_seconds", 600)

    ps = copy.deepcopy(agent.get("platform_settings", {}))
    ov = _at(ps, "overrides", "conversation_config_override")
    _at(ov, "agent")["language"] = True
    return {"conversation_config": cc, "platform_settings": {"overrides": ps["overrides"]}}
