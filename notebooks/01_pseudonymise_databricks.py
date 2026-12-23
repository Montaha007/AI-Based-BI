# Databricks notebook source
# MAGIC %md
# MAGIC # Pseudonymisation (PROTECTED ZONE)
# MAGIC Run by an authorised person only. Reads the three teacher files from `protected.raw_files`,
# MAGIC writes pseudonymised copies to `bronze.landing`. The HMAC key comes from the secret scope.
# MAGIC Import the repo as a Git folder so `src/aibi` is importable.
# MAGIC
# MAGIC Same logic as `scripts/pseudonymise_sources.py` (which you can also run on a laptop).
# MAGIC BI 2026 note: `school_id = etablissement|region|pays` contained the real name; it is
# MAGIC replaced everywhere by `school_pseudo`. The manual alias fixes of the BI 2026 notebook become
# MAGIC the human answers in `review_pairs.csv` (do NOT copy the hard-coded names into any agent file).

# COMMAND ----------
import os
import shutil
import sys

sys.path.append(os.path.abspath("../src"))
import pandas as pd  # noqa: E402

from aibi.config import columns  # noqa: E402
from aibi.pseudonymiser.match import cluster_names  # noqa: E402
from aibi.pseudonymiser.normalise import canonical  # noqa: E402
from aibi.pseudonymiser.pseudonymise import agent_zone_columns, apply_pseudonyms, build_mapping  # noqa: E402
from aibi.sources import read_raw  # noqa: E402

KEY = dbutils.secrets.get("bi_secrets", "hmac_key").encode()  # noqa: F821  (dbutils exists in notebooks)
RAW = "/Volumes/workspace/protected/raw_files"
OUT = "/Volumes/workspace/bronze/landing"
cols = columns()

# COMMAND ----------
named = {}
for src in ("performance", "couverture"):
    spec = cols[src]
    df = read_raw(f"{RAW}/{spec['file']}", spec["sep"])
    df["_blk"] = df[spec["columns"]["region"]["source"]].map(lambda r: canonical(r) or "")
    named[src] = (df, spec["columns"]["etablissement"]["source"], spec)

confirmed = set()
if os.path.exists(f"{RAW}/review_pairs.csv"):
    r = pd.read_csv(f"{RAW}/review_pairs.csv", dtype=str).fillna("")
    confirmed = {tuple(sorted((a, b))) for a, b, ok in zip(r.name_a, r.name_b, r["same_school(yes/no)"])
                 if ok.strip().lower() in {"yes", "oui", "y"}}
names = sum((list(d[n]) for d, n, _ in named.values()), [])
blocks = sum((list(d["_blk"]) for d, _, _ in named.values()), [])
mapping, review = cluster_names(names, blocks, confirmed_pairs=confirmed)
if not os.path.exists(f"{RAW}/review_pairs.csv"):
    review.to_csv(f"{RAW}/review_pairs.csv", index=False)  # a PERSON answers yes/no, then re-run
mapping = build_mapping(mapping, "hmac", key=KEY)
spark.createDataFrame(mapping).write.mode("overwrite").saveAsTable("workspace.protected.school_mapping")  # noqa: F821

# COMMAND ----------
for src, (df, name_col, spec) in named.items():
    out = apply_pseudonyms(df, name_col, mapping, block_col="_blk").drop(columns=["_blk"])
    out, dropped = agent_zone_columns(out, spec)
    print(spec["file"], "columns NOT given to the agents:", dropped)
    out.to_csv(f"{OUT}/{spec['file']}", sep=spec["sep"], index=False)
shutil.copyfile(f"{RAW}/{cols['competence']['file']}", f"{OUT}/{cols['competence']['file']}")
print(mapping.pseudonym.nunique(), "schools;", len(review), "pairs to review")
