"""k >= 5 rule for the answers of the analyst (Activity 4, step 5): a region or governorate with fewer than
k schools is never shown, because the place alone could reveal the school behind a pseudonym."""
from __future__ import annotations

import re

import pandas as pd

from .config import schema, settings
from .guards import run_guarded

NO_TABLE = re.compile(r"does not exist|not found|TABLE_OR_VIEW", re.I)


def small_places(agent: str = "analyst") -> dict[str, set[str]]:
    """{'region': {...}, 'gouvernorat': {...}}: the places with fewer than k schools in Gold."""
    k, out = int(settings()["privacy"]["k_threshold"]), {}
    for col in ("region", "gouvernorat"):
        try:
            df = run_guarded(agent, f"SELECT {col} AS place FROM {schema('gold')}.dim_etablissement WHERE {col} IS NOT NULL "
                                    f"GROUP BY {col} HAVING COUNT(DISTINCT school_pseudo) < {k}")
        except Exception as e:      # no school table yet: there is no place to hide. Any other error must stop the answer
            if not NO_TABLE.search(str(e)):
                raise
            return {"region": set(), "gouvernorat": set()}
        out[col] = {str(p).strip().lower() for p in df["place"]}
    return out


def hide_small_places(df: pd.DataFrame | None, agent: str = "analyst") -> tuple[pd.DataFrame | None, int]:
    """Drops the rows that name such a place. Returns (rows that may be shown, number of rows hidden)."""
    if df is None or df.empty:
        return df, 0
    text = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])]
    if not text:
        return df, 0
    small = small_places(agent)
    keep = pd.Series(True, index=df.index)
    for c in text:
        # the same word can be a region and a governorate: the column name tells which one, otherwise both count
        name = str(c).lower()
        places = small["gouvernorat"] if "gouv" in name or "gov" in name else small["region"] if "region" in name \
            else small["region"] | small["gouvernorat"]
        keep &= ~df[c].astype("string").str.strip().str.lower().isin(places).fillna(False).astype(bool)
    return df[keep], int((~keep).sum())
