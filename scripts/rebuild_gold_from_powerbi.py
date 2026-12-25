"""Rebuilds the Gold tables in DuckDB from the six Power BI files (export_powerbi.py), for a PC that has the
Power BI kit but not the source files. The analyst evaluation, the bypass tests and the score experiment then run.

  python scripts/rebuild_gold_from_powerbi.py --src ../data --db data/kit/aibi.duckdb

Same rows and same KPIs as the original Gold, with three differences:
- a region or governorate with fewer than 5 schools is already grouped as "Autres (moins de 5 établissements)";
- nombre_equipe is the number of candidates found per team (the original column is not in the files);
- pays is empty (not in the files).
"""
import argparse
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aibi.config import contracts  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True, help="folder with the six CSV files")
ap.add_argument("--db", default="data/kit/aibi.duckdb")
a = ap.parse_args()
db = ROOT / a.db
db.parent.mkdir(parents=True, exist_ok=True)
db.unlink(missing_ok=True)

con = duckdb.connect(str(db))
for layer in ("bronze", "silver", "gold", "ops"):
    con.execute(f"CREATE SCHEMA {layer}")
for name in ("Fact_Performance", "Fact_Competence", "Fact_Connectivite", "Dim_Etablissement", "Dim_Task", "Dim_Competence"):
    # everything as text first: 18-digit ids must not become numbers
    con.execute(f"CREATE TEMP TABLE {name} AS SELECT * FROM read_csv(?, header = true, all_varchar = true)",
                [str(Path(a.src) / f"{name}.csv")])
con.execute("CREATE TEMP TABLE ref AS SELECT * FROM read_csv(?, header = true, all_varchar = true)",
            [str(ROOT / "config" / "competence_ref.csv")])

GOLD = {
    "dim_etablissement": """SELECT d.Cle_etab AS school_pseudo, d.Region AS region,
            NULLIF(d.Gouvernorat, 'Non apparié') AS gouvernorat, CAST(NULL AS VARCHAR) AS pays, d.Type_etablissement AS type_etablissement,
            c.annee AS annee_connectivite_reference, d.Etat_historique AS etat_historique, CAST(d.Est_impute AS BOOLEAN) AS est_impute
        FROM Dim_Etablissement d LEFT JOIN (SELECT Cle_etab, MAX(CAST(Annee AS INT)) AS annee FROM Fact_Connectivite GROUP BY 1) c
        USING (Cle_etab)""",
    "dim_equipe": "SELECT id_equipe, CAST(COUNT(DISTINCT id_candidat) AS INT) AS nombre_equipe FROM Fact_Performance GROUP BY 1",
    "dim_candidat": "SELECT DISTINCT id_candidat FROM Fact_Performance",
    "dim_task": "SELECT Task AS task, CAST(CAST(Points_max AS DOUBLE) AS INT) AS points_max FROM Dim_Task",
    "dim_temps": """SELECT DISTINCT CAST(Annee AS INT) AS annee FROM Fact_Performance
        UNION SELECT DISTINCT CAST(Annee AS INT) FROM Fact_Connectivite""",
    # the category is empty ("nan") for two competencies in the files of 23 December: taken from config/competence_ref.csv
    "dim_competence": """SELECT CAST(d.Id_competence AS INT) AS competence_id, d.Competence AS ct, d.Sous_competence_SR AS sr_sub,
        COALESCE(NULLIF(d.Categorie_SR, 'nan'), r.sr_category) AS sr_category
        FROM Dim_Competence d LEFT JOIN ref r ON r.competence_id = d.Id_competence""",
    "fact_participation": """SELECT id_candidat, MAX(id_equipe) AS id_equipe, MAX(Cle_etab) AS school_pseudo, CAST(Annee AS INT) AS annee
        FROM Fact_Performance GROUP BY id_candidat, Annee""",
    "fact_performance_equipe": """SELECT id_equipe, CAST(Annee AS INT) AS annee, MAX(Cle_etab) AS school_pseudo,
        MAX(CAST(Score_Total_equipe AS DOUBLE)) AS score_total FROM Fact_Performance GROUP BY id_equipe, Annee""",
    "fact_performance_task": """SELECT id_equipe, Task AS task, CAST(Annee AS INT) AS annee, MAX(Cle_etab) AS school_pseudo,
        MAX(CAST(Score_task AS DOUBLE)) AS score_task FROM Fact_Performance WHERE Task IS NOT NULL GROUP BY id_equipe, Task, Annee""",
    "fact_competence": """SELECT f.id_candidat, CAST(f.Id_competence AS INT) AS competence_id, CAST(f.Annee AS INT) AS annee, p.id_equipe,
        f.Cle_etab AS school_pseudo, CAST(f.Score_competence AS DOUBLE) AS score
        FROM Fact_Competence f LEFT JOIN (SELECT id_candidat, MAX(id_equipe) AS id_equipe FROM Fact_Performance GROUP BY 1) p USING (id_candidat)""",
    "fact_connectivite": """SELECT f.Cle_etab AS school_pseudo, CAST(f.Annee AS INT) AS annee, NULLIF(d.Gouvernorat, 'Non apparié') AS gouvernorat,
        f.Connexion AS connexion, f.Couverture AS couverture, f.Qualification AS qualification, lower(f.Etat_connectivite) AS etat_connectivite,
        CASE WHEN f.Etat_affiche = 'Non renseigné' THEN 1 ELSE 0 END AS information_insuffisante,
        CAST(f.Est_impute AS BOOLEAN) AS est_impute, f.Methode_imputation AS methode_imputation
        FROM Fact_Connectivite f LEFT JOIN Dim_Etablissement d USING (Cle_etab)""",
}
for table, sql in GOLD.items():
    con.execute(f"CREATE TABLE gold.{table} AS {sql}")
    want = contracts()["gold"][table]["columns"]
    got = [c[0] for c in con.execute(f"DESCRIBE gold.{table}").fetchall()]
    if sorted(got) != sorted(want):
        sys.exit(f"{table}: columns {got}, the contract asks for {want}")
    print(f"gold.{table}: {con.execute(f'SELECT COUNT(*) FROM gold.{table}').fetchone()[0]} rows")
print("\nKPI values (must be those of the original Gold):")
for k in contracts()["kpis"]:
    print(f"  {k['name']}: {round(float(con.execute(k['reference_sql']).fetchone()[0]), 4)}")
con.close()
