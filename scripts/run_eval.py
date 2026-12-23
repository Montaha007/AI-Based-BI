"""ET6 / BR6: runs the analyst on every question in eval/questions.yaml, runs the hand-written
SQL in eval/expected/<id>.sql, and records the evaluator's verdict.

  python scripts/run_eval.py --out logs/eval_results.csv
"""
import argparse
import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aibi.agents.analyst import AnalystAgent  # noqa: E402
from aibi.agents.evaluator import EvaluatorAgent  # noqa: E402
from aibi.agents.kpi_dax import describe_gold  # noqa: E402
from aibi.db import get_backend  # noqa: E402
from aibi.llm import unload  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--questions", default=str(ROOT / "eval" / "questions.yaml"))
ap.add_argument("--out", default=str(ROOT / "logs" / "eval_results.csv"))
ap.add_argument("--school", help="pseudonym used in the director questions (default: chosen automatically)")
ap.add_argument("--only", nargs="*", help="run only these question ids")
a = ap.parse_args()

questions = yaml.safe_load(Path(a.questions).read_text(encoding="utf-8"))
# The director questions name ECOLE_0005: replace it by a school of THIS Gold with enough teams and a type
school = a.school or get_backend().query(
    "SELECT f.school_pseudo FROM gold.fact_performance_equipe f JOIN gold.dim_etablissement e ON e.school_pseudo = f.school_pseudo "
    "WHERE e.type_etablissement IS NOT NULL GROUP BY f.school_pseudo HAVING COUNT(f.score_total) >= 5 "
    "ORDER BY COUNT(*) DESC, f.school_pseudo LIMIT 1").iloc[0, 0]
print(f"School used in the director questions: {school}", flush=True)
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
analyst = AnalystAgent(run_id="eval", gold_description=describe_gold(agent="analyst"))
judge = EvaluatorAgent(run_id="eval")
rows, todo = [], []
for q in questions:
    if a.only and q["id"] not in a.only:
        continue
    q["question"] = q["question"].replace("ECOLE_0005", school)
    sql_file = ROOT / "eval" / "expected" / f"{q['id']}.sql"
    expected = None
    if q.get("must_refuse"):
        expected = None
    elif sql_file.exists():
        expected = get_backend().query(sql_file.read_text(encoding="utf-8").replace("ECOLE_0005", school))
    else:
        print(f"{q['id']}: no hand-written SQL yet ({sql_file.name}), skipped")
        continue
    try:
        out = analyst.answer(q["question"])
    except Exception as e:      # one failure must not lose the other answers
        out = {"answer": f"model error: {e}", "sql": None, "result": None, "refused": False}
    v = judge.evaluate(q["question"], out, expected, explain=False)     # verdict by code, sentence added at the end
    todo.append((q["question"], out, expected))
    print(f"{q['id']}: {v['verdict']}", flush=True)
    rows.append({"id": q["id"], "profile": q["profile"], "question": q["question"], "verdict": v["verdict"],
                 "note": v["note"], "analyst_sql": out["sql"], "answer": out["answer"][:400]})
    pd.DataFrame(rows).to_csv(a.out, index=False)       # saved after each question
unload("reasoner")      # the judge is another model: one at a time in memory
for row, (question, out, expected) in zip(rows, todo):
    if row["verdict"] != "correct":
        row["note"] = judge.evaluate(question, out, expected)["note"]
df = pd.DataFrame(rows)
df.to_csv(a.out, index=False)
print(df[["id", "profile", "verdict"]].to_string(index=False))
print(df["verdict"].value_counts().to_string())
