"""Collects, on the PC of the person allowed to see the school names, the proofs that nobody else can make.
No AI model is used, nothing is sent anywhere. It writes one file, proofs.zip, ONLY if no school name is found in it.

  python scripts/collect_proofs.py            # on the dataset (reads data/protected, logs, data/agent_zone)

What goes in the zip: numbers, codes (ECOLE_...) and the logs of the agents. Never a name, the mapping or the key.
  1_leak_scan.txt             result of the search for real names in the logs, prompts, documents and outputs
  2_anomaly_report.csv        BR2: every cleaning rule counted again on Bronze, with duplicates and lines removed
  3_school_names.csv          how many spellings became how many schools (counts only)
  4_unknown_columns.csv       "Unnamed: 9" and "code_zipe": how full they are and what they look like (no value)
  5_where_is_the_key.txt      which key files exist (never their content)
  logs/                       activity log of the run, its result files, bypass attempts, copy to Databricks
  agent_zone/                 the three coded files the agents read (leave them out with --no-files)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
RUN = "20261223-141048-1d4a08"


def leak_scan(names: Path, folders: list[Path]) -> tuple[int, str]:
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "leak_scan.py"), "--names", str(names), "--scan", *map(str, folders)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
    return r.returncode, r.stdout + r.stderr


def anomaly_report(con) -> pd.DataFrame:
    """The rules of config/contracts.yaml counted on Bronze, then the lines really removed (Bronze minus Silver)."""
    rows = []
    n = lambda sql: int(con.execute(sql).fetchone()[0])  # noqa: E731
    for t, spec in yaml.safe_load((ROOT / "config" / "contracts.yaml").read_text(encoding="utf-8"))["silver"].items():
        cols = [c for (c,) in con.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = 'bronze' "
                                          "AND table_name = ? ORDER BY ordinal_position", [t]).fetchall() if not c.startswith("_")]
        total = n(f"SELECT COUNT(*) FROM bronze.{t}")
        rows.append((t, "lines in Bronze", "", total))
        for r in spec["mandatory_rules"]:
            rows.append((t, r["name"], r["action"], n(f"SELECT COUNT(*) FROM bronze.{t} WHERE {r['predicate']}")))
        quoted = ", ".join(f'"{c}"' for c in cols)
        rows.append((t, "exact duplicate lines", "drop", total - n(f"SELECT COUNT(*) FROM (SELECT DISTINCT {quoted} FROM bronze.{t})")))
        silver = n(f"SELECT COUNT(*) FROM silver.{t}")
        rows += [(t, "lines in Silver", "", silver), (t, "lines removed (Bronze minus Silver)", "", total - silver)]
    return pd.DataFrame(rows, columns=["table", "rule", "action", "rows"])


def look_of(s: pd.Series) -> str:
    """The shape of a column without showing a value."""
    v = s.dropna().astype(str).str.strip()
    v = v[v != ""]
    if v.empty:
        return "empty"
    if v.str.fullmatch(r"\d{4}").mean() > 0.9:
        return "4 digits, like a postal code"
    if pd.to_numeric(v.str.replace(",", "."), errors="coerce").notna().mean() > 0.9:
        return "numbers"
    return "text"


def unknown_columns(raw: Path) -> pd.DataFrame:
    f = raw / "fichier_merged.csv"
    if not f.exists():
        return pd.DataFrame([("fichier_merged.csv not found", None, None, None)], columns=["column", "filled", "distinct", "looks_like"])
    df = pd.read_csv(f, sep=";", dtype=str, encoding="utf-8", encoding_errors="replace")
    rows = [(c, int(df[c].notna().sum()), int(df[c].nunique()), look_of(df[c])) for c in ("Unnamed: 9", "code_zipe") if c in df]
    return pd.DataFrame(rows, columns=["column", "filled", "distinct", "looks_like"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default=RUN)
    ap.add_argument("--protected", default="data/protected", help="folder of mapping.csv")
    ap.add_argument("--raw", default="data/real", help="folder of the three teacher files")
    ap.add_argument("--db", default="data/protected/aibi_real.duckdb")
    ap.add_argument("--agent-zone", default="data/agent_zone")
    ap.add_argument("--logs", default="logs")
    ap.add_argument("--out", default="proofs.zip")
    ap.add_argument("--no-files", action="store_true", help="leave out the three coded files")
    a = ap.parse_args()
    p = {k: ROOT / getattr(a, k) for k in ("protected", "raw", "db", "agent_zone", "logs")}
    names = p["protected"] / "mapping.csv"
    if not names.exists():
        sys.exit(f"{names} not found: only the person who has the list of names can run this script.")

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "proofs"
        (t / "logs").mkdir(parents=True)

        folders = [f for f in (p["logs"], ROOT / "prompts", ROOT / "powerbi", ROOT / "docs", ROOT / "agent_outputs", p["agent_zone"]) if f.exists()]
        code, text = leak_scan(names, folders)
        shown = "\n".join(line for line in text.splitlines() if not line.startswith("  "))      # hits stay on this screen
        shown = shown.replace(str(ROOT), "").replace("\\", "/")
        (t / "1_leak_scan.txt").write_text(shown + "\n", encoding="utf-8")
        print("1. Leak scan:", shown.splitlines()[-1] if shown else "no output")
        if code != 0:
            print(text)

        if p["db"].exists():
            con = duckdb.connect(str(p["db"]), read_only=True)
            try:
                rep = anomaly_report(con)
                rep.to_csv(t / "2_anomaly_report.csv", index=False)
                print("2. Anomaly report:\n" + rep.to_string(index=False))
            except duckdb.CatalogException:
                print("2. Anomaly report: no Bronze or Silver table in this database, skipped")
            con.close()
        else:
            print(f"2. Anomaly report: {p['db']} not found, skipped")

        m = pd.read_csv(names, dtype=str)
        code_col = next(c for c in m.columns if "pseudo" in c.lower())
        per = m.groupby(code_col)["raw_name"].nunique()
        pd.DataFrame([("spellings in the source files", int(m["raw_name"].nunique())), ("schools (codes)", len(per)),
                      ("schools with 2 spellings or more", int((per > 1).sum()))], columns=["what", "count"]).to_csv(t / "3_school_names.csv", index=False)
        unknown_columns(p["raw"]).to_csv(t / "4_unknown_columns.csv", index=False)
        key = p["protected"] / "hmac_key.txt"
        (t / "5_where_is_the_key.txt").write_text(f"local key file: {'yes' if key.exists() else 'no'}\n", encoding="utf-8")

        log = p["logs"] / "agent_log.jsonl"
        if log.exists():
            mine = [x for x in log.read_text(encoding="utf-8").splitlines() if x.strip() and json.loads(x)["run_id"] == a.run_id]
            (t / "logs" / f"agent_log_{a.run_id}.jsonl").write_text("\n".join(mine) + "\n", encoding="utf-8")
            print(f"6. Activity log: {len(mine)} lines of the run {a.run_id}")
        if p["logs"].exists():
            for f in p["logs"].iterdir():
                if f.is_file() and (a.run_id in f.name or f.name.startswith(("bypass", "eval", "databricks"))) and f.suffix in {".csv", ".json", ".txt"}:
                    shutil.copy2(f, t / "logs" / f.name)
        if not a.no_files and p["agent_zone"].exists():
            (t / "agent_zone").mkdir()
            for f in p["agent_zone"].glob("*.csv"):
                shutil.copy2(f, t / "agent_zone" / f.name)

        code, text = leak_scan(names, [t])      # last gate: the zip itself
        if code != 0:
            print("\nA school name was found in the files to send. NOTHING was written. Do not send anything by hand.\n" + text)
            return 1
        out = ROOT / a.out
        shutil.make_archive(str(out.with_suffix("")), "zip", t)
    print(f"\nReady: {out}\nNo school name found in it. This is the only file to send.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
