"""End-to-end chat flows through the real webhook, with Telegram's HTTP calls captured."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

from belesaala import config


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "STATE_FILE", tmp_path / "state.json")
    monkeypatch.setattr(config, "FARMERS_FILE", tmp_path / "farmers.json")
    monkeypatch.setattr(config, "TELEGRAM_BOT_TOKEN", "test")
    monkeypatch.setattr(config, "CRON_KEY", "")
    monkeypatch.setattr(config, "DEMO_PHONE", "+910000000000")
    sent = []
    from belesaala.channels import telegram
    monkeypatch.setattr(telegram, "_call", lambda method, payload: sent.append((method, payload)) or {"ok": True})
    from belesaala import api
    c = TestClient(api.app)
    c.sent = sent
    return c


def msg(text=None, chat=42, **extra):
    m = {"chat": {"id": chat}, **extra}
    if text is not None:
        m["text"] = text
    return {"message": m}


def last_text(c):
    return [p["text"] for m, p in c.sent if m == "sendMessage"][-1]


def test_link_report_plan_loan_ack(client):
    c = client
    c.post("/telegram/webhook", json=msg("/start"))
    assert "phone" in last_text(c).lower()
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "+91 0000000000"}))
    assert "Ramesh" in last_text(c)

    c.post("/telegram/webhook", json=msg("/report"))
    assert "ಎಚ್ಚರಿಕೆ" in last_text(c)            # Kannada shortfall warning

    c.post("/telegram/webhook", json=msg("/plan"))
    for answer in ["ಭತ್ತ", "ಒಂದೂವರೆ", "1.5", "August", "3", "2", "1", "30", "27000"]:
        c.post("/telegram/webhook", json=msg(answer))
    out = last_text(c)
    assert "ಯೂರಿಯಾ" in out and "₹" in out          # fertiliser advice in Kannada with savings

    c.post("/telegram/webhook", json=msg("/loan"))
    for answer in ["Moneylender Raju", "40,000", "3 rupees per 100 per month", "3", "Feb"]:
        c.post("/telegram/webhook", json=msg(answer))
    assert "Moneylender Raju" in last_text(c)
    f = c.get("/farmers/F001/view").json()["farmer"]
    raju = [l for l in f["loans"] if l["lender"] == "Moneylender Raju"][0]
    assert raju["annual_rate"] == 36 and raju["due_month"] == 2 and raju["principal"] == 40000

    a = c.post("/farmers/F001/alert").json()
    assert a["channel"] == "telegram"
    c.post("/telegram/webhook", json={"callback_query": {"id": "cb1", "data": f"ack:{a['id']}"}})
    assert [x for x in c.get("/alerts").json() if x["id"] == a["id"]][0]["acked"]


def test_unread_alert_escalates_to_call(client):
    c = client
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "0000000000"}))
    a = c.post("/farmers/F001/alert").json()
    r = c.post("/demo/unread-to-call?fid=F001").json()
    assert [x["id"] for x in r["escalated"]] == [a["id"]]


def test_offline_farmer_gets_call_channel(client):
    a = client.post("/farmers/F001/alert").json()
    assert a["channel"] == "call"


def test_voice_tool_plan(client):
    r = client.post("/voice/tools/plan", json={"phone": "+910000000000", "crop": "paddy", "acres": 1.5, "sowing_month": 8,
                                               "urea_bags": 3, "dap_bags": 2, "mop_bags": 1, "seed_kg": 30, "labour_cost": 27000}).json()
    assert "₹" in r["say"]


def test_register_and_view(client):
    f = client.post("/farmers", json={"name": "Lakshmi", "phone": "+919999999999", "lang": "hi", "village": "Hunsur",
                                      "lat": 12.31, "lon": 76.29, "acres": 1}).json()
    client.post(f"/farmers/{f['id']}/plans", json={"crop": "ragi", "acres": 1, "sowing_month": 7, "harvest_month": 11,
                                                   "urea_bags": 1, "dap_bags": 1, "mop_bags": 0})
    v = client.get(f"/farmers/{f['id']}/view?date=2025-09-20").json()
    assert v["messages"]["hi"][0].startswith("नमस्ते")


def test_loan_card_parse():
    from belesaala.sources.loan_card import parse
    d = parse("Spandana Sphoorty Financial\nLoan Amount: Rs 50,000\nROI 24.0 % p.a.\nEMI 4,700\nTenure 12 months")
    assert d["kind"] == "mfi" and d["principal"] == 50000 and d["annual_rate"] == 24.0 and d["emi"] == 4700 and d["months"] == 12


def test_parse_numbers_any_script():
    from belesaala.messages.parse import crop, month, number
    assert number("೩ ಚೀಲ") == 3 and number("२ बोरी") == 2 and number("1.5 lakh") == 150000 and number("ಅರ್ಧ") == 0.5
    assert crop("ಕಬ್ಬು") == "sugarcane" and crop("dhan") == "paddy"
    assert month("ಆಗಸ್ಟ್") == 8 and month("aug") == 8 and month("8") == 8


def test_schedule_endpoints_need_cron_key(client, monkeypatch):
    monkeypatch.setattr(config, "CRON_KEY", "s3cret")
    assert client.post("/alerts/escalate?dry_run=true").status_code == 401
    assert client.post("/alerts/escalate?dry_run=true", headers={"X-Cron-Key": "wrong"}).status_code == 401
    assert client.post("/alerts/escalate?dry_run=true", headers={"X-Cron-Key": "s3cret"}).status_code == 200
