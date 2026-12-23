"""Gold modeling agent (BR4). Writes the SELECT of each table of the star schema, one table at a time
(a small local model cannot write eleven at once). Code compares each SELECT with the BI 2026 reference.
Writing to Gold needs a human approval (ET5): propose() never writes."""
from __future__ import annotations

from ..config import contracts, schema
from ..contracts import check_select
from ..guards import run_guarded
from .base import BaseAgent, extract_json


def silver_columns(tables: list[str]) -> dict:
    out = {}
    for t in tables:
        df = run_guarded("gold_modeling", f"SELECT * FROM silver.{t}", limit=1)
        out[f"silver.{t}"] = [c for c in df.columns if not c.startswith("_")]
    return out


class GoldModelingAgent(BaseAgent):
    name = "gold_modeling"
    model_role = "coder"

    def propose_table(self, table: str, spec: dict) -> dict:
        payload = {"table": f"gold.{table}", "kind": spec["kind"], "grain": spec["grain"], "unique_key": spec["key"],
                   "required_columns": spec["columns"], "silver_tables": silver_columns(spec["from"]),
                   "business_rules": spec["hint"]}

        def check(reply: str) -> dict:
            d = extract_json(reply)
            d["select"] = d["select"].strip().rstrip(";")
            check_select("gold_modeling", d["select"], spec)
            return d

        d, origin, n = self.ask_checked(payload, f"propose_table:{table}", check,
                                        lambda: {"select": spec["reference_select"].strip()})
        return {"name": table, "kind": spec["kind"], "grain": spec["grain"], "columns": spec["columns"],
                "explanation": d.get("explanation", ""), "select": d["select"], "origin": origin, "attempts": n}

    def propose(self) -> dict:
        tables = [self.propose_table(t, spec) for t, spec in contracts()["gold"].items()]
        return {"tables": tables,
                "sql": [f"CREATE OR REPLACE TABLE {schema('gold')}.{t['name']} AS {t['select']}" for t in tables]}

    def apply(self, design: dict) -> dict:
        """Call ONLY after a human approved the design."""
        rows = {}
        for t, stmt in zip(design["tables"], design["sql"]):
            run_guarded("gold_modeling", stmt)
            rows[t["name"]] = int(run_guarded("gold_modeling", f"SELECT COUNT(*) AS n FROM {schema('gold')}.{t['name']}").iloc[0, 0])
        self.log("apply_gold", [t["name"] for t in design["tables"]], rows)
        return {"rows": rows, "written_by_model": sum(t["origin"] == "model" for t in design["tables"]),
                "from_reference": sum(t["origin"] == "fallback" for t in design["tables"])}
