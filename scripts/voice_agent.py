"""Check and fix the ElevenLabs phone agent, and read what recent calls actually heard.

    python scripts/voice_agent.py check          # live config problems + last calls' transcripts
    python scripts/voice_agent.py fix            # back up the config, then make the agent phone-ready
    python scripts/voice_agent.py fix --dry-run  # show the PATCH body only
    python scripts/voice_agent.py fix --ulaw     # also set μ-law 8 kHz in/out (register-call route only)
    python scripts/voice_agent.py calls 5        # transcripts of the last 5 calls

A working two-way call shows `user:` turns with what the farmer said, and agent turns that
answer them. A one-way call shows agent turns only, or user turns with empty / wrong-language text.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from belesaala import config  # noqa: E402
from belesaala.channels import voice  # noqa: E402


def show_calls(n: int) -> None:
    convs = voice.list_conversations(n)
    if not convs:
        print("no conversations yet")
    for c in convs:
        d = voice.get_conversation(c["conversation_id"])
        md = d.get("metadata", {})
        turns = d.get("transcript", [])
        heard = [t for t in turns if t.get("role") == "user" and (t.get("message") or "").strip()]
        lang = (d.get("conversation_initiation_client_data") or {}).get("conversation_config_override") or {}
        print(f"\n=== {c['conversation_id']}  {time.strftime('%Y-%m-%d %H:%M', time.localtime(md.get('start_time_unix_secs', 0)))}"
              f"  {md.get('call_duration_secs', '?')} s  status={d.get('status')}  end={md.get('termination_reason') or '-'}"
              f"  override={json.dumps(lang, ensure_ascii=False)}  main_language={c.get('main_language')}")
        print(f"    farmer turns heard: {len(heard)}  agent turns: {sum(t.get('role') == 'agent' for t in turns)}")
        for t in turns:
            msg = (t.get("message") or "").strip().replace("\n", " ")
            tools = [x.get("tool_name") for x in t.get("tool_calls") or []]
            print(f"    {t.get('time_in_call_secs', 0):>4}s {t.get('role'):>5}: {msg[:160] or '(nothing)'}"
                  + (" [interrupted]" if t.get("interrupted") else "") + (f" tools={tools}" if tools else ""))
        if md.get("error"):
            print(f"    error: {md['error']}")


def main() -> None:
    if not (config.ELEVENLABS_API_KEY and config.ELEVENLABS_AGENT_ID):
        sys.exit("set ELEVENLABS_API_KEY and ELEVENLABS_AGENT_ID (in .env on the server)")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "calls":
        return show_calls(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
    agent = voice.get_agent()
    if cmd == "check":
        cc = agent.get("conversation_config", {})
        print("agent:", agent.get("name"), config.ELEVENLABS_AGENT_ID)
        print("  language:", cc.get("agent", {}).get("language"), " tts:", cc.get("tts", {}).get("model_id"),
              " asr in:", cc.get("asr", {}).get("user_input_audio_format"),
              " tts out:", cc.get("tts", {}).get("agent_output_audio_format"))
        print("  turn:", json.dumps({k: cc.get("turn", {}).get(k) for k in
                                     ("turn_eagerness", "turn_timeout", "silence_end_call_timeout")}))
        probs = voice.problems(agent)
        print("\nproblems:" if probs else "\nconfig OK for two-way phone calls")
        for p in probs:
            print("  -", p)
        show_calls(3)
    elif cmd == "fix":
        patch = voice.agent_config_fix(agent, default_lang=sys.argv[sys.argv.index("--lang") + 1]
                                       if "--lang" in sys.argv else "kn", ulaw="--ulaw" in sys.argv)
        if "--dry-run" in sys.argv:
            print(json.dumps(patch, ensure_ascii=False, indent=1))
            return
        backup = config.ROOT / "var" / f"voice_agent_backup_{int(time.time())}.json"
        backup.parent.mkdir(exist_ok=True)
        backup.write_text(json.dumps(agent, ensure_ascii=False, indent=1))
        print("backup:", backup)
        voice.update_agent(patch)
        left = voice.problems(voice.get_agent())
        print("fixed" if not left else "still wrong after PATCH:\n  - " + "\n  - ".join(left))
        print("\nNow place a test call: POST /farmers/<id>/call, answer, talk back, then run: "
              "python scripts/voice_agent.py calls 1")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
