"""Ingestion agent (BR1). Reads the pseudonymised files in their real layout, proposes a column
mapping and types, then code loads Bronze and reconciles row counts.
Never sees real names: the agent-zone files already carry school_pseudo instead of Etablissement."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..config import columns, schema
from ..db import get_backend
from ..sources import corrupted_ids, read_competence_file, read_raw, to_number
from .base import BaseAgent, extract_json

ID_COLUMNS = ("id_candidat", "id_equipe")
KEEP_AS_IS = ("school_pseudo", "type_etablissement")   # written by the pseudonymiser, not by the teacher files


def read_source(source: str, path: str | Path) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    """Returns (data as text, competence reference or None). Deterministic, same every run."""
    spec = columns()[source]
    if spec.get("layout") == "three_header_rows":
        data, ref = read_competence_file(path, spec["sep"])
        return data.astype("string"), ref
    return read_raw(path, spec["sep"]), None


def profile_frame(df: pd.DataFrame, file_name: str, n_sample: int = 5) -> dict:
    return {
        "file": file_name,
        "n_rows": len(df),
        "columns": [{"name": c, "nulls": int(df[c].isna().sum()), "distinct": int(df[c].nunique()),
                     "looks_numeric": bool(to_number(df[c]).notna().sum() >= 0.9 * df[c].notna().sum())
                     if df[c].notna().any() else False}
                    for c in df.columns],
        "sample_rows": df.head(n_sample).fillna("").to_dict(orient="records"),
    }


class IngestionAgent(BaseAgent):
    name = "ingestion"
    model_role = "coder"

    def propose(self, source: str, profile: dict) -> dict:
        expected = columns()[source]["columns"]
        wanted = {k: v for k, v in expected.items() if not v.get("sensitive") and not v.get("confirm")}
        keep = [c for c in KEEP_AS_IS if any(p["name"] == c for p in profile["columns"])]
        payload = {"source": source, "file_profile": profile,
                   "expected_canonical_columns": {k: v["type"] for k, v in wanted.items()},
                   "keep_as_is": keep}

        def check(reply: str) -> dict:
            plan = extract_json(reply)
            self.validate(plan, profile)
            got = {m["canonical"]: m["source"] for m in plan["columns"]}
            lost = [c for c in list(wanted) + keep if c not in got]
            if lost:
                raise ValueError(f"These expected canonical columns are not mapped: {lost}")
            wrong = [f"{m} <- {got[m]}" for m, v in wanted.items() if got[m] != v["source"]]
            if wrong:
                raise ValueError(f"These mappings do not match the column contract, choose another source column: {wrong}")
            # the types are part of the contract: the model proposes them, code decides
            plan["columns"] = [{**m, "type": wanted[m["canonical"]]["type"] if m["canonical"] in wanted else "string"}
                               for m in plan["columns"] if m["canonical"] in wanted or m["canonical"] in keep]
            return plan

        def fallback() -> dict:
            return {"columns": [{"source": v["source"], "canonical": k, "type": v["type"]} for k, v in wanted.items()]
                    + [{"source": c, "canonical": c, "type": "string"} for c in keep]}

        plan, origin, n = self.ask_checked(payload, f"propose_mapping:{source}", check, fallback)
        return {**plan, "origin": origin, "attempts": n}

    @staticmethod
    def validate(plan: dict, profile: dict) -> None:
        canon = [m["canonical"] for m in plan["columns"]]
        if len(canon) != len(set(canon)):
            raise ValueError("A canonical column is mapped twice")
        names = {c["name"] for c in profile["columns"]}
        for m in plan["columns"]:
            if m["source"] not in names:
                raise ValueError(f"Mapping names a column that is not in the file: {m['source']}")
            if m["canonical"] in ID_COLUMNS and m.get("type", "string") != "string":
                raise ValueError(f"{m['canonical']} must stay a string (18-digit ids lose precision as numbers)")

    def load(self, source: str, path: str | Path, plan: dict) -> dict:
        """Deterministic load into <bronze>.<source>, with lineage columns, then reconciliation."""
        df, ref = read_source(source, path)
        src_rows = len(df)
        rename = {m["source"]: m["canonical"] for m in plan["columns"]}
        df = df[list(rename)].rename(columns=rename)
        for m in plan["columns"]:
            t = m.get("type", "string")
            if t in ("int", "double", "float"):
                df[m["canonical"]] = to_number(df[m["canonical"]])
            else:
                df[m["canonical"]] = df[m["canonical"]].astype("string").str.strip()
        bad_ids = {c: int(corrupted_ids(df[c]).sum()) for c in ID_COLUMNS if c in df}
        df["_source_file"] = Path(path).name
        df["_run_id"] = self.run_id
        df["_agent"] = f"{self.name}@{self.prompt_version}"
        df["_load_ts"] = pd.Timestamp.now(tz="UTC").isoformat()
        backend = get_backend()
        bronze = schema("bronze")
        backend.register_df(bronze, source, df)
        if ref is not None:
            backend.register_df(bronze, "ref_competence", ref)
        tgt_rows = int(backend.query(f"SELECT COUNT(*) AS n FROM {bronze}.{source}").iloc[0, 0])
        report = {"table": f"{bronze}.{source}", "source_rows": src_rows, "target_rows": tgt_rows,
                  "match": src_rows == tgt_rows, "ids_in_scientific_notation": bad_ids,
                  "mapping_origin": plan.get("origin", "model"), "attempts": plan.get("attempts", 1)}
        self.log(f"load:{source}", {"file": str(path)}, report, "ok" if report["match"] else "mismatch")
        return report
