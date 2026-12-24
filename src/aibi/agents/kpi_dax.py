"""KPI/DAX agent (BR5). For each KPI of the dictionary it writes a check SQL and a DAX measure. Code runs the
SQL and compares it with the reference value, and checks that the DAX only names columns of the Power BI model.
DAX cannot be executed here, so a right SQL value proves nothing about the DAX next to it: the measures to paste are
always the hand-written ones, and the model's DAX goes to a separate file for review. scripts/dax_tester.py runs the
measures in Power BI Desktop; the hand calculation and the definition stay with a person."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from ..config import OUT, contracts, schema
from ..guards import run_guarded
from .base import BaseAgent, extract_json


JOINS = {"dim_etablissement": "school_pseudo", "dim_task": "task", "dim_competence": "competence_id", "dim_equipe": "id_equipe"}


def describe_gold(table_names: list[str] | None = None, agent: str = "kpi_dax") -> dict:
    """What each Gold table holds, for the prompts: grain, columns, and the values of the short text columns."""
    out = {}
    for t in table_names or list(contracts()["gold"]):
        df = run_guarded(agent, f"SELECT * FROM {schema('gold')}.{t}")
        spec = contracts()["gold"].get(t, {})
        cols = {}
        for c in df.columns:
            s = df[c].dropna()
            cols[c] = "number" if pd.api.types.is_numeric_dtype(df[c]) else "text"
            if pd.api.types.is_bool_dtype(df[c]):
                cols[c] = "boolean"
            elif cols[c] == "text" and not c.startswith(("id_", "school")) and 0 < s.nunique() <= 6:
                cols[c] = "text, values: " + " | ".join(sorted(map(str, s.unique())))
            elif c == "annee":
                cols[c] = "number, values: " + " | ".join(str(int(v)) for v in sorted(s.unique()))
        out[f"gold.{t}"] = {"one_row_per": spec.get("grain", "?"), "columns": cols}
        joins = [f"gold.{d} ON {k}" for d, k in JOINS.items() if t.startswith("fact") and k in df.columns]
        if joins:
            out[f"gold.{t}"]["can_join"] = joins
    return out


def check_dax(dax: str, measures: set[str]) -> None:
    """Static check: balanced brackets, and every Table[Column] / [Measure] exists in the Power BI model."""
    if not dax or not dax.strip():
        raise ValueError("The DAX is empty")
    if re.search(r"\bselect\b.+\bfrom\b", dax, re.I | re.S):
        raise ValueError("The 'dax' field contains SQL. Write a DAX expression")
    for a, b in ("()", "[]", "{}"):
        if dax.count(a) != dax.count(b):
            raise ValueError(f"The DAX has unbalanced {a}{b}")
    bad = re.search(r"\b(DISTINCT|VALUES|SUM|MAX|MIN|AVERAGE|COUNT|DISTINCTCOUNT)\s+'?\w+'?\[", dax, re.I)
    if bad:
        raise ValueError(f"{bad.group(1)} is a function in DAX: write {bad.group(1)} ( Table[Column] )")
    model = {t.lower(): {c.lower() for c in cols} for t, cols in contracts()["powerbi_model"].items()}
    for table, col in re.findall(r"'?([A-Za-z_]\w*)'?\[([^\]]+)\]", dax):
        if table.lower() not in model:
            raise ValueError(f"The DAX uses table {table}, which is not in the Power BI model {list(contracts()['powerbi_model'])}")
        if col.lower() not in model[table.lower()]:
            raise ValueError(f"The DAX uses {table}[{col}], which does not exist. Columns: {contracts()['powerbi_model'].get(table)}")
    for m in re.findall(r"(?<![\w'])\[([^\]]+)\]", dax):
        if m not in measures and not m.startswith("@"):       # "@x" = a column added inside the measure
            raise ValueError(f"The DAX uses the measure [{m}], which does not exist")


class KpiDaxAgent(BaseAgent):
    name = "kpi_dax"
    model_role = "coder"

    def propose_one(self, spec: dict, known: set[str]) -> dict:
        ref_value = float(run_guarded("kpi_dax", spec["reference_sql"]).iloc[0, 0])
        payload = {"kpi": {k: spec[k] for k in ("name", "definition", "grain")},
                   "gold_tables": describe_gold(spec["tables"]), "power_bi_tables": contracts()["powerbi_model"],
                   "existing_measures": sorted(known)}

        def check(reply: str) -> dict:
            d = extract_json(reply)
            res = run_guarded("kpi_dax", d["check_sql"], select_only=True)
            if res.shape != (1, 1):
                raise ValueError(f"check_sql must return one row and one column, it returns {res.shape[0]} x {res.shape[1]}")
            if res.iloc[0, 0] is None or not np.isclose(float(res.iloc[0, 0]), ref_value, rtol=1e-4, atol=1e-6):
                raise ValueError(f"check_sql does not compute this definition: {spec['definition']}")
            check_dax(d["dax"], known)
            return d

        d, origin, n = self.ask_checked(payload, f"propose_kpi:{spec['name']}", check,
                                        lambda: {"dax": spec["reference_dax"], "check_sql": spec["reference_sql"]})
        return {"name": spec["name"], "profile": spec["profile"], "definition": spec["definition"], "grain": spec["grain"],
                "dax": d["dax"].strip(), "check_sql": " ".join(d["check_sql"].split()), "origin": origin, "attempts": n}

    def propose(self) -> list[dict]:
        kpis = []
        for spec in contracts()["kpis"]:
            kpis.append(self.propose_one(spec, {k["name"] for k in kpis}))
        return kpis

    def check(self, kpis: list[dict]) -> pd.DataFrame:
        """Runs each KPI's check_sql. Compare the value with DAX Studio and with a hand calculation."""
        rows = []
        for k in kpis:
            v = run_guarded("kpi_dax", k["check_sql"], select_only=True).iloc[0, 0]
            rows.append({"kpi": k["name"], "sql_value": round(float(v), 4), "written_by": k["origin"], "attempts": k["attempts"],
                         "dax_value": "", "hand_value": "", "status": "to check in DAX Studio and by hand"})
        return pd.DataFrame(rows)

    @staticmethod
    def write_outputs(kpis: list[dict]) -> None:
        folder = OUT / "powerbi" / "dax"
        folder.mkdir(parents=True, exist_ok=True)
        (OUT / "docs").mkdir(parents=True, exist_ok=True)
        ref = {s["name"]: s["reference_dax"].strip() for s in contracts()["kpis"]}
        dax = "\n\n".join(f"// {k['name']} ({k['profile']}), hand-written, to check with scripts/dax_tester.py\n// {k['definition']}\n{k['name']} =\n{ref[k['name']]}"
                          for k in kpis)
        (folder / "measures_to_paste.dax").write_text(dax + "\n", encoding="utf-8")
        review = "// DAX written by the model. Do NOT paste: DAX cannot be run here, review it against measures_to_paste.dax\n\n"
        review += "\n\n".join(f"// {k['name']}\n// {k['definition']}\n{k['name']} =\n{k['dax']}" for k in kpis if k["origin"] == "model")
        (folder / "model_dax_to_review.dax").write_text(review + "\n", encoding="utf-8")
        md = ["# KPI dictionary (generated by the KPI/DAX agent, last run)", "",
              "| KPI | Profile | Definition | Grain | DAX | Check SQL | SQL written by |", "|---|---|---|---|---|---|---|"]
        for k in kpis:
            dax1 = " ".join(ref[k["name"]].split()).replace("|", "\\|")
            md.append(f"| {k['name']} | {k['profile']} | {k['definition']} | {k['grain']} | `{dax1}` | `{k['check_sql']}` | {k['origin']} |")
        (OUT / "docs" / "kpi_dictionary_generated.md").write_text("\n".join(md) + "\n", encoding="utf-8")
