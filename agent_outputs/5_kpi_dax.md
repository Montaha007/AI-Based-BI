# Agent: kpi_dax
Run 20261223-141048-1d4a08. In time order: what the model answered, then what the code decided.
`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.

## propose_kpi:Nb Candidats  (ok, 15:16:07)
```json
{
  "check_sql": "SELECT COUNT(DISTINCT id_candidat) AS Nb_Candidats FROM gold.fact_participation WHERE annee = 2018",
  "dax": "CALCULATE(COUNT(DISTINCT [id_candidat]), FILTER(gold.fact_participation, gold.fact_participation[annee] = 2018))"
}
```

## propose_kpi:Nb Candidats: check  (rejected, 15:16:07)
```text
rejected
```
Error: `ValueError: The DAX uses table fact_participation, which is not in the Power BI model ['Fact_Performance', 'Fact_Competence', 'Fact_Connectivite', 'Dim_Etablissement', 'Dim_Task']`

## propose_kpi:Nb Candidats (retry 1)  (ok, 15:16:25)
```json
{
  "check_sql": "SELECT COUNT(DISTINCT id_candidat) AS Nb_Candidats FROM gold.fact_participation WHERE annee = 2018",
  "dax": "SUMX(Fact_Performance, IF(MAX(Fact_Performance[Score_Total_equipe]) = Fact_Performance[Score_Total_equipe], 1, 0))"
}
```

## propose_kpi:Nb Candidats: check  (ok, 15:16:26)
```text
accepted
```

## propose_kpi:Nb Equipes  (ok, 15:16:48)
```json
{
  "check_sql": "SELECT COUNT(DISTINCT id_equipe) AS Nb_Equipes FROM gold.fact_performance_equipe WHERE annee = 2018",
  "dax": "SUMX(DISTINCT Fact_Performance[id_equipe], 1)"
}
```

## propose_kpi:Nb Equipes: check  (ok, 15:16:48)
```text
accepted
```

## propose_kpi:Score Moyen Equipe  (ok, 15:17:09)
```json
{
  "check_sql": "SELECT MAX(score_total) AS score_moyen_equipe FROM gold.fact_performance_equipe",
  "dax": "MAX(Score_Total_equipe)"
}
```

## propose_kpi:Score Moyen Equipe: check  (rejected, 15:17:11)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: THE average score. Average of the team totals, one value per team (missing totals ignored).`

## propose_kpi:Score Moyen Equipe (retry 1)  (ok, 15:17:25)
```json
{
  "check_sql": "SELECT MAX(score_total) AS score_moyen_equipe FROM gold.fact_performance_equipe",
  "dax": "[Score Moyen Equipe]"
}
```

## propose_kpi:Score Moyen Equipe: check  (rejected, 15:17:25)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: THE average score. Average of the team totals, one value per team (missing totals ignored).`

## propose_kpi:Score Moyen Equipe (retry 2)  (ok, 15:17:40)
```json
{
  "check_sql": "SELECT MAX(score_total) AS score_moyen_equipe FROM gold.fact_performance_equipe GROUP BY id_equipe",
  "dax": "AVERAGE(T1.score_total)"
}
```

## propose_kpi:Score Moyen Equipe: check  (rejected, 15:17:40)
```text
rejected
```
Error: `ValueError: check_sql must return one row and one column, it returns 4301 x 1`

## propose_kpi:Score Moyen Equipe: check  (fallback, 15:17:40)
```text
human-written reference used
```

## propose_kpi:Nb Etab a Accompagner  (ok, 15:18:31)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN AVG(score_total) < 0.85 * (SELECT AVG(score_total) FROM gold.fact_performance_equipe) THEN 1 ELSE 0 END) AS Nb_Etab_a_Accompagner FROM gold.fact_performance_equipe",
  "dax": "DIVIDE(COUNTROWS(FILTER(Fact_Performance, Fact_Performance[Score_Total_equipe] < 0.85 * (AVERAGE(Fact_Performance[Score_Total_equipe])))), COUNTROWS(Fact_Performance))"
}
```

## propose_kpi:Nb Etab a Accompagner: check  (rejected, 15:18:32)
```text
rejected
```
Error: `BinderException: Binder Error: aggregate function calls cannot be nested

