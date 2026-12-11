"""Voice note -> text with ElevenLabs Speech-to-Text (Scribe). Kannada, Hindi, English."""
from __future__ import annotations

import json
import urllib.request
import uuid

from belesaala import config, net

STT_URL = "https://api.elevenlabs.io/v1/speech-to-text"     # VERIFY against current ElevenLabs docs
LANG3 = {"kn": "kan", "hi": "hin", "en": "eng"}


def available() -> bool:
    return bool(config.ELEVENLABS_API_KEY)


def _multipart(fields: dict, file_name: str, file_bytes: bytes, mime: str) -> tuple[bytes, str]:
    b = uuid.uuid4().hex
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items()]
    parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{file_name}"\r\n'
                 f"Content-Type: {mime}\r\n\r\n".encode() + file_bytes + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={b}"


def transcribe(audio: bytes, lang: str, file_name: str = "voice.ogg", mime: str = "audio/ogg") -> str | None:
    if not available():
        return None
    body, ctype = _multipart({"model_id": "scribe_v1", "language_code": LANG3.get(lang, "kan")}, file_name, audio, mime)
    req = urllib.request.Request(STT_URL, body, {"Content-Type": ctype, "xi-api-key": config.ELEVENLABS_API_KEY})
    try:
        with net.urlopen(req, 60) as r:
            return json.load(r).get("text")
    except Exception as e:                       # noqa: BLE001
        print(f"[speech] STT failed: {e}")
        return None
