"""Farmer-facing messages in Kannada, Hindi and English.

Built only from engine output (code calculates). The optional LLM layer may
re-phrase these, but never invents numbers. Have a native speaker review kn/hi.
"""
from __future__ import annotations

from belesaala.data.crops import crop_name, month_name

rs = lambda n: "₹" + f"{int(round(n, -2)):,}"           # round to nearest 100 for speech

T = {
    "greet": {
        "en": "Namaskara {name}, this is BELE-SAALA.",
        "hi": "नमस्ते {name}, मैं बेले-साला से बोल रहा हूँ।",
        "kn": "ನಮಸ್ಕಾರ {name}, ಇದು ಬೆಳೆ-ಸಾಲ.",
    },
    "crop": {
        "en": "Your {crop} crop: {health}. Expected income {low} to {high}, around {month}.",
        "hi": "आपकी {crop} फसल: {health}। {month} के आसपास अनुमानित आय {low} से {high}।",
        "kn": "ನಿಮ್ಮ {crop} ಬೆಳೆ: {health}. {month} ಸುಮಾರಿಗೆ ನಿರೀಕ್ಷಿತ ಆದಾಯ {low} ರಿಂದ {high}.",
    },
    "health": {
        "good": {"en": "healthy", "hi": "अच्छी", "kn": "ಉತ್ತಮ"},
        "average": {"en": "a little weak", "hi": "थोड़ी कमज़ोर", "kn": "ಸ್ವಲ್ಪ ದುರ್ಬಲ"},
        "stressed": {"en": "under stress", "hi": "तनाव में", "kn": "ಒತ್ತಡದಲ್ಲಿದೆ"},
    },
    "shortfall": {
        "en": "Warning: in {month} you may be {amount} short for your loan payments.",
        "hi": "चेतावनी: {month} में कर्ज़ चुकाने के लिए {amount} कम पड़ सकते हैं।",
        "kn": "ಎಚ್ಚರಿಕೆ: {month} ತಿಂಗಳಲ್ಲಿ ಸಾಲ ಕಟ್ಟಲು {amount} ಕೊರತೆ ಆಗಬಹುದು.",
    },
    "shortfall_home": {
        "en": "Warning: in {month} your money may be {amount} short of your household spending.",
        "hi": "चेतावनी: {month} में घर खर्च के लिए {amount} कम पड़ सकते हैं।",
        "kn": "ಎಚ್ಚರಿಕೆ: {month} ತಿಂಗಳಲ್ಲಿ ಮನೆ ಖರ್ಚಿಗೆ {amount} ಕೊರತೆ ಆಗಬಹುದು.",
    },
    "no_crop": {
        "en": "Add your crop so we can check your season: send /plan.",
        "hi": "अपनी फ़सल जोड़ें ताकि हम आपका सीज़न जाँच सकें: /plan भेजें।",
        "kn": "ನಿಮ್ಮ ಬೆಳೆ ಸೇರಿಸಿ, ನಿಮ್ಮ ಹಂಗಾಮು ಪರಿಶೀಲಿಸುತ್ತೇವೆ: /plan ಕಳುಹಿಸಿ.",
    },
    "safe": {
        "en": "Good news: your money should last through the year.",
        "hi": "अच्छी खबर: आपका पैसा पूरे साल चल जाना चाहिए।",
        "kn": "ಒಳ್ಳೆಯ ಸುದ್ದಿ: ನಿಮ್ಮ ಹಣ ವರ್ಷಪೂರ್ತಿ ಸಾಕಾಗಬಹುದು.",
    },
    "swap_loan": {
        "en": "Tip: take a 0% crop loan from your cooperative society (PACS) and close the {lender} loan at {rate}% interest. You save about {saving}.",
        "hi": "सलाह: अपनी सहकारी समिति (PACS) से 0% ब्याज का फसल ऋण लेकर {rate}% ब्याज वाला {lender} का कर्ज़ चुका दें। लगभग {saving} की बचत।",
        "kn": "ಸಲಹೆ: ನಿಮ್ಮ ಸಹಕಾರ ಸಂಘದಿಂದ (PACS) 0% ಬಡ್ಡಿಯ ಬೆಳೆ ಸಾಲ ಪಡೆದು, {rate}% ಬಡ್ಡಿಯ {lender} ಸಾಲ ತೀರಿಸಿ. ಸುಮಾರು {saving} ಉಳಿತಾಯ.",
    },
    "fertiliser": {
        "en": "{crop}: soil test says per acre you need urea {urea}, DAP {dap}, MOP {mop} bags. You planned {u0}, {d0}, {m0}. You save about {saving}.",
        "hi": "{crop}: मिट्टी जाँच के अनुसार प्रति एकड़ यूरिया {urea}, डीएपी {dap}, एमओपी {mop} बोरी काफ़ी है। आपकी योजना {u0}, {d0}, {m0} थी। लगभग {saving} की बचत।",
        "kn": "{crop}: ಮಣ್ಣು ಪರೀಕ್ಷೆ ಪ್ರಕಾರ ಎಕರೆಗೆ ಯೂರಿಯಾ {urea}, ಡಿಎಪಿ {dap}, ಎಂಓಪಿ {mop} ಚೀಲ ಸಾಕು. ನಿಮ್ಮ ಯೋಜನೆ {u0}, {d0}, {m0}. ಸುಮಾರು {saving} ಉಳಿತಾಯ.",
    },
    "align_emi": {
        "en": "Your harvest money comes in {harvest}. Ask your lender to move the {month} payment to after harvest.",
        "hi": "आपकी फसल का पैसा {harvest} में आएगा। अपने साहूकार/बैंक से {month} की किस्त फसल के बाद करने को कहें।",
        "kn": "ನಿಮ್ಮ ಬೆಳೆ ಹಣ {harvest} ತಿಂಗಳಲ್ಲಿ ಬರುತ್ತದೆ. {month} ಕಂತನ್ನು ಕೊಯ್ಲಿನ ನಂತರಕ್ಕೆ ಮುಂದೂಡಲು ಸಾಲದಾತರನ್ನು ಕೇಳಿ.",
    },
    "pmfby": {
        "en": "Your crop is insured. If you see damage, report it within 72 hours: call 14447. We can help you file.",
        "hi": "आपकी फसल का बीमा है। नुकसान दिखे तो 72 घंटे में 14447 पर बताएं। हम मदद करेंगे।",
        "kn": "ನಿಮ್ಮ ಬೆಳೆಗೆ ವಿಮೆ ಇದೆ. ಹಾನಿ ಕಂಡರೆ 72 ಗಂಟೆಯೊಳಗೆ 14447 ಗೆ ಕರೆ ಮಾಡಿ. ನಾವು ಸಹಾಯ ಮಾಡುತ್ತೇವೆ.",
    },
    "emi_reminder": {
        "en": "Reminder: {amount} due to {lender} this month.",
        "hi": "याद दिलाना: इस महीने {lender} को {amount} चुकाने हैं।",
        "kn": "ನೆನಪು: ಈ ತಿಂಗಳು {lender} ಗೆ {amount} ಕಟ್ಟಬೇಕು.",
    },
    "spray_rain": {
        "en": "Rain expected on {day}. Spray or apply fertiliser before that, not after.",
        "hi": "{day} को बारिश की संभावना है। छिड़काव या खाद उससे पहले डालें।",
        "kn": "{day} ರಂದು ಮಳೆ ಸಾಧ್ಯತೆ. ಅದಕ್ಕೂ ಮೊದಲು ಔಷಧಿ ಸಿಂಪಡಿಸಿ ಅಥವಾ ಗೊಬ್ಬರ ಹಾಕಿ.",
    },
    "ack": {
        "en": "Tap ✅ when you have read this.",
        "hi": "पढ़ लेने पर ✅ दबाएँ।",
        "kn": "ಓದಿದ ನಂತರ ✅ ಒತ್ತಿ.",
    },
}


