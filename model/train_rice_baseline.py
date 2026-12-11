"""Train an experimental district-level rice-yield baseline."""
import argparse
import hashlib
import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error


def metrics(y, pred):
    return {"mae": float(mean_absolute_error(y, pred)), "rmse": float(np.sqrt(mean_squared_error(y, pred)))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("model/crop_estimation.csv"))
    p.add_argument("--output-dir", type=Path, default=Path("model/experiments/rice_baseline"))
    p.add_argument("--test-from", type=int, default=2009)
    a = p.parse_args()
    if a.output_dir.exists():
        p.error("Output exists; choose a new --output-dir to preserve results.")
    df = pd.read_csv(a.data, dtype={"Year": "str"})
    for c in ("State", "District", "Crop", "Season"):
        df[c] = df[c].astype("string").str.strip().str.upper()
    df["season_year"] = pd.to_numeric(df.Year.str.extract(r"^(\d{4})-\d{2}$", expand=False), errors="coerce")
    df["Yield"] = pd.to_numeric(df.Yield, errors="coerce")
    df["Area"] = pd.to_numeric(df.Area, errors="coerce")
    group = ["State", "District", "Season"]
    ok = (df.Crop.eq("RICE") & df.season_year.between(1998, 2010) & df.Yield.gt(0) & df.Area.gt(0)
          & ~df.Season.isin(["TOTAL", "WHOLE YEAR"]) & df[group].notna().all(axis=1))
    data = df.loc[ok].copy()
    ambiguous = data.duplicated(group + ["season_year"], keep=False)
    excluded_ambiguous = int(ambiguous.sum())
    data = data.loc[~ambiguous].copy()
    train = data.loc[data.season_year < a.test_from].copy()
    test = data.loc[data.season_year >= a.test_from].copy()
    if train.empty or test.empty:
        raise SystemExit("Train or test split is empty.")
    categories = {c: sorted(train[c].unique().tolist()) for c in group}

    def features(part):
        out = pd.DataFrame(index=part.index)
        for c in group:
            codes = {value: index for index, value in enumerate(categories[c])}
            out[c] = part[c].map(codes).fillna(-1).astype("int32")
        out["season_year"] = part.season_year.astype("int32")
        return out

    xtrain, xtest = features(train), features(test)
    model = lgb.train({"objective": "regression", "learning_rate": 0.05, "num_leaves": 15,
                       "min_data_in_leaf": 30, "verbosity": -1, "num_threads": 2, "seed": 7},
                      lgb.Dataset(xtrain, label=train.Yield, categorical_feature=group), num_boost_round=150)
    means = train.groupby(group).Yield.mean()
    baseline = pd.MultiIndex.from_frame(test[group]).map(means).to_numpy(dtype=float)
    baseline = np.where(np.isnan(baseline), train.Yield.mean(), baseline)
    report = {"status": "research_only", "target": "district rice yield; verify source units before use",
              "data_sha256": hashlib.sha256(a.data.read_bytes()).hexdigest(),
              "train_years": [int(train.season_year.min()), int(train.season_year.max())],
              "test_years": [int(test.season_year.min()), int(test.season_year.max())],
              "train_rows": len(train), "test_rows": len(test),
              "excluded_ambiguous_duplicate_rows": excluded_ambiguous,
              "historical_mean_baseline": metrics(test.Yield, baseline),
              "lightgbm": metrics(test.Yield, model.predict(xtest)),
              "unknown_category_test_rows": int((xtest[group] < 0).any(axis=1).sum()),
              "features": list(xtrain.columns), "categories": categories,
              "limitations": ["District averages, not plot yields", "No satellite or weather inputs",
                              "Historical dataset; partial 2011 excluded", "No prediction intervals", "Not for farmer advice"]}
    a.output_dir.mkdir(parents=True)
    model.save_model(str(a.output_dir / "model.txt"))
    (a.output_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "categories"}, indent=2))
    print(f"Saved model and report in {a.output_dir}")


if __name__ == "__main__":
    main()
