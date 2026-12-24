"""DAX tester (BR5): runs the 10 measures inside Power BI Desktop and compares each one with its SQL value,
in total AND under filters: by year, by region, by school type and for each school alone.

Why filters: a wrong measure can still give the right total. Example: "Nb Etab a Accompagner" with the average of the
selected schools instead of the national one gives the same total, and even the same bars by school. It is only wrong
once a school is chosen in a slicer. So each region, school type and school is tested twice: as the groups of a visual
("by ...") and as the choice of a slicer ("slicer: ...").
To show that the tester sees such errors, it also runs four measures that are wrong on purpose.

  1. open the .pbix in Power BI Desktop (Windows), wait until the figures appear
  2. python scripts/dax_tester.py --db data/kit/aibi.duckdb --out evidence/dax_tester.csv

Only counts are written, no value of a school or of a small group. Same value as the SQL = same calculation. It does
not prove that the definition of the KPI is the right one: a person decides that.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb
import pandas as pd
from unidecode import unidecode

ROOT = Path(__file__).resolve().parents[1]
E = "JOIN gold.dim_etablissement e ON e.school_pseudo = f.school_pseudo"

# KPI -> (Power BI table that holds Annee, Gold table, SQL expression)
KPIS = {
    "Nb Candidats": ("Fact_Performance", "fact_participation", "COUNT(DISTINCT f.id_candidat)"),
    "Nb Equipes": ("Fact_Performance", "fact_performance_equipe", "COUNT(DISTINCT f.id_equipe)"),
    "Score Moyen Equipe": ("Fact_Performance", "fact_performance_equipe", "AVG(f.score_total)"),
    "Nb Etab a Accompagner": ("Fact_Performance", None, None),
    "Score Moyen Competence": ("Fact_Competence", "fact_competence", "AVG(f.score)"),
    "Taux Reussite Task": ("Fact_Performance", "fact_performance_task", "SUM(f.score_task) / SUM(t.points_max)"),
    "Taux Score Zero": ("Fact_Performance", "fact_performance_task", "AVG(CASE WHEN f.score_task = 0 THEN 1.0 ELSE 0.0 END)"),
    "Nb Etablissements": ("Fact_Connectivite", "fact_connectivite", "COUNT(DISTINCT f.school_pseudo)"),
    "Lignes Bonne Connectivite": ("Fact_Connectivite", "fact_connectivite", "AVG(CASE WHEN f.etat_connectivite = 'bonne' THEN 1.0 ELSE 0.0 END)"),
    "Part Imputee": ("Fact_Connectivite", "fact_connectivite", "AVG(CASE WHEN f.est_impute THEN 1.0 ELSE 0.0 END)"),
}
# cut -> (SQL column, DAX column; None = the Annee column of the fact table)
CUTS = {
    "total": ("'all'", ""),
    "by year": ("CAST(f.annee AS VARCHAR)", None),
    "by region": ("e.region", "Dim_Etablissement[Region]"),
    "by type": ("e.type_etablissement", "Dim_Etablissement[Type_etablissement]"),
    "by school": ("e.school_pseudo", "Dim_Etablissement[Cle_etab]"),
}
CUTS |= {c.replace("by ", "slicer: "): v for c, v in CUTS.items() if v[1]}
# wrong on purpose: name -> (KPI it imitates, DAX)
WRONG = {
    "WRONG average of the selection": ("Nb Etab a Accompagner", """VAR nat = CALCULATE ( [Score Moyen Equipe], ALLSELECTED ( Dim_Etablissement ) )
      RETURN COUNTROWS ( FILTER ( VALUES ( Dim_Etablissement[Cle_etab] ), NOT ISBLANK ( [Score Moyen Equipe] ) && [Score Moyen Equipe] < 0.85 * nat ) )"""),
    "WRONG one value per row, not per team": ("Score Moyen Equipe", "AVERAGE ( Fact_Performance[Score_Total_equipe] )"),
    "WRONG members of a team counted twice": ("Taux Reussite Task", "DIVIDE ( SUM ( Fact_Performance[Score_task] ), SUMX ( Fact_Performance, RELATED ( Dim_Task[Points_max] ) ) )"),
    "WRONG denominator ignores the filters": ("Lignes Bonne Connectivite", """DIVIDE ( CALCULATE ( COUNTROWS ( Fact_Connectivite ), Fact_Connectivite[Etat_connectivite] = "Bonne" ),
      CALCULATE ( COUNTROWS ( Fact_Connectivite ), ALL ( Dim_Etablissement ), ALL ( Fact_Connectivite ) ) )"""),
}

PS = r"""param([string]$in, [string]$out)
$ErrorActionPreference = 'Stop'
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\Microsoft Power BI Desktop\bin\Microsoft.PowerBI.AdomdClient.dll")
$m = Get-Process msmdsrv | Sort-Object StartTime | Select-Object -Last 1
$port = (Get-NetTCPConnection -OwningProcess $m.Id -State Listen | Select-Object -First 1).LocalPort
$c = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection "Data Source=localhost:$port"
$c.Open(); $all = @()
foreach ($q in (Get-Content $in -Raw -Encoding UTF8 | ConvertFrom-Json)) {
  $cmd = $c.CreateCommand(); $cmd.CommandText = $q.dax; $rows = @()
  $r = $cmd.ExecuteReader()
  while ($r.Read()) { $rows += ,@([string]$r.GetValue(0), $(if ($r.IsDBNull(1)) { $null } else { [double]$r.GetValue(1) })) }
  $r.Close(); $all += [pscustomobject]@{ id = $q.id; rows = $rows }
}
$c.Close(); ConvertTo-Json $all -Depth 5 -Compress | Out-File $out -Encoding utf8
"""


def dax_query(measure: str, fact: str, cut: str, define: str = "", values: list[str] = ()) -> str:
    col = CUTS[cut][1]
    if cut.startswith("slicer"):
        one = [f'CALCULATETABLE ( ROW ( "g", "{v}", "v", [{measure}] ), {col} = "{v}" )' for v in values]
        return f"{define}EVALUATE UNION ( {', '.join(one)} )"
    if cut == "total":
        return f'{define}EVALUATE ROW ( "g", "all", "v", [{measure}] )'
    return f'{define}EVALUATE SUMMARIZECOLUMNS ( {col or fact + "[Annee]"}, "v", [{measure}] )'


def run_dax(queries: list[dict]) -> dict[str, dict]:
    """Runs the queries in the open Power BI Desktop: {id: {group: value}}."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "q.json").write_text(json.dumps(queries), encoding="utf-8")
        (t / "run.ps1").write_text(PS, encoding="utf-8-sig")
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(t / "run.ps1"),
                        str(t / "q.json"), str(t / "r.json")], check=True)
        return {r["id"]: dict(r["rows"] or []) for r in json.loads((t / "r.json").read_text(encoding="utf-8-sig"))}