def t(key: str, lang: str, **kw) -> str:
    return T[key].get(lang, T[key]["en"]).format(**kw)


def report_messages(farmer, forecasts, report, lang: str | None = None) -> list[str]:
    """Short lines, one idea each: works as a chat message and as a call script."""
    lang = lang or farmer.lang
    lines = [t("greet", lang, name=farmer.name)]
    for f in forecasts:
        lines.append(t("crop", lang, crop=crop_name(f.crop, lang), health=T["health"][f.health][lang],
                       low=rs(f.income[0]), high=rs(f.income[2]), month=month_name(f.harvest_month, lang)))
    if not farmer.plans:
        lines.append(t("no_crop", lang))
    if report.shortfall_month:
        lines.append(t("shortfall" if farmer.loans else "shortfall_home", lang,
                       month=month_name(report.worst_month, lang), amount=rs(report.shortfall_amount)))
    else:
        lines.append(t("safe", lang))
    for fx in report.fixes:
        d = fx.detail
        if fx.key == "swap_loan":
            lines.append(t("swap_loan", lang, lender=d["lender"], rate=f"{d['rate']:g}", saving=rs(fx.saving)))
        elif fx.key == "fertiliser":
            r, p = d["recommended"], d["planned"]
            lines.append(t("fertiliser", lang, crop=crop_name(d["crop"], lang), urea=f"{r['urea']:g}", dap=f"{r['dap']:g}",
                           mop=f"{r['mop']:g}", u0=f"{p['urea']:g}", d0=f"{p['dap']:g}", m0=f"{p['mop']:g}", saving=rs(fx.saving)))
        elif fx.key == "align_emi":
            lines.append(t("align_emi", lang, month=month_name(d["month"], lang), harvest=month_name(d["harvest_month"], lang)))
        elif fx.key == "pmfby":
            lines.append(t("pmfby", lang))
    return lines