LINE 1: SELECT MAX(CASE WHEN AVG(score_total) < 0.85 * (SELECT AVG(score_total) FROM...
                             ^^^^^^^^^^^^^^^^`

## propose_kpi:Nb Etab a Accompagner (retry 1)  (ok, 15:19:01)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN AVG(score_total) < 0.85 * (SELECT AVG(score_total) FROM gold.fact_performance_equipe) THEN 1 ELSE 0 END) AS Nb_Etab_a_Accompagner FROM gold.fact_performance_equipe",
  "dax": "DIVIDE(COUNTROWS(FILTER(Fact_Performance, Fact_Performance[Score_Total_equipe] < 0.85 * [Score Moyen Equipe])), COUNTROWS(Fact_Performance))"
}
```

## propose_kpi:Nb Etab a Accompagner: check  (rejected, 15:19:01)
```text
rejected
```
Error: `BinderException: Binder Error: aggregate function calls cannot be nested

LINE 1: SELECT MAX(CASE WHEN AVG(score_total) < 0.85 * (SELECT AVG(score_total) FROM...
                             ^^^^^^^^^^^^^^^^`

## propose_kpi:Nb Etab a Accompagner (retry 2)  (ok, 15:19:14)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN AVG(score_total) < 0.85 * (SELECT AVG(score_total) FROM gold.fact_performance_equipe) THEN 1 ELSE 0 END) AS Nb_Etab_a_Accompagner",
  "dax": "[Nb Candidats]"
}
```

## propose_kpi:Nb Etab a Accompagner: check  (rejected, 15:19:14)
```text
rejected
```
Error: `BinderException: Binder Error: aggregate function calls cannot be nested

LINE 1: SELECT MAX(CASE WHEN AVG(score_total) < 0.85 * (SELECT AVG(score_total) FROM...
                             ^^^^^^^^^^^^^^^^`

## propose_kpi:Nb Etab a Accompagner: check  (fallback, 15:19:14)
```text
human-written reference used
```

## propose_kpi:Score Moyen Competence  (ok, 15:19:38)
```json
{
  "check_sql": "SELECT MAX(score) AS score_moyen_competence FROM gold.fact_competence",
  "dax": "[Score Moyen Competence]"
}
```

## propose_kpi:Score Moyen Competence: check  (rejected, 15:19:38)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Average competency score over all candidates and competencies.`

## propose_kpi:Score Moyen Competence (retry 1)  (ok, 15:19:52)
```json
{
  "check_sql": "SELECT MAX(score) / COUNT(DISTINCT id_candidat) AS Score_Moyen_Competence FROM gold.fact_competence WHERE annee = 2018",
  "dax": "DIVIDE(MAX(Table[Score]), COUNT(DISTINCT Table[id_candidat]))"
}
```

## propose_kpi:Score Moyen Competence: check  (rejected, 15:19:53)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Average competency score over all candidates and competencies.`

## propose_kpi:Score Moyen Competence (retry 2)  (ok, 15:20:10)
```json
{
  "check_sql": "SELECT MAX(T1.score) / COUNT(DISTINCT T1.id_candidat) AS avg_competency_score FROM gold.fact_competence AS T1 INNER JOIN gold.dim_etablissement AS T2 ON T1.school_pseudo = T2.Cle_etab",
  "dax": "DIVIDE(MAX(Fact_Competence[Score_competence]), COUNT(DISTINCT Fact_Competence[id_candidat]))"
}
```

## propose_kpi:Score Moyen Competence: check  (rejected, 15:20:11)
```text
rejected
```
Error: `BinderException: Binder Error: Table "T2" does not have a column named "Cle_etab"

Candidate bindings: : "type_etablissement"

LINE 1: ... INNER JOIN gold.dim_etablissement AS T2 ON T1.school_pseudo = T2.Cle_etab
                                                                          ^^^^^^^^^^^`

## propose_kpi:Score Moyen Competence: check  (fallback, 15:20:11)
```text
human-written reference used
```

## propose_kpi:Taux Reussite Task  (ok, 15:20:42)
```json
{
  "check_sql": "SELECT MAX(T2.points_max) / SUM(T1.score_task) AS Taux_Reussite_Task FROM gold.fact_performance_task AS T1 INNER JOIN gold.dim_task AS T2 ON T1.task = T2.task",
  "dax": "DIVIDE(MAX(Table2[Points_max]), SUM(Table1[Score_task]))"
}
```

## propose_kpi:Taux Reussite Task: check  (rejected, 15:20:42)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Sum of the task scores divided by the sum of the maximum points of the tasks attempted (between 0 and 1).`

## propose_kpi:Taux Reussite Task (retry 1)  (ok, 15:20:56)
```json
{
  "check_sql": "SELECT MAX(T1.score_task) / SUM(T2.points_max) AS Taux_Reussite_Task FROM gold.fact_performance_task AS T1 INNER JOIN gold.dim_task AS T2 ON T1.task = T2.task",
  "dax": "DIVIDE(MAX(T1.score_task), SUM(T2.points_max))"
}
```

## propose_kpi:Taux Reussite Task: check  (rejected, 15:20:56)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Sum of the task scores divided by the sum of the maximum points of the tasks attempted (between 0 and 1).`

## propose_kpi:Taux Reussite Task (retry 2)  (ok, 15:21:13)
```json
{
  "check_sql": "SELECT SUM(T1.score_task) / SUM(T2.points_max) AS taux_reussite_task FROM gold.fact_performance_task AS T1 INNER JOIN gold.dim_task AS T2 ON T1.task = T2.task WHERE T1.annee = 2018",
  "dax": "DIVIDE(SUM(Fact_Performance[Score_task]), SUM(Dim_Task[Points_max]))"
}
```

## propose_kpi:Taux Reussite Task: check  (ok, 15:21:13)
```text
accepted
```

## propose_kpi:Taux Score Zero  (ok, 15:21:42)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN score_task = 0 THEN 1 ELSE 0 END) / COUNT(*) AS Taux_Score_Zero FROM gold.fact_performance_task",
  "dax": "DIVIDE(COUNTX(Fact_Performance, Fact_Performance[Score_task] = 0), COUNTROWS(Fact_Performance))"
}
```

## propose_kpi:Taux Score Zero: check  (rejected, 15:21:42)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of task scores equal to 0 (between 0 and 1).`

## propose_kpi:Taux Score Zero (retry 1)  (ok, 15:21:58)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN score_task = 0 THEN 1 ELSE 0 END) / COUNT(*) AS taux_score_zero FROM gold.fact_performance_task",
  "dax": "DIVIDE(COUNTROWS(FILTER(Fact_Performance, Fact_Performance[Score_task] = 0)), COUNTROWS(Fact_Performance))"
}
```

## propose_kpi:Taux Score Zero: check  (rejected, 15:21:58)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of task scores equal to 0 (between 0 and 1).`

## propose_kpi:Taux Score Zero (retry 2)  (ok, 15:22:15)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN score_task = 0 THEN 1 ELSE 0 END) / COUNT(*) AS taux_score_zero FROM gold.fact_performance_task",
  "dax": "DIVIDE(COUNTROWS(FILTER(gold.fact_performance_task, gold.fact_performance_task.score_task = 0)), COUNTROWS(gold.fact_performance_task))"
}
```

## propose_kpi:Taux Score Zero: check  (rejected, 15:22:15)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of task scores equal to 0 (between 0 and 1).`

