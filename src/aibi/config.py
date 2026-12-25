"""Loads settings.yaml, columns.yaml, contracts.yaml and .env. One place for every path and name."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
# Where runs write (logs, generated DAX, generated dictionary). The tests point it to a temporary folder,
# so running pytest never overwrites your real results.
OUT = Path(os.environ.get("AIBI_OUT_ROOT") or ROOT)


def _yaml(name: str) -> dict:
    return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))


@lru_cache
def settings() -> dict:
    out = _yaml("settings.yaml")
    if os.environ.get("AIBI_MODELS_FILE"):      # e.g. models_16gb.yaml on a PC with more memory
        out["models"] = {**out["models"], **_yaml(os.environ["AIBI_MODELS_FILE"])}
    return out


@lru_cache
def columns() -> dict:
    return _yaml("columns.yaml")


@lru_cache
def contracts() -> dict:
    return _yaml("contracts.yaml")


def env(name: str, default: str | None = None) -> str | None:
    return os.environ.get(name, default)


def schema(layer: str) -> str:
    """Fully qualified schema name, e.g. workspace.silver on Databricks, silver on DuckDB."""
    name = settings()["schemas"][layer]
    if env("AIBI_BACKEND", "duckdb") == "databricks":
        return f"{env('DATABRICKS_CATALOG', 'workspace')}.{name}"
    return name
