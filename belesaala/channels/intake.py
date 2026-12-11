"""Step-by-step chat flows so a farmer can give his crop plan and loans in his own language.
Same questions are used by the voice agent (as a checklist) and the Telegram bot (one by one)."""
from __future__ import annotations

from belesaala import config, registry, store
from belesaala.channels import telegram
from belesaala.data.crops import CROPS
from belesaala.engines.plan_coach import coach
from belesaala.messages import parse
from belesaala.models import CropPlan, Loan

Q = {
    "plan": [
        ("crop", {"en": "Which crop? (paddy / sugarcane / ragi / maize)", "hi": "कौन सी फसल? (धान / गन्ना / रागी / मक्का)",
                  "kn": "ಯಾವ ಬೆಳೆ? (ಭತ್ತ / ಕಬ್ಬು / ರಾಗಿ / ಮೆಕ್ಕೆಜೋಳ)"}),
        ("acres", {"en": "How many acres?", "hi": "कितने एकड़?", "kn": "ಎಷ್ಟು ಎಕರೆ?"}),
        ("sowing_month", {"en": "Sowing month?", "hi": "बुवाई का महीना?", "kn": "ಬಿತ್ತನೆ ತಿಂಗಳು?"}),
        ("urea_bags", {"en": "Urea bags per acre?", "hi": "प्रति एकड़ यूरिया की बोरियाँ?", "kn": "ಎಕರೆಗೆ ಯೂರಿಯಾ ಎಷ್ಟು ಚೀಲ?"}),
        ("dap_bags", {"en": "DAP bags per acre?", "hi": "प्रति एकड़ डीएपी की बोरियाँ?", "kn": "ಎಕರೆಗೆ ಡಿಎಪಿ ಎಷ್ಟು ಚೀಲ?"}),
        ("mop_bags", {"en": "Potash (MOP) bags per acre?", "hi": "प्रति एकड़ पोटाश (एमओपी) की बोरियाँ?", "kn": "ಎಕರೆಗೆ ಪೊಟ್ಯಾಷ್ (ಎಂಓಪಿ) ಎಷ್ಟು ಚೀಲ?"}),
        ("seed_kg", {"en": "Seed kg per acre? (0 if not sure)", "hi": "प्रति एकड़ बीज कितने किलो? (पता न हो तो 0)",
                     "kn": "ಎಕರೆಗೆ ಬೀಜ ಎಷ್ಟು ಕೆಜಿ? (ಗೊತ್ತಿಲ್ಲದಿದ್ದರೆ 0)"}),
        ("labour_cost", {"en": "Total labour + other costs this season, in rupees?", "hi": "इस सीज़न मज़दूरी + बाकी खर्च कुल कितने रुपये?",
                         "kn": "ಈ ಹಂಗಾಮಿನ ಕೂಲಿ + ಇತರ ಖರ್ಚು ಒಟ್ಟು ಎಷ್ಟು ರೂಪಾಯಿ?"}),
    ],
    "loan": [
        ("lender", {"en": "Who gave the loan? (bank / society / microfinance / moneylender / SHG)",
                    "hi": "कर्ज़ किससे लिया? (बैंक / सोसाइटी / माइक्रोफाइनेंस / साहूकार / SHG)",
                    "kn": "ಸಾಲ ಯಾರಿಂದ? (ಬ್ಯಾಂಕ್ / ಸಂಘ / ಮೈಕ್ರೋಫೈನಾನ್ಸ್ / ಲೇವಾದೇವಿಗಾರ / ಸ್ವಸಹಾಯ ಸಂಘ)"}),
        ("principal", {"en": "How much is left to repay, in rupees?", "hi": "कितना कर्ज़ बाकी है, रुपये में?", "kn": "ಇನ್ನೂ ಎಷ್ಟು ಸಾಲ ಬಾಕಿ ಇದೆ (ರೂಪಾಯಿ)?"}),
        ("rate", {"en": "Interest: % per year, or rupees per 100 per month?", "hi": "ब्याज: सालाना %, या हर महीने सौ पर कितने रुपये?",
                  "kn": "ಬಡ್ಡಿ: ವರ್ಷಕ್ಕೆ %, ಅಥವಾ ತಿಂಗಳಿಗೆ ನೂರಕ್ಕೆ ಎಷ್ಟು ರೂಪಾಯಿ?"}),
        ("schedule", {"en": "How do you repay? 1 = monthly instalment, 2 = all at once, 3 = interest monthly, principal later",
                      "hi": "कैसे चुकाते हैं? 1 = मासिक किस्त, 2 = एक साथ, 3 = हर महीने ब्याज, मूल बाद में",
                      "kn": "ಹೇಗೆ ತೀರಿಸುತ್ತೀರಿ? 1 = ತಿಂಗಳ ಕಂತು, 2 = ಒಮ್ಮೆಗೇ, 3 = ತಿಂಗಳಿಗೆ ಬಡ್ಡಿ, ಅಸಲು ನಂತರ"}),
        ("when", {"en": "Monthly instalment amount? (or the month it is due)", "hi": "मासिक किस्त कितनी? (या किस महीने देना है)",
                  "kn": "ತಿಂಗಳ ಕಂತು ಎಷ್ಟು? (ಅಥವಾ ಯಾವ ತಿಂಗಳು ಕಟ್ಟಬೇಕು)"}),
    ],
}
SIGNUP_LANG = "ಭಾಷೆ ಆಯ್ಕೆಮಾಡಿ / भाषा चुनें / Choose language:\n1 = ಕನ್ನಡ\n2 = हिंदी\n3 = English"
SIGNUP = [
    ("village", {"en": "Which village is your farm in?", "hi": "आपका खेत किस गाँव में है?", "kn": "ನಿಮ್ಮ ಜಮೀನು ಯಾವ ಊರಿನಲ್ಲಿದೆ?"}),
    ("acres", {"en": "How many acres do you farm in total?", "hi": "कुल कितने एकड़ में खेती करते हैं?",
               "kn": "ಒಟ್ಟು ಎಷ್ಟು ಎಕರೆ ಬೇಸಾಯ ಮಾಡುತ್ತೀರಿ?"}),
    ("household_monthly_expense", {"en": "How much does your household spend in a month, in rupees?",
                                   "hi": "घर का महीने का खर्च कितने रुपये है?", "kn": "ಮನೆಯ ತಿಂಗಳ ಖರ್ಚು ಎಷ್ಟು ರೂಪಾಯಿ?"}),
    ("other_monthly_income", {"en": "Other income per month (milk, wages, pension), in rupees? 0 if none",
                              "hi": "महीने की दूसरी आमदनी (दूध, मज़दूरी, पेंशन) कितने रुपये? न हो तो 0",
                              "kn": "ತಿಂಗಳ ಇತರ ಆದಾಯ (ಹಾಲು, ಕೂಲಿ, ಪಿಂಚಣಿ) ಎಷ್ಟು ರೂಪಾಯಿ? ಇಲ್ಲದಿದ್ದರೆ 0"}),
    ("cash_in_hand", {"en": "How much cash or savings do you have now, in rupees?", "hi": "अभी हाथ में या बचत में कितने रुपये हैं?",
                      "kn": "ಈಗ ಕೈಯಲ್ಲಿ ಅಥವಾ ಉಳಿತಾಯದಲ್ಲಿ ಎಷ್ಟು ರೂಪಾಯಿ ಇದೆ?"}),
]
SIGNED_UP = {"en": "✅ Registered! One more step: where is your field?",
             "hi": "✅ पंजीकरण हो गया! एक और कदम: आपका खेत कहाँ है?",
             "kn": "✅ ನೋಂದಣಿ ಆಯಿತು! ಇನ್ನೊಂದು ಹಂತ: ನಿಮ್ಮ ಜಮೀನು ಎಲ್ಲಿದೆ?"}
