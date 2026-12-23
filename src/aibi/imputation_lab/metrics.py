"""Scenario A metrics: error vs truth, distribution shift, and business impact."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
from sklearn.metrics import accuracy_score, f1_score

from ..rules.connectivity import connectivity_state


def column_errors(truth: pd.DataFrame, imputed: pd.DataFrame, mask: pd.DataFrame) -> list[dict]:
    rows = []
    for c in mask.columns:
        m = mask[c].to_numpy()
        if not m.any():
            continue
        t, p = truth.loc[m, c], imputed.loc[m, c]
        if pd.api.types.is_numeric_dtype(truth[c]):
            err = p.astype(float).to_numpy() - t.astype(float).to_numpy()
            ks = ks_2samp(truth[c].astype(float), imputed[c].astype(float))
            rows.append({
                "column": c, "kind": "numeric",
                "rmse": float(np.sqrt(np.nanmean(err ** 2))),
                "mae": float(np.nanmean(np.abs(err))),
                "ks_stat": float(ks.statistic), "ks_pvalue": float(ks.pvalue),
                "variance_ratio": float(imputed[c].astype(float).var() / truth[c].astype(float).var()),
            })
        else:
            t_s, p_s = t.astype("string").fillna("__none__"), p.astype("string").fillna("__none__")
            rows.append({
                "column": c, "kind": "categorical",
                "accuracy": float(accuracy_score(t_s, p_s)),
                "f1_macro": float(f1_score(t_s, p_s, average="macro", zero_division=0)),
            })
    return rows


def business_impact(truth: pd.DataFrame, imputed: pd.DataFrame, region_col="region", score_col="score",
                    connexion_col="connexion", couverture_col="couverture") -> dict:
    """What a decision-maker would see change: average score by region, and the share of schools in
    "bonne" connectivity under the BI 2026 rule (connected OR 4G)."""
    out = {}
    if score_col in truth and region_col in truth:
        a = truth.groupby(region_col)[score_col].mean()
        b = imputed.groupby(region_col)[score_col].mean()
        diff = (b - a).abs()
        out["max_abs_diff_avg_score_by_region"] = float(diff.max())
        out["mean_abs_diff_avg_score_by_region"] = float(diff.mean())
    if couverture_col in truth:
        def good_rate(df):
            cx = df[connexion_col] if connexion_col in df else [None] * len(df)
            s = pd.Series([connectivity_state(c, q) for c, q in zip(cx, df[couverture_col])])
            return float((s == "bonne").mean())
        out["good_connectivity_rate_truth"] = good_rate(truth)
        out["good_connectivity_rate_imputed"] = good_rate(imputed)
        out["good_connectivity_rate_diff"] = out["good_connectivity_rate_imputed"] - out["good_connectivity_rate_truth"]
    return out