def sql_query(kpi: str, cut: str) -> str:
    g = CUTS[cut][0]
    if kpi == "Nb Etab a Accompagner":     # the limit is national; with a year filter, national for that year
        nat = "WHERE n.annee = s.annee" if cut == "by year" else ""
        year = ", f.annee" if cut == "by year" else ""
        return f"""SELECT g, COUNT(*) FROM (SELECT {g} AS g, f.school_pseudo{year}, AVG(f.score_total) AS v
            FROM gold.fact_performance_equipe f {E} GROUP BY 1, 2{', 3' if year else ''}) s
            WHERE s.v < 0.85 * (SELECT AVG(n.score_total) FROM gold.fact_performance_equipe n {nat}) GROUP BY g"""
    _, table, expr = KPIS[kpi]
    task = "JOIN gold.dim_task t ON t.task = f.task" if "t.points_max" in expr else ""
    return f"SELECT {g} AS g, {expr} FROM gold.{table} f {E} {task} GROUP BY 1"


def label(v) -> str:
    """The report shows "Lycée" where Gold holds "lycee": same group, other spelling."""
    return unidecode(str(v)).lower()


def compare(sql: dict, dax: dict) -> tuple[int, int]:
    """(groups compared, groups that differ). A blank in Power BI and no row in SQL both mean "nothing"."""
    keys = {k for k, v in sql.items() if v} | {k for k, v in dax.items() if v}
    bad = sum(1 for k in keys if abs((sql.get(k) or 0) - (dax.get(k) or 0)) > 1e-9 * max(1, abs(sql.get(k) or 0)))
    return len(set(sql) | set(dax)), bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "data" / "kit" / "aibi.duckdb"))
    ap.add_argument("--out", default=str(ROOT / "evidence" / "dax_tester.csv"))
    a = ap.parse_args()
    todo = [(k, k, "") for k in KPIS] + [(n, k, f"DEFINE MEASURE Fact_Performance[{n}] = {d}\n") for n, (k, d) in WRONG.items()]
    # the choices of the slicers, spelled as in the report
    choices = run_dax([{"id": c, "dax": f"EVALUATE SUMMARIZECOLUMNS ( {CUTS[c][1]}, \"n\", COUNTROWS ( Dim_Etablissement ) )"}
                       for c in CUTS if c.startswith("slicer")])
    got = run_dax([{"id": f"{n}|{cut}", "dax": dax_query(n, KPIS[k][0], cut, define, list(choices.get(cut, {})))}
                   for n, k, define in todo for cut in CUTS])
    got = {q: {label(k): v for k, v in rows.items()} for q, rows in got.items()}
    con = duckdb.connect(a.db, read_only=True)
    rows = []
    for name, kpi, define in todo:
        for cut in CUTS:
            n, bad = compare({label(k): v for k, v in con.execute(sql_query(kpi, cut)).fetchall()}, got[f"{name}|{cut}"])
            rows.append({"measure": name, "compared_with": kpi, "cut": cut, "groups": n, "different": bad,
                         "result": "same" if bad == 0 else "DIFFERENT", "wrong_on_purpose": bool(define)})
    df = pd.DataFrame(rows)
    df.to_csv(a.out, index=False)
    print(df.pivot(index="measure", columns="cut", values="different")[list(CUTS)].loc[[t[0] for t in todo]].to_string())
    print("groups compared:", df.groupby("cut")["groups"].max()[list(CUTS)].to_dict())
    right, wrong = df[~df.wrong_on_purpose], df[df.wrong_on_purpose]
    seen = wrong[wrong.different > 0].measure.nunique()
    print(f"{(right.different == 0).sum()}/{len(right)} checks of the real measures agree with the SQL. "
          f"{seen}/{len(WRONG)} wrong measures caught.")
    return int((right.different > 0).any() or seen < len(WRONG))


if __name__ == "__main__":
    sys.exit(main())
