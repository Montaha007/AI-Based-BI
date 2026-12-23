"""Three imputation methods. Deterministic code; the language model never produces a value.

mean   : mean (numbers) / most frequent value (categories). Fast, shrinks variance.
knn    : k nearest rows on the OTHER columns (numbers standardised, categories one-hot);
         numbers = mean of neighbours, categories = majority vote.
tfidf  : nearest rows by TF-IDF over the text of the other categorical columns; suited to
         text fields (region, governorate, qualification); numbers = neighbours' mean.

Every method learns only from the observed (non-missing) values of the masked frame, never
from the hidden truth, which avoids leakage.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def _is_num(s: pd.Series) -> bool:
    return pd.api.types.is_numeric_dtype(s)


def impute_mean(df: pd.DataFrame, targets: list[str], **_) -> pd.DataFrame:
    out = df.copy()
    for c in targets:
        if _is_num(out[c]):
            out[c] = out[c].fillna(out[c].mean())
        else:
            mode = out[c].mode(dropna=True)
            out[c] = out[c].fillna(mode.iloc[0] if len(mode) else None)
    return out


def _numeric_cat_features(df: pd.DataFrame, feature_cols: list[str]) -> np.ndarray:
    num = [c for c in feature_cols if _is_num(df[c])]
    cat = [c for c in feature_cols if not _is_num(df[c])]
    parts = []
    if num:
        X = df[num].astype(float)
        X = X.fillna(X.mean())
        parts.append(StandardScaler().fit_transform(X))  # scaling: no column dominates the distance
    if cat:
        enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        parts.append(enc.fit_transform(df[cat].astype("string").fillna("__missing__")))
    return np.hstack(parts) if parts else np.zeros((len(df), 1))


def _text_features(df: pd.DataFrame, feature_cols: list[str]):
    cat = [c for c in feature_cols if not _is_num(df[c])] or feature_cols
    docs = df[cat].astype("string").fillna("").apply(
        lambda r: " ".join(f"{c}={v}".replace(" ", "_") for c, v in r.items() if v), axis=1)
    return TfidfVectorizer(token_pattern=r"[^ ]+").fit_transform(docs)


def _neighbour_impute(df, targets, features_fn, k, feature_cols):
    out = df.copy()
    for c in targets:
        feats = [f for f in (feature_cols or df.columns) if f != c]
        X = features_fn(df, feats)
        obs = df[c].notna().to_numpy()
        miss = ~obs
        if not miss.any() or not obs.any():
            continue
        nn = NearestNeighbors(n_neighbors=min(k, int(obs.sum())), metric="cosine" if features_fn is _text_features else "euclidean")
        nn.fit(X[obs])
        _, idx = nn.kneighbors(X[miss])
        observed_vals = df.loc[obs, c].to_numpy()
        if _is_num(df[c]):
            vals = observed_vals[idx].astype(float).mean(axis=1)
        else:
            vals = [pd.Series(observed_vals[row]).mode().iloc[0] for row in idx]
        out.loc[miss, c] = vals
    return out


def impute_knn(df: pd.DataFrame, targets: list[str], k: int = 5, feature_cols=None) -> pd.DataFrame:
    return _neighbour_impute(df, targets, _numeric_cat_features, k, feature_cols)


def impute_tfidf(df: pd.DataFrame, targets: list[str], k: int = 5, feature_cols=None) -> pd.DataFrame:
    return _neighbour_impute(df, targets, _text_features, k, feature_cols)


METHODS = {"mean": impute_mean, "knn": impute_knn, "tfidf": impute_tfidf}
