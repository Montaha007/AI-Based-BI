"""PROTECTED ZONE step (run by an authorised person, never by an agent or any AI tool on real data).

Works on the three teacher files in their real layout:
  fichier_merged.csv            (";")  has school names  -> pseudonymised
  df_couverture.csv             (",")  has school names  -> pseudonymised
  Score_par_competenceFinal.csv (";")  no names           -> copied as is

1. Groups the spellings of each school across BOTH named files (TF-IDF, aibi.pseudonymiser.match),
   only inside the same region, so two schools with the same name in two regions stay apart
2. Writes uncertain pairs to <protected>/review_pairs.csv for a person to answer yes/no
3. Gives each school ONE pseudonym (HMAC by default, or --method token)
4. Writes copies for the agent zone where "Etablissement" is replaced by "school_pseudo"

  python scripts/pseudonymise_sources.py --raw data/fake/raw --out data/fake/agent_zone \
      --protected data/fake/protected
Re-run after filling review_pairs.csv: confirmed "yes" pairs are merged.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aibi.config import columns  # noqa: E402
from aibi.pseudonymiser.match import cluster_names  # noqa: E402
from aibi.pseudonymiser.normalise import canonical  # noqa: E402
from aibi.pseudonymiser.pseudonymise import agent_zone_columns, apply_pseudonyms, build_mapping  # noqa: E402
from aibi.sources import read_raw  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--raw", required=True, help="folder with the 3 teacher files (protected zone)")
ap.add_argument("--out", required=True, help="agent zone folder (pseudonyms only)")
ap.add_argument("--protected", required=True, help="protected folder (mapping, review pairs)")
ap.add_argument("--method", choices=["hmac", "token"], default="hmac")
ap.add_argument("--keep", nargs="*", default=[],
                help='columns dropped by default that you checked and want to keep, e.g. --keep code_zipe')
a = ap.parse_args()

cols = columns()
raw, prot, out = Path(a.raw), Path(a.protected), Path(a.out)
prot.mkdir(parents=True, exist_ok=True)
out.mkdir(parents=True, exist_ok=True)

named = {}
for src in ("performance", "couverture"):
    spec = cols[src]
    df = read_raw(raw / spec["file"], spec["sep"])
    name_col = spec["columns"]["etablissement"]["source"]
    region_col = spec["columns"]["region"]["source"]
    df["_blk"] = df[region_col].map(lambda r: canonical(r) or "")
    named[src] = (df, name_col, spec)

confirmed, answered = set(), pd.DataFrame()
review_file = prot / "review_pairs.csv"
if review_file.exists():
    r = pd.read_csv(review_file, dtype=str).fillna("")
    answered = r[r["same_school(yes/no)"].str.strip() != ""]
    for _, row in r.iterrows():
        if str(row["same_school(yes/no)"]).strip().lower() in {"yes", "oui", "y"}:
            confirmed.add(tuple(sorted((row["name_a"], row["name_b"]))))

names, blocks = [], []
for df, name_col, _ in named.values():
    names += list(df[name_col]); blocks += list(df["_blk"])
mapping, review = cluster_names(names, blocks, confirmed_pairs=confirmed)
existing = None
tok_file = prot / "token_table.csv"
if a.method == "token" and tok_file.exists():
    existing = pd.read_csv(tok_file)
mapping = build_mapping(mapping, method=a.method, existing_tokens=existing)
if a.method == "token":
    mapping[["school_key", "pseudonym"]].drop_duplicates().rename(columns={"school_key": "cluster_name"}).to_csv(tok_file, index=False)
mapping.to_csv(prot / "mapping.csv", index=False)
# keep every answer already given, add only the new pairs
if len(answered):
    old = set(zip(answered["name_a"], answered["name_b"], answered["block"]))
    review = review[[k not in old for k in zip(review["name_a"], review["name_b"], review["block"])]]
pd.concat([answered, review], ignore_index=True).to_csv(review_file, index=False)

for src, (df, name_col, spec) in named.items():
    clean = apply_pseudonyms(df, name_col, mapping, block_col="_blk").drop(columns=["_blk"])
    clean, dropped = agent_zone_columns(clean, spec, a.keep)
    print(f"{spec['file']}: columns NOT given to the agents: {dropped}")
    clean.to_csv(out / spec["file"], sep=spec["sep"], index=False)
shutil.copyfile(raw / cols["competence"]["file"], out / cols["competence"]["file"])

print(f"{mapping['raw_name'].nunique()} spellings -> {mapping['pseudonym'].nunique()} schools; "
      f"{len(review)} pairs still to review in {review_file}")
print(f"Agent-zone files written to {out}: " + ", ".join(cols[s]['file'] for s in ('performance', 'competence', 'couverture')))
