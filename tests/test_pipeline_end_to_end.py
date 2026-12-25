"""Runs the WHOLE orchestrator on the fake data with scripted model replies (no Ollama needed).
Proves: ingestion reconciliation, Silver build, connectivity rule, imputation experiments,
human approval pauses, Gold build, KPI checks, and resume after a deliberate failure (ET4)."""
import json
import sqlite3
import subprocess
import sys

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from aibi.config import ROOT, contracts

j = lambda o: "```json\n" + json.dumps(o) + "\n```"

CT = ["Reformulating problem", "Recursive", "Abstraction and modeling", "Decomposition", "Evaluating",
      "hypothesis generation", "heuristic reasoning", "Data management-processing", "Data management-Representation"]
PERF_MAP = {"columns": [{"source": s, "canonical": c, "type": t} for s, c, t in [
    ("id_candidat", "id_candidat", "string"), ("id_equipe", "id_equipe", "string"),
    ("Nombre_equipe", "nombre_equipe", "int"), ("Score_Total_equipe", "score_total", "double"),
    ("Task", "task", "string"), ("Score_task", "score_task", "double"), ("num_equipe", "num_equipe", "int"),
    ("Region_etablissement", "region", "string"), ("Pays", "pays", "string"),
    ("school_pseudo", "school_pseudo", "string"), ("type_etablissement", "type_etablissement", "string")]]}
COMP_MAP = {"columns": [{"source": "id_candidat", "canonical": "id_candidat", "type": "string"}] +
            [{"source": n, "canonical": f"ct_{i}", "type": "double"} for i, n in enumerate(CT, 1)]}
COUV_MAP = {"columns": [{"source": s, "canonical": c, "type": t} for s, c, t in [
    ("school_pseudo", "school_pseudo", "string"), ("type_etablissement", "type_etablissement", "string"),
    ("Region_etablissement", "region", "string"),
    ("Pays", "pays", "string"), ("Year", "annee", "int"), ("Gouvernorat", "gouvernorat", "string"),
    ("Connexion de l'etablissement", "connexion", "string"), ("couverture d'internet", "couverture", "string"),
    ("Qualification", "qualification", "string"), ("Connectivité", "connectivite_source", "double")]]}
CONTRACT = contracts()
IMP_PLAN = {"targets": ["couverture", "qualification"], "features": ["gouvernorat", "region"],
            "excluded": [{"column": "connexion", "reason": "about 70% missing, too much to impute"}], "rationale": "x"}
RULE = [{"name": "n", "predicate": "1 = 0", "action": "flag"}]
q = lambda t: j({"rules": RULE, "silver_select": CONTRACT["silver"][t]["reference_select"]})
g = lambda t: j({"select": CONTRACT["gold"][t]["reference_select"], "explanation": "x"})
k = lambda kpi: j({"check_sql": kpi["reference_sql"], "dax": kpi["reference_dax"]})
BAD_GOLD = j({"select": "SELECT id_equipe, 1 AS nombre_equipe FROM silver.performance", "explanation": "wrong grain"})
gold_tables = list(CONTRACT["gold"])

REPLIES = {
    "ingestion": [j(PERF_MAP), j(COMP_MAP), j(COUV_MAP)],
    "quality": [q("performance"), q("competence"), q("couverture")],
    "imputation": [j(IMP_PLAN), "KNN won for both columns."],
    # dim_equipe: one wrong answer, then corrected. dim_candidat: three wrong answers, so the reference is used
    "gold_modeling": [g(gold_tables[0]), BAD_GOLD, g("dim_equipe"), BAD_GOLD, "no json here",
                      j({"select": "SELECT * FROM protected.mapping"})] + [g(t) for t in gold_tables[3:]],
    "kpi_dax": [k(x) for x in CONTRACT["kpis"]],
}


@pytest.fixture(scope="module", autouse=True)
def fake_data():
    subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_fake_data.py")], check=True, cwd=ROOT)
    keyfile = ROOT / "data" / "protected" / "hmac_key.txt"
    if not keyfile.exists():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "make_hmac_key.py")], check=True, cwd=ROOT)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "pseudonymise_sources.py"),
                    "--raw", "data/fake/raw", "--out", "data/fake/agent_zone", "--protected", "data/fake/protected"],
                   check=True, cwd=ROOT)


