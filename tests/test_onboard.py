"""Field-agent onboarding: one form registers a farmer with his field boundary, crop plan and loans."""
from test_flows import client  # noqa: F401  (fixture)

from belesaala import onboard

# a ~2-acre rectangle near Hunsur, [lon, lat]
FIELD = [[76.2900, 12.3100], [76.2909, 12.3100], [76.2909, 12.3108], [76.2900, 12.3108]]


def form(**kw):
    b = {"name": "Manjunath", "phone": "98450 12345", "lang": "kn", "village": "Hunsur", "district": "Mysuru",
         "polygon": FIELD, "consent": True, "has_telegram": True,
         "plan": {"crop": "ragi", "sowing_month": 7, "urea_bags": 2, "dap_bags": 1.5, "labour_cost": 12000},
         "loans": [{"kind": "mfi", "lender": "Spandana", "principal": 40000, "annual_rate": 24,
                    "schedule": "monthly", "emi": 2200},
                   {"kind": "moneylender", "principal": 25000, "annual_rate": 36, "schedule": "bullet", "due_month": 1}]}
    b.update(kw)
    return b


def test_polygon_area():
    a = onboard.polygon_acres(FIELD)
    assert 2.0 < a < 2.4      # 97.8 m x 89 m ≈ 2.15 acres


def test_onboard_registers_everything(client):
    r = client.post("/onboard", json=form())
    assert r.status_code == 200, r.text
    d = r.json(); f = d["farmer"]
    assert f["id"] == "F004" and f["phone"].endswith("45") and "•" in f["phone"]
    p = f["plots"][0]
    assert abs(p["lat"] - 12.3104) < 1e-4 and abs(p["lon"] - 76.29045) < 1e-4 and 2.0 < p["acres"] < 2.4
    assert len(p["polygon"]) == 4
    assert f["plans"][0]["harvest_month"] == 11 and f["live_data"] is True
    assert [l["kind"] for l in f["loans"]] == ["mfi", "moneylender"] and f["loans"][0]["months_left"] == 19
    assert d["advice"][0]["lines"] and d["dashboard"] == "/dashboard?fid=F004"
    v = client.get("/farmers/F004/view?date=2025-09-20").json()
    assert v["farmer"]["polygon"] == [list(x) for x in p["polygon"]]
    assert v["facts"]["debt_trap_meter"] >= 0


def test_onboard_refuses_bad_input(client):
    assert client.post("/onboard", json=form(consent=False)).status_code == 400
    assert client.post("/onboard", json=form(polygon=FIELD[:2])).status_code == 400
    assert client.post("/onboard", json=form(phone="123")).status_code == 400
    assert client.post("/onboard", json=form(loans=[{"kind": "mfi", "principal": 1000, "schedule": "monthly"}])).status_code == 400
    assert client.post("/onboard", json=form()).status_code == 200
    assert client.post("/onboard", json=form(name="Someone else")).status_code == 409   # same phone


def test_onboarded_farmer_links_on_telegram_and_can_be_deleted(client):
    fid = client.post("/onboard", json=form(polygon=None, lat=12.31, lon=76.29, acres=1.5)).json()["farmer"]["id"]
    client.post("/telegram/webhook", json={"message": {"chat": {"id": 77}, "from": {"id": 77},
                                                       "contact": {"phone_number": "919845012345", "user_id": 77}}})
    from belesaala import store
    assert store.chat_farmer(77) == fid
    assert client.delete("/farmers/F001").status_code == 404           # demo farmers stay
    assert client.delete(f"/farmers/{fid}").json()["deleted"] == fid
    assert store.chat_farmer(77) is None and fid not in [f["id"] for f in client.get("/farmers").json()]


def test_onboard_page_and_options(client):
    assert client.get("/onboard").status_code == 200
    o = client.get("/onboard/options").json()
    assert "ragi" in o["crops"] and o["loan_kinds"]["moneylender"]["rate"] == 36.0


def test_events_go_to_n8n(client, monkeypatch):
    from belesaala import config, hooks
    posted = []
    monkeypatch.setattr(config, "N8N_WEBHOOK_URL", "https://n8n.example/webhook/belesaala")
    monkeypatch.setattr(hooks, "_post", lambda url, body: posted.append((url, body)))
    client.post("/onboard", json=form())
    import time; time.sleep(0.2)
    url, body = posted[-1]
    assert url.endswith("/belesaala") and body["event"] == "farmer_registered"
    assert body["data"]["farmer_id"] == "F004" and body["data"]["costly_loans"] == 2
    assert "phone" not in body["data"]                   # no phone numbers leave the server


def test_fpo_register_and_feed(client):
    assert client.get("/fpo").status_code == 200
    client.post("/onboard", json=form())
    reg = {f["id"]: f for f in client.get("/registry").json()}
    f = reg["F004"]
    assert not f["demo"] and f["traced"] and f["registered_at"] and f["costly_loans"] == 2 and "•" in f["phone"]
    assert reg["F001"]["demo"] and len(f["polygon"]) == 4
    feed = client.get("/activity").json()
    assert feed[0]["kind"] == "farmer_registered" and "Manjunath" in feed[0]["text"]
    client.delete("/farmers/F004")
    assert not any("Manjunath" in e["text"] for e in client.get("/activity").json())   # his lines leave the feed


def test_unfinished_signup_gets_no_scary_daily_warning(client):
    from belesaala import registry
    f = client.post("/onboard", json=form(plan=None, loans=[], household_monthly_expense=40000, cash_in_hand=20000)).json()["farmer"]
    v = client.get(f"/farmers/{f['id']}/view?date=2025-09-20").json()
    en = " ".join(v["messages"]["en"])
    assert "loan payments" not in en and "household spending" in en and "/plan" in en
    sent = client.post("/alerts/daily?date=2025-09-20&dry_run=true").json()
    assert f["id"] not in [a["farmer_id"] for a in sent["alerts"]] and "F001" in [a["farmer_id"] for a in sent["alerts"]]


def test_real_farmers_live_in_today_demo_farmers_stay_on_demo_date(client):
    import datetime as dt
    fid = client.post("/onboard", json=form()).json()["farmer"]["id"]
    assert client.get(f"/farmers/{fid}/view").json()["today"] == str(dt.date.today())
    assert client.get("/farmers/F001/view").json()["today"] == "2025-09-20"
    assert {f["id"]: f["demo"] for f in client.get("/farmers").json()}[fid] is False
