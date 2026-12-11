"""Buy together, tasks and memory: through the real API, with Telegram's HTTP calls captured."""
import json
import time

import pytest
from fastapi.testclient import TestClient

from belesaala import config


@pytest.fixture()
def c(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "STATE_FILE", tmp_path / "state.json")
    monkeypatch.setattr(config, "FARMERS_FILE", tmp_path / "farmers.json")
    monkeypatch.setattr(config, "TELEGRAM_BOT_TOKEN", "123:test")
    monkeypatch.setattr(config, "CRON_KEY", "")
    monkeypatch.setattr(config, "SUPPLIER_CHAT_ID", "777")
    monkeypatch.setattr(config, "COORDINATOR_CHAT_ID", "888")
    monkeypatch.setattr(config, "PUBLIC_URL", "https://example.test")
    sent = []
    from belesaala.channels import telegram
    monkeypatch.setattr(telegram, "_call", lambda method, payload: sent.append((method, payload)) or {"ok": True})
    from belesaala import api
    client = TestClient(api.app)
    client.sent = sent
    return client


def texts_to(c, chat):
    return [p["text"] for m, p in c.sent if m == "sendMessage" and p["chat_id"] == chat]


def link_ramesh(c, chat=42):
    c.post("/telegram/webhook", json={"message": {"chat": {"id": chat}, "from": {"id": chat},
                                                  "contact": {"phone_number": "+910000000000", "user_id": chat}}})


def harvester(me):
    return next(p for p in me["pools"] if p["item"] == "harvester")


def test_ramesh_sees_pools_from_his_crops(c):
    me = c.get("/app/me?fid=F001").json()
    assert me["farmer"]["name"] == "Ramesh"
    items = {p["item"] for p in me["pools"]}
    assert {"harvester", "tarpaulin"} <= items                 # paddy harvest in Dec
    h = harvester(me)
    assert h["suggested_qty"] == 1.5 and h["need_month"] == "2025-12" and h["status"] == "open"
    assert h["label"] == "ಕಂಬೈನ್ ಹಾರ್ವೆಸ್ಟರ್ ಬಾಡಿಗೆ" and "token" not in h and "members" not in h


def test_join_fills_pool_orders_wholesaler_then_pay_at_delivery(c):
    link_ramesh(c)
    pid = harvester(c.get("/app/me?fid=F001").json())["id"]
    r = c.post(f"/app/pools/{pid}/join?fid=F001", json={"qty": None}).json()
    assert r["filled_now"] and r["pool"]["status"] == "ordered"
    assert "ಆರ್ಡರ್ ಸಗಟು ವ್ಯಾಪಾರಿಗೆ ಹೋಗಿದೆ" in r["reply"]
    order = texts_to(c, 777)[-1]                               # the wholesaler got the order with the sheet link
    assert "Combine harvester hire" in order and "https://example.test/deliver/" in order
    assert any("FULL" in t for t in texts_to(c, 888))          # the FPO was told
    token = order.rsplit("/deliver/", 1)[1].strip()

    me = c.get("/app/me?fid=F001").json()
    h = harvester(me)
    assert h["my_delivery"] == {"status": "pending", "pay_mode": None, "amount": 3000}
    assert me["totals"]["to_pay_on_delivery"] >= 3000
    pay = next(t for t in me["tasks"] if t["kind"] == "pay")
    assert c.post(f"/app/tasks/{pay['id']}/done?fid=F001").status_code == 400   # only the wholesaler closes it

    assert c.get(f"/deliver/{token}").status_code == 200
    sheet = c.get(f"/deliver/{token}/sheet").json()
    assert sheet["rows"][0]["name"] == "Ramesh" and sheet["rows"][0]["amount"] == 3000
    assert sheet["other_farmers"]["count"] == 9
    sheet = c.post(f"/deliver/{token}/rows/F001", json={"status": "paid", "pay_mode": "upi"}).json()
    assert sheet["totals"]["amount_collected"] == 3000 and sheet["pool"]["status"] == "delivered"
    assert "₹3,000" in texts_to(c, 42)[-1]                     # receipt to Ramesh
    me = c.get("/app/me?fid=F001").json()
    assert next(t for t in me["tasks"] if t["kind"] == "pay")["status"] == "done"
    assert harvester(me)["my_delivery"]["status"] == "paid"
    # undo reopens
    c.post(f"/deliver/{token}/rows/F001", json={"status": "pending"})
    assert c.get(f"/deliver/{token}/sheet").json()["pool"]["status"] == "ordered"
    assert c.get("/deliver/not-a-token/sheet").status_code == 404


def test_closed_pool_cannot_be_joined_or_left(c):
    pid = harvester(c.get("/app/me?fid=F001").json())["id"]
    c.post(f"/app/pools/{pid}/join?fid=F001", json={})
    assert c.post(f"/app/pools/{pid}/leave?fid=F001").status_code == 400
    assert c.post(f"/app/pools/{pid}/join?fid=F002", json={"qty": 1}).status_code == 400


