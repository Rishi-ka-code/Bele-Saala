"""District crop-yield model for Karnataka (DES district APY 1998-2010 + 2021-23, NASA POWER rain).

Trained offline in ../ml/train.py (scikit-learn HistGradientBoostingRegressor); the trees are exported
to data/yield_model.json and evaluated here in pure Python, so the server needs no sklearn/pandas.

    district_yield("Mysuru", "ragi", "Kharif") -> (p10, p50, p90) quintals per acre, or None

Yields are DISTRICT averages (all farms, irrigated and rainfed), not a plot-level forecast. DES reports rice as
milled rice; the app's crop is paddy, so rice is converted with PADDY_PER_RICE (~1.5).
The feature code below is shared with the training script, so training and serving cannot drift apart.
"""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path

MODEL_FILE = Path(__file__).resolve().parent.parent / "data" / "yield_model.json"

APP_CROP = {"paddy": "Rice", "rice": "Rice", "ragi": "Ragi", "maize": "Maize", "sugarcane": "Sugarcane"}
CROP_CODE = {"Rice": 0, "Ragi": 1, "Maize": 2, "Sugarcane": 3}
SEASON_CODE = {"Kharif": 0, "Rabi": 1, "Summer": 2, "Whole Year": 3}
Q_PER_ACRE_PER_T_HA = 10 * 0.4047          # 1 t/ha = 10 q/ha = 4.047 q/acre
PADDY_PER_RICE = 1.5                      # DES rice is milled rice; paddy ~ 1.5 x rice (67% outturn)


def norm_key(name: str) -> str:
    return re.sub(r"[^a-z]", "", (name or "").lower())


def season_for(crop: str, sowing_month: int) -> str:
    """Kharif = sown Jun-Sep, Rabi = Oct-Jan, Summer = Feb-May; sugarcane is a Whole Year crop."""
    if APP_CROP.get(crop) == "Sugarcane":
        return "Whole Year"
    if 6 <= sowing_month <= 9:
        return "Kharif"
    if sowing_month >= 10 or sowing_month == 1:
        return "Rabi"
    return "Summer"


# ------------------------------------------------------------------ features (shared with ml/train.py)
def _mean(xs):
    return sum(xs) / len(xs)


def history_features(series, year: int, slope: float) -> dict | None:
    """Lag features from the observed (year, t/ha) series of one district-crop-season, using only years < `year`."""
    past = sorted((y, v) for y, v in series if y < year and v and v > 0)
    if not past:
        return None
    vals = [v for _, v in past]
    yrs = [y for y, _ in past]
    recent = [v for y, v in past if y >= yrs[-1] - 4][-3:]   # last <=3 values near the latest one (data has a 2010-20 gap)
    l3 = _mean(recent)
    lr = _mean(vals)
    trend = lr + slope * (year - _mean(yrs))          # district long-run mean + linear state trend
    trend = max(trend, 0.3 * lr)
    return {"l3": l3, "lag1": vals[-1], "lr": lr, "trend": trend, "n_hist": len(vals), "years_since": year - yrs[-1]}


def weather_features(weather: dict | None, normal: dict) -> dict:
    """Season weather as anomalies vs the district's 1998-2023 normal. weather=None -> a normal year."""
    w = weather or {}
    out = {"normal_jjas_mm": normal["jjas_mm"]}
    for k in ("jjas", "ondj", "fm"):
        mm = w.get(k + "_mm")
        out[k + "_anom"] = (mm / normal[k + "_mm"]) if mm is not None and normal[k + "_mm"] > 0 else w.get(k + "_anom", 1.0)
    out["dry_spells"] = w.get("dry_spells", normal["dry_spells"])
    out["tmax_anom"] = w.get("tmax_anom", 0.0)
    return out


