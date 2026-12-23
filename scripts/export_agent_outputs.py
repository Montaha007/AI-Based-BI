"""Writes one readable file per agent for one run, from logs/ (coded data only, no school names).
  python scripts/export_agent_outputs.py --run-id 20261223-141048-1d4a08
"""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--run-id", required=True)
ap.add_argument("--answers", default="logs/eval_real_data.csv")
a = ap.parse_args()
out = ROOT / "agent_outputs"
out.mkdir(exist_ok=True)
logs = ROOT / "logs"
rows = [json.loads(x) for x in (logs / "agent_log.jsonl").open(encoding="utf-8")]
rows = [r for r in rows if r["run_id"] == a.run_id]


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        data = list(csv.reader(f))
    line = lambda r: "| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in r) + " |"  # noqa: E731
    return "\n".join([line(data[0]), "|" + " --- |" * len(data[0])] + [line(r) for r in data[1:]])


FILES = [("ingestion", "1_ingestion", []), ("quality", "2_quality", ["anomalies"]),
         ("imputation", "3_imputation", ["imputation_choice", "imputation_results"]),
         ("gold_modeling", "4_gold_modeling", []), ("kpi_dax", "5_kpi_dax", ["kpi_checks"])]
for agent, name, extra in FILES:
    mine = [r for r in rows if r["agent"] == agent]
    if not mine:
        continue
    t = [f"# Agent: {agent}", f"Run {a.run_id}. In time order: what the model answered, then what the code decided.",
         "`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.\n"]
    for r in mine:
        t.append(f"## {r['step']}  ({r['status']}, {r['ts'][11:]})")
        body = str(r["output_summary"] or "").strip()
        t.append(body if body.startswith("```") else f"```text\n{body}\n```")
        if r["error"]:
            t.append(f"Error: `{str(r['error'])[:600]}`")
        t.append("")
    for e in extra:
        for f in sorted(logs.glob(f"{e}_{a.run_id}*.csv")):
            t += [f"## Result file: {f.name}", table(f), ""]
    (out / f"{name}.md").write_text("\n".join(t), encoding="utf-8")
    print(f"{name}.md: {len(mine)} steps")

ans = ROOT / a.answers
if ans.exists():
    t = ["# Agents: analyst and evaluator", f"From `{a.answers}`: question, SQL and answer of the analyst, then the verdict.\n"]
    with ans.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            t += [f"## {r['id']} ({r['profile']}): {r['verdict']}", f"**Question:** {r['question']}", "",
                  f"```sql\n{r['analyst_sql']}\n```", f"**Answer:** {r['answer']}", "", f"**Evaluator:** {r['note']}", ""]
    (out / "6_analyst_and_evaluator.md").write_text("\n".join(t), encoding="utf-8")
    print("6_analyst_and_evaluator.md")