LOC_ASK = {"en": "📍 Stand in the middle of your field and tap “Send my field location” below. The satellite will watch "
                 "exactly this spot every 5 days.\n\nNot in the field now? Tap “Later” (send /field any time).",
           "hi": "📍 अपने खेत के बीच में खड़े होकर नीचे “खेत की लोकेशन भेजें” दबाएँ। सैटेलाइट हर 5 दिन इसी जगह को देखेगा।"
                 "\n\nअभी खेत में नहीं हैं? “बाद में” दबाएँ (कभी भी /field भेजें)।",
           "kn": "📍 ನಿಮ್ಮ ಜಮೀನಿನ ಮಧ್ಯದಲ್ಲಿ ನಿಂತು ಕೆಳಗಿನ “ಜಮೀನಿನ ಲೊಕೇಶನ್ ಕಳುಹಿಸಿ” ಒತ್ತಿ. ಉಪಗ್ರಹ ಪ್ರತಿ 5 ದಿನಕ್ಕೊಮ್ಮೆ "
                 "ಇದೇ ಜಾಗವನ್ನು ನೋಡುತ್ತದೆ.\n\nಈಗ ಜಮೀನಿನಲ್ಲಿ ಇಲ್ಲವೇ? “ನಂತರ” ಒತ್ತಿ (ಯಾವಾಗ ಬೇಕಾದರೂ /field ಕಳುಹಿಸಿ)."}