T.update({
    "seed_rate": {
        "en": "Seed: {rec} kg per acre is enough ({method}). You save about {saving}.",
        "hi": "बीज: प्रति एकड़ {rec} किलो काफ़ी है ({method})। लगभग {saving} की बचत।",
        "kn": "ಬೀಜ: ಎಕರೆಗೆ {rec} ಕೆಜಿ ಸಾಕು ({method}). ಸುಮಾರು {saving} ಉಳಿತಾಯ.",
    },
    "sri_dsr": {
        "en": "Try SRI or direct-seeded paddy: less seed, water and labour. Raitha Samparka Kendra can show you.",
        "hi": "SRI या सीधी बुवाई वाला धान आज़माएँ: कम बीज, पानी और मज़दूरी। रैता संपर्क केंद्र मदद करेगा।",
        "kn": "SRI ಅಥವಾ ನೇರ ಬಿತ್ತನೆ ಭತ್ತ ಪ್ರಯತ್ನಿಸಿ: ಕಡಿಮೆ ಬೀಜ, ನೀರು, ಕೂಲಿ. ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರ ತೋರಿಸುತ್ತದೆ.",
    },
    "storage_loan": {
        "en": "Do not sell everything at harvest, when prices are lowest. Store in a warehouse and take a pledge loan (e-NWR) if you need cash.",
        "hi": "कटाई के समय सब न बेचें, तब दाम सबसे कम होते हैं। गोदाम में रखकर ज़रूरत हो तो गिरवी ऋण (e-NWR) लें।",
        "kn": "ಕೊಯ್ಲಿನ ತಕ್ಷಣ ಎಲ್ಲವನ್ನೂ ಮಾರಬೇಡಿ, ಆಗ ಬೆಲೆ ಕಡಿಮೆ. ಗೋದಾಮಿನಲ್ಲಿ ಇಟ್ಟು ಬೇಕಾದರೆ ಅಡಮಾನ ಸಾಲ (e-NWR) ಪಡೆಯಿರಿ.",
    },
    "schemes": {
        "en": "Also check: PM-KISAN ₹6,000 a year, free soil test, PMFBY crop insurance, drip irrigation subsidy.",
        "hi": "यह भी देखें: पीएम-किसान ₹6,000 सालाना, मुफ़्त मिट्टी जाँच, पीएमएफबीवाई फसल बीमा, ड्रिप सिंचाई सब्सिडी।",
        "kn": "ಇವನ್ನೂ ಪಡೆಯಿರಿ: ಪಿಎಂ-ಕಿಸಾನ್ ವರ್ಷಕ್ಕೆ ₹6,000, ಉಚಿತ ಮಣ್ಣು ಪರೀಕ್ಷೆ, ಪಿಎಂಎಫ್‌ಬಿವೈ ಬೆಳೆ ವಿಮೆ, ಹನಿ ನೀರಾವರಿ ಸಹಾಯಧನ.",
    },
    "fert_ok": {
        "en": "{crop}: your fertiliser plan already matches the soil test. Good.",
        "hi": "{crop}: आपकी खाद योजना मिट्टी जाँच के अनुसार ठीक है।",
        "kn": "{crop}: ನಿಮ್ಮ ಗೊಬ್ಬರ ಯೋಜನೆ ಮಣ್ಣು ಪರೀಕ್ಷೆಗೆ ಸರಿಯಾಗಿದೆ.",
    },
    "plan_total": {
        "en": "Total saving from these changes: about {saving} this season.",
        "hi": "इन बदलावों से इस सीज़न कुल लगभग {saving} की बचत।",
        "kn": "ಈ ಬದಲಾವಣೆಗಳಿಂದ ಈ ಹಂಗಾಮಿನಲ್ಲಿ ಒಟ್ಟು ಸುಮಾರು {saving} ಉಳಿತಾಯ.",
    },
    "emi_soon": {
        "en": "Next month {lender} needs {amount}. Your cash may be short; talk to us before then.",
        "hi": "अगले महीने {lender} को {amount} देने हैं। पैसा कम पड़ सकता है, पहले हमसे बात करें।",
        "kn": "ಮುಂದಿನ ತಿಂಗಳು {lender} ಗೆ {amount} ಕಟ್ಟಬೇಕು. ಹಣ ಕಡಿಮೆ ಆಗಬಹುದು, ಮೊದಲೇ ನಮ್ಮೊಡನೆ ಮಾತನಾಡಿ.",
    },
    "sowing_soon": {
        "en": "{crop} sowing is next month. Buy only: urea {urea}, DAP {dap}, MOP {mop} bags per acre.",
        "hi": "{crop} की बुवाई अगले महीने है। प्रति एकड़ सिर्फ़ यूरिया {urea}, डीएपी {dap}, एमओपी {mop} बोरी खरीदें।",
        "kn": "{crop} ಬಿತ್ತನೆ ಮುಂದಿನ ತಿಂಗಳು. ಎಕರೆಗೆ ಯೂರಿಯಾ {urea}, ಡಿಎಪಿ {dap}, ಎಂಓಪಿ {mop} ಚೀಲ ಮಾತ್ರ ಖರೀದಿಸಿ.",
    },
})


def plan_advice_lines(advice, plan, lang: str) -> list[str]:
    fa = advice.fertiliser
    r, p = fa.recommended_bags, fa.planned_bags
    cn = crop_name(plan.crop, lang)
    lines = []
    if fa.saving > 0 or fa.flags:
        lines.append(t("fertiliser", lang, crop=cn, urea=f"{r['urea']:g}", dap=f"{r['dap']:g}", mop=f"{r['mop']:g}",
                       u0=f"{p['urea']:g}", d0=f"{p['dap']:g}", m0=f"{p['mop']:g}", saving=rs(max(0, fa.saving))))
    else:
        lines.append(t("fert_ok", lang, crop=cn))
    for tip in advice.tips:
        k = tip["key"]
        if k == "seed_rate":
            from belesaala.data.crops import CROPS
            rec = CROPS[plan.crop]["seed_kg_per_acre"][plan.method]
            lines.append(t("seed_rate", lang, rec=rec, method=plan.method, saving=rs(tip["saving"])))
        elif k in ("sri_dsr", "storage_loan", "schemes"):
            lines.append(t(k, lang))
    if advice.total_saving > 0:
        lines.append(t("plan_total", lang, saving=rs(advice.total_saving)))
    return lines
