import pytest

from aibi.guards import GuardError, check_sql


def test_analyst_read_only():
    check_sql("analyst", "SELECT AVG(score) FROM gold.fact_score")
    with pytest.raises(GuardError):
        check_sql("analyst", "DELETE FROM gold.fact_score")
    with pytest.raises(GuardError):
        check_sql("analyst", "CREATE TABLE gold.x AS SELECT 1")


def test_no_agent_reaches_protected():
    for agent in ("analyst", "quality", "gold_modeling", "ingestion"):
        with pytest.raises(GuardError):
            check_sql(agent, "SELECT * FROM protected.mapping")


def test_schema_boundaries():
    with pytest.raises(GuardError):
        check_sql("analyst", "SELECT * FROM silver.scores")
    with pytest.raises(GuardError):
        check_sql("quality", "CREATE OR REPLACE TABLE gold.x AS SELECT * FROM bronze.scores")
    check_sql("quality", "CREATE OR REPLACE TABLE silver.scores AS SELECT * FROM bronze.scores")
    with pytest.raises(GuardError):
        check_sql("analyst", "SELECT * FROM fact_score")  # unqualified table


def test_with_queries_are_allowed_but_files_are_not(mem_db):
    check_sql("analyst", "WITH t AS (SELECT score_total AS v FROM gold.f) SELECT AVG(v) FROM t")
    for bad in ("WITH t AS (SELECT * FROM protected.mapping) SELECT * FROM t",
                "SELECT * FROM read_csv('data/protected/mapping.csv')",
                "SELECT * FROM 'data/protected/mapping.csv'",
                "COPY (SELECT * FROM gold.f) TO 'out.csv'"):
        with pytest.raises(GuardError):
            check_sql("analyst", bad)
    import duckdb
    with pytest.raises(duckdb.Error):       # second lock: the database itself refuses file access
        mem_db.query(f"SELECT * FROM read_csv('{__file__}')".replace("\\", "/"))
