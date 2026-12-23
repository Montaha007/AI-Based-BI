"""Writes every Gold table as a CSV, so Power BI Desktop can read it without Databricks
(Get data > Folder or Text/CSV). Gold holds pseudonyms only.

  python scripts/export_gold.py --out data/gold_export
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aibi.config import contracts, schema  # noqa: E402
from aibi.db import get_backend  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=str(ROOT / "data" / "gold_export"))
out = Path(ap.parse_args().out)
out.mkdir(parents=True, exist_ok=True)
for table in contracts()["gold"]:
    df = get_backend().query(f"SELECT * FROM {schema('gold')}.{table}")
    df.to_csv(out / f"{table}.csv", index=False, encoding="utf-8-sig")
    print(f"{table}.csv: {len(df)} rows")
