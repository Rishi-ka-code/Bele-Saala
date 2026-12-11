"""HTTP API: dashboard, n8n (schedules + fallback), Telegram webhook + Mini App, ElevenLabs agent tools,
wholesaler delivery sheet."""
from __future__ import annotations

import datetime as dt
import tempfile
import time
from dataclasses import asdict
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.security import APIKeyHeader

from belesaala import config, db, onboard, registry, sangha, store
from belesaala.channels import intake, router, speech, telegram, voice, webapp
from belesaala.data.demo import FARMERS as DEMO_FARMERS
from belesaala.engines import pools, tasks
from belesaala.data.crops import CROPS
from belesaala.engines.forecast import normal_ndvi
from belesaala.engines.plan_coach import coach
from belesaala.engines import reminders
from belesaala.messages import llm
from belesaala.messages.compose import plan_advice_lines, report_messages
from belesaala.models import CropPlan, Farmer, Loan, Plot
from belesaala.pipeline import analyse, facts as _engine_facts
from belesaala.sources import loan_card, satellite, weather

app = FastAPI(title="BELE-SAALA", version="0.3")


def facts(res: dict) -> dict:
    """Engine facts + the farmer's memory (recent updates, open tasks, group purchases): the chat AI and the
    call agent answer from this, so they know what he already did and said."""
    return {**_engine_facts(res), **sangha.memory(res["farmer"]), **sangha.suggestions(res["farmer"], _today(None, res["farmer"]))}
WEB = Path(__file__).resolve().parent / "web"


def _farmer(fid: str) -> Farmer:
    f = registry.get(fid)
    if not f:
        raise HTTPException(404, "farmer not found")
    return f


_ADMIN_HEADER = APIKeyHeader(name="X-Admin-Key", auto_error=False)   # also gives /docs an "Authorize" button


def _admin_key(x_admin_key: str | None = Depends(_ADMIN_HEADER)):
    """Routes that send calls/messages or change data: the server is public, so require ADMIN_KEY when one is set."""
    if config.ADMIN_KEY and x_admin_key != config.ADMIN_KEY:
        raise HTTPException(401, "missing or wrong X-Admin-Key")


ADMIN = [Depends(_admin_key)]


def _today(d: str | None, f: Farmer | None = None) -> dt.date:
    """The date a farmer is assessed on: an explicit ?date= wins; real (registered) farmers live in today's date;
    the demo farmers F001-F003 stay on DEMO_DATE so their scripted mid-season story never moves."""
    if d:
        return dt.date.fromisoformat(d)
    if f is not None and f.live_data:
        return dt.date.today()
    return dt.date.fromisoformat(config.DEMO_DATE) if config.DEMO_DATE else dt.date.today()


# ------------------------------------------------------------------ dashboard
@app.get("/")
def root():
    return RedirectResponse("/dashboard")


@app.get("/dashboard")
def dashboard():
    return FileResponse(WEB / "index.html")


@app.get("/health")
def health():
    return {"ok": True, "telegram": telegram.available(), "call": voice.available(), "stt": speech.available(),
            "llm": llm.available(), "satellite": bool(config.GEE_PROJECT), "demo_date": config.DEMO_DATE}


@app.get("/model")
def model_card():
    """The district yield model's accuracy vs baselines, data sources and training date (for judges)."""
    from belesaala.engines import yield_model
    s = yield_model.summary()
    if s is None:
        raise HTTPException(503, "yield model file missing")
    return s


@app.get("/farmers")
def farmers():
    return [{"id": f.id, "name": f.name, "village": f.village, "district": f.district, "lang": f.lang,
             "demo": not f.live_data}
            for f in registry.all_farmers()]


def _public(f: Farmer) -> dict:
    """Farmer as the open API shows it: phone masked (the server is on the public internet)."""
    d = asdict(f)
    d["phone"] = d["phone"][:3] + "•" * max(0, len(d["phone"]) - 5) + d["phone"][-2:]
    return d


@app.get("/farmers/{fid}/view")
def view(fid: str, lang: str | None = None, date: str | None = None):
    """Everything the dashboard draws, in one call."""
    f = _farmer(fid)
    today = _today(date, f)
    res = analyse(f, today)
    r = res["report"]
    curves = []
    for plan in f.plans:
        series, src = satellite.ndvi_series(plan, f.plots[0], today, 0.82 if plan.crop == "paddy" and not f.live_data else 1.0,
                                            live=f.live_data)
        L = CROPS[plan.crop]["season_days"]
        curves.append({"crop": plan.crop, "source": src, "season_days": L,
                       "observed": series, "normal": [(d, round(normal_ndvi(plan.crop, d), 3)) for d in range(0, L + 1, 5)]})
    plot = f.plots[0]
    return {
        "farmer": {**_public(f), "polygon": satellite._polygon(plot)},
        "today": str(today),
        "facts": facts(res),
        "messages": {l: report_messages(f, res["forecasts"], r, l) for l in ("kn", "hi", "en")},
        "cashflow": [{"month": x.month, "balance": x.balance, "loan_payments": x.loan_payments} for x in r.rows],
        "after": [{"month": x.month, "balance": x.balance} for x in r.after_fixes.rows] if r.after_fixes else None,
        "forecasts": [asdict(x) for x in res["forecasts"]],
        "plan_advice": [{"crop": p.crop, "lines": plan_advice_lines(a, p, lang or f.lang), "saving": a.total_saving}
                        for a, p in zip(res["advice"], f.plans)],
        "ndvi": curves,
        "sources": res["sources"],
        "alerts": sorted([a for a in store.alerts() if a["farmer_id"] == fid], key=lambda a: -a["sent_at"])[:12],
        "channel": "telegram" if (f.telegram_chat_id or store.telegram_chat(fid)) else "call",
        "market": sangha.app_me(f, today),
    }