def test_join_and_leave_open_pool_from_telegram_buttons(c):
    link_ramesh(c)
    c.post("/telegram/webhook", json={"message": {"chat": {"id": 42}, "from": {"id": 42}, "text": "/market"}})
    m, payload = next((m, p) for m, p in reversed(c.sent) if m == "sendMessage" and "reply_markup" in p)
    rows = payload["reply_markup"]["inline_keyboard"]
    assert rows[0][0]["web_app"]["url"] == "https://example.test/app"
    tarp = next(b[0]["callback_data"] for b in rows[1:] if "ಟಾರ್ಪಾಲಿನ್" in b[0]["text"])
    c.post("/telegram/webhook", json={"callback_query": {"id": "q", "data": tarp, "message": {"chat": {"id": 42}}}})
    assert "ಟಾರ್ಪಾಲಿನ್" in texts_to(c, 42)[-1]
    t = next(p for p in c.get("/app/me?fid=F001").json()["pools"] if p["item"] == "tarpaulin")
    assert t["joined"] and t["my_qty"] == 1 and t["status"] == "open"
    assert c.post(f"/app/pools/{t['id']}/leave?fid=F001").json()["ok"]


def test_mini_app_signin(c):
    from belesaala.channels import webapp
    link_ramesh(c, chat=4242)
    good = webapp.sign({"auth_date": str(int(time.time())), "user": json.dumps({"id": 4242, "first_name": "R"})}, "123:test")
    assert c.get("/app/me", headers={"X-Telegram-Init-Data": good}).json()["farmer"]["id"] == "F001"
    forged = good.replace("4242", "4243")
    assert c.get("/app/me", headers={"X-Telegram-Init-Data": forged}).status_code == 401
    stranger = webapp.sign({"auth_date": str(int(time.time())), "user": json.dumps({"id": 9})}, "123:test")
    assert c.get("/app/me", headers={"X-Telegram-Init-Data": stranger}).status_code == 403
    old = webapp.sign({"auth_date": "1000", "user": json.dumps({"id": 4242})}, "123:test")
    assert c.get("/app/me", headers={"X-Telegram-Init-Data": old}).status_code == 401


def test_browser_fid_only_for_demo_farmers_when_admin_key_set(c, monkeypatch):
    monkeypatch.setattr(config, "ADMIN_KEY", "k")
    assert c.get("/app/me?fid=F001").status_code == 200
    assert c.get("/app/me?fid=F999").status_code == 401
    assert c.get("/app/me").status_code == 401
    assert c.get("/pools").status_code == 401 and c.get("/pools", headers={"X-Admin-Key": "k"}).status_code == 200


def test_reminders_become_tasks_sent_once_and_done_by_voice(c, monkeypatch):
    from belesaala.sources import weather
    monkeypatch.setattr(weather, "rain_next_days", lambda lat, lon: [])     # no network in tests
    link_ramesh(c)
    first = c.post("/reminders/run?date=2025-09-20").json()
    assert first["sent"] >= 1                                  # Microfinance EMI this month
    assert c.post("/reminders/run?date=2025-09-20").json()["sent"] == 0    # daily run: no repeat
    assert c.post("/reminders/run?date=2025-09-21").json()["sent"] == 0
    tasks = c.get("/app/me?fid=F001").json()["tasks"]
    emi = next(t for t in tasks if t["kind"] == "emi")
    # he says it in Kannada on the call
    say = c.post("/voice/tools/task_done", json={"phone": "+910000000000", "what": "ಮೈಕ್ರೋಫೈನಾನ್ಸ್ ಕಂತು ಕಟ್ಟಿದೆ"}).json()["say"]
    assert "ಮುಗಿದಿದೆ" in say
    me = c.get("/app/me?fid=F001").json()
    assert next(t for t in me["tasks"] if t["id"] == emi["id"])["status"] == "done"
    assert me["log"][0]["via"] == "call" and me["log"][0]["kind"] == "task_done"


def test_memory_reaches_chat_and_call_facts(c):
    link_ramesh(c)
    c.post("/telegram/webhook", json={"message": {"chat": {"id": 42}, "from": {"id": 42}, "text": "ನನ್ನ ಹಸು ಕಾಯಿಲೆ ಬಿದ್ದಿದೆ"}})
    c.post("/voice/tools/note", json={"phone": "+910000000000", "text": "Wants to sell paddy in January, not December"})
    fx = c.post("/voice/tools/report", json={"phone": "+910000000000"}).json()["facts"]
    said = [u["what"] for u in fx["memory"]["recent_updates"]]
    assert said[0].startswith("Wants to sell paddy") and "ನನ್ನ ಹಸು ಕಾಯಿಲೆ ಬಿದ್ದಿದೆ" in said