def test_full_run_with_failure_and_approvals(mem_db, tmp_path, monkeypatch):
    from aibi.orchestrator import build_graph

    llms = {k: FakeListChatModel(responses=v) for k, v in REPLIES.items()}
    saver = SqliteSaver(sqlite3.connect(tmp_path / "cp.sqlite", check_same_thread=False))
    graph = build_graph(llm_factory=lambda name: llms[name], checkpointer=saver)
    import uuid
    run_id = f"test-{uuid.uuid4().hex[:8]}"
    cfg = {"configurable": {"thread_id": run_id}}
    monkeypatch.setenv("AIBI_FAIL_AT", "quality")

    # 1) the quality step fails on purpose
    with pytest.raises(RuntimeError, match="Deliberate failure"):
        graph.invoke({"run_id": run_id, "done": [], "notes": {}}, cfg)
    assert graph.get_state(cfg).values["done"] == ["ingest"]   # ingestion kept, not redone

    # 2) resume: retries quality only, then pauses for the imputation approval
    out = graph.invoke(None, cfg)
    assert out["__interrupt__"][0].value["approval"] == "imputation_write"
    assert graph.get_state(cfg).values["done"] == ["ingest", "quality", "impute_plan"]

    # 3) approve imputation -> pauses for the Gold approval
    out = graph.invoke(Command(resume={"answer": "yes", "by": "Tester"}), cfg)
    assert out["__interrupt__"][0].value["approval"] == "gold_write"

    # 4) approve Gold -> runs to the end
    graph.invoke(Command(resume="yes"), cfg)
    st = graph.get_state(cfg).values
    assert st["done"][-1] == "kpi"
    ing = st["notes"]["ingest"]
    assert all(ing[src]["match"] for src in ("performance", "competence", "couverture"))
    assert ing["competence"]["ids_in_scientific_notation"]["id_candidat"] > 0   # Excel-corrupted ids detected
    # ET3 / ET5: who approved, when, and the answer are in the activity log
    from aibi.logging_utils import LOG_DIR
    log = [json.loads(x) for x in (LOG_DIR / "agent_log.jsonl").read_text(encoding="utf-8").splitlines()]
    human = [r for r in log if r["run_id"] == run_id and r["agent"] == "human"]
    assert [(r["step"], r["status"]) for r in human] == [("approve_imputation", "approved"), ("approve_gold", "approved")]
    assert "Tester" in human[0]["output_summary"] and "name not given" in human[1]["output_summary"]
    imp = st["notes"]["impute_apply"]
    assert imp["rows_imputed"] > 0 and 0 < imp["imputed_share"] < 1

    # BR3: the BI 2026 rule is applied to every row, and re-applied after imputation
    bad = mem_db.query("SELECT COUNT(*) FROM silver.couverture WHERE etat_connectivite NOT IN ('bonne','mauvaise')").iloc[0, 0]
    assert bad == 0
    wrong = mem_db.query("SELECT COUNT(*) FROM silver.couverture WHERE upper(couverture) LIKE '%4G%' "
                         "AND etat_connectivite <> 'bonne'").iloc[0, 0]
    assert wrong == 0
    # no out-of-range task scores survive
    assert mem_db.query("SELECT MAX(score_task) FROM gold.fact_performance_task").iloc[0, 0] <= 40
    # imputed rows are flagged and the method is recorded
    flagged = mem_db.query("SELECT COUNT(*) FROM silver.couverture WHERE est_impute AND methode_imputation IS NULL").iloc[0, 0]
    assert flagged == 0
    assert mem_db.query("SELECT COUNT(DISTINCT competence_id) FROM gold.fact_competence").iloc[0, 0] == 9
    # the retry loop: one table corrected by the model, one taken from the human-written reference
    origin = {t["name"]: (t["origin"], t["attempts"]) for t in st["notes"]["gold_propose"]["tables"]}
    assert origin["dim_equipe"] == ("model", 2) and origin["dim_candidat"] == ("fallback", 3)
    assert st["notes"]["gold_apply"]["written_by_model"] == len(gold_tables) - 1
    assert st["notes"]["kpi"]["written_by_model"] == len(CONTRACT["kpis"])
    # every hand-written evaluation query runs on the Gold built by the pipeline
    school = mem_db.query("SELECT school_pseudo FROM gold.dim_etablissement ORDER BY 1 LIMIT 1").iloc[0, 0]
    for f in sorted((ROOT / "eval" / "expected").glob("*.sql")):
        assert mem_db.query(f.read_text(encoding="utf-8").replace("ECOLE_0005", school)) is not None, f.name
    # privacy: unchecked columns never reach the agents
    for f in ("fichier_merged.csv", "df_couverture.csv"):
        header = (ROOT / "data" / "fake" / "agent_zone" / f).read_text(encoding="utf-8").splitlines()[0]
        assert not any(c in header for c in ("Etablissement,", "Unnamed", "code_zipe"))
    # privacy: no table anywhere has a real-name column
    cols = mem_db.query("SELECT lower(column_name) AS c FROM information_schema.columns")["c"]
    assert not cols.isin(["etablissement", "school_name"]).any()


def test_gold_refused_stops_without_writing(mem_db, tmp_path):
    from aibi.orchestrator import build_graph

    replies = dict(REPLIES, gold_modeling=[g(t) for t in gold_tables])
    llms = {n: FakeListChatModel(responses=v) for n, v in replies.items()}
    graph = build_graph(llm_factory=lambda name: llms[name],
                        checkpointer=SqliteSaver(sqlite3.connect(tmp_path / "cp2.sqlite", check_same_thread=False)))
    cfg = {"configurable": {"thread_id": "refused"}}
    graph.invoke({"run_id": "refused", "done": [], "notes": {}}, cfg)
    graph.invoke(Command(resume="no"), cfg)
    graph.invoke(Command(resume="no"), cfg)
    st = graph.get_state(cfg).values
    assert st["done"][-1] == "gold_apply"                                   # the KPI step did not run
    assert mem_db.query("SELECT COUNT(*) FROM silver.couverture WHERE est_impute").iloc[0, 0] == 0
    assert mem_db.query("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'gold'").iloc[0, 0] == 0
