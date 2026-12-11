"""Crop and input reference numbers.

These are working defaults for the prototype. Every number marked VERIFY should be
checked against the UAS Bangalore / Karnataka package of practices and current
Agmarknet prices before the demo. Change them here, nowhere else.
"""

# Prices in Rs per quintal. MSP / FRP for 2025-26 marketing season.
CROPS = {
    "paddy": {
        "names": {"en": "paddy", "hi": "धान", "kn": "ಭತ್ತ"},
        "yield_q_per_acre": (14, 22, 28),       # bad / likely / good   VERIFY (Mysuru, irrigated)
        "price_per_q": (2100, 2369, 2600),      # 2369 = MSP common paddy 2025-26
        "npk_kg_per_ha": (100, 50, 50),         # VERIFY: Karnataka POP, irrigated paddy. CONFLICT: Mandya (UAS-B) trials
                                                # cite RDF 125:62.5:62.5 for transplanted rice; a 2017 aerobic-rice study used 100:50:50
        "seed_kg_per_acre": {"transplanted": 24, "SRI": 2, "DSR": 12},
        "season_days": 130,
        "ndvi_peak": 0.75,
        "storable": True,
    },
    "sugarcane": {
        "names": {"en": "sugarcane", "hi": "गन्ना", "kn": "ಕಬ್ಬು"},
        "yield_q_per_acre": (300, 400, 500),    # 30-50 t/acre   VERIFY
        "price_per_q": (330, 355, 370),         # 355 = FRP 2025-26
        "npk_kg_per_ha": (250, 75, 190),        # VERIFY: = UAS Dharwad POP (cited in J. Farm Sci. fertigation study);
                                                # ICAR-AICRP Mandya report uses 250:100:125 - check UAS-B / VC Farm Mandya POP
        "seed_kg_per_acre": {},
        "season_days": 360,
        "ndvi_peak": 0.80,
        "storable": False,
    },
    "ragi": {
        "names": {"en": "ragi", "hi": "रागी", "kn": "ರಾಗಿ"},
        "yield_q_per_acre": (6, 10, 14),        # VERIFY
        "price_per_q": (3800, 4886, 5000),      # 4886 = MSP 2025-26
        "npk_kg_per_ha": (50, 40, 25),          # VERIFY: no source found yet (UAS-B trials cite 100:50:50 irrigated)
        "seed_kg_per_acre": {"transplanted": 4, "broadcast": 6},
        "season_days": 115,
        "ndvi_peak": 0.65,
        "storable": True,
    },
    "maize": {
        "names": {"en": "maize", "hi": "मक्का", "kn": "ಮೆಕ್ಕೆಜೋಳ"},
        "yield_q_per_acre": (15, 22, 30),       # VERIFY
        "price_per_q": (1900, 2400, 2500),      # 2400 = MSP 2025-26
        "npk_kg_per_ha": (150, 75, 40),         # Source (secondary): several UAS-B trial papers (Mysore J. Agric. Sci.)
                                                # raise maize at 150:75:40 "as per package of practices". Confirm in POP
        "seed_kg_per_acre": {"line_sowing": 8},
        "season_days": 115,
        "ndvi_peak": 0.75,
        "storable": True,
    },
}

# Fertiliser: nutrient fraction, bag size (kg), price per bag (Rs).
# urea 267: statutory MRP Rs 242/45 kg bag excl. neem coating + taxes (PIB, Ministry of Chemicals & Fertilizers);
#           news reports cite Rs 266.50/bag as sold (what that includes: unconfirmed). dap 1350: PIB, DAP held at Rs 1,350/50 kg bag (Kharif 2026).
# mop 1700: VERIFY - no fixed MRP; Parliament replies give ~Rs 3,225-3,400/quintal avg (= ~Rs 1,600-1,700/bag).
FERTILISER = {
    "urea": {"N": 0.46, "P": 0.0, "K": 0.0, "bag_kg": 45, "price": 267},
    "dap":  {"N": 0.18, "P": 0.46, "K": 0.0, "bag_kg": 50, "price": 1350},
    "mop":  {"N": 0.0, "P": 0.0, "K": 0.60, "bag_kg": 50, "price": 1700},
}

# Soil Health Card rating -> adjustment of the recommended dose (common +-25% rule).
SOIL_ADJUST = {"low": 1.25, "medium": 1.0, "high": 0.75}

HA_PER_ACRE = 0.4047

MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "hi": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
    "kn": ["ಜನವರಿ", "ಫೆಬ್ರವರಿ", "ಮಾರ್ಚ್", "ಏಪ್ರಿಲ್", "ಮೇ", "ಜೂನ್", "ಜುಲೈ", "ಆಗಸ್ಟ್", "ಸೆಪ್ಟೆಂಬರ್", "ಅಕ್ಟೋಬರ್", "ನವೆಂಬರ್", "ಡಿಸೆಂಬರ್"],
}


def crop_name(crop: str, lang: str) -> str:
    return CROPS[crop]["names"].get(lang, crop)


def month_name(m: int, lang: str) -> str:
    return MONTHS.get(lang, MONTHS["en"])[(m - 1) % 12]
