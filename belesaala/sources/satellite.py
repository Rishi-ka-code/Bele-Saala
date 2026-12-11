"""Field Eye: NDVI time series for one plot.

Real path: Google Earth Engine, Sentinel-2 surface reflectance with the scene
classification (SCL) cloud mask, mean NDVI inside the plot polygon, plus
Sentinel-1 VH radar backscatter for cloudy monsoon weeks.
Fallback: a synthetic curve (normal crop curve x stress) so the demo runs offline.
"""
from __future__ import annotations

import datetime as dt
import random

from belesaala import config
from belesaala.engines.forecast import normal_ndvi
from belesaala.models import CropPlan, Plot


def _polygon(plot: Plot) -> list[list[float]]:
    if plot.polygon:
        return [list(p) for p in plot.polygon]
    # No boundary yet: a square of the plot's area around the GPS pin.
    side_m = (plot.acres * 4046.86) ** 0.5
    dlat = side_m / 2 / 111_320
    dlon = dlat / max(0.2, abs(__import__("math").cos(__import__("math").radians(plot.lat))))
    return [[plot.lon - dlon, plot.lat - dlat], [plot.lon + dlon, plot.lat - dlat],
            [plot.lon + dlon, plot.lat + dlat], [plot.lon - dlon, plot.lat + dlat]]


_ee_ready = False


def _ee():
    """Earth Engine, signed in with the service-account key file (server) or a personal login (laptop)."""
    global _ee_ready
    import ee  # pip install earthengine-api
    if not _ee_ready:
        import json, os
        if os.path.exists(config.GEE_KEY_FILE):
            email = json.load(open(config.GEE_KEY_FILE))["client_email"]
            ee.Initialize(ee.ServiceAccountCredentials(email, config.GEE_KEY_FILE), project=config.GEE_PROJECT)
        else:
            ee.Initialize(project=config.GEE_PROJECT)      # after `earthengine authenticate`
        _ee_ready = True
    return ee


def gee_ndvi(plot: Plot, start: dt.date, end: dt.date) -> list[tuple[dt.date, float]]:
    ee = _ee()
    geom = ee.Geometry.Polygon([_polygon(plot)])

    def mask_and_ndvi(img):
        scl = img.select("SCL")
        clear = scl.neq(3).And(scl.neq(8)).And(scl.neq(9)).And(scl.neq(10))   # shadow, cloud, cirrus
        ndvi = img.normalizedDifference(["B8", "B4"]).rename("ndvi").updateMask(clear)
        stats = ndvi.reduceRegion(ee.Reducer.mean(), geom, 10)
        valid = clear.reduceRegion(ee.Reducer.mean(), geom, 10).get("SCL")
        return ee.Feature(None, {"date": img.date().format("YYYY-MM-dd"), "ndvi": stats.get("ndvi"), "clear": valid})

    col = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
           .filterBounds(geom).filterDate(str(start), str(end)).map(mask_and_ndvi))
    feats = col.getInfo()["features"]
    out = []
    for f in feats:
        p = f["properties"]
        if p.get("ndvi") is not None and (p.get("clear") or 0) > 0.6:      # >60% of plot cloud-free
            out.append((dt.date.fromisoformat(p["date"]), round(p["ndvi"], 3)))
    return sorted(out)


def gee_radar_vh(plot: Plot, start: dt.date, end: dt.date) -> list[tuple[dt.date, float]]:
    """Sentinel-1 VH backscatter (dB): rises as the canopy grows; works through clouds."""
    ee = _ee()
    geom = ee.Geometry.Polygon([_polygon(plot)])
    col = (ee.ImageCollection("COPERNICUS/S1_GRD").filterBounds(geom).filterDate(str(start), str(end))
           .filter(ee.Filter.eq("instrumentMode", "IW"))
           .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VH")).select("VH"))
    feats = col.map(lambda img: ee.Feature(None, {
        "date": img.date().format("YYYY-MM-dd"),
        "vh": img.reduceRegion(ee.Reducer.mean(), geom, 10).get("VH")})).getInfo()["features"]
    return sorted((dt.date.fromisoformat(f["properties"]["date"]), round(f["properties"]["vh"], 2))
                  for f in feats if f["properties"].get("vh") is not None)


def synthetic_ndvi(plan: CropPlan, today: dt.date, stress: float = 0.82, seed: int = 1) -> list[tuple[int, float]]:
    """Demo curve: normal crop curve, gradually falling to `stress` x normal (failed August rain)."""
    sow = dt.date(today.year if plan.sowing_month <= today.month else today.year - 1, plan.sowing_month, 10)
    days = (today - sow).days
    rng = random.Random(seed)
    out = []
    for d in range(5, max(6, days), 5):
        factor = 1 - (1 - stress) * min(1, d / 60)
        out.append((d, round(normal_ndvi(plan.crop, d) * factor + rng.uniform(-0.02, 0.02), 3)))
    return out


def ndvi_series(plan: CropPlan, plot: Plot, today: dt.date | None = None,
                demo_stress: float = 0.82, live: bool = True) -> tuple[list[tuple[int, float]], str]:
    """Returns ([(days_after_sowing, ndvi)], source)."""
    today = today or dt.date.today()
    sow = dt.date(today.year if plan.sowing_month <= today.month else today.year - 1, plan.sowing_month, 10)
    if live and config.GEE_PROJECT:
        try:
            pts = gee_ndvi(plot, sow, today)
            if pts:
                return [((d - sow).days, v) for d, v in pts], "sentinel-2"
        except Exception as e:                       # noqa: BLE001 - keep the demo alive
            print(f"[satellite] Earth Engine failed, using demo curve: {e}")
    return synthetic_ndvi(plan, today, demo_stress), "demo"