# ------------------------------------------------------------------ farmer data
@app.post("/farmers", dependencies=ADMIN)
def register(body: dict):
    """Register a farmer (FPO / field agent). Minimal: name, phone, lang, village, lat, lon, acres."""
    fid = registry.new_id()
    f = Farmer(id=fid, name=body["name"], phone=body["phone"], lang=body.get("lang", "kn"),
               village=body.get("village", ""), district=body.get("district", "Mysuru"),
               cash_in_hand=int(body.get("cash_in_hand", 0)),
               household_monthly_expense=int(body.get("household_monthly_expense", 8000)),
               other_monthly_income=int(body.get("other_monthly_income", 0)),
               pmfby_enrolled=bool(body.get("pmfby_enrolled", False)), live_data=bool(body.get("live_data", True)),
               plots=[Plot("P1", body.get("survey_no", ""), body.get("village", ""), float(body["lat"]), float(body["lon"]),
                           float(body.get("acres", 1)), polygon=body.get("polygon"),
                           soil_n=body.get("soil_n", "medium"), soil_p=body.get("soil_p", "medium"),
                           soil_k=body.get("soil_k", "medium"))])
    return _public(registry.save(f))


@app.get("/onboard")
def onboard_page():
    """Field-agent registration: farmer, field boundary on the satellite map, crop plan, loans."""
    return FileResponse(WEB / "onboard.html")


@app.get("/onboard/options")
def onboard_options():
    return {"crops": {k: {"season_days": v["season_days"]} for k, v in CROPS.items()},
            "loan_kinds": {k: {"label": l, "rate": r} for k, (l, r) in onboard.LOAN_KINDS.items()},
            "bot": config.TELEGRAM_BOT_USERNAME}


