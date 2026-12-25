"""Readers for the three teacher files, in their real layout (BI 2026 profiling).

Deterministic code: the ingestion agent proposes and checks the mapping, but the odd layouts
(three header lines, decimal commas, 18-digit ids) are handled here once, the same way every run.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from .config import ROOT, columns

SCI_NOTATION = re.compile(r"^\d+([.,]\d+)?E\+\d+$", re.I)


def read_raw(path: str | Path, sep: str) -> pd.DataFrame:
    """Everything as text: ids must never become floats (18 digits lose precision)."""
    return pd.read_csv(path, sep=sep, dtype=str, keep_default_na=True, encoding="utf-8", encoding_errors="replace")


def to_number(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype("string").str.replace(",", ".", regex=False).str.strip(), errors="coerce")


def corrupted_ids(s: pd.Series) -> pd.Series:
    """True where an id was saved in scientific notation by Excel (e.g. 1,82593E+14): unrecoverable."""
    return s.astype("string").str.strip().str.match(SCI_NOTATION).fillna(False)


def read_competence_file(path: str | Path, sep: str = ";") -> tuple[pd.DataFrame, pd.DataFrame]:
    """The competence file has 3 header lines: SR category, SR sub-skill, then id_candidat + CT names.
    Returns (scores with columns id_candidat + 9 CT names, reference table competence_id/ct/sr_sub/sr_category)."""
    raw = pd.read_csv(path, sep=sep, header=None, dtype=str, encoding="utf-8", encoding_errors="replace")
    cat, sub, names = raw.iloc[0].tolist(), raw.iloc[1].tolist(), raw.iloc[2].tolist()
    data = raw.iloc[3:].reset_index(drop=True)
    data.columns = [str(n).strip() for n in names]
    ref = pd.DataFrame({"ct": [str(n).strip() for n in names[1:]],
                        "sr_sub": [str(s).strip() for s in sub[1:]],
                        "sr_category": [re.sub(r"\s*\.\d+$", "", str(c)).strip() for c in cat[1:]]})
    # a category that covers several columns is one merged cell in Excel: only its first column has a value
    ref[["sr_sub", "sr_category"]] = ref[["sr_sub", "sr_category"]].replace({"nan": None, "": None}).ffill()
    ref.insert(0, "competence_id", range(1, len(ref) + 1))
    for c in data.columns[1:]:
        data[c] = to_number(data[c])
    return data, ref


def canonical_frame(source: str, df: pd.DataFrame) -> pd.DataFrame:
    """Rename source columns to canonical names (config/columns.yaml) and cast types; ids stay text."""
    spec = columns()[source]["columns"]
    rename, out = {}, pd.DataFrame(index=df.index)
    for canon, info in spec.items():
        src = info["source"]
        if src in df.columns:
            rename[src] = canon
        elif canon in df.columns:      # already canonical (e.g. school_pseudo files)
            rename[canon] = canon
    out = df[list(rename)].rename(columns=rename)
    for canon, info in spec.items():
        if canon not in out:
            continue
        if info["type"] in ("int", "double"):
            out[canon] = to_number(out[canon])
        else:
            out[canon] = out[canon].astype("string").str.strip()
    for extra in ("school_pseudo", "type_etablissement"):
        if extra in df.columns:
            out[extra] = df[extra]
    return out


def competence_reference() -> pd.DataFrame:
    return pd.read_csv(ROOT / "config" / "competence_ref.csv")