LOC_BTN = {"en": "📍 Send my field location", "hi": "📍 खेत की लोकेशन भेजें", "kn": "📍 ಜಮೀನಿನ ಲೊಕೇಶನ್ ಕಳುಹಿಸಿ"}
LATER = {"en": "Later", "hi": "बाद में", "kn": "ನಂತರ"}
MAP_HINT = {"en": "Or mark the corners of your field on the satellite map:",
            "hi": "या सैटेलाइट नक्शे पर अपने खेत के कोने लगाएँ:",
            "kn": "ಅಥವಾ ಉಪಗ್ರಹ ನಕ್ಷೆಯಲ್ಲಿ ನಿಮ್ಮ ಜಮೀನಿನ ಮೂಲೆಗಳನ್ನು ಗುರುತಿಸಿ:"}
MAP_BTN = {"en": "🗺️ Mark my field on the map", "hi": "🗺️ नक्शे पर खेत लगाएँ", "kn": "🗺️ ನಕ್ಷೆಯಲ್ಲಿ ಜಮೀನು ಗುರುತಿಸಿ"}
LOC_SAVED = {"en": "📍 Field location saved: {lat:.5f}, {lon:.5f}. The satellite now watches your field.",
             "hi": "📍 खेत की लोकेशन सेव हो गई: {lat:.5f}, {lon:.5f}. अब सैटेलाइट आपके खेत को देखेगा।",
             "kn": "📍 ಜಮೀನಿನ ಲೊಕೇಶನ್ ಉಳಿಸಲಾಗಿದೆ: {lat:.5f}, {lon:.5f}. ಈಗ ಉಪಗ್ರಹ ನಿಮ್ಮ ಜಮೀನನ್ನು ನೋಡುತ್ತದೆ."}
FIELD_SAVED = {"en": "🗺️ Field boundary saved: {acres:.2f} acres around {lat:.5f}, {lon:.5f}. The satellite now watches exactly this field.",
               "hi": "🗺️ खेत की सीमा सेव हो गई: {acres:.2f} एकड़, {lat:.5f}, {lon:.5f} के पास। अब सैटेलाइट ठीक इसी खेत को देखेगा।",
               "kn": "🗺️ ಜಮೀನಿನ ಗಡಿ ಉಳಿಸಲಾಗಿದೆ: {acres:.2f} ಎಕರೆ, {lat:.5f}, {lon:.5f} ಬಳಿ. ಈಗ ಉಪಗ್ರಹ ಇದೇ ಜಮೀನನ್ನು ನೋಡುತ್ತದೆ."}
NEXT_CROP = {"en": "Now your main crop. (Later: /loan to add each loan.)",
             "hi": "अब आपकी मुख्य फसल। (बाद में: /loan से हर कर्ज़ जोड़ें।)",
             "kn": "ಈಗ ನಿಮ್ಮ ಮುಖ್ಯ ಬೆಳೆ. (ನಂತರ: /loan ಮೂಲಕ ಪ್ರತಿ ಸಾಲ ಸೇರಿಸಿ.)"}
FIELD_LATER = {"en": "OK. Send /field when you are in your field.", "hi": "ठीक है। खेत में हों तब /field भेजें।",
               "kn": "ಸರಿ. ಜಮೀನಿನಲ್ಲಿದ್ದಾಗ /field ಕಳುಹಿಸಿ."}


def field_url() -> str:
    return f"{config.PUBLIC_URL.rstrip('/')}/app/field"


