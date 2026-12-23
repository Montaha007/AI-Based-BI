"""Runs every method on every mask rate and returns one tidy results table.

    python -m aibi.imputation_lab.run_experiments --input silver_couverture.csv \
        --targets couverture qualification --features gouvernorat region --out logs/imputation_results.csv
"""
from __future__ import annotations

import argparse

import pandas as pd

from ..config import settings
from .mask import mask_values
from .methods import METHODS
from .metrics import business_impact, column_errors


def run(df: pd.DataFrame, targets: list[str], rates=None, seed=None, k=None, feature_cols=None) -> pd.DataFrame:
    cfg = settings()["imputation"]
    rates = rates or cfg["mask_rates"]
    seed = cfg["seed"] if seed is None else seed
    k = k or cfg["knn_neighbors"]
    complete = df.dropna(subset=targets).reset_index(drop=True)
    rows = []
    for rate in rates:
        masked, mask = mask_values(complete, targets, rate, seed)
        for name, fn in METHODS.items():
            imputed = fn(masked, targets, k=k, feature_cols=feature_cols)
            impact = business_impact(complete, imputed)
            for r in column_errors(complete, imputed, mask):
                rows.append({"rate": rate, "method": name, **r, **impact})
    return pd.DataFrame(rows)


def choose_per_column(results: pd.DataFrame) -> pd.DataFrame:
    """Best method per column, averaged over rates: lowest RMSE (numbers), highest F1 (categories)."""
    picks = []
    for col, g in results.groupby("column"):
        if g["kind"].iloc[0] == "numeric":
            best = g.groupby("method")["rmse"].mean().idxmin()
            metric = "rmse"
        else:
            best = g.groupby("method")["f1_macro"].mean().idxmax()
            metric = "f1_macro"
        picks.append({"column": col, "chosen_method": best, "by": metric,
                      "value": float(g[g.method == best][metric].mean())})
    return pd.DataFrame(picks)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--targets", nargs="+", required=True)
    ap.add_argument("--features", nargs="*", default=[])
    ap.add_argument("--out", default="logs/imputation_results.csv")
    a = ap.parse_args()
    cols = list(dict.fromkeys(a.targets + a.features))
    res = run(pd.read_csv(a.input)[cols], a.targets, feature_cols=cols)
    res.to_csv(a.out, index=False)
    print(choose_per_column(res).to_string(index=False))
