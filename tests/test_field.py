"""Registering inside Telegram includes the field: a 📍 GPS button during sign-up, /field later, and a Mini App
where the farmer traces his field boundary on the satellite map."""
from test_flows import client, last_text, msg  # noqa: F401  (fixture)

from belesaala import config, registry, store

FIELD = [[76.2900, 12.3100], [76.2909, 12.3100], [76.2909, 12.3108], [76.2900, 12.3108]]   # ~2.15 acres


def markups(c, method="sendMessage"):
    return [p.get("reply_markup") or {} for m, p in c.sent if m == method]


def signup(c, chat=42):
    c.post("/telegram/webhook", json=msg(chat=chat, contact={"phone_number": "919812345678", "user_id": chat,
                                                              "first_name": "Kavya"}))
    for answer in ["3", "Nanjangud", "2", "9000", "4000", "15000"]:
        c.post("/telegram/webhook", json=msg(answer, chat=chat))
    return next(x["id"] for x in c.get("/farmers").json() if x["name"] == "Kavya")


def test_signup_asks_for_field_location(client, monkeypatch):
    monkeypatch.setattr(config, "PUBLIC_URL", "https://bele.example")
    signup(client)
    kb = [m for m in markups(client) if "keyboard" in m][-1]["keyboard"]
    assert kb[0][0]["request_location"] is True and "location" in kb[0][0]["text"].lower()
    assert kb[1][0]["text"] == "Later"
    web = [m for m in markups(client) if "inline_keyboard" in m][-1]["inline_keyboard"][0][0]
    assert web["web_app"]["url"] == "https://bele.example/app/field"     # 🗺️ trace the boundary
    assert "middle of your field" in "\n".join(p["text"] for m, p in client.sent if m == "sendMessage")


def test_location_during_signup_saves_and_goes_on_to_crop(client):
    fid = signup(client)
    client.post("/telegram/webhook", json=msg(location={"latitude": 12.3104, "longitude": 76.2904}))
    t = last_text(client)
    assert "12.31040, 76.29040" in t and "crop" in t.lower()
    assert markups(client)[-1] == {"remove_keyboard": True}
    p = registry.get(fid).plots[0]
    assert (p.lat, p.lon, p.polygon) == (12.3104, 76.2904, None)
    assert store.get_session(42)["flow"] == "plan"


def test_skip_location_keeps_the_flow(client):
    fid = signup(client)
    client.post("/telegram/webhook", json=msg("Later"))
    assert "crop" in last_text(client).lower() and markups(client)[-1] == {"remove_keyboard": True}
    assert store.get_session(42)["flow"] == "plan" and registry.get(fid).plots[0].lat == 12.2958   # untouched


def test_field_command_for_a_linked_farmer(client):
    client.post("/telegram/webhook", json=msg(contact={"phone_number": config.DEMO_PHONE, "user_id": 42}))
    client.post("/telegram/webhook", json=msg("/field"))
    assert any("keyboard" in m and m["keyboard"][0][0].get("request_location") for m in markups(client))
    client.post("/telegram/webhook", json=msg(location={"latitude": 12.5, "longitude": 76.5}))
    assert "12.50000, 76.50000" in last_text(client) and store.get_session(42) is None
    client.post("/telegram/webhook", json=msg("/field"))
    client.post("/telegram/webhook", json=msg("not now"))
    assert "/field" in last_text(client) and store.get_session(42) is None


def test_mini_app_saves_traced_boundary(client):
    client.post("/telegram/webhook", json=msg(contact={"phone_number": config.DEMO_PHONE, "user_id": 42}))
    assert client.get("/app/field").status_code == 200
    d = client.get("/app/field/data?fid=F001").json()
    assert d["name"] == "Ramesh" and d["lang"] == "kn"
    r = client.post("/app/field?fid=F001", json={"polygon": FIELD})
    assert r.status_code == 200, r.text
    assert 2.0 < r.json()["acres"] < 2.4 and r.json()["corners"] == 4
    p = registry.get("F001").plots[0]
    assert len(p.polygon) == 4 and abs(p.lat - 12.3104) < 1e-4 and 2.0 < p.acres < 2.4
    assert "ಎಕರೆ" in last_text(client)                         # the bot confirms in his chat, in Kannada
    assert client.get("/app/field/data?fid=F001").json()["polygon"][0] == FIELD[0]
    v = client.get("/farmers/F001/view?date=2025-09-20").json()["farmer"]["polygon"]
    assert v == FIELD


def test_mini_app_refuses_bad_boundaries(client):
    assert client.post("/app/field?fid=F001", json={"polygon": FIELD[:2]}).status_code == 400
    assert client.post("/app/field?fid=F001", json={"polygon": "x"}).status_code == 400
    tiny = [[76.29, 12.31], [76.29001, 12.31], [76.29001, 12.31001]]
    assert client.post("/app/field?fid=F001", json={"polygon": tiny}).status_code == 400
    huge = [[76.0, 12.0], [77.0, 12.0], [77.0, 13.0], [76.0, 13.0]]
    assert client.post("/app/field?fid=F001", json={"polygon": huge}).status_code == 400
    assert client.post("/app/field", json={"polygon": FIELD}).status_code == 401              # no Telegram sign-in
