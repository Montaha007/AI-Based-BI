"""Guardrails enforced in code, not only in prompts (ET1, ET2).

- An agent may only read/write the schemas listed for it in settings.yaml.
- Read-only agents may only run a single SELECT.
- The protected schema is never reachable by any agent.
"""
from __future__ import annotations

import sqlglot
from sqlglot import exp

from .config import settings

WRITE_NODES = (exp.Insert, exp.Update, exp.Delete, exp.Create, exp.Drop, exp.Merge, exp.Alter)


class GuardError(Exception):
    pass


def _schemas_in(statement: exp.Expression) -> set[str]:
    out = set()
    ctes = {c.alias_or_name.lower() for c in statement.find_all(exp.CTE)}   # WITH x AS (...): x is not a table
    for t in statement.find_all(exp.Table):
        if t.db:
            out.add(t.db.lower())
        elif not (isinstance(t.this, exp.Identifier) and t.name.lower() in ctes):
            out.add("<unqualified>")    # also catches file reads such as read_csv('...')
    return out


def check_sql(agent: str, sql: str, dialect: str = "databricks") -> list[exp.Expression]:
    perms = settings()["permissions"][agent]
    protected = settings()["schemas"]["protected"].lower()
    allowed_read = {s.lower() for s in perms.get("read", [])}
    allowed_write = {s.lower() for s in perms.get("write", [])}

    try:
        statements = [s for s in sqlglot.parse(sql, read=dialect) if s is not None]
    except sqlglot.errors.ParseError as e:
        raise GuardError(f"SQL could not be parsed: {e}") from e
    if not statements:
        raise GuardError("Empty SQL")

    for st in statements:
        schemas = _schemas_in(st)
        if protected in schemas:
            raise GuardError(f"Agent '{agent}' tried to touch the protected schema")
        if "<unqualified>" in schemas:
            raise GuardError("Every table must be written as schema.table")
        is_write = isinstance(st, WRITE_NODES)
        if is_write:
            if not allowed_write:
                raise GuardError(f"Agent '{agent}' is read-only")
            target = st.find(exp.Table)
            if target is None or target.db.lower() not in allowed_write:
                raise GuardError(f"Agent '{agent}' may not write to {target.db if target else '?'}")
            read_part = schemas - {target.db.lower()}
            bad = read_part - allowed_read
        else:
            if not isinstance(st, exp.Query):   # SELECT / UNION only: no COPY ... TO, SET, ATTACH
                raise GuardError(f"Statement type {type(st).__name__} not allowed")
            bad = schemas - allowed_read
        if bad:
            raise GuardError(f"Agent '{agent}' may not read {sorted(bad)}")
    return statements


def run_guarded(agent: str, sql: str, *, limit: int | None = None, select_only: bool = False):
    """Check then run. Returns a DataFrame for SELECTs, None for writes."""
    from .db import DuckDBBackend, get_backend

    statements = check_sql(agent, sql)
    if select_only and (len(statements) != 1 or not isinstance(statements[0], exp.Query)):
        raise GuardError("Write exactly one SELECT, nothing else")
    backend = get_backend()
    out_dialect = "duckdb" if isinstance(backend, DuckDBBackend) else "databricks"
    result = None
    for st in statements:
        if isinstance(st, WRITE_NODES):
            backend.execute(st.sql(dialect=out_dialect))
        else:
            if limit is not None and not st.args.get("limit"):
                st = st.limit(limit)
            result = backend.query(st.sql(dialect=out_dialect))
    return result
