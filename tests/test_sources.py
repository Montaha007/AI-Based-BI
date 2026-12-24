"""The real file layouts of BI 2026: 3 header lines, decimal commas, 18-digit ids, homonyms."""
import pandas as pd

from aibi.sources import corrupted_ids, read_competence_file, to_number


def test_competence_file_three_header_lines(tmp_path):
    f = tmp_path / "comp.csv"
    f.write_text("Sub skills of RL/SR;Hypothetico-deductive reasoning;Experimental Design\n"
                 "Sub SR;Design and modeling an experiment or system;Identifying regularities in pattern of data\n"
                 "id_candidat;Reformulating problem;Recursive\n"
                 "638365660486491761;26,2;25.6\n"
                 "1,82593E+14;10;\n", encoding="utf-8")
    data, ref = read_competence_file(f)
    assert list(data.columns) == ["id_candidat", "Reformulating problem", "Recursive"]
    assert data.loc[0, "id_candidat"] == "638365660486491761"         # not a float
    assert data.loc[0, "Reformulating problem"] == 26.2                # decimal comma read
    assert pd.isna(data.loc[1, "Recursive"])
    assert ref.loc[0, "sr_category"] == "Hypothetico-deductive reasoning"
    assert list(corrupted_ids(data["id_candidat"])) == [False, True]


def test_merged_category_cells_are_filled(tmp_path):
    f = tmp_path / "comp.csv"
    f.write_text("Sub skills of RL/SR;Experimental Design;;Quantitative\nSub SR;a;b;c\nid_candidat;X;Y;Z\n638365660486491761;1;2;3\n",
                 encoding="utf-8")
    _, ref = read_competence_file(f)
    assert ref["sr_category"].tolist() == ["Experimental Design", "Experimental Design", "Quantitative"]


def test_to_number_handles_commas_and_blanks():
    assert list(to_number(pd.Series(["1,5", " 2 ", "", None, "abc"])).fillna(-1)) == [1.5, 2.0, -1, -1, -1]


def test_homonyms_in_two_regions_stay_apart(monkeypatch):
    from aibi.pseudonymiser.match import cluster_names
    names = ["college les oliviers", "college les oliviers", "colege les oliviers"]
    blocks = ["tozeur", "tunis", "tunis"]
    # a person answered "yes" for the misspelling in review_pairs.csv
    mapping, _ = cluster_names(names, blocks, confirmed_pairs={("colege les oliviers", "college les oliviers")})
    clusters = mapping.groupby("block")["cluster_name"].nunique()
    assert clusters["tunis"] == 1                                       # misspelling merged inside tunis
    assert mapping[mapping.block == "tozeur"]["cluster_name"].nunique() == 1
    pairs = set(zip(mapping.block, mapping.cluster_name))
    assert len(pairs) == 2                                              # one school per region, never merged
