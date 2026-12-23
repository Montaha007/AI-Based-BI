"""Two ways to make pseudonyms (Scenario B asks you to compare them).

1. HMAC-SHA256 with a secret key (Databricks secret scope). Same input + same key = same
   pseudonym every campaign, no table to protect, but whoever holds the key can test guesses.
2. Random tokens + a mapping table in the protected schema. No key to leak, nothing to
   guess, but the table must be kept and reused to stay stable across campaigns.

A plain hash WITHOUT a key is NOT acceptable: with a public list of Tunisian schools,
anyone can hash every name and reverse the pseudonyms in seconds.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from pathlib import Path

import pandas as pd

from ..config import ROOT, env, settings


def load_key() -> bytes:
    """In a Databricks notebook use dbutils.secrets.get('bi_secrets', 'hmac_key') instead."""
    path = ROOT / env("AIBI_HMAC_KEY_FILE", "data/protected/hmac_key.txt")
    if not path.exists():
        raise FileNotFoundError(
            f"No HMAC key at {path}. Create one with: python scripts/make_hmac_key.py")
    return path.read_text(encoding="utf-8").strip().encode()


def hmac_pseudonym(cluster_name: str, key: bytes, prefix: str | None = None, length: int = 8) -> str:
    prefix = prefix or settings()["privacy"]["pseudonym_prefix"]
    digest = hmac.new(key, cluster_name.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{prefix}{digest[:length].upper()}"


def token_table(cluster_names, existing: pd.DataFrame | None = None, prefix: str | None = None) -> pd.DataFrame:
    """Random tokens. Reuses tokens from `existing` so pseudonyms stay stable between campaigns."""
    prefix = prefix or settings()["privacy"]["pseudonym_prefix"]
    table = {} if existing is None else dict(zip(existing["cluster_name"], existing["pseudonym"]))
    used = set(table.values())
    for name in sorted(set(cluster_names)):
        if name in table:
            continue
        while True:
            tok = f"{prefix}{secrets.token_hex(4).upper()}"
            if tok not in used:
                break
        table[name] = tok
        used.add(tok)
    return pd.DataFrame(sorted(table.items()), columns=["cluster_name", "pseudonym"])


def school_type(cluster_name: str) -> str:
    """Type of school, read from the name in the protected zone: agents never see the name, but Gold needs the type."""
    w = str(cluster_name).split()
    first = w[0] if w else ""
    if first.startswith("lyc"):
        return "lycee"
    if first.startswith("col"):
        return "college"
    if first.startswith("eco"):
        if len(w) > 1 and w[1].startswith("prep"):
            return "ecole preparatoire"
        return "ecole primaire" if len(w) > 1 and w[1].startswith("prim") else "ecole"
    return "institut" if first.startswith("inst") else "autre"


def agent_zone_columns(df: pd.DataFrame, spec: dict, keep: list[str] | None = None) -> tuple[pd.DataFrame, list[str]]:
    """Privacy by default: only columns declared in columns.yaml go to the agents. Columns marked confirm: true
    (nobody has checked what they hold) and unknown columns are dropped unless named in `keep`."""
    keep = set(keep or [])
    ok = {c["source"] for c in spec["columns"].values() if not c.get("sensitive") and not c.get("confirm")}
    ok |= {"school_pseudo", "type_etablissement"} | keep
    dropped = [c for c in df.columns if c not in ok]
    return df.drop(columns=dropped), dropped


def build_mapping(mapping: pd.DataFrame, method: str = "hmac", key: bytes | None = None,
                  existing_tokens: pd.DataFrame | None = None) -> pd.DataFrame:
    """mapping: output of match.cluster_names. Adds a 'pseudonym' column. Checks collisions."""
    out = mapping.copy()
    # a school = name + region: two schools with the same name in two regions get two pseudonyms
    out["school_key"] = [f"{n}|{b}" if b else n for n, b in zip(out["cluster_name"], out["block"].fillna(""))]
    if method == "hmac":
        key = key or load_key()
        out["pseudonym"] = out["school_key"].map(lambda n: hmac_pseudonym(n, key))
    elif method == "token":
        tt = token_table(out["school_key"], existing_tokens).rename(columns={"cluster_name": "school_key"})
        out = out.merge(tt, on="school_key", how="left")
    else:
        raise ValueError("method must be 'hmac' or 'token'")
    out["type_etablissement"] = out["cluster_name"].map(school_type)
    per_pseudo = out.groupby("pseudonym")["school_key"].nunique()
    if (per_pseudo > 1).any():
        raise RuntimeError("Pseudonym collision: increase the length")
    return out


def apply_pseudonyms(df: pd.DataFrame, name_col: str, mapping: pd.DataFrame,
                     block_col: str | None = None, out_col: str = "school_pseudo") -> pd.DataFrame:
    """Replace the real-name column with the pseudonym. The real name column is DROPPED."""
    from .normalise import canonical

    tmp = df.copy()
    tmp["_canonical"] = tmp[name_col].map(canonical)
    tmp["_block"] = tmp[block_col] if block_col else ""
    extra = ["type_etablissement"] if "type_etablissement" in mapping else []
    m = mapping[["canonical", "block", "pseudonym"] + extra].drop_duplicates(["canonical", "block"])
    tmp = tmp.merge(m, left_on=["_canonical", "_block"], right_on=["canonical", "block"], how="left")
    missing = tmp["pseudonym"].isna() & tmp[name_col].notna()
    if missing.any():
        raise RuntimeError(f"{int(missing.sum())} rows have a name with no pseudonym; rebuild the mapping")
    tmp = tmp.drop(columns=[name_col, "_canonical", "_block", "canonical", "block"])
    return tmp.rename(columns={"pseudonym": out_col})
