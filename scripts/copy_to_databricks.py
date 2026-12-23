"""Copies the finished local tables (Bronze, Silver, Gold) to Databricks as Delta tables, in NEW schemas
(bronze_ai, silver_ai, gold_ai) so the BI 2026 tables are not touched. A person runs it.

  python scripts/copy_to_databricks.py --dry-run     # nothing is sent: lists the tables and scans them for names
  python scripts/copy_to_databricks.py               # stops if a table already exists there
  python scripts/copy_to_databricks.py --replace     # replaces the tables of an earlier copy

Before any upload, every table is scanned for real school names. One hit = nothing is sent.
Needs in .env: DATABRICKS_HOST, DATABRICKS_TOKEN, DATABRICKS_HTTP_PATH. Last real copy: 23 Dec 2026, 19 tables, all row counts equal (logs/databricks_copy.txt).
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aibi.config import env  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--replace", action="store_true")
ap.add_argument("--suffix", default="_ai", help="added to bronze / silver / gold")
ap.add_argument("--names", default="data/protected/mapping.csv")
a = ap.parse_args()

con = duckdb.connect(str(ROOT / env("AIBI_DUCKDB_PATH", "data/fake/aibi.duckdb")), read_only=True)
tables = con.execute("SELECT schema_name, table_name FROM duckdb_tables() WHERE schema_name IN ('bronze', 'silver', 'gold') "
                     "ORDER BY schema_name, table_name").fetchall()
frames = {(s, t): con.execute(f'SELECT * FROM {s}."{t}"').df() for s, t in tables}
con.close()
if not any(s == "gold" for s, _ in frames):
    sys.exit("No Gold table found: run the agents first.")
for (s, t), df in frames.items():
    print(f"{s}.{t}: {len(df)} rows")

with tempfile.TemporaryDirectory() as tmp:
    for (s, t), df in frames.items():
        df.to_csv(Path(tmp) / f"{s}_{t}.csv", index=False, encoding="utf-8")
    scan = subprocess.run([sys.executable, str(ROOT / "scripts" / "leak_scan.py"), "--names", str(ROOT / a.names), "--scan", tmp],
                          capture_output=True, text=True, encoding="utf-8")
if scan.returncode != 0:
    sys.exit("The scan for real names failed or found something. Nothing was sent.\n" + scan.stdout[-600:] + scan.stderr[-600:])
print("Scan: no real name found.")
if a.dry_run:
    sys.exit("Dry run: nothing was sent.")

missing = [k for k in ("DATABRICKS_HOST", "DATABRICKS_TOKEN", "DATABRICKS_HTTP_PATH") if not env(k) or "<" in env(k)]
if missing:
    sys.exit(f"Fill these lines in .env first: {', '.join(missing)}")
os.environ["DATABRICKS_VOLUME"] = f"bronze{a.suffix}/landing"
from aibi.db import DatabricksBackend  # noqa: E402

catalog = env("DATABRICKS_CATALOG", "workspace")
db = DatabricksBackend()
for s in ("bronze", "silver", "gold"):
    db.execute(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{s}{a.suffix}")
db.execute(f"CREATE VOLUME IF NOT EXISTS {catalog}.bronze{a.suffix}.landing")
if not a.replace:
    for s in ("bronze", "silver", "gold"):
        there = db.query(f"SHOW TABLES IN {catalog}.{s}{a.suffix}")
        if len(there):
            sys.exit(f"{catalog}.{s}{a.suffix} already holds {len(there)} table(s). Nothing was sent. Use --replace to overwrite them.")
bad = 0
for (s, t), df in frames.items():
    db.register_df(f"{catalog}.{s}{a.suffix}", t, df)
    n = int(db.query(f"SELECT COUNT(*) AS n FROM {catalog}.{s}{a.suffix}.{t}").iloc[0, 0])
    bad += n != len(df)
    print(f"{s}{a.suffix}.{t}: {n} rows in Databricks, {len(df)} on this PC {'OK' if n == len(df) else 'DIFFERENT'}")
sys.exit(f"{bad} table(s) differ" if bad else 0)
