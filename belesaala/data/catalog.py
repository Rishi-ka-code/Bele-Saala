"""What farmers can buy together ("Buy together" / ಒಟ್ಟಾಗಿ ಖರೀದಿ), and from whom.

Prices are DEMO numbers, rupees per unit, VERIFY: replace them with the FPO's real wholesaler quotes.
mrp  = what one farmer pays alone at the shop / for one hiring.
pool = the wholesale price once the group reaches the minimum order (moq).
need = when he needs it: at sowing or at harvest of the crop it is for.
"""
from __future__ import annotations

ITEMS = {
    "paddy_seed": {
        "names": {"en": "Certified paddy seed", "hi": "प्रमाणित धान बीज", "kn": "ಪ್ರಮಾಣಿತ ಭತ್ತದ ಬೀಜ"},
        "unit": "kg", "units": {"en": "kg", "hi": "किलो", "kn": "ಕೆಜಿ"},
        "mrp": 60, "pool": 46, "moq": 500, "crops": ["paddy"], "per_acre": 24, "need": "sowing",
    },
    "ragi_seed": {
        "names": {"en": "Ragi seed (GPU-28)", "hi": "रागी बीज (GPU-28)", "kn": "ರಾಗಿ ಬೀಜ (GPU-28)"},
        "unit": "kg", "units": {"en": "kg", "hi": "किलो", "kn": "ಕೆಜಿ"},
        "mrp": 90, "pool": 70, "moq": 100, "crops": ["ragi"], "per_acre": 4, "need": "sowing",
    },
    "maize_seed": {
        "names": {"en": "Hybrid maize seed", "hi": "हाइब्रिड मक्का बीज", "kn": "ಹೈಬ್ರಿಡ್ ಮೆಕ್ಕೆಜೋಳ ಬೀಜ"},
        "unit": "kg", "units": {"en": "kg", "hi": "किलो", "kn": "ಕೆಜಿ"},
        "mrp": 380, "pool": 300, "moq": 150, "crops": ["maize"], "per_acre": 8, "need": "sowing",
    },
    "zinc": {
        "names": {"en": "Zinc sulphate", "hi": "जिंक सल्फेट", "kn": "ಜಿಂಕ್ ಸಲ್ಫೇಟ್"},
        "unit": "kg", "units": {"en": "kg", "hi": "किलो", "kn": "ಕೆಜಿ"},
        "mrp": 75, "pool": 55, "moq": 300, "crops": ["paddy"], "per_acre": 10, "need": "sowing",
    },
    "sprayer": {
        "names": {"en": "Battery sprayer", "hi": "बैटरी स्प्रेयर", "kn": "ಬ್ಯಾಟರಿ ಸ್ಪ್ರೇಯರ್"},
        "unit": "piece", "units": {"en": "piece", "hi": "नग", "kn": "ಒಂದು"},
        "mrp": 3800, "pool": 2900, "moq": 10, "crops": ["paddy", "ragi", "maize"], "per_farmer": 1, "need": "sowing",
    },
    "tarpaulin": {
        "names": {"en": "Tarpaulin (drying sheet)", "hi": "तिरपाल (सुखाने की चादर)", "kn": "ಟಾರ್ಪಾಲಿನ್ (ಒಣಗಿಸುವ ಹಾಳೆ)"},
        "unit": "piece", "units": {"en": "piece", "hi": "नग", "kn": "ಒಂದು"},
        "mrp": 2600, "pool": 1950, "moq": 25, "crops": ["paddy", "ragi", "maize"], "per_farmer": 1, "need": "harvest",
    },
    "harvester": {
        "names": {"en": "Combine harvester hire", "hi": "कंबाइन हार्वेस्टर किराया", "kn": "ಕಂಬೈನ್ ಹಾರ್ವೆಸ್ಟರ್ ಬಾಡಿಗೆ"},
        "unit": "acre", "units": {"en": "acre", "hi": "एकड़", "kn": "ಎಕರೆ"},
        "mrp": 3000, "pool": 2300, "moq": 30, "crops": ["paddy", "ragi"], "per_acre": 1, "need": "harvest",
    },
}