def ask_field(chat_id: int, lang: str, intro: str = "") -> str:
    """Ask for the field: a GPS button (reply keyboard) and, on an https server, a Mini App to trace the boundary.
    Sends the messages itself; returns '' (nothing more to send)."""
    telegram.ask_location(chat_id, (intro + "\n\n" if intro else "") + LOC_ASK[lang], LOC_BTN[lang], LATER[lang])
    if field_url().startswith("https://"):     # Telegram opens Mini Apps only over https
        telegram.send_buttons(chat_id, MAP_HINT[lang], [[{"text": MAP_BTN[lang], "web_app": {"url": field_url()}}]])
    return ""


def field_saved(chat_id: int | None, farmer, acres: float | None = None) -> None:
    """GPS point or traced boundary saved: confirm (taking the button away) and, mid sign-up, go on to the crop."""
    if not chat_id:
        return
    p, lang = farmer.plots[0], farmer.lang
    text = (FIELD_SAVED if acres else LOC_SAVED)[lang].format(lat=p.lat, lon=p.lon, acres=acres or 0)
    sess = store.get_session(chat_id)
    if sess and sess.get("flow") == "signup" and sess.get("step") == "loc":
        text += "\n\n" + NEXT_CROP[lang] + "\n\n" + start(chat_id, "plan", lang)
    elif sess and sess.get("flow") == "field":
        store.set_session(chat_id, None)
    telegram.send_clear(chat_id, text)


def start_signup(chat_id: int) -> str:
    store.set_session(chat_id, {"flow": "signup", "step": -1, "data": {}})
    return SIGNUP_LANG


def _signup_lang(text: str) -> str | None:
    t = text.strip().lower()
    if t.startswith("1") or "ಕನ್ನ" in t or "kann" in t:
        return "kn"
    if t.startswith("2") or "हिं" in t or "hindi" in t:
        return "hi"
    if t.startswith("3") or "eng" in t:
        return "en"
    return None


def _signup(chat_id: int, farmer, step, data: dict, text: str) -> str:
    if step == "loc":                      # he typed instead of sharing a location: "later", go on to the crop
        telegram.send_clear(chat_id, NEXT_CROP[farmer.lang] + "\n\n" + start(chat_id, "plan", farmer.lang))
        return ""
    if step == -1:
        lang = _signup_lang(text)
        if not lang:
            return SIGNUP_LANG
        farmer.lang = lang; registry.save(farmer)
        store.set_session(chat_id, {"flow": "signup", "step": 0, "data": data})
        return SIGNUP[0][1][lang]
    key, q = SIGNUP[step]
    val = text.strip()[:40] if key == "village" else parse.number(text)
    if val is None or val == "":
        return RETRY[farmer.lang] + q[farmer.lang]
    data[key] = val
    if step + 1 < len(SIGNUP):
        store.set_session(chat_id, {"flow": "signup", "step": step + 1, "data": data})
        return SIGNUP[step + 1][1][farmer.lang]
    farmer.village = farmer.plots[0].village = data["village"]
    farmer.plots[0].acres = float(data["acres"]) or 1.0
    for k in ("household_monthly_expense", "other_monthly_income", "cash_in_hand"):
        setattr(farmer, k, int(data[k]))
    registry.save(farmer)
    store.set_session(chat_id, {"flow": "signup", "step": "loc", "data": {}})
    return ask_field(chat_id, farmer.lang, SIGNED_UP[farmer.lang])


RETRY = {"en": "Sorry, I did not understand. ", "hi": "माफ़ कीजिए, समझ नहीं आया। ", "kn": "ಕ್ಷಮಿಸಿ, ಅರ್ಥವಾಗಲಿಲ್ಲ. "}
SAVED_LOAN = {"en": "Saved the loan from {lender}. Send /report for your updated forecast.",
              "hi": "{lender} का कर्ज़ दर्ज हो गया। नया अनुमान देखने के लिए /report भेजें।",
              "kn": "{lender} ಸಾಲ ದಾಖಲಾಯಿತು. ಹೊಸ ಮುನ್ಸೂಚನೆಗೆ /report ಕಳುಹಿಸಿ."}
