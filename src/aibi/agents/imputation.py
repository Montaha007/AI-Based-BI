"""Imputation agent (BR8). The model plans and explains; scikit-learn computes every value.
Only couverture and qualification may be imputed: code refuses any other target.
Writing imputed values to Silver is a mass change: it needs a human approval (ET5)."""
from __future__ import annotations

import pandas as pd

from ..config import schema
from ..guards import run_guarded
from ..imputation_lab.methods import METHODS
from ..imputation_lab.run_experiments import choose_per_column, run
from .base import BaseAgent, extract_json


ALLOWED_TARGETS = {"couverture", "qualification"}
ALLOWED_FEATURES = {"gouvernorat", "region", "type_etablissement", "annee", "pays", "couverture", "qualification"}
DEFAULT_PLAN = {"targets": ["couverture", "qualification"], "features": ["gouvernorat", "region", "type_etablissement"],
                "excluded": [{"column": "connexion", "reason": "about 70% missing: imputing would invent most of it"}],
                "rationale": "human-written default plan"}


def check_plan(plan: dict, columns: list[str]) -> dict:
    targets, features = plan["targets"], plan.get("features", [])
    if not targets or not set(targets) <= ALLOWED_TARGETS:
        raise ValueError(f"targets must be chosen in {sorted(ALLOWED_TARGETS)}, you gave {targets}")
    if set(targets) != ALLOWED_TARGETS:
        raise ValueError(f"Both {sorted(ALLOWED_TARGETS)} have missing values and must be in targets")
    bad = [f for f in features if f not in ALLOWED_FEATURES or f not in columns]
    if bad or not features:
        raise ValueError(f"features must be chosen in {sorted(ALLOWED_FEATURES & set(columns))}, these are not allowed: {bad}")
    return plan


class ImputationAgent(BaseAgent):
    name = "imputation"
    model_role = "reasoner"

    def plan(self, table: str) -> dict:
        df = run_guarded("imputation", f"SELECT * FROM {schema('silver')}.{table}")
        missing = {c: int(df[c].isna().sum()) for c in df.columns if not c.startswith("_") and df[c].isna().any()}
        payload = {"table": table, "rows": len(df), "missing_by_column": missing,
                   "dtypes": {c: str(t) for c, t in df.dtypes.items() if not c.startswith('_')}}
        plan, origin, n = self.ask_checked(payload, f"plan:{table}", lambda r: check_plan(extract_json(r), list(df.columns)),
                                           lambda: dict(DEFAULT_PLAN))
        return {**plan, "origin": origin, "attempts": n}

    def experiment(self, table: str, plan: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
        df = run_guarded("imputation", f"SELECT * FROM {schema('silver')}.{table}")
        cols = list(dict.fromkeys(plan["targets"] + plan.get("features", [])))
        # connexion is not used to impute, only to measure the business impact with the full BI 2026 rule
        extra = [c for c in ("connexion",) if c in df.columns and c not in cols]
        res = run(df[cols + extra], plan["targets"], feature_cols=cols)
        picks = choose_per_column(res)
        self.log(f"experiment:{table}", plan, picks.to_dict(orient="records"))
        return res, picks

    def explain(self, results: pd.DataFrame, picks: pd.DataFrame) -> str:
        payload = {"results_summary": results.groupby(["column", "method"]).mean(numeric_only=True).round(4).reset_index().to_dict(orient="records"),
                   "chosen": picks.to_dict(orient="records")}
        return self.ask(payload, "explain")

    def apply(self, table: str, picks: pd.DataFrame, features: list[str]) -> dict:
        """Call ONLY after a human approved. Rewrites Silver with flags set on imputed cells' rows."""
        df = run_guarded("imputation", f"SELECT * FROM {schema('silver')}.{table}")
        out = df.copy()
        methods_used = pd.Series([None] * len(df), dtype="object")
        for _, p in picks.iterrows():
            col, method = p["column"], p["chosen_method"]
            miss = df[col].isna()
            if not miss.any():
                continue
            cols = list(dict.fromkeys([col] + features))
            imputed = METHODS[method](df[cols], [col], feature_cols=cols)
            out.loc[miss, col] = imputed.loc[miss, col]
            methods_used[miss] = methods_used[miss].fillna("").map(lambda s: (s + "," if s else "") + f"{col}:{method}")
        out["est_impute"] = methods_used.notna().to_numpy() | out["est_impute"].astype(bool).to_numpy()
        out["methode_imputation"] = methods_used.to_numpy()
        if "etat_connectivite" in out:   # the BI 2026 rule is re-applied by code on the completed values
            from ..rules.connectivity import connectivity_state, information_insuffisante
            cx = out["connexion"] if "connexion" in out else [None] * len(out)
            out["etat_connectivite"] = [connectivity_state(a, b) for a, b in zip(cx, out["couverture"])]
            out["information_insuffisante"] = [information_insuffisante(a, b) for a, b in zip(cx, out["couverture"])]
        from ..db import get_backend
        get_backend().register_df(schema("silver"), table, out)
        summary = {"rows": len(out), "rows_imputed": int(out["est_impute"].sum()),
                   "imputed_share": round(float(out["est_impute"].mean()), 4)}
        if "etat_connectivite" in out:      # BR8: what a decision-maker sees change
            summary["share_bonne_before"] = round(float((df["etat_connectivite"] == "bonne").mean()), 4)
            summary["share_bonne_after"] = round(float((out["etat_connectivite"] == "bonne").mean()), 4)
        self.log(f"apply:{table}", picks.to_dict(orient="records"), summary)
        return summary