@app.post("/onboard", dependencies=ADMIN)
def onboard_register(body: dict):
    """One step: build, check and save the farmer the field agent entered; then first advice on his plan."""
    try:
        f = onboard.register(body)
    except LookupError as e:
        raise HTTPException(409, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
    db.log(f.id, "system", "registered", f"registered by field agent; field {f.plots[0].acres:g} acres at "
                                         f"{f.plots[0].lat:.5f}, {f.plots[0].lon:.5f}")
    advice = [{"crop": p.crop, "lines": plan_advice_lines(coach(p, f.plots[0]), p, "en")} for p in f.plans]
    pl = f.plots[0]
    sangha.coordinator(f"🧑‍🌾 New farmer {f.name} ({f.village or f.district}) registered as {f.id}: {pl.acres:g} acres, "
                       f"{', '.join(p.crop for p in f.plans) or 'no crop yet'}, {len(f.loans)} loan(s).",
                       "farmer_registered", farmer_id=f.id, farmer=f.name, village=f.village, district=f.district,
                       acres=pl.acres, lat=pl.lat, lon=pl.lon, crops=[p.crop for p in f.plans], loans=len(f.loans),
                       costly_loans=sum(l.high_cost for l in f.loans), lang=f.lang, dashboard=f"/dashboard?fid={f.id}")
    return {"farmer": _public(f), "polygon": satellite._polygon(f.plots[0]), "advice": advice,
            "dashboard": f"/dashboard?fid={f.id}", "market": f"/app?fid={f.id}"}


@app.get("/fpo")
def fpo_page():
    """FPO register: every farmer, his field on one map, risk, channel, and the live activity feed."""
    return FileResponse(WEB / "fpo.html")


@app.get("/registry", dependencies=ADMIN)
def registry_list():
    """All registered farmers with their fields (for the FPO page). Phone masked; meters are fetched per farmer."""
    reg = {r["ref"]: r["at"] for r in db.q(
        "SELECT ref, MIN(at) AS at FROM events WHERE farmer_id=? AND kind='farmer_registered' GROUP BY ref", (sangha.FPO_FEED,))}
    last = {r["farmer_id"]: r["at"] for r in db.q("SELECT farmer_id, MAX(at) AS at FROM events GROUP BY farmer_id")}
    open_tasks = {r["farmer_id"]: r["n"] for r in db.q("SELECT farmer_id, COUNT(*) AS n FROM tasks WHERE status='open' GROUP BY farmer_id")}
    pools_in = {r["farmer_id"]: r["n"] for r in db.q("SELECT farmer_id, COUNT(*) AS n FROM pool_members GROUP BY farmer_id")}
    out = []
    for f in registry.all_farmers():
        pl = f.plots[0]
        out.append({
            "id": f.id, "name": f.name, "village": f.village, "district": f.district, "lang": f.lang,
            "phone": _public(f)["phone"], "demo": not f.live_data,
            "acres": pl.acres, "lat": pl.lat, "lon": pl.lon, "polygon": satellite._polygon(pl), "traced": bool(pl.polygon),
            "survey_no": pl.survey_no, "crops": [{"crop": p.crop, "acres": p.acres} for p in f.plans],
            "loans": len(f.loans), "costly_loans": sum(l.high_cost for l in f.loans),
            "owed": sum(l.principal for l in f.loans),
            "telegram": bool(f.telegram_chat_id or store.telegram_chat(f.id)), "consent_calls": f.consent_calls,
            "registered_at": reg.get(f.id), "last_activity": last.get(f.id),
            "open_tasks": open_tasks.get(f.id, 0), "pools": pools_in.get(f.id, 0)})
    return out


@app.get("/activity", dependencies=ADMIN)
def activity(n: int = 40):
    """The FPO feed: registrations, group joins, orders, payments, plus fields saved and tasks done."""
    return db.q("SELECT at, farmer_id, via, kind, text, ref FROM events WHERE farmer_id=? "
                "OR kind IN ('field_saved', 'task_done') ORDER BY at DESC, id DESC LIMIT ?",
                (sangha.FPO_FEED, max(1, min(n, 200))))


@app.delete("/farmers/{fid}", dependencies=ADMIN)
def delete_farmer(fid: str):
    """Remove a test registration (demo farmers F001-F003 cannot be deleted)."""
    if not registry.delete(fid):
        raise HTTPException(404, "not found, or a demo farmer")
    store.forget_farmer(fid); sangha.reset_farmer(fid)
    return {"ok": True, "deleted": fid}


@app.post("/farmers/{fid}/plans", dependencies=ADMIN)
def add_plan(fid: str, plan: dict):
    f = _farmer(fid)
    p = CropPlan(**plan)
    f.plans = [x for x in f.plans if x.crop != p.crop] + [p]
    registry.save(f)
    return {"saved": asdict(p), "advice": asdict(coach(p, f.plots[0])), "lines": plan_advice_lines(coach(p, f.plots[0]), p, f.lang)}


@app.post("/farmers/{fid}/loans", dependencies=ADMIN)
def add_loan(fid: str, loan: dict):
    f = _farmer(fid)
    f.loans.append(Loan(**loan))
    registry.save(f)
    return _public(f)


@app.post("/plan/check")
def plan_check(fid: str, plan: dict):
    f = _farmer(fid)
    p = CropPlan(**plan)
    a = coach(p, f.plots[0])
    return {"advice": asdict(a), "lines": plan_advice_lines(a, p, f.lang)}


@app.post("/demo/reset", dependencies=ADMIN)
def demo_reset(fid: str | None = None):
    """With fid (e.g. F001): put that one demo farmer back to the seed data and clear only his alerts;
    sign-ups and phone links stay. Without fid: wipe everything (all farmers, alerts and phone links)."""
    if fid:
        if not registry.reset_one(fid):
            raise HTTPException(404, "not a demo farmer")
        store.reset_farmer(fid); sangha.reset_farmer(fid)
        if fid == "F001":            # Ramesh's story fills the harvester pool: give the demo pools back too
            pools.reset_demo_pools()
        return {"ok": True, "reset": fid}
    registry.reset_demo(); store.reset(); db.reset()
    return {"ok": True, "reset": "all"}


# ------------------------------------------------------------------ alerts (n8n)
def _cron_key(x_cron_key: str | None = Header(default=None)):
    """Schedule endpoints are called by n8n cloud over the internet: require the shared key when one is set."""
    if config.CRON_KEY and x_cron_key != config.CRON_KEY:
        raise HTTPException(401, "missing or wrong X-Cron-Key")


@app.post("/farmers/{fid}/alert", dependencies=ADMIN)
def send_alert(fid: str, lang: str | None = None, date: str | None = None, dry_run: bool = False):
    f = _farmer(fid)
    res = analyse(f, _today(date, f))
    return router.deliver(f, "report", report_messages(f, res["forecasts"], res["report"], lang), facts(res), dry_run=dry_run)


@app.post("/farmers/{fid}/call", dependencies=ADMIN)
def call_now(fid: str, date: str | None = None):
    f = _farmer(fid)
    res = analyse(f, _today(date, f))
    lines = report_messages(f, res["forecasts"], res["report"])
    a = store.new_alert(fid, "report", lines, "call")
    if voice.available():
        store.update_alert(a["id"], call=voice.call(f.phone, lines, f.lang, facts(res), f.name, f.id))
    else:
        store.update_alert(a["id"], note="call not configured; printed only")
    return a


@app.post("/alerts/daily", dependencies=[Depends(_cron_key)])
def daily(date: str | None = None, dry_run: bool = False):
    """n8n: every morning, push the report to every farmer whose Debt-Trap Meter is not 'safe'."""
    out = []
    for f in registry.all_farmers():
        if not f.plans:          # sign-up not finished (no crop yet): no daily warning, the bot asks for /plan instead
            continue
        res = analyse(f, _today(date, f))
        if res["report"].level != "safe":
            out.append(router.deliver(f, "report", report_messages(f, res["forecasts"], res["report"]), facts(res), dry_run))
    return {"sent": len(out), "alerts": out}


@app.post("/reminders/run", dependencies=[Depends(_cron_key)])
def run_reminders(date: str | None = None, dry_run: bool = False):
    """n8n: daily. EMI, sowing and spray-before-rain reminders. Each reminder becomes a task in his list and is
    sent once (EMI and sowing once a month, rain once a day), so a daily run never repeats it."""
    out = []
    for f in registry.all_farmers():
        rain = weather.rain_next_days(f.plots[0].lat, f.plots[0].lon) if f.plots else []
        for t in sangha.sync_tasks(f, _today(date, f), rain):
            out.append(router.deliver(f, t["kind"], [t["title"]], dry_run=dry_run))
            if not dry_run:
                tasks.mark_sent(t["id"])
    return {"sent": len(out), "alerts": out}


@app.post("/alerts/escalate", dependencies=[Depends(_cron_key)])
def escalate(dry_run: bool = False):
    """n8n: every 15 min. Unread chat alerts become AI phone calls."""
    return {"escalated": router.escalate(registry.get, dry_run=dry_run,
                                         get_facts=lambda f: facts(analyse(f, _today(None, f))))}


@app.get("/alerts")
def alerts():
    return sorted(store.alerts(), key=lambda a: -a["sent_at"])


@app.post("/alerts/{aid}/ack", dependencies=ADMIN)
def ack(aid: str):
    return store.update_alert(aid, acked=True) or {}


@app.post("/demo/unread-to-call", dependencies=ADMIN)
def demo_unread_to_call(fid: str = "F001"):
    """Live demo: pretend the latest chat alert has been unread for hours, then escalate now."""
    for a in store.alerts():
        if a["farmer_id"] == fid and a["channel"] == "telegram" and not a["acked"]:
            store.update_alert(a["id"], sent_at=time.time() - (config.ESCALATE_AFTER_MIN + 1) * 60)
    return escalate()


# ------------------------------------------------------------------ AI layer
@app.post("/ask")
def ask(fid: str, question: str, lang: str | None = None):
    f = _farmer(fid)
    fx = facts(analyse(f, _today(None, f)))
    answer = llm.ask(question, fx, lang or f.lang)
    return {"answer": answer, "grounded": answer is not None}


def _voice_farmer(body: dict) -> Farmer:
    """Outbound calls send {{farmer_id}}; inbound calls only have the caller's phone."""
    fid = (body.get("farmer_id") or "").strip()
    if fid and registry.get(fid):
        return registry.get(fid)
    phone = "".join(c for c in body.get("phone", "") if c.isdigit())
    return (registry.by_phone(phone) if len(phone) >= 10 else None) or _farmer("F001")


@app.post("/voice/tools/report")
def voice_tool_report(body: dict):
    """ElevenLabs agent tool: caller's phone -> script + facts to speak from."""
    f = _voice_farmer(body)
    res = analyse(f, _today(None, f))
    return {"script": " ".join(report_messages(f, res["forecasts"], res["report"])), "facts": facts(res)}


@app.post("/voice/tools/market")
def voice_tool_market(body: dict):
    """ElevenLabs agent tool: group purchases he can join (numbered), to read out and offer."""
    f = _voice_farmer(body)
    today = _today(None, f)
    item = sangha.find_item(f, body.get("want") or "", today) if body.get("want") else None
    if item:
        try:
            p = sangha.pool_for_item(f, item, today)
            ps = [p]
            text = pools.line(p, f.lang) + (f" {p['why']}" if p.get("why") else "")
        except KeyError:
            text, ps = sangha.MARKET_NONE[f.lang], []
    else:
        text, ps = sangha.market_text(f, today)
    return {"say": text, "offers": [{"number": i + 1, "pool_id": p["id"], "item": p["item"], "label": p["label"],
                                     "qty": p["my_qty"] or p["suggested_qty"], "unit": p["unit_label"],
                                     "price": p["pool_price"], "shop_price": p["mrp"], "status": p["status"],
                                     "joined": p["joined"]} for i, p in enumerate(ps)]}


@app.post("/voice/tools/join")
def voice_tool_join(body: dict):
    """ElevenLabs agent tool: he said yes on the call. Body: phone + one of pool_id / item / number, optional qty."""
    f = _voice_farmer(body)
    today = _today(None, f)
    ps = pools.for_farmer(f, today)
    n = body.get("number")
    p = next((x for x in ps if x["id"] == body.get("pool_id") or (body.get("item") and x["item"] == body.get("item"))), None) \
        or (ps[int(n) - 1] if str(n or "").isdigit() and 1 <= int(n) <= len(ps) else None)
    item = body.get("item") if body.get("item") in pools.ITEMS else \
        sangha.find_item(f, body.get("want") or body.get("item") or "", today)
    if not p and item:                    # something outside his crop plan: the nearest open group for it
        try:
            p = sangha.pool_for_item(f, item, today)
        except KeyError:
            p = None
    if not p:
        return {"say": sangha.market_text(f, today)[0]}
    try:
        return {"say": sangha.join_pool(f, p["id"], body.get("qty"), "call", today, registry.get)["reply"]}
    except (KeyError, ValueError) as e:
        return {"say": str(e)}


@app.post("/voice/tools/task_done")
def voice_tool_task_done(body: dict):
    """ElevenLabs agent tool: he says he finished something ("I paid the EMI"). Body: phone, what."""
    f = _voice_farmer(body)
    what = (body.get("what") or "").strip()
    say = sangha.done_from_words(f, what if tasks.says_done(what) else f"done {what}", "call")
    return {"say": say or sangha.tasks_text(f)[0]}


@app.post("/voice/tools/note")
def voice_tool_note(body: dict):
    """ElevenLabs agent tool: anything he tells us that should be remembered next time (one short sentence)."""
    f = _voice_farmer(body)
    if (body.get("text") or "").strip():
        db.log(f.id, "call", "said", body["text"].strip())
    return {"ok": True}


@app.post("/voice/tools/plan")
def voice_tool_plan(body: dict):
    """ElevenLabs agent tool: plan collected on the call -> advice to read back."""
    f = _voice_farmer(body)
    d = {k: body.get(k) for k in ("crop", "acres", "sowing_month", "urea_bags", "dap_bags", "mop_bags", "seed_kg", "labour_cost")}
    d["crop"] = d["crop"] if d["crop"] in CROPS else "paddy"
    d = {k: (v if v is not None else 0) for k, v in d.items()}
    return {"say": intake.finish_plan(f, d)}


# ------------------------------------------------------------------ Telegram
HELP = {"en": "Send /report for your forecast, /plan to check your crop plan, /loan to add a loan, or a photo of your loan card. "
              "/market to buy together with other farmers, /tasks for your to-do list, /field to mark your field. "
              "You can also send a voice note.",
        "hi": "/report से अनुमान, /plan से फसल योजना जाँच, /loan से कर्ज़ जोड़ें, या लोन कार्ड की फोटो भेजें। "
              "/market से मिलकर ख़रीदें, /tasks से अपने काम देखें, /field से अपना खेत लगाएँ। आवाज़ में भी भेज सकते हैं।",
        "kn": "ಮುನ್ಸೂಚನೆಗೆ /report, ಬೆಳೆ ಯೋಜನೆ ಪರೀಕ್ಷೆಗೆ /plan, ಸಾಲ ಸೇರಿಸಲು /loan, ಅಥವಾ ಸಾಲದ ಕಾರ್ಡ್ ಫೋಟೋ ಕಳುಹಿಸಿ. "
              "ಒಟ್ಟಾಗಿ ಖರೀದಿಸಲು /market, ನಿಮ್ಮ ಕೆಲಸಗಳಿಗೆ /tasks, ಜಮೀನು ಗುರುತಿಸಲು /field. ಧ್ವನಿ ಸಂದೇಶವೂ ಕಳುಹಿಸಬಹುದು."}


def _with_offer(chat: int, f: Farmer, text: str, via: str, fresh: Farmer | None = None) -> str:
    """After advice, offer the inputs he will need, bought together (reply YES)."""
    offer = sangha.offer_after_advice(fresh or f, _today(None, f))
    if not offer:
        return text
    store.set_session(chat, {"flow": "market_offer", "pids": offer[1], "via": via})
    return text + "\n\n" + offer[0]


def _send_market(chat: int, f: Farmer) -> None:
    text, ps = sangha.market_text(f, _today(None, f))
    rows = []
    if sangha.app_url().startswith("https://"):      # Mini Apps need https
        rows.append([{"text": sangha.OPEN_APP[f.lang], "web_app": {"url": sangha.app_url()}}])
    rows += [[{"text": sangha.JOIN_BTN[f.lang].format(item=p["label"])[:60], "callback_data": f"join:{p['id']}"}]
             for p in ps if p["status"] == "open" and not p["joined"]]
    telegram.send_buttons(chat, text, rows) if rows else telegram.send(chat, text)


def _send_tasks(chat: int, f: Farmer) -> None:
    text, open_ = sangha.tasks_text(f)
    rows = [[{"text": f"✅ {i + 1}", "callback_data": f"done:{t['id']}"}] for i, t in enumerate(open_)
            if t["kind"] not in tasks.FARMER_CANNOT_CLOSE]
    telegram.send_buttons(chat, text, rows) if rows else telegram.send(chat, text)


def _handle_text(chat: int, f: Farmer, text: str, via: str = "telegram") -> str:
    """Reply text ('' when the reply was already sent, e.g. a message with buttons)."""
    if text.startswith("/market"):
        store.set_session(chat, None); _send_market(chat, f); return ""
    if text.startswith("/tasks"):
        store.set_session(chat, None); _send_tasks(chat, f); return ""
    if text.startswith("/done"):
        parts = text.split()
        if len(parts) > 1 and parts[1].isdigit():
            return sangha.done_by_number(f, int(parts[1]), via)
        _send_tasks(chat, f); return ""
    if text.startswith("/report"):
        store.set_session(chat, None)
        res = analyse(f, _today(None, f))
        return _with_offer(chat, f, "\n\n".join(report_messages(f, res["forecasts"], res["report"])), via)
    if text.startswith("/plan"):
        return intake.start(chat, "plan", f.lang)
    if text.startswith("/loan"):
        return intake.start(chat, "loan", f.lang)
    if text.startswith(("/field", "/location")):
        store.set_session(chat, {"flow": "field", "step": 0, "data": {}})
        return intake.ask_field(chat, f.lang)
    if text.startswith("/lang"):
        parts = text.split()
        if len(parts) > 1 and parts[1] in ("kn", "hi", "en"):
            f.lang = parts[1]; registry.save(f)
        return HELP[f.lang]
    if text.startswith("/help") or text.startswith("/start"):
        return HELP[f.lang]
    sess = store.get_session(chat)
    if sess and sess.get("flow") == "market_offer":       # he is answering "want these cheaper together?"
        reply, nxt = sangha.answer_offer(f, sess, text, _today(None, f), registry.get)
        store.set_session(chat, nxt)
        if reply:
            return reply
        sess = None
    if sess and sess.get("flow") == "loan_photo":
        if text.strip().lower() in ("1", "yes", "ok", "haan", "ಹೌದು", "हाँ", "ha"):
            d = sess["data"]
            f.loans.append(Loan(d["lender"], d["kind"], int(d["principal"]), float(d["annual_rate"] or 24), d["schedule"],
                                emi=int(d["emi"] or 0), months_left=int(d["months"] or 12)))
            registry.save(f); store.set_session(chat, None)
            return intake.SAVED_LOAN[f.lang].format(lender=d["lender"])
        store.set_session(chat, None)
        return intake.start(chat, "loan", f.lang)
    flow_reply = intake.reply(chat, f, text)
    if flow_reply is not None:                              # '' = the flow already sent its message (with buttons)
        if sess and sess.get("flow") == "plan" and store.get_session(chat) is None:   # plan advice done: offer the inputs
            return _with_offer(chat, f, flow_reply, via, registry.get(f.id))
        return flow_reply
    if text and not text.startswith("/"):
        db.log(f.id, via, "said", text)                  # remembered for the next chat or call
        done = sangha.done_from_words(f, text, via)
        if done:
            return done
        want = sangha.market_intent(f, text, _today(None, f))      # "I want a sprayer", "ಟಾರ್ಪಾಲಿನ್ ಬೇಕು", "market"
        if want:
            reply, pids = want
            store.set_session(chat, {"flow": "market_offer", "pids": pids, "via": via} if pids else None)
            return reply
    answer = llm.ask(text, facts(analyse(f, _today(None, f))), f.lang)
    return answer or HELP[f.lang]


@app.post("/telegram/webhook")
async def telegram_webhook(req: Request):
    if config.TELEGRAM_WEBHOOK_SECRET and req.headers.get("x-telegram-bot-api-secret-token") != config.TELEGRAM_WEBHOOK_SECRET:
        raise HTTPException(401, "not from Telegram")
    upd = await req.json()
    if "callback_query" in upd:
        cq = upd["callback_query"]
        data = cq.get("data", "")
        if data.startswith("ack:"):
            store.update_alert(data[4:], acked=True, acked_at=time.time())
        elif data.startswith(("join:", "done:")):
            chat_id = ((cq.get("message") or {}).get("chat") or {}).get("id") or (cq.get("from") or {}).get("id")
            fid = store.chat_farmer(chat_id) if chat_id else None
            f = registry.get(fid) if fid else None
            if f:
                try:
                    if data.startswith("join:"):
                        reply = sangha.join_pool(f, data[5:], None, "telegram", _today(None, f), registry.get)["reply"]
                    else:
                        t = sangha.complete_task(f, data[5:], "telegram")
                        reply = sangha.TASK_DONE[f.lang].format(title=t["title"])
                except (KeyError, ValueError) as e:
                    reply = str(e)
                telegram.send(chat_id, reply)
        telegram.answer_callback(cq["id"])
        return {"ok": True}
    msg = upd.get("message") or {}
    chat = msg.get("chat", {}).get("id")
    if not chat:
        return {"ok": True}
    if "contact" in msg:
        contact = msg["contact"]
        if contact.get("user_id") is None or contact.get("user_id") != (msg.get("from") or {}).get("id"):
            telegram.ask_contact(chat, "Please share your own number with the button below.")   # not a forwarded card
            return {"ok": True}
        f = registry.by_phone(contact["phone_number"])
        if f:
            store.link_telegram(f.id, chat)
            telegram.send(chat, f"✅ {f.name}\n\n{HELP[f.lang]}")
        elif config.OPEN_SIGNUP:
            f = registry.save(Farmer(
                id=registry.new_id(), name=(contact.get("first_name") or "Farmer")[:40],
                phone="+" + "".join(c for c in contact["phone_number"] if c.isdigit()), lang="kn",
                village="", district="Mysuru", cash_in_hand=0, household_monthly_expense=8000, other_monthly_income=0,
                has_internet=True, live_data=True, plots=[Plot("P1", "", "", 12.2958, 76.6394, 1.0)]))   # Mysuru until he shares 📍
            store.link_telegram(f.id, chat)
            sangha.coordinator(f"🧑‍🌾 {f.name} signed up on Telegram as {f.id} (finishing the questions now).",
                               "farmer_registered", farmer_id=f.id, farmer=f.name, via="telegram")
            telegram.send(chat, intake.start_signup(chat))
        else:
            telegram.send(chat, "Number not registered yet. Please contact your FPO / Raitha Samparka Kendra.")
        return {"ok": True}
    fid = store.chat_farmer(chat)
    if not fid:
        telegram.ask_contact(chat, "ನಮಸ್ಕಾರ! BELE-SAALA (ಬೆಳೆ-ಸಾಲ). Please share your phone number to begin.")
        return {"ok": True}
    f = registry.get(fid)
    if "location" in msg:                 # 📍 button (request_location) or 📎 → Location
        f.plots[0].lat, f.plots[0].lon = float(msg["location"]["latitude"]), float(msg["location"]["longitude"])
        f.plots[0].polygon = None
        registry.save(f)
        db.log(f.id, "telegram", "field_saved", f"field location {f.plots[0].lat:.5f}, {f.plots[0].lon:.5f}")
        intake.field_saved(chat, f)
        return {"ok": True}
    if "voice" in msg or "audio" in msg:
        media = msg.get("voice") or msg.get("audio")
        text = speech.transcribe(telegram.download(media["file_id"]), f.lang)
        if not text:
            telegram.send(chat, HELP[f.lang]); return {"ok": True}
        telegram.send(chat, f"🎙️ “{text}”")
        out = _handle_text(chat, f, text, via="telegram voice note")
        if out:
            telegram.send(chat, out)
        return {"ok": True}
    if "photo" in msg:
        img = telegram.download(msg["photo"][-1]["file_id"])
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp.write(img)
        raw = loan_card.ocr(tmp.name)
        d = loan_card.parse(raw) if raw else None
        if not d or not d.get("principal"):
            telegram.send(chat, intake.start(chat, "loan", f.lang)); return {"ok": True}
        store.set_session(chat, {"flow": "loan_photo", "step": 0, "data": d})
        telegram.send(chat, f"📄 {d['lender']}\n₹{d['principal']:,} · {d['annual_rate'] or '?'}% · EMI ₹{d['emi'] or '-'}\n\n"
                            + {"en": "Is this right? Reply 1 = yes, 2 = no (I will ask step by step)",
                               "hi": "क्या यह सही है? 1 = हाँ, 2 = नहीं",
                               "kn": "ಇದು ಸರಿಯೇ? 1 = ಹೌದು, 2 = ಇಲ್ಲ"}[f.lang])
        return {"ok": True}
    out = _handle_text(chat, f, (msg.get("text") or "").strip())
    if out:
        telegram.send(chat, out)
    return {"ok": True}


# ------------------------------------------------------------------ Telegram Mini App (farmer's market)
def _app_farmer(request: Request, fid: str | None = None) -> Farmer:
    """Inside Telegram: the signed initData says who he is (his chat must be linked by sharing his phone).
    In a plain browser: ?fid= for the demo farmers (APP_BROWSER_DEMO), or any farmer with the admin key."""
    init = request.headers.get("x-telegram-init-data", "")
    if init:
        user = webapp.verify(init, config.TELEGRAM_BOT_TOKEN)
        if not user:
            raise HTTPException(401, "Telegram sign-in failed: close and open the market again.")
        linked = store.chat_farmer(int(user["id"]))
        if not linked:
            raise HTTPException(403, "Open the bot, send /start and share your phone number first.")
        return _farmer(linked)
    admin_ok = not config.ADMIN_KEY or request.headers.get("x-admin-key") == config.ADMIN_KEY
    if fid and ((config.APP_BROWSER_DEMO and fid in DEMO_FARMERS) or admin_ok):
        return _farmer(fid)
    raise HTTPException(401, "Open this page from the BELE-SAALA Telegram bot (/market).")


def _err(e: Exception) -> HTTPException:
    return HTTPException(404 if isinstance(e, KeyError) else 400, str(e).strip("'\""))


@app.get("/app")
def mini_app():
    return FileResponse(WEB / "app.html")


@app.get("/app/field")
def field_page():
    """Mini App: the farmer traces his own field boundary on the satellite map (opened from the bot's 🗺️ button)."""
    return FileResponse(WEB / "field.html")


@app.get("/app/field/data")
def field_data(f: Farmer = Depends(_app_farmer)):
    p = f.plots[0]
    return {"name": f.name, "lang": f.lang, "village": f.village, "lat": p.lat, "lon": p.lon, "acres": p.acres,
            "polygon": [list(x) for x in p.polygon] if p.polygon else None}


@app.post("/app/field")
def field_save(body: dict, f: Farmer = Depends(_app_farmer)):
    """Save the traced boundary ([lon, lat] corners): centre, area in acres; the bot confirms in his chat."""
    try:
        poly = [(round(float(x[0]), 6), round(float(x[1]), 6)) for x in body.get("polygon") or []]
    except (TypeError, ValueError, IndexError):
        raise HTTPException(400, "polygon: a list of [lon, lat] corners")
    if len(poly) < 3:
        raise HTTPException(400, "polygon: mark at least 3 corners")
    lon, lat = sum(x[0] for x in poly) / len(poly), sum(x[1] for x in poly) / len(poly)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise HTTPException(400, "polygon: corners are [lon, lat]")
    acres = onboard.polygon_acres([list(x) for x in poly])
    if not 0.05 <= acres <= 500:
        raise HTTPException(400, f"polygon: {acres:.2f} acres is not a farm field (0.05 to 500)")
    p = f.plots[0]
    p.polygon, p.lat, p.lon, p.acres = poly, round(lat, 6), round(lon, 6), round(acres, 2)
    registry.save(f)
    db.log(f.id, "app", "field_saved", f"field boundary {p.acres:g} acres, {len(poly)} corners, at {p.lat:.5f}, {p.lon:.5f}")
    chat = f.telegram_chat_id or store.telegram_chat(f.id)
    if chat and telegram.available():
        try:
            intake.field_saved(chat, f, p.acres)
        except Exception as e:  # noqa: BLE001
            print(f"[field] telegram confirm failed: {type(e).__name__}")
    return {"ok": True, "acres": p.acres, "lat": p.lat, "lon": p.lon, "corners": len(poly)}


@app.get("/app/me")
def app_me(f: Farmer = Depends(_app_farmer)):
    return sangha.app_me(f, _today(None, f))


@app.post("/app/pools/{pid}/join")
def app_join(pid: str, body: dict | None = None, f: Farmer = Depends(_app_farmer)):
    try:
        return sangha.join_pool(f, pid, (body or {}).get("qty"), "app", _today(None, f), registry.get)
    except (KeyError, ValueError) as e:
        raise _err(e)


@app.post("/app/pools/{pid}/leave")
def app_leave(pid: str, f: Farmer = Depends(_app_farmer)):
    try:
        return {"ok": True, "reply": sangha.leave_pool(f, pid, "app")}
    except (KeyError, ValueError) as e:
        raise _err(e)


@app.post("/app/tasks/{tid}/done")
def app_task_done(tid: str, f: Farmer = Depends(_app_farmer)):
    try:
        t = sangha.complete_task(f, tid, "app")
    except (KeyError, ValueError) as e:
        raise _err(e)
    return {"id": t["id"], "title": t["title"], "status": t["status"], "kind": t["kind"]}


# ------------------------------------------------------------------ wholesaler + FPO
@app.get("/deliver/{token}")
def deliver_page(token: str):
    """The wholesaler's delivery sheet. The token in the link is the key: only he (and the FPO) get it."""
    if not pools.by_token(token):
        raise HTTPException(404, "order not found")
    return FileResponse(WEB / "deliver.html")


@app.get("/deliver/{token}/sheet")
def deliver_sheet(token: str):
    sheet = sangha.delivery_sheet(token, registry.get)
    if not sheet:
        raise HTTPException(404, "order not found")
    return sheet


@app.post("/deliver/{token}/rows/{fid}")
def deliver_mark(token: str, fid: str, body: dict):
    try:
        return sangha.record_delivery(token, fid, body.get("status", ""), body.get("pay_mode"), registry.get)
    except (KeyError, ValueError) as e:
        raise _err(e)


@app.get("/pools", dependencies=ADMIN)
def all_pools():
    """FPO view: every group purchase, with members and the delivery-sheet link once ordered."""
    return [{**{k: v for k, v in p.items() if k != "token"},
             "sheet": sangha.sheet_url(p) if p.get("token") else None} for p in pools.all_pools()]