def test_voice_market_and_join(c):
    offers = c.post("/voice/tools/market", json={"phone": "+910000000000"}).json()
    assert offers["offers"] and "1." in offers["say"]
    n = next(o["number"] for o in offers["offers"] if o["item"] == "tarpaulin")
    say = c.post("/voice/tools/join", json={"phone": "+910000000000", "number": n}).json()["say"]
    assert "ಟಾರ್ಪಾಲಿನ್" in say
    me = c.get("/app/me?fid=F001").json()
    assert next(p for p in me["pools"] if p["item"] == "tarpaulin")["joined"]
    assert me["log"][0]["via"] == "call" and me["log"][0]["kind"] == "joined"


def test_reset_one_farmer_reopens_his_pools(c):
    pid = harvester(c.get("/app/me?fid=F001").json())["id"]
    c.post(f"/app/pools/{pid}/join?fid=F001", json={})
    c.post("/demo/reset?fid=F001")
    h = harvester(c.get("/app/me?fid=F001").json())
    assert h["status"] == "open" and not h["joined"] and h["total_qty"] == 18.5


def say(c, text, chat=42):
    c.post("/telegram/webhook", json={"message": {"chat": {"id": chat}, "from": {"id": chat}, "text": text}})
    return texts_to(c, chat)[-1]


def test_i_want_an_item_in_chat_then_yes_joins(c):
    link_ramesh(c)
    r = say(c, "ನನಗೆ ಸ್ಪ್ರೇಯರ್ ಬೇಕು")                         # not from his crop plan: nearest open group
    assert "ಬ್ಯಾಟರಿ ಸ್ಪ್ರೇಯರ್" in r and "ಹೌದು" in r
    r = say(c, "ಹೌದು")
    assert r.startswith("✅") and "ಬ್ಯಾಟರಿ ಸ್ಪ್ರೇಯರ್" in r
    me = c.get("/app/me?fid=F001").json()
    assert next(p for p in me["pools"] if p["item"] == "sprayer")["joined"]
    r = say(c, "I want a sprayer")
    assert "ಈಗಾಗಲೇ" in r                                       # already in the group


def test_report_offers_inputs_then_pick_by_number(c):
    link_ramesh(c)
    r = say(c, "/report")
    assert "🛒" in r and "ಟಾರ್ಪಾಲಿನ್" in r and "ಹೌದು" in r     # advice → "you'll need these, cheaper together"
    r = say(c, "haan")
    assert "1." in r and "2." in r
    tarp_no = 1 + [p["item"] for p in c.get("/app/me?fid=F001").json()["pools"]].index("tarpaulin")
    r = say(c, str(tarp_no))
    assert r.startswith("✅") and "ಟಾರ್ಪಾಲಿನ್" in r
    r = say(c, "/report")
    assert "ಕಂಬೈನ್" in r                                        # still offers the harvester he has not joined


def test_offer_no_and_unrelated_question_fall_through(c):
    link_ramesh(c)
    say(c, "/report")
    assert "/market" in say(c, "ಬೇಡ")
    say(c, "/report")
    r = say(c, "ಸಾಲ ಎಷ್ಟು ಇದೆ")                                  # not an answer to the offer: normal handling
    assert not r.startswith("✅")


def test_hindi_and_market_word(c):
    c.post("/telegram/webhook", json={"message": {"chat": {"id": 7}, "from": {"id": 7},
                                                  "contact": {"phone_number": "+910000000002", "user_id": 7}}})
    r = say(c, "बाज़ार", chat=7)
    assert "मिलकर" in r and "नंबर" in r


def test_call_agent_gets_suggestions_and_wants(c):
    fx = c.post("/voice/tools/report", json={"phone": "+910000000000"}).json()["facts"]
    sug = {s["item"]: s for s in fx["market_suggestions"]}
    assert "Combine harvester hire" in sug and sug["Combine harvester hire"]["his_saving"] == 750
    assert "Dry the grain" not in sug["Tarpaulin (drying sheet)"]["why"]      # his language (Kannada)
    r = c.post("/voice/tools/market", json={"phone": "+910000000000", "want": "ನನಗೆ ತಾಡಪತ್ರಿ ಬೇಕು"}).json()
    assert len(r["offers"]) == 1 and r["offers"][0]["item"] == "tarpaulin"
    r = c.post("/voice/tools/join", json={"phone": "+910000000000", "item": "sprayer", "qty": 1}).json()
    assert r["say"].startswith("✅")


def test_demo_reset_restores_demo_pools(c):
    h = harvester(c.get("/app/me?fid=F001").json())
    c.post(f"/app/pools/{h['id']}/join?fid=F001", json={"qty": 1.5})
    assert harvester(c.get("/app/me?fid=F001").json())["status"] == "ordered"
    c.post("/demo/reset?fid=F001")
    h = harvester(c.get("/app/me?fid=F001").json())
    assert h["status"] == "open" and h["total_qty"] == 18.5 and not h["joined"] and h["price_source"]