KINDS = [("society", "coop_crop", 0.0), ("pacs", "coop_crop", 0.0), ("ಸಂಘ", "coop_crop", 0.0), ("सोसाइटी", "coop_crop", 0.0),
         ("kcc", "kcc", 7.0), ("bank", "bank_term", 10.0), ("ಬ್ಯಾಂಕ್", "bank_term", 10.0), ("बैंक", "bank_term", 10.0),
         ("micro", "mfi", 24.0), ("ಮೈಕ್ರೋ", "mfi", 24.0), ("माइक्रो", "mfi", 24.0), ("shg", "shg", 12.0),
         ("ಸ್ವಸಹಾಯ", "shg", 12.0), ("money", "moneylender", 36.0), ("ಲೇವಾ", "moneylender", 36.0), ("साहूकार", "moneylender", 36.0)]


def start(chat_id: int, flow: str, lang: str) -> str:
    store.set_session(chat_id, {"flow": flow, "step": 0, "data": {}})
    return Q[flow][0][1][lang]


def _parse(flow: str, key: str, text: str, data: dict):
    if key == "crop":
        return parse.crop(text)
    if key == "sowing_month":
        return parse.month(text)
    if key == "lender":
        return text.strip()[:40] or None
    if key == "schedule":
        v = parse.number(text)
        return {1: "monthly", 2: "bullet", 3: "interest_only"}.get(int(v)) if v else None
    if key == "rate":
        v = parse.number(text)
        if v is None:
            return None
        return v * 12 if v <= 5 and ("100" in text or "month" in text.lower() or "ತಿಂಗ" in text or "महीन" in text) else v
    if key == "when":
        if data.get("schedule") == "monthly":
            return parse.number(text)
        return parse.month(text)
    return parse.number(text)


def reply(chat_id: int, farmer, text: str) -> str | None:
    """Feed the farmer's answer to the active flow. None = no flow active."""
    sess = store.get_session(chat_id)
    if not sess:
        return None
    flow, step, data, lang = sess["flow"], sess["step"], sess["data"], farmer.lang
    if flow == "signup":
        return _signup(chat_id, farmer, step, data, text)
    if flow == "field":                    # asked for /field, then typed something: leave it for later
        store.set_session(chat_id, None)
        telegram.send_clear(chat_id, FIELD_LATER[lang])
        return ""
    key, _ = Q[flow][step]
    val = _parse(flow, key, text, data)
    if val is None:
        return RETRY[lang] + Q[flow][step][1][lang]
    data[key] = val
    step += 1
    if step < len(Q[flow]):
        store.set_session(chat_id, {"flow": flow, "step": step, "data": data})
        return Q[flow][step][1][lang]
    store.set_session(chat_id, None)
    return finish_plan(farmer, data) if flow == "plan" else finish_loan(farmer, data)


def finish_plan(farmer, d: dict) -> str:
    from belesaala.messages.compose import plan_advice_lines
    days = CROPS[d["crop"]]["season_days"]
    plan = CropPlan(d["crop"], float(d["acres"]), int(d["sowing_month"]),
                    ((int(d["sowing_month"]) - 1 + round(days / 30)) % 12) + 1,
                    urea_bags=d["urea_bags"], dap_bags=d["dap_bags"], mop_bags=d["mop_bags"],
                    seed_kg=d.get("seed_kg") or 0, method="transplanted" if d["crop"] == "paddy" else "",
                    labour_cost=int(d["labour_cost"]))
    farmer.plans = [p for p in farmer.plans if p.crop != plan.crop] + [plan]
    registry.save(farmer)
    return "\n\n".join(plan_advice_lines(coach(plan, farmer.plots[0]), plan, farmer.lang))


def finish_loan(farmer, d: dict) -> str:
    lender = d["lender"]
    kind, default_rate = next(((k, r) for key, k, r in KINDS if key in lender.lower()), ("other", 18.0))
    rate = d.get("rate", default_rate)
    sched = d["schedule"]
    loan = Loan(lender, kind, int(d["principal"]), float(rate), sched,
                emi=int(d["when"]) if sched == "monthly" else 0,
                due_month=None if sched == "monthly" else int(d["when"]),
                months_left=max(1, round(d["principal"] / d["when"])) if sched == "monthly" and d["when"] else 12)
    farmer.loans.append(loan)
    registry.save(farmer)
    return SAVED_LOAN[farmer.lang].format(lender=lender)
