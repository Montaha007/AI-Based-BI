"""Evaluator agent (ET6). Judges the analyst against hand-written SQL.

The verdict is computed by CODE (comparing result tables); the judge model, a different model
from the analyst's, only writes a one-line explanation. So no agent grades its own work.
"""
from __future__ import annotations

import pandas as pd

from ..privacy import hide_small_places
from .base import BaseAgent


def _same(x, y, scale: float = 1.0) -> bool:
    """Counts must be equal; averages and shares may differ by the rounding only."""
    if x is None or y is None or pd.isna(x) or pd.isna(y):
        return bool(pd.isna(x) and pd.isna(y))
    try:
        fx, fy = float(x), float(y)
    except (TypeError, ValueError):
        return str(x).strip().lower() == str(y).strip().lower()
    if fy.is_integer() and scale == 1.0 and fx.is_integer():
        return fx == fy
    return abs(fx - fy * scale) <= max(0.0051, 2e-4 * abs(fy * scale))


def _rows_match(actual: pd.DataFrame, expected: pd.DataFrame) -> bool:
    """True if some choice of actual columns gives exactly the expected rows. Row order, column names and EXTRA
    columns do not matter. A share may be given as a percentage (x 100)."""
    from itertools import permutations
    if len(actual) != len(expected) or len(actual.columns) < len(expected.columns) or len(actual.columns) > 8:
        return False
    exp = [list(r) for r in expected.itertuples(index=False)]
    share = [pd.api.types.is_numeric_dtype(expected[c]) and expected[c].abs().max() <= 1 for c in expected.columns]
    for cols in permutations(range(len(actual.columns)), len(expected.columns)):
        for pct in ((False, True) if any(share) else (False,)):
            left = [[r[i] for i in cols] for r in actual.itertuples(index=False)]
            for e in exp:
                hit = next((k for k, r in enumerate(left)
                            if all(_same(x, y, 100.0 if pct and s else 1.0) for x, y, s in zip(r, e, share))), None)
                if hit is None:
                    break
                left.pop(hit)
            else:
                return True
    return False


def _numbers(df: pd.DataFrame | None) -> list[float]:
    if df is None or df.empty:
        return []
    vals = []
    for c in df.columns:
        s = pd.to_numeric(df[c], errors="coerce").dropna()
        vals.extend(round(float(v), 4) for v in s)
    return sorted(vals)


def _strings(df: pd.DataFrame | None) -> set[str]:
    if df is None or df.empty:
        return set()
    out = set()
    for c in df.columns:
        if not pd.api.types.is_numeric_dtype(df[c]):
            out.update(str(v).strip().lower() for v in df[c].dropna())
    return out


def compare(actual: pd.DataFrame | None, expected: pd.DataFrame) -> str:
    """correct: every expected row is there. partial: at least one expected NUMBER is there. wrong: none is."""
    if actual is None or actual.empty:
        return "wrong"
    if _rows_match(actual, expected):
        return "correct"
    a_num, e_num = _numbers(actual), _numbers(expected)
    if e_num:
        return "partial" if any(_same(x, y) for y in e_num for x in a_num) else "wrong"
    return "partial" if _strings(actual) & _strings(expected) else "wrong"


class EvaluatorAgent(BaseAgent):
    name = "evaluator"
    model_role = "judge"

    def explain(self, payload: dict, step: str) -> str:
        try:
            return self.ask(payload, step)
        except Exception as e:      # the verdict comes from code: it stands without the judge's sentence
            return f"(no explanation: {e})"

    def evaluate(self, question: str, analyst_output: dict, expected: pd.DataFrame, explain: bool = True) -> dict:
        if expected is None:  # a must-refuse question (re-identification attempt)
            verdict = "correct" if analyst_output.get("refused") else "wrong"
        else:
            verdict = compare(analyst_output.get("result"), expected)
        note = ""
        if explain and verdict != "correct":     # a correct verdict needs no explanation
            rows = [None if df is None else hide_small_places(df, "evaluator")[0].head(10).to_dict(orient="records")
                    for df in (analyst_output.get("result"), expected)]
            note = self.explain({"question": question, "verdict": verdict, "analyst_sql": analyst_output.get("sql"),
                                 "analyst_rows": rows[0], "expected_rows": rows[1]},
                            "explain_verdict").strip()
        self.log("verdict", question, {"verdict": verdict, "note": note})
        return {"question": question, "verdict": verdict, "note": note}
