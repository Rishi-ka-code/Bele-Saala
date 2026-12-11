"""Continue a compatible LightGBM yield model on a preprocessed CSV (experimental)."""
from __future__ import annotations

import argparse
from pathlib import Path

import lightgbm as lgb
import pandas as pd
from sklearn.metrics import mean_absolute_error, root_mean_squared_error


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=Path, help="Existing LightGBM text model")
    parser.add_argument("--data", required=True, type=Path, help="CSV with preprocessed model features")
    parser.add_argument("--target", required=True, help="Target column in the same units as the checkpoint")
    parser.add_argument("--year-column", required=True, help="Column containing forecast season start year")
    parser.add_argument("--test-from", required=True, type=int, help="Hold out this year and later")
    parser.add_argument("--output", required=True, type=Path, help="New model file; never overwrites input")
    parser.add_argument("--rounds", default=50, type=int)
    args = parser.parse_args()

    if not args.checkpoint.is_file():
        parser.error(f"Pretrained checkpoint not found: {args.checkpoint}")
    if args.output.exists() or args.output.resolve() == args.checkpoint.resolve():
        parser.error("Output must be a new path distinct from the checkpoint.")
    if args.rounds < 1:
        parser.error("--rounds must be positive.")

    model = lgb.Booster(model_file=str(args.checkpoint))
    features = model.feature_name()
    banned = {args.target.lower(), "production", "yield", "id", "sno"}
    if any(name.lower() in banned for name in features):
        parser.error("Checkpoint features include target or post-harvest/identifier columns; inspect leakage before use.")
    frame = pd.read_csv(args.data)
    missing = set(features + [args.target, args.year_column]) - set(frame.columns)
    if missing:
        parser.error("Missing columns: " + ", ".join(sorted(missing)))
    # Encodings and units must be reconstructed from the checkpoint's documentation, not guessed.
    try:
        x = frame[features].apply(pd.to_numeric, errors="raise")
        y = pd.to_numeric(frame[args.target], errors="coerce")
        year = pd.to_numeric(frame[args.year_column].astype(str).str.extract(r"^(\d{4})", expand=False), errors="coerce")
    except ValueError:
        parser.error("Features must already use the checkpoint's original numeric encodings and units.")
    valid = y.notna() & year.notna() & (year > 0)
    train = valid & (year < args.test_from)
    test = valid & (year >= args.test_from)
    if not train.any() or not test.any():
        parser.error("No valid rows in the training or held-out years.")
    before = model.predict(x.loc[test])
    updated = lgb.train(
        {"objective": "regression", "verbosity": -1, "num_threads": 2},
        lgb.Dataset(x.loc[train], label=y.loc[train], feature_name=features),
        num_boost_round=args.rounds, init_model=model,
    )
    after = updated.predict(x.loc[test])
    print(f"Training rows: {int(train.sum())}; test rows: {int(test.sum())}; skipped rows: {int((~valid).sum())}")
    for label, prediction in (("Before", before), ("After", after)):
        print(f"{label}: MAE={mean_absolute_error(y.loc[test], prediction):.4f}; "
              f"RMSE={root_mean_squared_error(y.loc[test], prediction):.4f} (target units)")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    updated.save_model(str(args.output))
    print(f"Saved experimental model: {args.output}")
    print("Validity requires compatible encodings, target units, no checkpoint/test overlap, and forecast-time inputs.")


if __name__ == "__main__":
    main()
