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
    m = {"chat": {"id": chat}, "from": {"id": chat}, **extra}
    if text is not None:
        m["text"] = text
    return {"message": m}


def last_text(c):
    return [p["text"] for m, p in c.sent if m == "sendMessage"][-1]


def test_link_report_plan_loan_ack(client):
    c = client
    c.post("/telegram/webhook", json=msg("/start"))
    assert "phone" in last_text(c).lower()
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "+91 0000000000", "user_id": 42}))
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
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "0000000000", "user_id": 42}))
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


def test_forwarded_contact_is_refused(client):
    c = client
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "+91 0000000000", "user_id": 999}))
    assert "own number" in last_text(c)
    assert c.post("/telegram/webhook", json=msg("/report")) and "phone" in last_text(c).lower()   # still not linked


def test_three_demo_farmers(client):
    names = {f["id"]: (f["name"], f["lang"]) for f in client.get("/farmers").json()}
    assert names == {"F001": ("Ramesh", "kn"), "F002": ("Lakshmi", "hi"), "F003": ("Suresh", "en")}
    c = client
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "+910000000002", "user_id": 42}))
    assert "Lakshmi" in last_text(c)


def test_new_number_signs_up_then_gets_report(client):
    c = client
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "919812345678", "user_id": 42, "first_name": "Kavya"}))
    assert "English" in last_text(c)                       # language choice
    for answer in ["3", "Nanjangud", "2", "9000", "4000", "15000"]:
        c.post("/telegram/webhook", json=msg(answer))
    assert "Registered" in last_text(c) and "field" in last_text(c).lower()   # asks for the field location
    c.post("/telegram/webhook", json=msg("Later"))                              # skip: on to the crop
    assert "crop" in last_text(c).lower()
    for answer in ["maize", "2", "June", "2", "1", "1", "8", "16000"]:
        c.post("/telegram/webhook", json=msg(answer))
    c.post("/telegram/webhook", json=msg(location={"latitude": 12.12, "longitude": 76.68}))
    assert "location" in last_text(c).lower()
    c.post("/telegram/webhook", json=msg("/report"))
    assert "₹" in last_text(c)
    f = next(x for x in c.get("/farmers").json() if x["name"] == "Kavya")
    v = c.get(f"/farmers/{f['id']}/view").json()["farmer"]
    from belesaala import registry
    assert registry.get(f["id"]).phone == "+919812345678" and v["phone"] == "+91" + "•" * 8 + "78"
    assert v["village"] == "Nanjangud" and v["lang"] == "en"
    assert v["plans"][0]["crop"] == "maize" and v["plots"][0]["lat"] == 12.12 and v["cash_in_hand"] == 15000


def test_signup_can_be_switched_off(client, monkeypatch):
    from belesaala import config
    monkeypatch.setattr(config, "OPEN_SIGNUP", False)
    client.post("/telegram/webhook", json=msg(contact={"phone_number": "919812345678", "user_id": 42}))
    assert "not registered" in last_text(client)


def test_escalated_call_carries_facts(client, monkeypatch):
    """The auto-call after an unread alert must give the agent the farmer's facts, so it can answer questions."""
    from belesaala.channels import voice
    calls = []
    monkeypatch.setattr(voice, "available", lambda: True)
    monkeypatch.setattr(voice, "call", lambda to, lines, lang, facts=None, **kw: calls.append((to, lang, facts, kw)) or {"ok": True})
    c = client
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "+91 0000000000", "user_id": 42}))
    c.post("/farmers/F001/alert")
    c.post("/demo/unread-to-call?fid=F001")
    assert calls and calls[0][0] == "+910000000000" and calls[0][1] == "kn"
    assert calls[0][2]["debt_trap_meter"] == 90 and calls[0][2]["fixes"][0]["action"].startswith("Close the")
    assert calls[0][3]["farmer_id"] == "F001"          # the agent's tools find him by id on an outbound call


def test_several_unread_alerts_make_one_call(client, monkeypatch):
    """Pressing Send alert three times must not ring the farmer's phone three times (call-waiting breaks the call)."""
    from belesaala.channels import voice
    calls = []
    monkeypatch.setattr(voice, "available", lambda: True)
    monkeypatch.setattr(voice, "call", lambda to, lines, lang, facts=None, **kw: calls.append(to) or {"ok": True})
    c = client
    c.post("/telegram/webhook", json=msg(contact={"phone_number": "+91 0000000000", "user_id": 42}))
    for _ in range(3):
        c.post("/farmers/F001/alert")
    c.post("/demo/unread-to-call?fid=F001")
    assert len(calls) == 1
    c.post("/demo/unread-to-call?fid=F001")  # pressing the demo button again: nothing left unread, no new call
    assert len(calls) == 1


def test_admin_key_locks_buttons_and_demo_routes(client, monkeypatch):
    monkeypatch.setattr(config, "ADMIN_KEY", "k1")
    for path in ("/farmers/F001/alert", "/farmers/F001/call", "/demo/unread-to-call?fid=F001", "/demo/reset"):
        assert client.post(path).status_code == 401, path
    assert client.post("/farmers", json={"name": "X", "phone": "+919999999999", "lat": 12, "lon": 76}).status_code == 401
    assert client.post("/farmers/F001/alert", headers={"X-Admin-Key": "wrong"}).status_code == 401
    assert client.post("/farmers/F001/alert?dry_run=true", headers={"X-Admin-Key": "k1"}).status_code == 200
    assert client.get("/farmers/F001/view").status_code == 200       # reading the dashboard stays open


def test_webhook_secret(client, monkeypatch):
    monkeypatch.setattr(config, "TELEGRAM_WEBHOOK_SECRET", "s1")
    assert client.post("/telegram/webhook", json=msg("/start")).status_code == 401
    ok = client.post("/telegram/webhook", json=msg("/start"), headers={"X-Telegram-Bot-Api-Secret-Token": "s1"})
    assert ok.status_code == 200


def test_reset_one_farmer_keeps_signups_and_links(client):
    from belesaala import registry, store
    client.post("/telegram/webhook", json=msg(contact={"phone_number": "+910000000000", "user_id": 42}))
    assert store.chat_farmer(42) == "F001"
    client.post("/telegram/webhook", json=msg(chat=77, contact={"phone_number": "+919812345678", "user_id": 77}))
    newcomer = store.chat_farmer(77)
    assert newcomer and newcomer not in ("F001", "F002", "F003")
    f = registry.get("F001"); f.cash_in_hand = 1; f.plans = f.plans[:1]; registry.save(f)    # drifted demo data
    client.post("/farmers/F001/alert?dry_run=false")
    assert client.post("/demo/reset?fid=F001").json() == {"ok": True, "reset": "F001"}
    f = registry.get("F001")
    assert f.cash_in_hand == 35000 and len(f.plans) == 2
    assert store.chat_farmer(42) == "F001" and store.chat_farmer(77) == newcomer          # links kept
    assert registry.get(newcomer) is not None                                             # sign-up kept
    assert not [a for a in store.alerts() if a["farmer_id"] == "F001"]
    assert client.post("/demo/reset?fid=F099").status_code == 404
