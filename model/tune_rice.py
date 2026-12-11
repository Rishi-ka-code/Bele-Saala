"""Time-based LightGBM tuning for the historical district rice dataset."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error


def scores(actual, predicted):
    return {"mae": float(mean_absolute_error(actual, predicted)),
            "rmse": float(np.sqrt(mean_squared_error(actual, predicted)))}


def encode(train, other):
    cols = ["State", "District", "Season"]
    categories = {col: sorted(train[col].unique().tolist()) for col in cols}
    def transform(rows):
        out = pd.DataFrame(index=rows.index)
        for col in cols:
            lookup = {value: i for i, value in enumerate(categories[col])}
            out[col] = rows[col].map(lookup).fillna(-1).astype("int32")
        out["season_year"] = rows.season_year.astype("int32")
        return out
    return transform(train), transform(other), categories


def fit(train, other, params):
    xtrain, xother, cats = encode(train, other)
    model = lgb.train({"objective": "regression", "learning_rate": 0.05, "verbosity": -1,
                       "num_threads": 2, "seed": 7, **params},
                      lgb.Dataset(xtrain, label=train.Yield, categorical_feature=["State", "District", "Season"]),
                      num_boost_round=150)
    return model, model.predict(xother), cats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("model/crop_estimation.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("model/experiments/rice_tuned"))
    args = parser.parse_args()
    if args.output_dir.exists():
        parser.error("Output directory exists; choose a new --output-dir.")
    df = pd.read_csv(args.data, dtype={"Year": "str"})
    for col in ("State", "District", "Crop", "Season"):
        df[col] = df[col].astype("string").str.strip().str.upper()
    df["season_year"] = pd.to_numeric(df.Year.str.extract(r"^(\d{4})-\d{2}$", expand=False), errors="coerce")
    for col in ("Yield", "Area"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    group = ["State", "District", "Season"]
    mask = (df.Crop.eq("RICE") & df.season_year.between(1998, 2010) & df.Yield.gt(0) & df.Area.gt(0)
            & ~df.Season.isin(["TOTAL", "WHOLE YEAR"]) & df[group].notna().all(axis=1))
    data = df.loc[mask].copy()
    duplicate = data.duplicated(group + ["season_year"], keep=False)
    excluded = int(duplicate.sum())
    data = data.loc[~duplicate].copy()
    development = data.loc[data.season_year <= 2008]
    test = data.loc[data.season_year.between(2009, 2010)]
    candidates = [dict(num_leaves=leaves, min_data_in_leaf=minimum, lambda_l2=l2)
                  for leaves, minimum, l2 in itertools.product([7, 15, 31], [30, 80], [0, 2])]
    results = []
    for index, params in enumerate(candidates, 1):
        fold_mae = []
        for year in (2006, 2007, 2008):
            train = development.loc[development.season_year < year]
            validation = development.loc[development.season_year == year]
            if train.empty or validation.empty:
                raise SystemExit(f"Missing training or validation data for {year}.")
            _, pred, _ = fit(train, validation, params)
            fold_mae.append(float(mean_absolute_error(validation.Yield, pred)))
        results.append({"params": params, "fold_mae": fold_mae, "mean_mae": float(np.mean(fold_mae))})
        print(f"Candidate {index}/{len(candidates)}: validation MAE {results[-1]['mean_mae']:.4f}", flush=True)
    best = min(results, key=lambda result: result["mean_mae"])
    model, prediction, categories = fit(development, test, best["params"])
    means = development.groupby(group).Yield.mean()
    baseline = pd.MultiIndex.from_frame(test[group]).map(means).to_numpy(dtype=float)
    baseline = np.where(np.isnan(baseline), development.Yield.mean(), baseline)
    karnataka = test.State.eq("KARNATAKA").to_numpy()
    report = {"status": "research_only", "target": "district rice yield; source units unverified",
              "data_sha256": hashlib.sha256(args.data.read_bytes()).hexdigest(),
              "validation_years": [2006, 2007, 2008], "test_years": [2009, 2010],
              "development_rows": len(development), "test_rows": len(test),
              "excluded_ambiguous_duplicate_rows": excluded, "best": best, "candidates": results,
              "test_historical_mean": scores(test.Yield, baseline), "test_lightgbm": scores(test.Yield, prediction),
              "karnataka_test_rows": int(karnataka.sum()),
              "karnataka_test_lightgbm": scores(test.Yield.iloc[karnataka], prediction[karnataka]) if karnataka.any() else None,
              "categories": categories,
              "limitations": ["District averages, not plot yield", "Historical data; partial 2011 excluded",
                              "No satellite or weather inputs", "No prediction intervals", "Not for farmer advice"]}
    args.output_dir.mkdir(parents=True)
    model.save_model(str(args.output_dir / "model.txt"))
    (args.output_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("categories", "candidates")}, indent=2))


if __name__ == "__main__":
    main()