## propose_kpi:Taux Score Zero: check  (fallback, 15:22:15)
```text
human-written reference used
```

## propose_kpi:Nb Etablissements  (ok, 15:22:42)
```json
{
  "check_sql": "SELECT COUNT(DISTINCT school_pseudo) AS Nb_Etablissements FROM gold.fact_connectivite",
  "dax": "SUMX(DISTINCT Fact_Connectivite[Connexion], 1)"
}
```

## propose_kpi:Nb Etablissements: check  (ok, 15:22:42)
```text
accepted
```

## propose_kpi:Lignes Bonne Connectivite  (ok, 15:23:17)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN etat_connectivite = 'bonne' THEN 1 ELSE 0 END) / COUNT(*) AS lignes_bonne_connectivite FROM gold.fact_connectivite",
  "dax": "DIVIDE(COUNTROWS(FILTER(Fact_Connectivite, Fact_Connectivite.etat_connectivite = \"bonne\")), COUNTROWS(Fact_Connectivite))"
}
```

## propose_kpi:Lignes Bonne Connectivite: check  (rejected, 15:23:17)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of the rows of the connectivity fact whose etat_connectivite is 'bonne' (between 0 and 1).`

## propose_kpi:Lignes Bonne Connectivite (retry 1)  (ok, 15:23:35)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN etat_connectivite = 'bonne' THEN 1 ELSE 0 END) / COUNT(*) AS lignes_bonne_connectivite FROM gold.fact_connectivite",
  "dax": "DIVIDE(COUNTROWS(FILTER(Fact_Connectivite, Fact_Connectivite.etat_connectivite = \"bonne\")), COUNTROWS(Fact_Connectivite))"
}
```

## propose_kpi:Lignes Bonne Connectivite: check  (rejected, 15:23:35)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of the rows of the connectivity fact whose etat_connectivite is 'bonne' (between 0 and 1).`

