"""Phone-call setup: what each outbound call sends, and how the agent config is made phone-ready.
ElevenLabs' HTTP is captured; nothing leaves the machine."""
import io
import json
import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

from belesaala import config
from belesaala.channels import voice


@pytest.fixture()
def eleven(monkeypatch):
    monkeypatch.setattr(config, "ELEVENLABS_API_KEY", "k")
    monkeypatch.setattr(config, "ELEVENLABS_AGENT_ID", "agent_1")
    monkeypatch.setattr(config, "ELEVENLABS_PHONE_NUMBER_ID", "phnum_1")
    sent, replies = [], []

    class Resp(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): pass

    def urlopen(req, timeout=20):
        body = json.loads(req.data) if req.data else None
        sent.append((req.get_method(), req.full_url, body))
        r = replies.pop(0) if replies else {"success": True, "conversation_id": "c1"}
        if isinstance(r, Exception):
            raise r
        return Resp(json.dumps(r).encode())

    monkeypatch.setattr(voice.net, "urlopen", urlopen)
    return sent, replies


LINES = ["ನಮಸ್ಕಾರ Ramesh, ಇದು ಬೆಳೆ-ಸಾಲ.", "Paddy is average.", "Shortfall of Rs 17,961 in April."]


def test_call_sets_language_for_speech_recognition_and_opens_with_a_question(eleven):
    sent, _ = eleven
    voice.call("+919900000000", LINES, "kn", {"shortfall_amount": 17961}, "Ramesh", "F001")
    method, url, body = sent[0]
    assert (method, url) == ("POST", voice.OUTBOUND_URL)
    cd = body["conversation_initiation_client_data"]
    assert cd["conversation_config_override"] == {"agent": {"language": "kn"}}
    v = cd["dynamic_variables"]
    assert v["language"] == "Kannada" and v["farmer_id"] == "F001"
    assert "Ramesh" in v["opening"] and v["opening"].rstrip().endswith("?")
    # the greeting is replaced by the opening; the rest is numbered for the agent to go through
    assert v["script"] == "1. Paddy is average.\n2. Shortfall of Rs 17,961 in April."
    assert json.loads(v["facts"]) == {"shortfall_amount": 17961}
    assert all(isinstance(x, str) for x in v.values())


def test_call_still_goes_out_when_language_override_is_not_enabled(eleven):
    sent, replies = eleven
    replies.append(urllib.error.HTTPError(voice.OUTBOUND_URL, 400, "bad", {},
                                          io.BytesIO(b'{"detail":"Override for field language is not allowed"}')))
    res = voice.call("+919900000000", LINES, "hi", {}, "Ramesh", "F001")
    assert len(sent) == 2
    assert "conversation_config_override" not in sent[1][2]["conversation_initiation_client_data"]
    assert res["success"] and "warning" in res


def test_other_call_errors_are_reported_not_raised(eleven):
    _, replies = eleven
    replies.append(urllib.error.HTTPError(voice.OUTBOUND_URL, 401, "no", {}, io.BytesIO(b"invalid api key")))
    res = voice.call("+919900000000", LINES, "en")
    assert res["success"] is False and res["status"] == 401


BROKEN_AGENT = {
    "name": "bele",
    "conversation_config": {
        "agent": {"language": "en", "first_message": "{{script}}",
                  "prompt": {"prompt": "Read the script.", "llm": "claude-haiku-5-5",
                             "tools": [{"type": "webhook", "name": "check_plan"}]}},
        "asr": {"user_input_audio_format": "pcm_16000", "provider": "scribe_v3_live"},
        "tts": {"model_id": "eleven_flash_v2", "voice_id": "v1", "agent_output_audio_format": "pcm_16000"},
        "turn": {"turn_timeout": 7, "turn_eagerness": "normal"},
        "conversation": {"client_events": ["audio", "agent_response"], "max_duration_seconds": 600},
    },
    "platform_settings": {"overrides": {"conversation_config_override": {"agent": {"first_message": True}}},
                          "widget": {"variant": "full"}},
}


def test_problems_explain_one_way_calls():
    probs = " | ".join(voice.problems(BROKEN_AGENT))
    for needle in ("Language override", "Kannada", "monologue", "interruption", "end_call"):
        assert needle in probs


def test_fix_makes_agent_phone_ready_and_keeps_everything_else():
    patch = voice.agent_config_fix(BROKEN_AGENT)
    fixed = {**BROKEN_AGENT, **patch}
    assert voice.problems(fixed) == []
    cc = patch["conversation_config"]
    assert cc["agent"]["prompt"]["tools"] == [{"type": "webhook", "name": "check_plan"}]   # tools kept
    assert cc["agent"]["prompt"]["llm"] == "claude-haiku-5-5" and cc["tts"]["voice_id"] == "v1"
    assert cc["turn"]["turn_eagerness"] == "patient"
    assert cc["asr"]["user_input_audio_format"] == "pcm_16000"          # native Twilio route: left alone
    ulaw = voice.agent_config_fix(BROKEN_AGENT, ulaw=True)["conversation_config"]
    assert ulaw["asr"]["user_input_audio_format"] == ulaw["tts"]["agent_output_audio_format"] == "ulaw_8000"
    assert cc["agent"]["dynamic_variables"]["dynamic_variable_placeholders"]["script"] == ""
    ov = patch["platform_settings"]["overrides"]["conversation_config_override"]["agent"]
    assert ov == {"first_message": True, "language": True}
    assert BROKEN_AGENT["conversation_config"]["agent"]["language"] == "en"   # input not mutated


def test_agent_tools_find_the_farmer_on_outbound_calls(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "STATE_FILE", tmp_path / "state.json")
    monkeypatch.setattr(config, "FARMERS_FILE", tmp_path / "farmers.json")
    from fastapi.testclient import TestClient
    from belesaala import api, registry
    c = TestClient(api.app)
    other = [f for f in registry.all_farmers() if f.id != "F001"][0]
    # outbound: phone is our own Twilio number, farmer_id comes from the call's variables
    r = c.post("/voice/tools/report", json={"phone": "+15550001111", "farmer_id": other.id})
    assert other.name in r.json()["script"]
    # inbound: caller's phone
    r = c.post("/voice/tools/report", json={"phone": other.phone, "farmer_id": ""})
    assert other.name in r.json()["script"]
