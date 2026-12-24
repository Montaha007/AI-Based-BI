"""Orchestrator: assembles the agents in one LangGraph graph (Activity 5).

- Reads no business data: it only starts steps, passes file paths and small summaries (ET2).
- Checkpoints after every step in logs/checkpoints.sqlite: a failed run resumes at the
  failed step, the finished steps are not redone (ET4).
- Pauses for a person before mass imputation and before any Gold write (ET5).
- Every agent call is logged with agent, prompt version and model (ET3).

Usage:
  python -m aibi.orchestrator run                       # new run, stops at the first approval
  python -m aibi.orchestrator resume --run-id <id> --answer yes --by <first name>   # logged
  python -m aibi.orchestrator resume --run-id <id>      # after a failure: retries the failed step
  python -m aibi.orchestrator status --run-id <id>      # what is done, what it waits for
Demo of the recovery (PowerShell): $env:AIBI_FAIL_AT="quality"; python -m aibi.orchestrator run
then: Remove-Item Env:AIBI_FAIL_AT; python -m aibi.orchestrator resume --run-id <id>
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from typing import Any, Callable, TypedDict

import pandas as pd
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from .agents.gold_modeling import GoldModelingAgent
from .agents.imputation import ImputationAgent
from .agents.ingestion import IngestionAgent, profile_frame, read_source
from .agents.kpi_dax import KpiDaxAgent
from .agents.quality import QualityAgent, profile_table
from .config import ROOT, env, settings
from .guards import run_guarded
from .logging_utils import LOG_DIR, log_step, new_run_id

LlmFactory = Callable[[str], Any] | None
SOURCES = ("performance", "competence", "couverture")   # the three teacher files
IMPUTED_TABLE = "couverture"   # Scenario A: connectivity fields only, never student scores


class RunState(TypedDict, total=False):
    run_id: str
    done: list[str]
    notes: dict
    imputation_approved: bool
    gold_approved: bool


def _maybe_fail(step: str, state: RunState) -> None:
    """Deliberate failure for the recovery demo: fails once, then succeeds on resume."""
    marker = LOG_DIR / f".failed_{state['run_id']}_{step}"
    if os.environ.get("AIBI_FAIL_AT") == step and not marker.exists():
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        marker.touch()
        raise RuntimeError(f"Deliberate failure in step '{step}' (AIBI_FAIL_AT)")


def _approved(state: RunState, step: str, asked, answer) -> bool:
    """Reads the answer of the person and logs it (ET3, ET5): who, when, what was asked, yes or no.
    The answer is "yes" / "no", or {"answer": "yes", "by": "first name"}."""
    by = answer.get("by") if isinstance(answer, dict) else None
    text = str(answer.get("answer") if isinstance(answer, dict) else answer).strip()
    yes = text.lower() in {"yes", "y", "oui"}
    log_step(state["run_id"], step, "human", "-", "-", asked, {"answer": text, "by": by or "name not given"},
             "approved" if yes else "refused")
    return yes


def _done(state: RunState, step: str, note) -> dict:
    notes = dict(state.get("notes", {}))
    notes[step] = note
    return {"done": state.get("done", []) + [step], "notes": notes}


def build_graph(llm_factory: LlmFactory = None, checkpointer=None):
    def llm(agent: str):
        return llm_factory(agent) if llm_factory else None

    inputs = dict(settings()["inputs"])
    folder = env("AIBI_INPUT_DIR")      # .env: data/agent_zone for the real (coded) files
    if folder:
        inputs.update({s: f"{folder}/{os.path.basename(inputs[s])}" for s in SOURCES})

    def ingest(state: RunState):
        _maybe_fail("ingest", state)
        agent = IngestionAgent(llm("ingestion"), state["run_id"])
        reports = {}
        for source in SOURCES:
            path = ROOT / inputs[source]
            df, _ = read_source(source, path)
            plan = agent.propose(source, profile_frame(df, path.name))
            reports[source] = agent.load(source, path, plan)
        if not all(r["match"] for r in reports.values()):
            raise RuntimeError(f"Reconciliation failed: {reports}")
        return _done(state, "ingest", reports)

    def quality(state: RunState):
        _maybe_fail("quality", state)
        agent = QualityAgent(llm("quality"), state["run_id"])
        rules_file = ROOT / inputs["quality_rules"]
        rules = rules_file.read_text(encoding="utf-8") if rules_file.exists() else "NOT PROVIDED"
        out = {}
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        for table in SOURCES:
            plan = agent.propose(table, profile_table(table), rules)
            report = agent.anomaly_report(table, plan)
            report.to_csv(LOG_DIR / f"anomalies_{state['run_id']}_{table}.csv", index=False)
            out[table] = {"written_by": plan["origin"], "attempts": plan["attempts"], "silver_rows": agent.build_silver(table, plan, with_connectivity=(table == "couverture")),
                          "anomalies": int(report["rows_affected"].sum()) if len(report) else 0}
        # the competence reference (CT -> SR) is copied as is: no model involved
        run_guarded("quality", "CREATE OR REPLACE TABLE silver.ref_competence AS SELECT * FROM bronze.ref_competence")
        return _done(state, "quality", out)

    def impute_plan(state: RunState):
        _maybe_fail("impute_plan", state)
        agent = ImputationAgent(llm("imputation"), state["run_id"])
        plan = agent.plan(IMPUTED_TABLE)
        results, picks = agent.experiment(IMPUTED_TABLE, plan)
        results.to_csv(LOG_DIR / f"imputation_results_{state['run_id']}.csv", index=False)
        picks.to_csv(LOG_DIR / f"imputation_choice_{state['run_id']}.csv", index=False)
        explanation = agent.explain(results, picks)
        return _done(state, "impute_plan", {"plan": plan, "choice": picks.to_dict(orient="records"),
                                            "explanation": explanation[:1500]})

    def approve_imputation(state: RunState):
        answer = interrupt({"approval": "imputation_write",
                            "question": "Write imputed values into Silver with these methods?",
                            "choice": state["notes"]["impute_plan"]["choice"]})
        return {"imputation_approved": _approved(state, "approve_imputation", state["notes"]["impute_plan"]["choice"], answer)}

    def impute_apply(state: RunState):
        _maybe_fail("impute_apply", state)
        if not state.get("imputation_approved"):
            return _done(state, "impute_apply", "skipped: not approved")
        agent = ImputationAgent(llm("imputation"), state["run_id"])
        picks = pd.DataFrame(state["notes"]["impute_plan"]["choice"])
        plan = state["notes"]["impute_plan"]["plan"]
        return _done(state, "impute_apply", agent.apply(IMPUTED_TABLE, picks, plan["targets"] + plan.get("features", [])))

    def gold_propose(state: RunState):
        _maybe_fail("gold_propose", state)
        design = GoldModelingAgent(llm("gold_modeling"), state["run_id"]).propose()
        (LOG_DIR / f"gold_design_{state['run_id']}.json").write_text(json.dumps(design, indent=1, ensure_ascii=False), encoding="utf-8")
        return _done(state, "gold_propose", design)

    def approve_gold(state: RunState):
        design = state["notes"]["gold_propose"]
        answer = interrupt({"approval": "gold_write", "question": "Create these Gold tables?",
                            "tables": design.get("tables"), "sql": design.get("sql")})
        return {"gold_approved": _approved(state, "approve_gold", {"tables": design.get("tables")}, answer)}

    def gold_apply(state: RunState):
        _maybe_fail("gold_apply", state)
        if not state.get("gold_approved"):
            return _done(state, "gold_apply", "skipped: not approved")
        return _done(state, "gold_apply", GoldModelingAgent(llm("gold_modeling"), state["run_id"]).apply(state["notes"]["gold_propose"]))

    def kpi(state: RunState):
        _maybe_fail("kpi", state)
        agent = KpiDaxAgent(llm("kpi_dax"), state["run_id"])
        kpis = agent.propose()
        agent.write_outputs(kpis)
        checks = agent.check(kpis)
        checks.to_csv(LOG_DIR / f"kpi_checks_{state['run_id']}.csv", index=False)
        return _done(state, "kpi", {"kpis": len(kpis), "written_by_model": sum(k["origin"] == "model" for k in kpis)})

    g = StateGraph(RunState)
    for name, fn in [("ingest", ingest), ("quality", quality), ("impute_plan", impute_plan),
                     ("approve_imputation", approve_imputation), ("impute_apply", impute_apply),
                     ("gold_propose", gold_propose), ("approve_gold", approve_gold),
                     ("gold_apply", gold_apply), ("kpi", kpi)]:
        g.add_node(name, fn)
    g.add_edge(START, "ingest")
    chain = ["ingest", "quality", "impute_plan", "approve_imputation", "impute_apply",
             "gold_propose", "approve_gold", "gold_apply", "kpi"]
    for a, b in zip(chain, chain[1:]):
        if a != "gold_apply":
            g.add_edge(a, b)
    # Gold refused: nothing was written, so there is nothing to compute KPIs on
    g.add_conditional_edges("gold_apply", lambda s: "kpi" if s.get("gold_approved") else END, ["kpi", END])
    g.add_edge("kpi", END)
    return g.compile(checkpointer=checkpointer)


def default_checkpointer():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    return SqliteSaver(sqlite3.connect(LOG_DIR / "checkpoints.sqlite", check_same_thread=False))


def _print_pause(result, run_id):
    for it in result.get("__interrupt__", []) if isinstance(result, dict) else []:
        print("\n=== HUMAN APPROVAL NEEDED ===")
        print(json.dumps(it.value, indent=1, ensure_ascii=False, default=str))
        print(f"Answer with: python -m aibi.orchestrator resume --run-id {run_id} --answer yes --by <your first name>   (or no)")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--run-id")
    s = sub.add_parser("resume"); s.add_argument("--run-id", required=True); s.add_argument("--answer")
    s.add_argument("--by", help="who answers: written in the activity log")
    t = sub.add_parser("status"); t.add_argument("--run-id", required=True)
    d = sub.add_parser("redo-gold"); d.add_argument("--run-id", required=True)   # design Gold again, then ask again
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # Windows consoles are not UTF-8 by default
    graph = build_graph(checkpointer=default_checkpointer())
    run_id = a.run_id or new_run_id()
    config = {"configurable": {"thread_id": run_id}}
    print(f"run_id = {run_id}", flush=True)
    if a.cmd == "status":
        st = graph.get_state(config)
        print("Steps done:", st.values.get("done"), "\nNext:", st.next)
        return
    try:
        if a.cmd == "redo-gold":
            values = graph.get_state(config).values
            if "impute_apply" not in values.get("done", []) or "gold_apply" in values["done"]:
                raise RuntimeError("redo-gold only works while the run waits at the Gold approval")
            kept = values["done"][:values["done"].index("impute_apply") + 1]
            graph.update_state(config, {"done": kept, "gold_approved": False}, as_node="impute_apply")
            result = graph.invoke(None, config)
        elif a.cmd == "run":
            result = graph.invoke({"run_id": run_id, "done": [], "notes": {}}, config)
        elif a.answer:
            result = graph.invoke(Command(resume={"answer": a.answer, "by": a.by}), config)
        else:
            result = graph.invoke(None, config)  # retry from the failed step
    except Exception as e:
        print(f"\nStep failed: {e}\nFix the cause, then: python -m aibi.orchestrator resume --run-id {run_id}")
        sys.exit(1)
    _print_pause(result, run_id)
    print("Steps done:", graph.get_state(config).values.get("done"))


if __name__ == "__main__":
    main()