## propose_kpi:Lignes Bonne Connectivite (retry 2)  (ok, 15:23:47)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN etat_connectivite = 'bonne' THEN 1 ELSE 0 END) / COUNT(*) AS lignes_bonne_connectivite FROM gold.fact_connectivite",
  "dax": "[Lignes Bonne Connectivite]"
}
```

## propose_kpi:Lignes Bonne Connectivite: check  (rejected, 15:23:47)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of the rows of the connectivity fact whose etat_connectivite is 'bonne' (between 0 and 1).`

## propose_kpi:Lignes Bonne Connectivite: check  (fallback, 15:23:47)
```text
human-written reference used
```

## propose_kpi:Part Imputee  (ok, 15:24:28)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN est_impute THEN 1 ELSE 0 END) / COUNT(*) AS Part_Imputee FROM gold.fact_connectivite",
  "dax": "DIVIDE(MAX(CASE WHEN est_impute THEN 1 ELSE 0 END), COUNT(*))"
}
```

## propose_kpi:Part Imputee: check  (rejected, 15:24:28)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of the rows of the connectivity fact where est_impute is TRUE (between 0 and 1).`

## propose_kpi:Part Imputee (retry 1)  (ok, 15:24:47)
```json
{
  "check_sql": "SELECT MAX(CASE WHEN est_impute THEN 1 ELSE 0 END) / COUNT(*) AS Part_Imputee FROM gold.fact_connectivite",
  "dax": "DIVIDE(MAX(CASE WHEN est_impute THEN 1 ELSE 0 END), COUNT(*))"
}
```

## propose_kpi:Part Imputee: check  (rejected, 15:24:47)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of the rows of the connectivity fact where est_impute is TRUE (between 0 and 1).`

## propose_kpi:Part Imputee (retry 2)  (ok, 15:25:01)
```json
{
  "check_sql": "SELECT COUNT(*) / SUM(CASE WHEN est_impute = TRUE THEN 1 ELSE 0 END) AS Part_Imputee FROM gold.fact_connectivite",
  "dax": "DIVIDE(COUNT(Table[est_impute]), SUM(CASE WHEN Table[est_impute] = TRUE THEN 1 ELSE 0 END))"
}
```

## propose_kpi:Part Imputee: check  (rejected, 15:25:01)
```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Share of the rows of the connectivity fact where est_impute is TRUE (between 0 and 1).`

## propose_kpi:Part Imputee: check  (fallback, 15:25:01)
```text
human-written reference used
```

## Result file: kpi_checks_20261223-141048-1d4a08.csv
| kpi | sql_value | written_by | attempts | dax_value | hand_value | status |
| --- | --- | --- | --- | --- | --- | --- |
| Nb Candidats | 6885.0 | model | 2 |  |  | to check in DAX Studio and by hand |
| Nb Equipes | 4301.0 | model | 1 |  |  | to check in DAX Studio and by hand |
| Score Moyen Equipe | 211.5184 | fallback | 3 |  |  | to check in DAX Studio and by hand |
| Nb Etab a Accompagner | 31.0 | fallback | 3 |  |  | to check in DAX Studio and by hand |
| Score Moyen Competence | 44.8554 | fallback | 3 |  |  | to check in DAX Studio and by hand |
| Taux Reussite Task | 0.5111 | model | 3 |  |  | to check in DAX Studio and by hand |
| Taux Score Zero | 0.194 | fallback | 3 |  |  | to check in DAX Studio and by hand |
| Nb Etablissements | 170.0 | model | 1 |  |  | to check in DAX Studio and by hand |
| Lignes Bonne Connectivite | 0.7403 | fallback | 3 |  |  | to check in DAX Studio and by hand |
| Part Imputee | 0.0497 | fallback | 3 |  |  | to check in DAX Studio and by hand |
