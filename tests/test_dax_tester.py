"""The DAX tester without Power BI: its SQL side on a tiny Gold, and what counts as a difference."""
import importlib.util
from pathlib import Path

import duckdb
import pytest

spec = importlib.util.spec_from_file_location("dax_tester", Path(__file__).resolve().parents[1] / "scripts" / "dax_tester.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


@pytest.fixture()
def con():
    c = duckdb.connect()
    c.execute("CREATE SCHEMA gold")
    c.execute("CREATE TABLE gold.dim_etablissement AS SELECT * FROM (VALUES ('A','r1','lycee'),('B','r1','lycee'),('C','r2','college')) t(school_pseudo, region, type_etablissement)")
    c.execute("CREATE TABLE gold.fact_performance_equipe AS SELECT * FROM (VALUES (1,'A',2017,300),(2,'B',2017,200),(3,'C',2016,100)) t(id_equipe, school_pseudo, annee, score_total)")
    return c


def test_limit_stays_national_for_one_school(con):
    assert con.execute(T.sql_query("Nb Etab a Accompagner", "slicer: school")).fetchall() == [("C", 1)]
    assert con.execute(T.sql_query("Nb Etab a Accompagner", "total")).fetchall() == [("all", 1)]


def test_limit_is_the_one_of_the_year_with_a_year_filter(con):
    assert con.execute(T.sql_query("Nb Etab a Accompagner", "by year")).fetchall() == [("2017", 1)]     # B: 200 < 0.85 x 250


def test_compare_blank_equals_nothing_but_sees_a_missing_group():
    assert T.compare({"a": 1.0, "b": 0}, {"a": 1.0}) == (2, 0)
    assert T.compare({"a": 1.0, "b": 2.0}, {"a": 1.0, "b": None}) == (2, 1)
    assert T.label("Lycée") == T.label("lycee")