WHY = {
    "sowing": {"en": "for sowing your {crop} in {month}", "hi": "{month} में {crop} की बुवाई के लिए",
               "kn": "{month} ರಲ್ಲಿ {crop} ಬಿತ್ತನೆಗೆ"},
    "harvest": {"en": "for your {crop} harvest in {month}", "hi": "{month} में {crop} की कटाई के लिए",
                "kn": "{month} ರಲ್ಲಿ {crop} ಕೊಯ್ಲಿಗೆ"},
}

# Wholesalers who take a full pool's order, deliver to each farmer and collect payment at delivery (cash / UPI).
# Demo names: replace with the FPO's real, agreed suppliers. The order reaches the wholesaler on Telegram
# (SUPPLIER_CHAT_ID for the demo) with a private link to the delivery sheet.
SUPPLIERS = {
    "seed_input": {"name": "Mysuru seed & input wholesaler (demo)", "items": ["paddy_seed", "maize_seed", "ragi_seed", "zinc"]},
    "equipment": {"name": "Mysuru farm equipment wholesaler (demo)", "items": ["sprayer", "tarpaulin"]},
    "machinery": {"name": "Custom hiring centre, combine harvesters (demo)", "items": ["harvester"]},
}

# Demo: farmers who already joined through the FPO's paper register (not on the app), so the demo pools look
# like a real village. (item, district, need_month) -> (qty, farmers). Ramesh's 1.5 acres fill the harvester pool.
DEMO_POOL_SEED = {
    ("harvester", "Mysuru", "2025-12"): (28.5, 13),
    ("tarpaulin", "Mysuru", "2025-12"): (13, 13),
    ("harvester", "Mysuru", "2025-11"): (12, 6),
}


def supplier_for(item: str) -> str:
    return next(k for k, v in SUPPLIERS.items() if item in v["items"])


def item_name(item: str, lang: str) -> str:
    return ITEMS[item]["names"].get(lang, ITEMS[item]["names"]["en"])


def unit_name(item: str, lang: str) -> str:
    return ITEMS[item]["units"].get(lang, ITEMS[item]["unit"])


# Words a farmer may use for each item (chat, voice note, call). Lower-case; matched as substrings.
SYNONYMS = {
    "paddy_seed": ("paddy seed", "rice seed", "seed", "ಬೀಜ", "ಭತ್ತದ ಬೀಜ", "बीज", "धान बीज", "beeja", "beej"),
    "ragi_seed": ("ragi seed", "ರಾಗಿ ಬೀಜ", "रागी बीज", "रागी का बीज"),
    "maize_seed": ("maize seed", "corn seed", "ಮೆಕ್ಕೆಜೋಳ ಬೀಜ", "ಮೆಕ್ಕೆ ಬೀಜ", "मक्का बीज", "मक्के का बीज"),
    "zinc": ("zinc", "ಜಿಂಕ್", "जिंक", "ज़िंक"),
    "sprayer": ("sprayer", "spray pump", "ಸ್ಪ್ರೇ", "ಸಿಂಪಡ", "स्प्रे", "छिड़काव"),
    "tarpaulin": ("tarpaulin", "tarpal", "tirpal", "drying sheet", "ಟಾರ್ಪಾಲ", "ತಾಡಪತ್ರಿ", "तिरपाल", "तारपोलिन"),
    "harvester": ("harvester", "harvest machine", "combine", "ಹಾರ್ವೆಸ್ಟರ್", "ಕೊಯ್ಲು ಯಂತ್ರ", "ಕೊಯ್ಲು ಮಷೀನ್", "हार्वेस्टर", "कटाई मशीन"),
}

