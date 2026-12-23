import itertools

import pandas as pd
import pytest

from aibi.rules.connectivity import (connectivity_sql, connectivity_state, information_insuffisante,
                                     information_insuffisante_sql)


@pytest.mark.parametrize("connexion,couverture,state,insuff", [
    ("Connecté", "2G/EDGE", "bonne", 0),      # connected -> good whatever the coverage
    ("Non connecté", "4G", "bonne", 0),       # not connected but 4G -> good
    ("Non connecté", "2G/EDGE", "mauvaise", 0),  # bad, observed
    (None, "4G", "bonne", 0),
    (None, "2G/EDGE", "mauvaise", 1),         # bad only because connexion is missing
    ("Non renseigné", "3G", "mauvaise", 1),
    ("Non connecté", None, "mauvaise", 1),
    (None, None, "mauvaise", 1),
    ("connecte", " 4 g ", "bonne", 0),        # case, accents, spaces
])
def test_rule(connexion, couverture, state, insuff):
    assert connectivity_state(connexion, couverture) == state
    assert information_insuffisante(connexion, couverture) == insuff


def test_sql_matches_python(mem_db):
    """BR3: 100% of rows conform. The SQL used in Silver agrees with the Python rule on every combination."""
    cx = ["Connecté", "Non connecté", "Non renseigné", "connecte", "", None]
    cv = ["4G", "2G/EDGE", "3G", "4g", " 4 G", "", None]
    df = pd.DataFrame(list(itertools.product(cx, cv)), columns=["connexion", "couverture"])
    mem_db.register_df("t", "c", df)
    got = mem_db.query(f"SELECT connexion, couverture, {connectivity_sql()} AS s, "
                       f"{information_insuffisante_sql()} AS i FROM t.c")
    for _, r in got.iterrows():
        cxv = None if pd.isna(r.connexion) else r.connexion
        cvv = None if pd.isna(r.couverture) else r.couverture
        assert r.s == connectivity_state(cxv, cvv), r.to_dict()
        assert int(r.i) == information_insuffisante(cxv, cvv), r.to_dict()
