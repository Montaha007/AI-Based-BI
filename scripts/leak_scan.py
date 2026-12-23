"""ET1 leak test. Searches every log, prompt and output for any REAL school name.
Run it yourself as an authorised person (it reads the real-name list). Zero hits allowed.

  python scripts/leak_scan.py --names data/fake/protected/mapping.csv --name-col raw_name \
      --scan logs prompts powerbi docs data/fake/agent_zone
Exit code 1 if anything leaks.
"""
import argparse
import csv
import io
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from aibi.pseudonymiser.normalise import canonical, match_key  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--names", required=True, help="CSV with the real names (protected zone)")
ap.add_argument("--name-col", default="raw_name")
ap.add_argument("--scan", nargs="+", required=True)
ap.add_argument("--min-len", type=int, default=6, help="ignore very short keys to avoid false hits")
a = ap.parse_args()

table = pd.read_csv(a.names, dtype=str)
names = table[a.name_col].dropna().unique()
# "lycee <town>" has the town as its short form: the town alone is in the region column and names no school
places = {w for b in table.get("block", pd.Series(dtype=str)).dropna() for w in b.split()}
needles = set()
for n in names:
    for v in (canonical(n), match_key(n)):
        if v and len(v) >= a.min_len and (v == canonical(n) or not set(v.split()) <= places):
            needles.add(v)

hits = []
for root in a.scan:
    for f in Path(root).rglob("*"):
        if not f.is_file() or "protected" in f.parts or f.suffix in {".sqlite", ".duckdb", ".png", ".pbix"}:
            continue
        try:
            raw = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            print(f"  could not read {f}")
            sys.exit(2)
        if f.suffix == ".csv":      # cell by cell: "lycee" ending one row and a town starting the next is not a name
            sep = ";" if raw.split("\n", 1)[0].count(";") > raw.split("\n", 1)[0].count(",") else ","
            cells = {c for row in csv.reader(io.StringIO(raw), delimiter=sep) for c in row}
            text = " | ".join(filter(None, map(canonical, cells)))
        else:
            text = canonical(raw) or ""
        for n in needles:
            if f" {n} " in f" {text} ":
                hits.append((str(f), n))

print(f"Scanned for {len(needles)} name forms in {', '.join(a.scan)}")
if hits:
    print(f"LEAK: {len(hits)} hit(s)")
    for f, n in hits[:50]:
        print(f"  {f}: '{n[:3]}...' ")  # do not print the full name
    sys.exit(1)
print("No real name found. ET1 leak test passed.")