# Why the item helps, tied to what BELE-SAALA already advises him (plan coach / report). Shown with each offer.
ADVICE = {
    "paddy_seed": {"en": "Certified seed at the right rate (your plan coach: {rate} kg per acre) gives an even crop.",
                   "hi": "सही मात्रा में प्रमाणित बीज (आपकी योजना: {rate} किलो प्रति एकड़) से फसल एक जैसी आती है।",
                   "kn": "ಸರಿಯಾದ ಪ್ರಮಾಣದ ಪ್ರಮಾಣಿತ ಬೀಜ (ನಿಮ್ಮ ಯೋಜನೆ: ಎಕರೆಗೆ {rate} ಕೆಜಿ) ಬೆಳೆ ಸಮನಾಗಿ ಬರುತ್ತದೆ."},
    "zinc": {"en": "Mysuru paddy soils often lack zinc; a little zinc sulphate at transplanting protects yield.",
             "hi": "धान के खेत में अक्सर ज़िंक कम होता है; रोपाई पर थोड़ा जिंक सल्फेट पैदावार बचाता है।",
             "kn": "ಭತ್ತದ ಮಣ್ಣಿನಲ್ಲಿ ಜಿಂಕ್ ಕೊರತೆ ಸಾಮಾನ್ಯ; ನಾಟಿ ಸಮಯದಲ್ಲಿ ಸ್ವಲ್ಪ ಜಿಂಕ್ ಸಲ್ಫೇಟ್ ಇಳುವರಿ ಉಳಿಸುತ್ತದೆ."},
    "sprayer": {"en": "Your own sprayer lets you spray on time, before the rain, without waiting for a hired one.",
                "hi": "अपना स्प्रेयर हो तो बारिश से पहले समय पर छिड़काव कर सकते हैं।",
                "kn": "ನಿಮ್ಮದೇ ಸ್ಪ್ರೇಯರ್ ಇದ್ದರೆ ಮಳೆಗೂ ಮುನ್ನ ಸಮಯಕ್ಕೆ ಸಿಂಪಡಿಸಬಹುದು."},
    "tarpaulin": {"en": "Dry the grain well and keep it: prices are lowest right after harvest, so you can sell later.",
                  "hi": "अनाज अच्छी तरह सुखाकर रखें: कटाई के तुरंत बाद दाम सबसे कम होते हैं, बाद में बेच सकते हैं।",
                  "kn": "ಧಾನ್ಯವನ್ನು ಚೆನ್ನಾಗಿ ಒಣಗಿಸಿ ಇಟ್ಟುಕೊಳ್ಳಿ: ಕೊಯ್ಲಾದ ತಕ್ಷಣ ಬೆಲೆ ಕಡಿಮೆ, ನಂತರ ಮಾರಬಹುದು."},
    "harvester": {"en": "A machine on the right day cuts grain loss and labour cost at harvest.",
                  "hi": "सही दिन मशीन मिले तो कटाई में अनाज का नुकसान और मज़दूरी कम होती है।",
                  "kn": "ಸರಿಯಾದ ದಿನ ಯಂತ್ರ ಸಿಕ್ಕರೆ ಕೊಯ್ಲಿನಲ್ಲಿ ಧಾನ್ಯ ನಷ್ಟ ಮತ್ತು ಕೂಲಿ ಖರ್ಚು ಕಡಿಮೆ."},
    "ragi_seed": {"en": "Good seed of a proven variety (GPU-28) holds up in a dry spell.",
                  "hi": "अच्छी किस्म (GPU-28) का बीज सूखे में भी टिकता है।",
                  "kn": "ಒಳ್ಳೆಯ ತಳಿಯ (GPU-28) ಬೀಜ ಒಣ ಹವೆಯಲ್ಲೂ ತಡೆದುಕೊಳ್ಳುತ್ತದೆ."},
    "maize_seed": {"en": "Hybrid seed bought together costs much less than at the shop.",
                   "hi": "हाइब्रिड बीज मिलकर ख़रीदें तो दुकान से काफ़ी सस्ता पड़ता है।",
                   "kn": "ಹೈಬ್ರಿಡ್ ಬೀಜ ಒಟ್ಟಾಗಿ ಖರೀದಿಸಿದರೆ ಅಂಗಡಿಗಿಂತ ತುಂಬಾ ಕಡಿಮೆ."},
}
