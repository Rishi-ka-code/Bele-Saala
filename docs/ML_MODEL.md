# BELE-SAALA: the yield model

Team Khaos · HACKKSHETRA 3.0 · December 2026

How we trained the model that predicts crop yield, what data it learned from, which algorithm won, how much more accurate it is than before, and what the app does with it. Live metrics: [khaosplus.xyz/model](https://khaosplus.xyz/model).

## 1. In one paragraph

BELE-SAALA needs to know how much a farmer's field is likely to produce before it can forecast his income. We trained a model on **government crop statistics for every district of Karnataka (1998–2010 and 2021–23)**, plus 25 years of NASA daily weather. We compared a **machine-learning model (gradient boosting)** with simpler statistical methods, and tested each one honestly: **trained on 1998–2009, then asked to predict 2021–23**, years it had never seen. The simplest method, **the district's average of its last 3 years**, was the most accurate, with **19.1% average error**; gradient boosting scored 23.0%. So that is what we ship. Compared with the fixed yields the app used before, error fell from **60.1% to 19.0%**: about **3× more accurate**.

## 2. What it predicts, and what the app uses it for

**Prediction:** the expected yield of **paddy, ragi, maize or sugarcane** in a given **district and season** (Kharif, Rabi, Summer, Whole Year), as a range: low (P10), likely (P50) and high (P90), in quintals per acre.

**Use in the app:** it is the first step of every forecast for a registered farmer.

1. **Yield model**: "a ragi field in Mysuru in Kharif usually gives 4.2 to 10.4 quintals an acre, most likely 6.5."
2. **Satellite**: the farmer's own Sentinel-2 crop health (NDVI) moves that range up or down, and a rain penalty applies to rainfed crops.
3. **Price**: the mandi price range (Agmarknet) turns yield into **income: P10 / P50 / P90**.
4. **Cash flow**: 12 months of income against every loan payment gives the **Debt-Trap Meter** and the month his money runs out.
5. **Fixes**: each fix (cheaper loan, right fertiliser dose) is re-run through the same numbers.

The demo farmers (Ramesh, Lakshmi, Suresh) keep fixed numbers so the demo always shows the same story. Every farmer who registers gets the trained model.

## 3. The data

| Source | Years | What it gives | Used for |
|---|---|---|---|
| **DES district-wise crop statistics** (Directorate of Economics and Statistics, Ministry of Agriculture) | 1998-99 to 2009-10 | Area and production per district, crop and season | Training |
| **DES district report, Karnataka** | 2021-22, 2022-23 | The same, for recent years | **The test** (then added to training for the final model) |
| **DES state-wise estimates** | 2021-22 to 2025-26 | State totals | A cross-check of the district data |
| **NASA POWER** daily weather | 1998 to 2023 | Daily rainfall and maximum temperature at each district's centre | Weather features |

**Cleaning:**
- Yield = production ÷ area, for each district, crop, season and year.
- Removed "Total" rows, district-seasons under 100 hectares (their yields jump around), and 6 impossible values.
- Matched old district names to new ones (Mysore → Mysuru, Gulbarga → Kalaburagi…). Newer districts borrow their parent district's history (Yadgir ← Kalaburagi, Vijayanagara ← Ballari, Chikkaballapur ← Kolar, Ramanagara ← Bengaluru Rural).

**Result: 2,324 clean records** (district × crop × season × year) across Karnataka's 31 districts: rice 797, maize 801, ragi 483, sugarcane 243.

## 4. What the model looks at (features)

| Group | Features |
|---|---|
| History | Last year's yield, the 3-year average, the long-run average, the trend, years since the last record, how many years of history |
| Crop and time | Crop, season, year |
| Weather | June–September rain (normal and this year's difference), dry spells (10+ days with under 2.5 mm in the monsoon), October–January and February–May rain differences, maximum-temperature difference |

## 5. The algorithms we compared

| Name | What it is |
|---|---|
| **3-year district average** (B1) | The average yield of that district, crop and season over its last 3 available years |
| Long-run average + trend (B2) | The district's long-term average plus the state's yearly trend |
| **Gradient boosting** (HGB) | scikit-learn `HistGradientBoostingRegressor`: 150 small decision trees (depth 3, learning rate 0.05, at least 40 records per leaf, L2 regularisation 5). It learns how far this year will be from the 3-year average, using all the features above. |
| 3-year average + rain adjustment | The 3-year average, moved by the gradient-boosting model only when the season's weather is unusual |

## 6. How we trained and tested it

1. **Clean** the data and **build the features** (section 3 and 4).
2. **Choose the tree settings** with *rolling-origin* validation: train on all years before *t*, predict *t*, for every year from 2003 to 2009. Two tree settings were tried; the one with the lower error was kept.
3. **The real test:** train on **1998–2009 only**, then predict **2021-22 and 2022-23**: 289 district-crop-season records the model had never seen, 12 years later.
4. **Pick the winner** on that test: the lowest average error across all crops.
5. **Retrain on all years** (1998–2010 and 2021–23), so predictions from 2023 onward use the newest data.
6. **Export** everything to one file, `belesaala/data/yield_model.json`: the method, the district averages, the trees and every test score.
7. **Check the server matches training exactly:** the server's pure-Python code reproduces scikit-learn's predictions with **zero difference on 300 test rows**.

**Never a random split.** A random split would let the model "see the future" (train on 2008, test on 2005) and look better than it is. We only ever predict forwards in time, as in real use.

## 7. Results

**The real test: trained on 1998–2009, predicting 2021–23** (average error, MAPE: lower is better)

| Crop | Records | **3-year average (shipped)** | Gradient boosting | Average + rain | Long-run + trend |
|---|---|---|---|---|---|
| Rice (paddy) | 78 | **16.1%** | 16.8% | 15.9% | 18.3% |
| Ragi | 57 | **24.3%** | 27.1% | 27.9% | 48.5% |
| Maize | 106 | **18.6%** | 25.6% | 19.1% | 23.4% |
| Sugarcane | 48 | **18.9%** | 22.4% | 20.3% | 29.1% |
| **All crops** | **289** | **19.1%** | 23.0% | 20.2% | 27.9% |

**By year:** 24.7% error in 2021-22 (predicted 12 years after the training data) and **14.0% in 2022-23** (once 2021-22 was known, as in real use).

**On the older data (rolling 2003–2009)**, gradient boosting was slightly ahead: 23.1% against 24.2%. It learned the drought-heavy 1998–2010 period well, but that pattern didn't hold in 2021–23. **We chose the method that works on new years, not the one that looks best on old ones.**

**Weather adds little at district level.** The most useful weather features (October–January and February–May rain) changed the error by under half a percentage point. District averages mix thousands of farms, irrigated and rainfed, so one district's rain barely shows. That is why the app adds rain and **satellite crop health per field** on top.

**The range is honest:** the P10–P90 band should contain the real yield 80% of the time. On the test it did **86% for rice, 82% ragi, 80% maize, 73% sugarcane**.

## 8. How much more accurate is it?

Before the model, the app used one fixed "likely" yield per crop for every farmer in Karnataka (from `crops.py`: paddy 22, ragi 10, maize 22, sugarcane 400 quintals per acre). We scored those fixed numbers on the **same 2021–23 test records** (the 268 test records that have earlier history for that district, crop and season):

| Crop | Old fixed yields | **Trained model** | Error reduced by |
|---|---|---|---|
| Rice (paddy) | 46.3% | **15.5%** | 67% |
| Ragi | 91.4% | **24.4%** | 73% |
| Maize | 71.0% | **19.0%** | 73% |
| Sugarcane | 22.1% | **18.5%** | 16% |
| **All crops** | **60.1%** | **19.0%** | **68%: about 3× more accurate** |

**Against the other methods** on the official 289-record test: **4 points better than gradient boosting** (19.1% vs 23.0%) and **9 points better than long-run + trend** (19.1% vs 27.9%).

The fixed numbers were picked for irrigated Mysuru, so they were far off for most of the state. The model gives each district its own yield.

## 9. Example: what it says for Mysuru (quintals per acre)

| Crop | Season | Low (P10) | Likely (P50) | High (P90) |
|---|---|---|---|---|
| Paddy | Kharif | 14.2 | 18.9 | 27.3 |
| Paddy | Rabi | 11.3 | 15.1 | 21.8 |
| Ragi | Kharif | 4.2 | 6.5 | 10.4 |
| Maize | Kharif | 9.9 | 13.9 | 19.4 |
| Sugarcane | Whole year | 358.7 | 473.5 | 585.1 |

DES reports rice as milled rice; the app converts it to paddy (× 1.5). 1 tonne per hectare = 4.047 quintals per acre.

## 10. Where it runs

| What | Where |
|---|---|
| Training | [`ml/train.py`](../ml/train.py) with the data in [`ml/data/`](../ml/data/), on a laptop (scikit-learn, pandas), about 11 seconds. Full run output: [`ml/training_log.txt`](../ml/training_log.txt) |
| The trained model | `belesaala/data/yield_model.json` (139 KB), in the repo |
| The code that uses it | `belesaala/engines/yield_model.py`: pure Python, no ML libraries on the server |
| Used by | `belesaala/engines/forecast.py`, for every registered farmer |
| Live | Inside the BELE-SAALA Docker container on **AWS EC2 (Mumbai)**, deployed with the rest of the app on every push to `main` |
| Metrics | [khaosplus.xyz/model](https://khaosplus.xyz/model) |

**Retrain:** `cd ml && .venv/bin/pip install -r requirements.txt && .venv/bin/python train.py` (in a venv) rewrites the JSON; push to `main` to deploy it. The engine can switch to the gradient-boosting or rain-adjusted method by changing one field (`mode`) in the JSON, with no code change.

## 11. Honest limits

- It predicts the **district average**, not one farmer's plot. The farmer's satellite crop health and rain are applied on top, but that step isn't yet validated on real harvests; its sensitivity is set by hand.
- No district data exists for 2010-11 to 2020-21, so the 2021-22 test had a 12-year gap. That makes the test harder than real use, not easier.
- NASA POWER weather is on a ~50 km grid, read at each district's centre.
- The 2021–23 file has no Summer season, so Summer predictions rest on 1998–2010 data only.

**Next:** fit the plot-level step on real harvests (farmer-reported yields and the government's crop-cutting experiments), and add Sentinel-1 radar for cloudy monsoon weeks.

## 12. Short answers for the judges

**Is it machine learning?** We trained a gradient-boosting model and tested it honestly against simpler methods. On years it had never seen, the 3-year district average was more accurate (19.1% vs 23.0%), so we ship that, and the trained trees stay in the file for when we have more data.

**How accurate is it?** 19.1% average error across all crops on 2021–23, and 14.0% on 2022-23. That is 3× more accurate than the fixed yields the app used before (60.1%).

**Why not a random train/test split?** It leaks the future into training. We only predict forwards in time.

**What is the training data used for?** To give every registered farmer a yield range for his own district, crop and season. That range becomes his income forecast, his cash-flow plan and his Debt-Trap Meter.