def feature_row(hist: dict, wx: dict, crop: str, season: str, year: int, ref: str) -> tuple[dict, float]:
    """All candidate features + the log reference the model predicts a deviation from."""
    ref_val = {"trailing3": hist["l3"], "trend": hist["trend"], "none": 1.0}[ref]
    ref_log = math.log(ref_val)
    f = {"crop": CROP_CODE[crop], "season": SEASON_CODE[season], "year": year,
         "l3_log": math.log(hist["l3"]), "lag1_dev": math.log(hist["lag1"] / hist["l3"]),
         "lr_dev": math.log(hist["lr"] / hist["l3"]), "trend_dev": math.log(hist["trend"] / hist["l3"]),
         "n_hist": hist["n_hist"], "years_since": hist["years_since"], **wx}
    return f, ref_log


def tree_predict(trees, baseline: float, x: list) -> float:
    """Sum of HistGradientBoosting trees. Node = [value, feature_idx, threshold, left, right, is_leaf, missing_left]."""
    total = baseline
    for nodes in trees:
        i = 0
        while not nodes[i][5]:
            v = x[nodes[i][1]]
            if v is None or (isinstance(v, float) and math.isnan(v)):
                i = nodes[i][3] if nodes[i][6] else nodes[i][4]
            else:
                i = nodes[i][3] if v <= nodes[i][2] else nodes[i][4]
        total += nodes[i][0]
    return total


# ------------------------------------------------------------------ serving
@lru_cache(maxsize=1)
def load() -> dict | None:
    try:
        return json.loads(MODEL_FILE.read_text())
    except (OSError, ValueError):
        return None


def district_name(district: str, m: dict | None = None) -> str | None:
    m = m or load()
    return None if m is None else m["aliases"].get(norm_key(district))


def predict_tha(district: str, des_crop: str, season: str, rain_features: dict | None = None,
                year: int | None = None) -> tuple[float, float, float] | None:
    """(p10, p50, p90) district yield in DES units (t/ha; rice = milled rice), or None."""
    m = load()
    if m is None:
        return None
    d = district_name(district, m)
    if d is None or des_crop not in CROP_CODE or season not in SEASON_CODE:
        return None
    year = year or m["predict_year"]
    key = f"{des_crop}|{season}"
    series = m["history"].get(f"{d}|{key}") or m["history"].get(f"{m['parents'].get(d)}|{key}")
    if not series or key not in m["slopes"] or d not in m["normals"]:
        return None
    hist = history_features(series, year, m["slopes"][key])
    if hist is None:
        return None
    f, ref_log = feature_row(hist, weather_features(rain_features, m["normals"][d]), des_crop, season, year, m["ref"])
    mode = m.get("mode", "hgb")
    log_dev = 0.0
    if mode == "hgb":                     # trees predict log(yield / reference) directly
        log_dev = tree_predict(m["trees"], m["baseline"], [f[k] for k in m["features"]])
    elif mode == "rain_adj" and rain_features:   # trees only shift the trailing mean for an unusual season
        fn, _ = feature_row(hist, weather_features(None, m["normals"][d]), des_crop, season, year, m["ref"])
        log_dev = (tree_predict(m["trees"], m["baseline"], [f[k] for k in m["features"]])
                   - tree_predict(m["trees"], m["baseline"], [fn[k] for k in m["features"]]))
    p50 = math.exp(ref_log + log_dev)
    lo, hi = m["band"][des_crop]
    return (p50 * math.exp(lo), p50, p50 * math.exp(hi))


def district_yield(district: str, crop: str, season: str, rain_features: dict | None = None,
                   year: int | None = None) -> tuple[float, float, float] | None:
    """(p10, p50, p90) in quintals per acre of the app's crop (paddy, not milled rice), or None if unknown."""
    des = APP_CROP.get(crop)
    r = predict_tha(district, des, season, rain_features, year) if des else None
    if r is None:
        return None
    k = Q_PER_ACRE_PER_T_HA * (PADDY_PER_RICE if des == "Rice" and crop != "rice" else 1.0)
    return tuple(round(v * k, 1) for v in r)


def summary() -> dict | None:
    """What /model shows: metrics, baselines, sources, training date (no trees)."""
    m = load()
    if m is None:
        return None
    return {k: m[k] for k in ("name", "trained_at", "method", "mode", "config", "target", "ref", "features", "feature_importance", "metrics",
                              "state_check", "band", "sources", "units", "caveats", "rows", "predict_year")
            if k in m}
