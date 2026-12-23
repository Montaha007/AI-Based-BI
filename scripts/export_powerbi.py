"""Writes the Gold data with the table and column names of the BI 2026 Power BI model, so the measures of
powerbi/dax/measures_to_paste.dax work as they are. Codes only. A place with fewer than 5 schools is shown as
"Autres (moins de 5 établissements)": alone, it could reveal a school (k >= 5 rule).

  python scripts/export_powerbi.py          # writes data/gold_export/powerbi/*.csv
"""
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aibi.config import env  # noqa: E402

OTHER = "'Autres (moins de 5 établissements)'"
TABLES = {
    "Fact_Performance": """SELECT p.id_candidat, p.id_equipe, p.school_pseudo AS Cle_etab, p.annee AS Annee, t.task AS Task,
        t.score_task AS Score_task, e.score_total AS Score_Total_equipe
        FROM gold.fact_participation p JOIN gold.fact_performance_equipe e USING (id_equipe, annee)
        LEFT JOIN gold.fact_performance_task t USING (id_equipe, annee)""",
    "Fact_Competence": """SELECT id_candidat, school_pseudo AS Cle_etab, competence_id AS Id_competence, annee AS Annee,
        score AS Score_competence FROM gold.fact_competence""",
    "Fact_Connectivite": """SELECT school_pseudo AS Cle_etab, annee AS Annee, connexion AS Connexion, couverture AS Couverture,
        qualification AS Qualification, CASE WHEN information_insuffisante = 1 THEN 'Non renseigné'
        WHEN etat_connectivite = 'bonne' THEN 'Bonne' ELSE 'Mauvaise' END AS Etat_affiche,
        CASE WHEN etat_connectivite = 'bonne' THEN 'Bonne' ELSE 'Mauvaise' END AS Etat_connectivite,
        est_impute AS Est_impute, methode_imputation AS Methode_imputation FROM gold.fact_connectivite""",
    "Dim_Etablissement": f"""SELECT school_pseudo AS Cle_etab, school_pseudo AS Libelle, type_etablissement AS Type_etablissement,
        CASE WHEN COUNT(*) OVER (PARTITION BY region) >= 5 THEN region ELSE {OTHER} END AS Region,
        CASE WHEN gouvernorat IS NULL THEN 'Non apparié' WHEN COUNT(*) OVER (PARTITION BY gouvernorat) >= 5 THEN gouvernorat
        ELSE {OTHER} END AS Gouvernorat, etat_historique AS Etat_historique, est_impute AS Est_impute FROM gold.dim_etablissement""",
    "Dim_Task": "SELECT task AS Task, points_max AS Points_max FROM gold.dim_task",
    "Dim_Competence": """SELECT competence_id AS Id_competence, ct AS Competence, sr_sub AS Sous_competence_SR,
        sr_category AS Categorie_SR FROM gold.dim_competence""",
}
con = duckdb.connect(str(ROOT / env("AIBI_DUCKDB_PATH")), read_only=True)
out = ROOT / "data" / "gold_export" / "powerbi"
out.mkdir(parents=True, exist_ok=True)
for name, sql in TABLES.items():
    df = con.execute(sql).df()
    df.to_csv(out / f"{name}.csv", index=False, encoding="utf-8-sig")
    print(f"{name}.csv: {len(df)} rows")
