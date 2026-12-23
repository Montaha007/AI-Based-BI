"""Runs SQL on Databricks Free Edition (SQL warehouse) or, for local tests, on DuckDB.

Agents never call this directly: they go through aibi.guards.run_guarded(), which checks
the SQL against the agent's permissions first.
"""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from .config import ROOT, env


class Backend:
    def query(self, sql: str) -> pd.DataFrame:  # pragma: no cover - interface
        raise NotImplementedError

    def execute(self, sql: str) -> None:  # pragma: no cover - interface
        raise NotImplementedError

    def register_df(self, schema: str, table: str, df: pd.DataFrame) -> None:  # pragma: no cover - interface
        raise NotImplementedError


class DuckDBBackend(Backend):
    def __init__(self, path: str | None = None):
        import duckdb

        path = path or env("AIBI_DUCKDB_PATH", "data/fake/aibi.duckdb")
        full = path if path == ":memory:" else str(ROOT / path)
        if full != ":memory:":
            Path(full).parent.mkdir(parents=True, exist_ok=True)
        self.con = duckdb.connect(full)
        # no SQL, whoever wrote it, may read or write files (e.g. the mapping in the protected zone)
        self.con.execute("SET enable_external_access = false")
        # same layers as on Databricks (sql/00_create_schemas.sql); protected stays out of the agents' DB
        for layer in ("bronze", "silver", "gold", "ops"):
            self.con.execute(f"CREATE SCHEMA IF NOT EXISTS {layer}")

    def query(self, sql: str) -> pd.DataFrame:
        return self.con.execute(sql).df()

    def execute(self, sql: str) -> None:
        self.con.execute(sql)

    def register_df(self, schema: str, table: str, df: pd.DataFrame) -> None:
        self.con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        self.con.register("_tmp_df", df)
        self.con.execute(f"CREATE OR REPLACE TABLE {schema}.{table} AS SELECT * FROM _tmp_df")
        self.con.unregister("_tmp_df")


class DatabricksBackend(Backend):
    def __init__(self):
        from databricks import sql as dbsql

        host = env("DATABRICKS_HOST", "").replace("https://", "")
        self.con = dbsql.connect(
            server_hostname=host,
            http_path=env("DATABRICKS_HTTP_PATH"),
            access_token=env("DATABRICKS_TOKEN"),
            catalog=env("DATABRICKS_CATALOG", "workspace"),   # so gold.x means workspace.gold.x
        )

    def query(self, sql: str) -> pd.DataFrame:
        with self.con.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description] if cur.description else []
        return pd.DataFrame([tuple(r) for r in rows], columns=cols)

    def execute(self, sql: str) -> None:
        with self.con.cursor() as cur:
            cur.execute(sql)

    def register_df(self, schema: str, table: str, df: pd.DataFrame) -> None:
        """Writes a DataFrame as a Delta table: upload one Parquet file to the bronze.landing volume, then
        CREATE TABLE ... AS SELECT from it. `schema` is catalog.schema (see config.schema)."""
        from databricks.sdk import WorkspaceClient

        volume = env("DATABRICKS_VOLUME", "bronze/landing")
        path = f"/Volumes/{env('DATABRICKS_CATALOG', 'workspace')}/{volume}/load_{table}.parquet"  # no leading "_": Spark skips such files
        buf = io.BytesIO()
        out = df.copy()
        for c in out.columns:       # all-empty columns have no type in Parquet: make them text
            if out[c].isna().all():
                out[c] = out[c].astype("string")
        out.to_parquet(buf, index=False)
        buf.seek(0)
        w = WorkspaceClient(host=env("DATABRICKS_HOST"), token=env("DATABRICKS_TOKEN"))
        w.files.upload(path, buf, overwrite=True)
        try:
            self.execute(f"CREATE OR REPLACE TABLE {schema}.{table} AS SELECT * FROM parquet.`{path}`")
        finally:
            w.files.delete(path)


_backend: Backend | None = None


def get_backend() -> Backend:
    global _backend
    if _backend is None:
        _backend = DatabricksBackend() if env("AIBI_BACKEND", "duckdb") == "databricks" else DuckDBBackend()
    return _backend


def set_backend(backend: Backend) -> None:
    """Used by tests to inject an in-memory DuckDB."""
    global _backend
    _backend = backend
