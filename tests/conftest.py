"""Tests never reach real services: blank every external key, whatever the local .env holds."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

from belesaala import config

EXTERNAL = ("ELEVENLABS_API_KEY", "ELEVENLABS_AGENT_ID", "ELEVENLABS_PHONE_NUMBER_ID", "WATSONX_API_KEY",
            "WATSONX_PROJECT_ID", "ANTHROPIC_API_KEY", "GEE_PROJECT", "DATA_GOV_API_KEY", "TELEGRAM_BOT_TOKEN")


@pytest.fixture(autouse=True)
def no_external_services(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "DB_FILE", tmp_path / "belesaala.db")      # never the real var/belesaala.db
    monkeypatch.setattr(config, "COORDINATOR_CHAT_ID", "")
    monkeypatch.setattr(config, "SUPPLIER_CHAT_ID", "")
    for k in EXTERNAL:
        monkeypatch.setattr(config, k, "")
    monkeypatch.setattr(config, "DEMO_PHONE", "+910000000000")
    monkeypatch.setattr(config, "DEMO_PHONE_2", "+910000000002")
    monkeypatch.setattr(config, "DEMO_PHONE_3", "+910000000003")
    monkeypatch.setattr(config, "OPEN_SIGNUP", True)
    monkeypatch.setattr(config, "ADMIN_KEY", "")
    monkeypatch.setattr(config, "TELEGRAM_WEBHOOK_SECRET", "")
