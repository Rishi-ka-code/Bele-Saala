"""Data preparation: clean district yields (DES APY) + NASA POWER seasonal weather features."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from apy_parse import parse
from districts import CENTROIDS
from xlsx_read import read_sheets

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CROPS = ["Rice", "Ragi", "Maize", "Sugarcane"]
MIN_AREA_HA = 100                               # smaller district-season areas give erratic yields
YIELD_RANGE = {"Rice": (0.3, 7), "Ragi": (0.2, 5), "Maize": (0.3, 12), "Sugarcane": (20, 250)}   # t/ha sanity

ALIASES = {  # norm_key(old or variant spelling) -> modern district name
    "bagalkot": "Bagalkote", "bagalkote": "Bagalkote", "bangalorerural": "Bengaluru Rural",
    "bengalururural": "Bengaluru Rural", "bangaloreurban": "Bengaluru Urban", "bengaluruurban": "Bengaluru Urban",
    "bangalore": "Bengaluru Urban", "bengaluru": "Bengaluru Urban", "belgaum": "Belagavi", "belagavi": "Belagavi",
    "bellary": "Ballari", "ballari": "Ballari", "bidar": "Bidar", "bijapur": "Vijayapura", "vijayapura": "Vijayapura",
    "chamarajannagar": "Chamarajanagar", "chamarajanagar": "Chamarajanagar", "chamarajanagara": "Chamarajanagar",
    "chickballapur": "Chikkaballapur", "chikballapur": "Chikkaballapur", "chikkaballapur": "Chikkaballapur",
    "chikkaballapura": "Chikkaballapur", "chikmagalur": "Chikkamagaluru", "chikkamagaluru": "Chikkamagaluru",
    "chikkamagalur": "Chikkamagaluru", "chitradurga": "Chitradurga", "dakshinakannada": "Dakshina Kannada",
    "dakshinkannad": "Dakshina Kannada", "mangalore": "Dakshina Kannada", "mangaluru": "Dakshina Kannada",
    "davangere": "Davanagere", "davanagere": "Davanagere", "dharwad": "Dharwad", "gadag": "Gadag",
    "gulbarga": "Kalaburagi", "kalaburagi": "Kalaburagi", "hassan": "Hassan", "haveri": "Haveri",
    "kodagucoorg": "Kodagu", "kodagu": "Kodagu", "coorg": "Kodagu", "kolar": "Kolar", "koppal": "Koppal",
    "mandya": "Mandya", "mysore": "Mysuru", "mysuru": "Mysuru", "raichur": "Raichur", "ramanagar": "Ramanagara",
    "ramanagara": "Ramanagara", "shimoga": "Shivamogga", "shivamogga": "Shivamogga", "tumkur": "Tumakuru",
    "tumakuru": "Tumakuru", "udupi": "Udupi", "uttarakannada": "Uttara Kannada", "uttarkannad": "Uttara Kannada",
    "vijayanagar": "Vijayanagara", "vijayanagara": "Vijayanagara", "yadgir": "Yadgir", "yadagiri": "Yadgir",
}
PARENTS = {"Yadgir": "Kalaburagi", "Vijayanagara": "Ballari", "Chikkaballapur": "Kolar", "Ramanagara": "Bengaluru Rural"}


def norm_key(name):
    return re.sub(r"[^a-z]", "", str(name).lower())


def modern(name):
    k = norm_key(name)
    if k not in ALIASES:
        raise KeyError(f"unknown district {name!r}")
    return ALIASES[k]


def load_yields() -> tuple[pd.DataFrame, dict]:
    log = {}
    a = pd.read_csv(DATA / "karnataka_district_1998-2010.csv", na_values=["NA"], dtype={"Year": str})
    a["Season"] = a["Season"].str.strip()
    a = a[(a.Year != "0") & a.Crop.isin(CROPS) & (a.Season != "Total")]
    a = pd.DataFrame({"district": a.District.map(modern), "crop": a.Crop, "season": a.Season.replace({"Whole year": "Whole Year"}),
                      "year": a.Year.str[:4].astype(int), "area": a.Area, "prod": a.Production, "yld": a.Yield, "src": "DES 1998-2010"})
    b = pd.DataFrame(parse(DATA / "karnataka_district_2021-23.xls"))
    b = b[b.crop.isin(CROPS)]
    b = pd.DataFrame({"district": b.district.map(modern), "crop": b.crop, "season": b.season, "year": b.year.str[:4].astype(int),
                      "area": b.area, "prod": b["prod"], "yld": b.yld, "src": "DES 2021-23"})
    d = pd.concat([a, b], ignore_index=True)
    log["raw_rows"] = len(d)
    calc = d["prod"] / d["area"]
    d["yld"] = np.where(d["prod"].notna() & (d["area"] > 0), calc, d["yld"])
    d = d[d.yld.notna() & (d.area >= MIN_AREA_HA)]
    lo = d.crop.map(lambda c: YIELD_RANGE[c][0]); hi = d.crop.map(lambda c: YIELD_RANGE[c][1])
    log["dropped_out_of_range"] = int(((d.yld < lo) | (d.yld > hi)).sum())
    d = d[(d.yld >= lo) & (d.yld <= hi)]
    d = d.groupby(["district", "crop", "season", "year"], as_index=False).agg(area=("area", "sum"), prod=("prod", "sum"),
                                                                              yld=("yld", "mean"), src=("src", "first"))
    d["yld"] = d.yld.round(4)                   # the exported history uses 4 decimals; train on the same numbers
    log["clean_rows"] = len(d)
    return d.sort_values(["crop", "season", "district", "year"]).reset_index(drop=True), log


# ------------------------------------------------------------------ weather
def load_daily() -> pd.DataFrame:
    cache = DATA / "nasa_power_karnataka_daily.csv"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["date"])
    frames = []
    for name in CENTROIDS:
        p = ROOT / "raw_power" / (name.replace(" ", "_") + ".json")
        par = json.loads(p.read_text())["properties"]["parameter"]
        s = pd.DataFrame({"rain": pd.Series(par["PRECTOTCORR"]), "tmax": pd.Series(par["T2M_MAX"])})
        s.index = pd.to_datetime(s.index, format="%Y%m%d")
        s = s.mask(s <= -900)                                           # POWER fill value
        frames.append(s.rename_axis("date").reset_index().assign(district=name))
    d = pd.concat(frames)[["district", "date", "rain", "tmax"]]
    d.round(2).to_csv(cache, index=False)
    return d


def dry_spells(rain: np.ndarray, min_len=10, thr=2.5) -> int:
    n = run = 0
    for r in rain:
        if r < thr:
            run += 1
        else:
            n += run >= min_len; run = 0
    return int(n + (run >= min_len))


def seasonal_weather(daily: pd.DataFrame) -> pd.DataFrame:
    """One row per district x crop year Y (Kharif Jun-Sep Y, Rabi Oct Y-Jan Y+1, Summer Feb-May Y+1)."""
    rows = []
    for dist, g in daily.groupby("district"):
        g = g.set_index("date").sort_index()
        for y in range(1998, 2023):
            win = lambda a, b: g.loc[a:b]
            jjas, ondj, fm = win(f"{y}-06-01", f"{y}-09-30"), win(f"{y}-10-01", f"{y+1}-01-31"), win(f"{y+1}-02-01", f"{y+1}-05-31")
            rows.append({"district": dist, "year": y, "jjas_mm": jjas.rain.sum(), "ondj_mm": ondj.rain.sum(), "fm_mm": fm.rain.sum(),
                         "dry_spells": dry_spells(jjas.rain.fillna(0).values),
                         "tmax_Kharif": jjas.tmax.mean(), "tmax_Rabi": ondj.tmax.mean(), "tmax_Summer": fm.tmax.mean(),
                         "tmax_Whole Year": win(f"{y}-06-01", f"{y+1}-05-31").tmax.mean()})
    w = pd.DataFrame(rows)
    w.round(3).to_csv(DATA / "nasa_power_karnataka_seasonal.csv", index=False)
    return w


def normals(w: pd.DataFrame) -> dict:
    cols = ["jjas_mm", "ondj_mm", "fm_mm", "dry_spells", "tmax_Kharif", "tmax_Rabi", "tmax_Summer", "tmax_Whole Year"]
    return {d: {k: round(float(v), 3) for k, v in g[cols].mean().items()} for d, g in w.groupby("district")}


# ------------------------------------------------------------------ state-level check (DES state-wise xlsx)
def state_yields() -> dict:
    """{(crop, season, year): kg/ha} for Karnataka from the DES state-wise workbook."""
    out = {}
    sheets = read_sheets(DATA / "statewise_2021-26.xlsx")
    for crop in CROPS:
        rows = sheets[crop]
        hdr = next(r for r in rows if r and len(r) > 4 and r[3] == "2021-22")
        years = [int(h[:4]) for h in hdr[13:18]]
        state = None
        for r in rows:
            if not r or len(r) < 3:
                continue
            if r[1]:
                state = r[1]
            if state == "Karnataka" and r[2]:
                for y, v in zip(years, (r + [None] * 18)[13:18]):
                    if v not in (None, ""):
                        out[(crop, r[2].strip().replace("Whole year", "Whole Year"), y)] = float(v)
    return out
