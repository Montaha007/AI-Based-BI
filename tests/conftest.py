import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
# Tests write in a temporary folder: never in your real logs/, powerbi/, docs/ or database
_TMP = Path(tempfile.mkdtemp(prefix="aibi-tests-"))
os.environ["AIBI_OUT_ROOT"] = str(_TMP)
os.environ["AIBI_DUCKDB_PATH"] = str(_TMP / "fake.duckdb")
os.environ["AIBI_BACKEND"] = "duckdb"
os.environ["AIBI_INPUT_DIR"] = "data/fake/agent_zone"     # tests never read the real files
os.environ.pop("AIBI_FAIL_AT", None)


@pytest.fixture
def mem_db(tmp_path, monkeypatch):
    """A fresh DuckDB per test, so tests never touch Databricks or each other."""
    from aibi import db

    monkeypatch.setenv("AIBI_BACKEND", "duckdb")
    backend = db.DuckDBBackend(str(tmp_path / "test.duckdb"))
    db.set_backend(backend)
    yield backend
    db.set_backend(None)
    backend.con.close()
