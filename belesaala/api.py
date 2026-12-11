"""HTTP API: dashboard, n8n (schedules + fallback), Telegram webhook, ElevenLabs agent tools."""
from __future__ import annotations

import datetime as dt
import tempfile
import time
from dataclasses import asdict
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.security import APIKeyHeader

from belesaala import config, registry, store
from belesaala.channels import intake, router, speech, telegram, voice
from belesaala.data.crops import CROPS
from belesaala.engines.forecast import normal_ndvi
from belesaala.engines.plan_coach import coach
from belesaala.engines import reminders
from belesaala.messages import llm
from belesaala.messages.compose import plan_advice_lines, report_messages
from belesaala.models import CropPlan, Farmer, Loan, Plot
from belesaala.pipeline import analyse, facts
from belesaala.sources import loan_card, satellite, weather

app = FastAPI(title="BELE-SAALA", version="0.2")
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


def _today(d: str | None) -> dt.date:
    d = d or config.DEMO_DATE
    return dt.date.fromisoformat(d) if d else dt.date.today()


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


@app.get("/farmers")
def farmers():
    return [{"id": f.id, "name": f.name, "village": f.village, "district": f.district, "lang": f.lang}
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
    today = _today(date)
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
        store.reset_farmer(fid)
        return {"ok": True, "reset": fid}
    registry.reset_demo(); store.reset()
    return {"ok": True, "reset": "all"}


# ------------------------------------------------------------------ alerts (n8n)
def _cron_key(x_cron_key: str | None = Header(default=None)):
    """Schedule endpoints are called by n8n cloud over the internet: require the shared key when one is set."""
    if config.CRON_KEY and x_cron_key != config.CRON_KEY:
        raise HTTPException(401, "missing or wrong X-Cron-Key")


@app.post("/farmers/{fid}/alert", dependencies=ADMIN)
def send_alert(fid: str, lang: str | None = None, date: str | None = None, dry_run: bool = False):
    f = _farmer(fid)
    res = analyse(f, _today(date))
    return router.deliver(f, "report", report_messages(f, res["forecasts"], res["report"], lang), facts(res), dry_run=dry_run)


@app.post("/farmers/{fid}/call", dependencies=ADMIN)
def call_now(fid: str, date: str | None = None):
    f = _farmer(fid)
    res = analyse(f, _today(date))
    lines = report_messages(f, res["forecasts"], res["report"])
    a = store.new_alert(fid, "report", lines, "call")
    if voice.available():
        store.update_alert(a["id"], call=voice.call(f.phone, lines, f.lang, facts(res)))
    else:
        store.update_alert(a["id"], note="call not configured; printed only")
    return a


@app.post("/alerts/daily", dependencies=[Depends(_cron_key)])
def daily(date: str | None = None, dry_run: bool = False):
    """n8n: every morning, push the report to every farmer whose Debt-Trap Meter is not 'safe'."""
    out = []
    for f in registry.all_farmers():
        res = analyse(f, _today(date))
        if res["report"].level != "safe":
            out.append(router.deliver(f, "report", report_messages(f, res["forecasts"], res["report"]), facts(res), dry_run))
    return {"sent": len(out), "alerts": out}


@app.post("/reminders/run", dependencies=[Depends(_cron_key)])
def run_reminders(date: str | None = None, dry_run: bool = False):
    """n8n: daily. EMI, sowing and spray-before-rain reminders."""
    out = []
    for f in registry.all_farmers():
        rain = weather.rain_next_days(f.plots[0].lat, f.plots[0].lon) if f.plots else []
        for kind, line in reminders.due(f, _today(date), rain):
            out.append(router.deliver(f, kind, [line], dry_run=dry_run))
    return {"sent": len(out), "alerts": out}


@app.post("/alerts/escalate", dependencies=[Depends(_cron_key)])
def escalate(dry_run: bool = False):
    """n8n: every 15 min. Unread chat alerts become AI phone calls."""
    return {"escalated": router.escalate(registry.get, dry_run=dry_run,
                                         get_facts=lambda f: facts(analyse(f, _today(None))))}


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
    fx = facts(analyse(f, _today(None)))
    answer = llm.ask(question, fx, lang or f.lang)
    return {"answer": answer, "grounded": answer is not None}


@app.post("/voice/tools/report")
def voice_tool_report(body: dict):
    """ElevenLabs agent tool: caller's phone -> script + facts to speak from."""
    f = registry.by_phone(body.get("phone", "")) or _farmer(body.get("farmer_id", "F001"))
    res = analyse(f, _today(None))
    return {"script": " ".join(report_messages(f, res["forecasts"], res["report"])), "facts": facts(res)}


@app.post("/voice/tools/plan")
def voice_tool_plan(body: dict):
    """ElevenLabs agent tool: plan collected on the call -> advice to read back."""
    f = registry.by_phone(body.get("phone", "")) or _farmer(body.get("farmer_id", "F001"))
    d = {k: body.get(k) for k in ("crop", "acres", "sowing_month", "urea_bags", "dap_bags", "mop_bags", "seed_kg", "labour_cost")}
    d["crop"] = d["crop"] if d["crop"] in CROPS else "paddy"
    d = {k: (v if v is not None else 0) for k, v in d.items()}
    return {"say": intake.finish_plan(f, d)}


# ------------------------------------------------------------------ Telegram
HELP = {"en": "Send /report for your forecast, /plan to check your crop plan, /loan to add a loan, or a photo of your loan card. You can also send a voice note.",
        "hi": "/report से अनुमान, /plan से फसल योजना जाँच, /loan से कर्ज़ जोड़ें, या लोन कार्ड की फोटो भेजें। आवाज़ में भी भेज सकते हैं।",
        "kn": "ಮುನ್ಸೂಚನೆಗೆ /report, ಬೆಳೆ ಯೋಜನೆ ಪರೀಕ್ಷೆಗೆ /plan, ಸಾಲ ಸೇರಿಸಲು /loan, ಅಥವಾ ಸಾಲದ ಕಾರ್ಡ್ ಫೋಟೋ ಕಳುಹಿಸಿ. ಧ್ವನಿ ಸಂದೇಶವೂ ಕಳುಹಿಸಬಹುದು."}


def _handle_text(chat: int, f: Farmer, text: str) -> str:
    if text.startswith("/report"):
        store.set_session(chat, None)
        res = analyse(f, _today(None))
        return "\n\n".join(report_messages(f, res["forecasts"], res["report"]))
    if text.startswith("/plan"):
        return intake.start(chat, "plan", f.lang)
    if text.startswith("/loan"):
        return intake.start(chat, "loan", f.lang)
    if text.startswith("/lang"):
        parts = text.split()
        if len(parts) > 1 and parts[1] in ("kn", "hi", "en"):
            f.lang = parts[1]; registry.save(f)
        return HELP[f.lang]
    if text.startswith("/help") or text.startswith("/start"):
        return HELP[f.lang]
    sess = store.get_session(chat)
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
    if flow_reply:
        return flow_reply
    answer = llm.ask(text, facts(analyse(f, _today(None))), f.lang)
    return answer or HELP[f.lang]


@app.post("/telegram/webhook")
async def telegram_webhook(req: Request):
    if config.TELEGRAM_WEBHOOK_SECRET and req.headers.get("x-telegram-bot-api-secret-token") != config.TELEGRAM_WEBHOOK_SECRET:
        raise HTTPException(401, "not from Telegram")
    upd = await req.json()
    if "callback_query" in upd:
        cq = upd["callback_query"]
        if cq.get("data", "").startswith("ack:"):
            store.update_alert(cq["data"][4:], acked=True, acked_at=time.time())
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
            telegram.send(chat, intake.start_signup(chat))
        else:
            telegram.send(chat, "Number not registered yet. Please contact your FPO / Raitha Samparka Kendra.")
        return {"ok": True}
    fid = store.chat_farmer(chat)
    if not fid:
        telegram.ask_contact(chat, "ನಮಸ್ಕಾರ! BELE-SAALA (ಬೆಳೆ-ಸಾಲ). Please share your phone number to begin.")
        return {"ok": True}
    f = registry.get(fid)
    if "location" in msg:
        f.plots[0].lat, f.plots[0].lon = float(msg["location"]["latitude"]), float(msg["location"]["longitude"])
        f.plots[0].polygon = None
        registry.save(f)
        telegram.send(chat, {"en": "📍 Farm location saved.", "hi": "📍 खेत की लोकेशन सेव हो गई।",
                             "kn": "📍 ಜಮೀನಿನ ಲೊಕೇಶನ್ ಉಳಿಸಲಾಗಿದೆ."}[f.lang])
        return {"ok": True}
    if "voice" in msg or "audio" in msg:
        media = msg.get("voice") or msg.get("audio")
        text = speech.transcribe(telegram.download(media["file_id"]), f.lang)
        if not text:
            telegram.send(chat, HELP[f.lang]); return {"ok": True}
        telegram.send(chat, f"🎙️ “{text}”")
        telegram.send(chat, _handle_text(chat, f, text))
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
    telegram.send(chat, _handle_text(chat, f, (msg.get("text") or "").strip()))
    return {"ok": True}
