"""Quality agent (BR2, BR3). Proposes cleaning rules as SQL predicates and a Silver SELECT;
code counts the anomalies, adds the BI 2026 connectivity rule (never written by the model) and lineage."""
from __future__ import annotations

import pandas as pd

from ..config import contracts, schema
from ..contracts import check_select
from ..guards import run_guarded
from ..rules.connectivity import connectivity_sql, information_insuffisante_sql
from .base import BaseAgent, extract_json


def profile_table(table: str) -> dict:
    df = run_guarded("quality", f"SELECT * FROM {schema('bronze')}.{table}")
    prof = []
    for c in df.columns:
        if c.startswith("_"):
            continue
        s = df[c]
        item = {"name": c, "dtype": str(s.dtype), "nulls": int(s.isna().sum()), "distinct": int(s.nunique())}
        if pd.api.types.is_numeric_dtype(s):
            item.update(min=float(s.min()) if s.notna().any() else None, max=float(s.max()) if s.notna().any() else None)
        else:
            item["top_values"] = {str(k): int(v) for k, v in s.value_counts().head(8).items()}
        prof.append(item)
    data = df.drop(columns=[c for c in df.columns if c.startswith("_")])
    return {"table": table, "rows": len(df), "duplicate_rows": int(data.duplicated().sum()), "columns": prof}


def rules_for(table: str, text: str) -> str:
    """Only the section of this table: with all the rules, a small model writes conditions on another table's columns."""
    title = {"performance": "## Performance file", "competence": "## Competence file", "couverture": "## Connectivity file"}[table]
    parts = [p for p in text.split("\n## ") if ("## " + p).startswith(title)]
    return "## " + parts[0].strip() if parts else text


class QualityAgent(BaseAgent):
    name = "quality"
    model_role = "coder"

    def propose(self, table: str, profile: dict, rules_text: str) -> dict:
        spec = contracts()["silver"][table]
        payload = {"bronze_table": f"bronze.{table}", "silver_table": f"silver.{table}", "grain": spec["grain"],
                   "required_silver_columns": spec["columns"], "table_rules": spec["hint"], "profile": profile,
                   "bi2026_quality_rules": rules_for(table, rules_text)}

        def check(reply: str) -> dict:
            plan = extract_json(reply)
            if not plan.get("rules"):
                raise ValueError("The list 'rules' is empty")
            good, bad = [], []
            for r in plan["rules"]:     # a rule that does not run is left out and logged; BI 2026 rules are counted by code
                try:
                    run_guarded("quality", f"SELECT COUNT(*) AS n FROM bronze.{table} WHERE {r['predicate']}", select_only=True)
                    good.append({"name": str(r["name"]), "predicate": r["predicate"], "action": str(r["action"])})
                except Exception as e:
                    bad.append({"rule": r, "error": str(e)[:200]})
            plan["rules"] = good
            if bad:
                self.log(f"rules_left_out:{table}", bad, f"{len(good)} rules kept", "rejected")
            check_select("quality", plan["silver_select"], spec)
            return plan

        plan, origin, n = self.ask_checked(
            payload, f"propose_cleaning:{table}", check,
            lambda: {"rules": [], "silver_select": spec["reference_select"], "notes": "human-written reference"})
        return {**plan, "origin": origin, "attempts": n}

    def anomaly_report(self, table: str, plan: dict) -> pd.DataFrame:
        rows = []
        # the model's rules, then the BI 2026 rules that are always counted, so the report is never incomplete
        rules = [{**r, "origin": "model"} for r in plan.get("rules", [])]
        rules += [{**r, "origin": "code"} for r in contracts()["silver"][table]["mandatory_rules"]]
        for rule in rules:
            sql = f"SELECT COUNT(*) AS n FROM {schema('bronze')}.{table} WHERE {rule['predicate']}"
            n = int(run_guarded("quality", sql).iloc[0, 0])
            rows.append({"table": table, "rule": rule["name"], "predicate": rule["predicate"],
                         "action": rule["action"], "origin": rule["origin"], "rows_affected": n})
        cols = run_guarded("quality", f"SELECT * FROM {schema('bronze')}.{table} LIMIT 0").columns
        data = ", ".join(c for c in cols if not c.startswith("_"))
        n = int(run_guarded("quality", f"SELECT (SELECT COUNT(*) FROM {schema('bronze')}.{table}) - COUNT(*) AS n "
                                       f"FROM (SELECT DISTINCT {data} FROM {schema('bronze')}.{table}) d").iloc[0, 0])
        rows.append({"table": table, "rule": "exact duplicate rows", "predicate": "SELECT DISTINCT", "action": "drop",
                     "origin": "code", "rows_affected": n})
        report = pd.DataFrame(rows, columns=["table", "rule", "predicate", "action", "origin", "rows_affected"])
        self.log(f"anomaly_report:{table}", plan.get("rules"), report.to_dict(orient="records"))
        return report

    def build_silver(self, table: str, plan: dict, with_connectivity: bool = False) -> int:
        """Wraps the model's SELECT, adds lineage + imputation flags (+ the connectivity rule), writes Silver."""
        select_sql = plan["silver_select"].strip().rstrip(";")
        extra = [f"'{self.run_id}' AS _run_id", f"'{self.name}@{self.prompt_version}' AS _agent",
                 "FALSE AS est_impute", "CAST(NULL AS STRING) AS methode_imputation"]
        if with_connectivity:   # BI 2026 rule, deterministic: bonne if connected OR 4G
            extra += [f"{connectivity_sql()} AS etat_connectivite",
                      f"{information_insuffisante_sql()} AS information_insuffisante"]
        sql = (f"CREATE OR REPLACE TABLE {schema('silver')}.{table} AS "
               f"SELECT q.*, {', '.join(extra)} FROM ({select_sql}) q")
        run_guarded("quality", sql)
        n = int(run_guarded("quality", f"SELECT COUNT(*) AS n FROM {schema('silver')}.{table}").iloc[0, 0])
        self.log(f"build_silver:{table}", select_sql, {"rows": n})
        return n
