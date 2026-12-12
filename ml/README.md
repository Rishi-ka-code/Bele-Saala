# BELE-SAALA district crop-yield model (Karnataka)

Predicts the **district-average** yield of rice (→ paddy), ragi, maize and sugarcane per season for Karnataka's 31
districts, and gives a p10 / p50 / p90 band. The app (`belesaala/engines/yield_model.py`) uses it as the yield prior for
registered farmers (`live_data=True`); demo farmers F001-F003 keep the fixed constants.

## Re-run

```sh
cd ml
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # scikit-learn, pandas, numpy
.venv/bin/python train.py   # ~11 s: cleans data, validates, refits on all years, writes ../belesaala/data/yield_model.json
.venv/bin/python show.py    # prints the metric tables from results.json
```

All the data is in `ml/data/`, so no download is needed. `./fetch_power.sh` rebuilds the NASA POWER weather from the
API only if you delete `data/nasa_power_karnataka_daily.csv`. Re-running `train.py` gives back the same model (only
`trained_at` changes). `training_log.txt` is the console output of a full run.

```sh
cd .. && git checkout belesaala/data/yield_model.json   # undo the retrain if you only wanted to check it
```

Files: `prep.py` (cleaning, district-name harmonisation, NASA POWER seasonal features, state workbook reader),
`train.py` (validation + export), `apy_parse.py` (DES APY HTML-as-.xls parser), `xlsx_read.py` (stdlib .xlsx reader),
`districts.py` (hand-written district centroids), `results.json` (all metrics), `training_log.txt` (a full run's output).
Feature code is shared with the server engine, and `train.py` asserts the pure-Python engine reproduces sklearn exactly
(max |diff| 0 on 300 rows, plus end-to-end Mysuru probes).

## Data

| source | use |
|---|---|
| DES district-wise APY, Karnataka 1998-99 … 2009-10 (`data/karnataka_district_1998-2010.csv`) | training |
| DES APY report, Karnataka districts 2021-22, 2022-23 (`data/karnataka_district_2021-23.xls`) | test, then training |
| DES state-wise final/advance estimates 2021-22 … 2025-26 (`data/statewise_2021-26.xlsx`) | state-level check |
| NASA POWER daily PRECTOTCORR + T2M_MAX, 1998-2023, district centroids (`data/nasa_power_karnataka_daily.csv`) | weather features |

Cleaning: "Total" season rows and Year "0" rows dropped; seasons kept separate (Kharif / Rabi / Summer / Whole Year);
yield = production / area; district-seasons under 100 ha dropped (erratic); 6 out-of-range yields dropped; old names mapped
to modern ones (Mysore → Mysuru, Gulbarga → Kalaburagi, …). New districts use their parent's history until they have their own
(Yadgir ← Kalaburagi, Vijayanagara ← Ballari, Chikkaballapur ← Kolar, Ramanagara ← Bengaluru Rural).
The 2021-23 file has no Summer season, so Summer predictions rest on 1998-2010 data only.
Clean rows: Rice 797, Maize 801, Ragi 483, Sugarcane 243 (2,324 district × crop × season × year).

## Methods compared

* **B1** district trailing mean of the last ≤3 available years (within 5 years of the latest one).
* **B2** district long-run mean + linear state trend (within-district slope per crop-season).
* **HGB** sklearn HistGradientBoostingRegressor (depth 3, lr 0.05, 150 trees, min leaf 40, L2 5) on log(yield / B1) with
  lags (last year, long-run, trend, years since last observation), crop, season, year, June-Sep rain (mm normal and
  anomaly), dry spells (≥10 days < 2.5 mm in Jun-Sep), Oct-Jan and Feb-May rain anomalies, season Tmax anomaly.
* **B1_rain_adj** B1 × exp(HGB(season weather) − HGB(normal weather)): the trees only move the trailing mean for an unusual season.

Validation is never random: (a) rolling origin (train on years < t, test t, t = 2003 … 2009); (b) the real test:
train on 1998-2009, predict 2021-22 and 2022-23 (2022-23 may use the 2021-22 actuals as lags, as in real use).
Weather in validation is the observed season weather (hindcast).

**(a) Rolling origin 2003-04 … 2009-10 (train on earlier years)** (MAE t/ha / RMSE / MAPE % / R², n)

| crop | n | B1_trailing3 | B2_longrun_trend | HGB_trailing3 | B1_rain_adj |
|---|---|---|---|---|---|
| Rice | 419 | 0.559 / 0.762 / 21.8 / 0.198 | 0.595 / 0.79 / 23.3 / 0.138 | 0.589 / 0.806 / 22.7 / 0.102 | 0.62 / 0.833 / 24.1 / 0.04 |
| Ragi | 244 | 0.404 / 0.53 / 30.7 / 0.106 | 0.444 / 0.6 / 31.8 / -0.142 | 0.366 / 0.496 / 28.2 / 0.219 | 0.433 / 0.551 / 33.0 / 0.037 |
| Maize | 425 | 0.591 / 0.792 / 24.3 / 0.046 | 0.618 / 0.818 / 25.2 / -0.018 | 0.551 / 0.751 / 23.0 / 0.142 | 0.621 / 0.84 / 25.7 / -0.074 |
| Sugarcane | 99 | 12.811 / 16.568 / 17.7 / 0.389 | 16.347 / 20.801 / 19.8 / 0.037 | 10.549 / 14.496 / 12.7 / 0.532 | 13.344 / 17.491 / 17.2 / 0.319 |
| all crops MAPE | | 24.2 | 25.4 | 23.1 | 25.9 |

**(b) Real test: train 1998-2009, test 2021-22 + 2022-23** (MAE t/ha / RMSE / MAPE % / R², n)

| crop | n | B1_trailing3 | B2_longrun_trend | HGB_trailing3 | B1_rain_adj |
|---|---|---|---|---|---|
| Rice | 78 | 0.437 / 0.645 / 16.1 / 0.148 | 0.478 / 0.665 / 18.3 / 0.097 | 0.466 / 0.666 / 16.8 / 0.093 | 0.432 / 0.619 / 15.9 / 0.216 |
| Ragi | 57 | 0.302 / 0.426 / 24.3 / -1.227 | 0.629 / 0.835 / 48.5 / -7.582 | 0.349 / 0.491 / 27.1 / -1.962 | 0.351 / 0.488 / 27.9 / -1.922 |
| Maize | 106 | 0.621 / 0.867 / 18.6 / -0.047 | 0.78 / 1.059 / 23.4 / -0.564 | 0.88 / 1.09 / 25.6 / -0.655 | 0.618 / 0.846 / 19.1 / 0.002 |
| Sugarcane | 48 | 15.11 / 18.88 / 18.9 / 0.017 | 26.692 / 30.335 / 29.1 / -1.537 | 20.455 / 24.905 / 22.4 / -0.71 | 16.106 / 19.916 / 20.3 / -0.093 |
| all crops MAPE | | 19.1 | 27.9 | 23.0 | 20.2 |

**(b) test 2021-22 only** (MAE t/ha / RMSE / MAPE % / R², n)

| crop | n | B1_trailing3 | B2_longrun_trend | HGB_trailing3 | B1_rain_adj |
|---|---|---|---|---|---|
| Rice | 35 | 0.48 / 0.688 / 17.9 / -0.173 | 0.462 / 0.619 / 17.7 / 0.05 | 0.493 / 0.69 / 18.2 / -0.182 | 0.484 / 0.669 / 17.9 / -0.111 |
| Ragi | 28 | 0.475 / 0.573 / 37.0 / -3.704 | 0.747 / 0.942 / 57.4 / -11.707 | 0.51 / 0.659 / 38.5 / -5.219 | 0.516 / 0.65 / 38.9 / -5.049 |
| Maize | 51 | 0.833 / 1.028 / 24.2 / -0.801 | 0.794 / 1.037 / 24.0 / -0.834 | 1.027 / 1.213 / 30.2 / -1.508 | 0.799 / 1.0 / 23.9 / -0.705 |
| Sugarcane | 24 | 18.44 / 22.526 / 21.4 / -0.793 | 33.152 / 35.811 / 35.1 / -3.532 | 28.833 / 32.549 / 30.7 / -2.744 | 17.122 / 22.31 / 20.2 / -0.759 |
| all crops MAPE | | 24.7 | 31.1 | 28.9 | 24.8 |

**(b) test 2022-23 only** (MAE t/ha / RMSE / MAPE % / R², n)

| crop | n | B1_trailing3 | B2_longrun_trend | HGB_trailing3 | B1_rain_adj |
|---|---|---|---|---|---|
| Rice | 43 | 0.401 / 0.609 / 14.6 / 0.33 | 0.491 / 0.699 / 18.9 / 0.116 | 0.445 / 0.646 / 15.7 / 0.246 | 0.39 / 0.575 / 14.3 / 0.402 |
| Ragi | 29 | 0.136 / 0.198 / 12.1 / 0.577 | 0.515 / 0.718 / 39.8 / -4.58 | 0.193 / 0.233 / 16.2 / 0.411 | 0.192 / 0.244 / 17.3 / 0.355 |
| Maize | 55 | 0.425 / 0.685 / 13.5 / 0.437 | 0.768 / 1.08 / 22.9 / -0.4 | 0.744 / 0.962 / 21.3 / -0.111 | 0.45 / 0.674 / 14.8 / 0.455 |
| Sugarcane | 24 | 11.78 / 14.334 / 16.4 / 0.484 | 20.232 / 23.623 / 23.1 / -0.402 | 12.077 / 13.458 / 14.2 / 0.545 | 15.091 / 17.192 / 20.4 / 0.257 |
| all crops MAPE | | 14.0 | 25.0 | 17.6 | 16.0 |

**State-level check (area-weighted, t/ha) vs DES state-wise workbook**

| crop | season | year | state xlsx | districts actual | shipped (B1) | B2 |
|---|---|---|---|---|---|---|
| Rice | Kharif | 2021-22 | 3.097 | 3.097 | 2.735 | 2.928 |
| Rice | Rabi | 2021-22 | 3.069 | 2.559 | 2.286 | 2.697 |
| Maize | Kharif | 2021-22 | 3.231 | 3.231 | 2.623 | 2.276 |
| Maize | Rabi | 2021-22 | 3.621 | 3.633 | 2.844 | 3.544 |
| Ragi | all (state sheet: Kharif) | 2021-22 | 1.332 | 1.321 | 1.582 | 1.447 |
| Sugarcane | Whole Year | 2021-22 | 96.0 | 96.078 | 83.557 | 61.242 |
| Rice | Kharif | 2022-23 | 3.344 | 3.344 | 3.116 | 3.088 |
| Rice | Rabi | 2022-23 | 2.633 | 2.663 | 3.191 | 3.566 |
| Maize | Kharif | 2022-23 | 2.985 | 2.985 | 3.187 | 2.304 |
| Maize | Rabi | 2022-23 | 3.49 | 3.49 | 3.524 | 3.575 |
| Ragi | all (state sheet: Kharif) | 2022-23 | 1.414 | 1.41 | 1.309 | 1.462 |
| Sugarcane | Whole Year | 2022-23 | 90.0 | 89.533 | 95.964 | 63.305 |

p10-p90 coverage on test: {'Rice': 0.86, 'Ragi': 0.82, 'Maize': 0.8, 'Sugarcane': 0.73} quantile-HGB: 0.7

## Result, plainly

The gradient-boosted model is slightly better than the baselines in the 1998-2010 rolling validation (all-crop MAPE 23.1 %
vs 24.2 % for B1), but **it does not beat the simple trailing mean on the real 2021-23 test** (23.0 % vs 19.1 %). It learned
the 1998-2010 regime (drought years, lower yields) and over-corrects. Rain features add little at district level
(permutation importance is small; the largest are trend deviation, Oct-Jan and Feb-May rain anomalies).
So the **shipped model is B1, the district trailing mean**, with a p10-p90 band from the rolling-validation residuals
(test coverage 73-86 % against a nominal 80 %). The trees are still exported, and the engine can switch to `rain_adj`
or `hgb` mode by changing `mode` in the JSON. The final export is refit on all years, so for 2023 onward the trailing
mean uses 2021-22 and 2022-23.

## Caveats

* District averages (irrigated + rainfed together), not a plot forecast. The app applies the farmer's NDVI health and
  season rain on top (`yield_multiplier`).
* DES rice is milled rice; paddy ≈ rice × 1.5. q/acre = t/ha × 4.047.
* No district data for 2010-11 … 2020-21; 2021-22 predictions use lags from 2009-10 or earlier (hence B2's poor test).
* NASA POWER is a ~50 km grid at hand-picked centroids.
