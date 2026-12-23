"""Day-1 check that the whole toolchain works: Ollama -> LangGraph pause -> SQL on your backend.

  python scripts/smoke_test.py            # uses AIBI_BACKEND from .env (duckdb or databricks)
  python scripts/smoke_test.py --table gold.fact_performance_equipe
"""
import argparse
import sys
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from langchain_core.messages import HumanMessage  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.graph import END, START, StateGraph  # noqa: E402
from langgraph.types import Command, interrupt  # noqa: E402

from aibi.agents.base import extract_block  # noqa: E402
from aibi.db import get_backend  # noqa: E402
from aibi.llm import get_llm  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--table", default="gold.fact_performance_equipe")
table = ap.parse_args().table


class S(TypedDict, total=False):
    sql: str
    ok: bool


def write(_: S):
    reply = get_llm("coder").invoke([HumanMessage(
        content=f"Write one SQL query that counts the rows of {table}. Answer only with a ```sql block.")]).content
    return {"sql": extract_block(reply, "sql") or reply.strip()}


def approve(s: S):
    return {"ok": interrupt({"sql": s["sql"]}) == "yes"}


def run(s: S):
    if s["ok"]:
        print("Result:\n", get_backend().query(s["sql"]))
    else:
        print("Not approved, nothing ran.")
    return {}


g = StateGraph(S)
g.add_node("write", write); g.add_node("approve", approve); g.add_node("run", run)
g.add_edge(START, "write"); g.add_edge("write", "approve"); g.add_edge("approve", "run"); g.add_edge("run", END)
graph = g.compile(checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "smoke"}}
out = graph.invoke({}, cfg)
print("The model wrote:\n", out["__interrupt__"][0].value["sql"])
graph.invoke(Command(resume=input("Run it? (yes/no) ").strip().lower()), cfg)
