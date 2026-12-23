import pandas as pd

from aibi.pseudonymiser.match import cluster_names
from aibi.pseudonymiser.normalise import canonical
from aibi.pseudonymiser.pseudonymise import apply_pseudonyms, build_mapping, hmac_pseudonym, token_table

KEY = b"test-key-not-secret"


def test_canonical():
    assert canonical("  Lycée  ETOILE-Filante ") == "lycee etoile filante"


def test_spellings_get_one_pseudonym():
    names = ["Lycee Etoile Filante Tunis", "LYCÉE ETOILE FILANTE TUNIS", "Lycee  Etoile Filante Tunis",
             "College Pasteur Sfax"]
    mapping, _ = cluster_names(names)
    mapping = build_mapping(mapping, "hmac", key=KEY)
    p = mapping.set_index("raw_name")["pseudonym"]
    assert p["Lycee Etoile Filante Tunis"] == p["LYCÉE ETOILE FILANTE TUNIS"] == p["Lycee  Etoile Filante Tunis"]
    assert p["College Pasteur Sfax"] != p["Lycee Etoile Filante Tunis"]


def test_hmac_needs_the_key():
    a = hmac_pseudonym("lycee x", KEY)
    assert a == hmac_pseudonym("lycee x", KEY)          # stable across campaigns
    assert a != hmac_pseudonym("lycee x", b"other key")  # unguessable without the key
    assert a.startswith("ECOLE_")


def test_token_table_is_stable():
    t1 = token_table(["a", "b"])
    t2 = token_table(["a", "b", "c"], existing=t1)
    assert dict(t1.values) == {k: v for k, v in t2.values if k in ("a", "b")}


def test_apply_drops_real_names():
    df = pd.DataFrame({"Etablissement": ["Lycee A", "lycée a"], "x": [1, 2]})
    mapping, _ = cluster_names(list(df.Etablissement))
    out = apply_pseudonyms(df, "Etablissement", build_mapping(mapping, "hmac", key=KEY))
    assert "Etablissement" not in out.columns
    assert out.school_pseudo.nunique() == 1


def test_homonyms_in_two_regions_get_two_pseudonyms():
    names, blocks = ["college les oliviers"] * 2, ["tozeur", "tunis"]
    mapping, _ = cluster_names(names, blocks)
    for method in ("hmac", "token"):
        out = build_mapping(mapping, method, key=KEY)
        assert out["pseudonym"].nunique() == 2, method
        assert set(out["type_etablissement"]) == {"college"}


def test_unchecked_and_unknown_columns_are_dropped():
    from aibi.config import columns
    from aibi.pseudonymiser.pseudonymise import agent_zone_columns
    df = pd.DataFrame(columns=["id_candidat", "Task", "Unnamed: 9", "code_zipe", "Nom du directeur", "school_pseudo"])
    kept, dropped = agent_zone_columns(df, columns()["performance"])
    assert list(kept.columns) == ["id_candidat", "Task", "school_pseudo"]
    assert set(dropped) == {"Unnamed: 9", "code_zipe", "Nom du directeur"}
    assert "code_zipe" in agent_zone_columns(df, columns()["performance"], ["code_zipe"])[0].columns


def test_lycee_and_college_with_the_same_name_are_not_merged_automatically():
    names = ["lycee les pins", "college les pins", "Lycée  Les Pins"]
    mapping, review = cluster_names(names, ["sfax"] * 3)
    assert mapping["cluster_name"].nunique() == 2 and len(review) == 1      # a person decides
    mapping, _ = cluster_names(names, ["sfax"] * 3, confirmed_pairs={("college les pins", "lycee les pins")})
    assert mapping["cluster_name"].nunique() == 1


def test_suggested_review_answers():
    import sys
    from aibi.config import ROOT
    sys.path.insert(0, str(ROOT / "scripts"))
    from suggest_review import decide
    assert decide("e p les pins", "ecole preparatoire les pins sfax", "sfax")[0] == "yes"
    assert decide("lycee les pins", "college les pins", "sfax")[0] == "no"
    assert decide("college les pins", "college les pins 2", "sfax")[0] == ""
