"""Checks an agent's SELECT against the hand-written reference in config/contracts.yaml.

This is the "code CHECKS" half of the rule "the model proposes, code checks and runs". A proposal passes only
if it has the right columns, the right grain and the same content as the reference (row count, missing values,
sums, distinct values). The error text is written for the model: it is sent back so it can correct itself.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .guards import run_guarded


class ContractError(ValueError):
    pass


def _fingerprint(s: pd.Series) -> dict:
    fp = {"missing": int(s.isna().sum())}
    if pd.api.types.is_bool_dtype(s) or pd.api.types.is_numeric_dtype(s):
        fp["sum"] = float(pd.to_numeric(s, errors="coerce").fillna(0).astype(float).sum())
    else:
        fp["distinct"] = int(s.dropna().astype(str).str.strip().str.lower().nunique())
    return fp


def check_frame(got: pd.DataFrame, ref: pd.DataFrame, columns: list[str], key: list[str] | None = None) -> None:
    missing = [c for c in columns if c not in got.columns]
    if missing:
        raise ContractError(f"Missing columns in your SELECT: {missing}. Required columns: {columns}")
    extra = [c for c in got.columns if c not in columns]
    if extra:
        raise ContractError(f"Unexpected columns in your SELECT: {extra}. Required columns: {columns}")
    if key and got.duplicated(key).any():
        raise ContractError(f"Wrong grain: {int(got.duplicated(key).sum())} duplicate rows for the key {key}")
    if len(got) != len(ref):
        raise ContractError(f"Wrong number of rows: your SELECT returns {len(got)}, expected {len(ref)}. "
                            "Check the filters, DISTINCT / GROUP BY and joins")
    for c in columns:
        a, b = _fingerprint(got[c]), _fingerprint(ref[c])
        if a["missing"] != b["missing"]:
            raise ContractError(f"Column {c}: {a['missing']} missing values, expected {b['missing']}")
        if "sum" in b and "sum" not in a:
            raise ContractError(f"Column {c} must be a number, you return text")
        if "sum" in b and not np.isclose(a["sum"], b["sum"], rtol=1e-6, atol=1e-6):
            raise ContractError(f"Column {c}: wrong values (the total differs from the expected one)")
        if "distinct" in b and a.get("distinct") != b["distinct"]:
            raise ContractError(f"Column {c}: {a.get('distinct')} distinct values, expected {b['distinct']}")


def check_select(agent: str, select: str, spec: dict) -> None:
    got = run_guarded(agent, select, select_only=True)
    ref = run_guarded(agent, spec["reference_select"], select_only=True)
    check_frame(got, ref, spec["columns"], spec.get("key"))
