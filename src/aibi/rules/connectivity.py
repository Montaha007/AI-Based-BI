"""BR3: connectivity state, the business rule of the BI 2026 brief, as implemented in BI 2026.

    connexion = "connecté"                 -> "bonne"
    else couverture d'internet contains 4G -> "bonne"
    else                                   -> "mauvaise"
  + information_insuffisante = 1 when the state is "mauvaise" only because connexion or couverture
    is missing (so Power BI can show "Non renseigné" instead of a false "Mauvaise").

Note (BI 2026 finding): the 4G information is in "couverture d'internet". The column
"Qualification" describes the setting (urbaine / rural), not the network.
Deterministic code, never decided by a model.
"""
from __future__ import annotations

from unidecode import unidecode


def _norm(v) -> str | None:
    if v is None:
        return None
    s = unidecode(str(v)).strip().lower()
    return None if s in {"", "nan", "none", "null", "na", "n/a", "<na>"} else s


def is_connected(v) -> bool | None:
    s = _norm(v)
    if s is None or s in {"non renseigne"}:
        return None
    return s == "connecte"


def has_4g(v) -> bool | None:
    s = _norm(v)
    if s is None:
        return None
    return "4g" in s.replace(" ", "")


def connectivity_state(connexion, couverture) -> str:
    return "bonne" if (is_connected(connexion) is True or has_4g(couverture) is True) else "mauvaise"


def information_insuffisante(connexion, couverture) -> int:
    state = connectivity_state(connexion, couverture)
    missing = is_connected(connexion) is None or has_4g(couverture) is None
    return int(state == "mauvaise" and missing)


def connectivity_sql(connexion_col: str = "connexion", couverture_col: str = "couverture") -> str:
    """Same rule in Spark SQL / DuckDB SQL. Tested against the Python version on every combination."""
    c = f"lower(trim({connexion_col}))"
    return (f"CASE WHEN {c} IN ('connecté', 'connecte') "
            f"OR upper(replace({couverture_col}, ' ', '')) LIKE '%4G%' THEN 'bonne' ELSE 'mauvaise' END")


def information_insuffisante_sql(connexion_col: str = "connexion", couverture_col: str = "couverture") -> str:
    c = f"lower(trim({connexion_col}))"
    missing = (f"({connexion_col} IS NULL OR trim({connexion_col}) = '' OR {c} IN ('non renseigné', 'non renseigne') "
               f"OR {couverture_col} IS NULL OR trim({couverture_col}) = '')")
    return f"CASE WHEN ({connectivity_sql(connexion_col, couverture_col)}) = 'mauvaise' AND {missing} THEN 1 ELSE 0 END"
