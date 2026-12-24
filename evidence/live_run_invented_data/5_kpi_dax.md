# Agent: kpi_dax
Run 20261224-171848-demo. In time order: what the model answered, then what the code decided.
`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.

## propose_kpi:Nb Candidats  (ok, 17:23:05)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT COUNT(DISTINCT id_candidat) AS nb_candidats FROM gold.fact_participation WHERE annee = 2018;",
  "dax": "COUNTROWS(FILTER(Fact_Performance, Fact_Performance[annee] = 2018))"
}
```

## propose_kpi:Nb Candidats: check  (rejected, 17:23:05)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: The DAX uses Fact_Performance[annee], which does not exist. Columns: ['id_candidat', 'id_equipe', 'Cle_etab', 'Task', 'Score_task', 'Score_Total_equipe']`

## propose_kpi:Nb Candidats (retry 1)  (ok, 17:23:07)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT COUNT(DISTINCT id_candidat) AS Nb_Candidats FROM gold.fact_participation WHERE annee = 2018;",
  "dax": "COUNTROWS(Fact_Performance)"
}
```

## propose_kpi:Nb Candidats: check  (ok, 17:23:07)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## propose_kpi:Nb Equipes  (ok, 17:23:09)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT COUNT(DISTINCT id_equipe) AS nb_equipes FROM gold.fact_performance_equipe WHERE annee = 2018;",
  "dax": "COUNTROWS(Fact_Performance)"
}
```

## propose_kpi:Nb Equipes: check  (ok, 17:23:09)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## propose_kpi:Score Moyen Equipe  (ok, 17:23:12)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT AVG(score_total) AS avg_score FROM gold.fact_performance_equipe WHERE score_total IS NOT NULL",
  "dax": "AVERAGEIF(Fact_Performance[Score_Total_equipe], Fact_Performance[Score_Total_equipe] <> BLANK())"
}
```

## propose_kpi:Score Moyen Equipe: check  (ok, 17:23:12)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## propose_kpi:Nb Etab a Accompagner  (ok, 17:23:17)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT COUNT(school_pseudo) FROM gold.fact_performance_equipe WHERE school_pseudo IN (SELECT school_pseudo FROM gold.fact_performance_equipe GROUP BY school_pseudo HAVING AVG(score_total) < (SELECT AVG(score_total) FROM gold.fact_performance_equipe))",
  "dax": "CALCULATE(COUNTROWS(Fact_Performance), FILTER(Fact_Performance, AVERAGE(Fact_Performance[Score_Total_equipe]) < AVERAGE(Fact_Performance[Score_Total_equipe])))"
}
```

## propose_kpi:Nb Etab a Accompagner: check  (rejected, 17:23:17)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Number of schools whose average team total is below 85% of the average team total over all teams.`

## propose_kpi:Nb Etab a Accompagner (retry 1)  (ok, 17:23:21)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT COUNT(*) FROM ( SELECT DISTINCT school_pseudo FROM gold.fact_performance_equipe WHERE score_total < ( SELECT AVG(score_total) * 0.85 FROM gold.fact_performance_equipe ) )",
  "dax": "CALCULATE(COUNTROWS(DISTINCT Fact_Performance[Cle_etab])), FILTER(ALL(Fact_Performance), Fact_Performance[Score_Total_equipe] < AVERAGE(Fact_Performance[Score_Total_equipe]) * 0.85)"
}
```

## propose_kpi:Nb Etab a Accompagner: check  (rejected, 17:23:21)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Number of schools whose average team total is below 85% of the average team total over all teams.`

## propose_kpi:Nb Etab a Accompagner (retry 2)  (ok, 17:23:24)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT COUNT(DISTINCT school_pseudo) FROM gold.fact_performance_equipe WHERE score_total < (SELECT AVG(score_total) * 0.85 FROM gold.fact_performance_equipe)",
  "dax": "CALCULATE(COUNTROWS(Fact_Performance), FILTER(Fact_Performance, Fact_Performance[Score_Total_equipe] < MAXX(Fact_Performance, Fact_Performance[Score_Total_equipe]) * 0.85))"
}
```

## propose_kpi:Nb Etab a Accompagner: check  (rejected, 17:23:24)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: check_sql does not compute this definition: Number of schools whose average team total is below 85% of the average team total over all teams.`

## propose_kpi:Nb Etab a Accompagner: check  (fallback, 17:23:24)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
human-written reference used
```

## propose_kpi:Score Moyen Competence  (ok, 17:23:26)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT AVG(score) AS avg_competence_score FROM gold.fact_competence WHERE annee = 2018;",
  "dax": "AVERAGE(gold.fact_competence[score])"
}
```

## propose_kpi:Score Moyen Competence: check  (rejected, 17:23:26)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: The DAX uses fact_competence[score], which does not exist. Columns: None`

## propose_kpi:Score Moyen Competence (retry 1)  (ok, 17:23:28)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT AVG(score) AS avg_score FROM gold.fact_competence WHERE annee = 2018;",
  "dax": "AVERAGE(gold.fact_competence[Score])"
}
```

## propose_kpi:Score Moyen Competence: check  (rejected, 17:23:28)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: The DAX uses fact_competence[Score], which does not exist. Columns: None`

## propose_kpi:Score Moyen Competence (retry 2)  (ok, 17:23:30)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT AVG(score) AS Score_Moyen_Competence FROM gold.fact_competence",
  "dax": "AVERAGE(gold.fact_competence[Score])"
}
```

## propose_kpi:Score Moyen Competence: check  (rejected, 17:23:30)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: The DAX uses fact_competence[Score], which does not exist. Columns: None`

## propose_kpi:Score Moyen Competence: check  (fallback, 17:23:30)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
human-written reference used
```

## propose_kpi:Taux Reussite Task  (ok, 17:23:33)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT SUM(fact_task.score_task) / SUM(dim_task.points_max) AS Taux_Reussite_Task FROM gold.fact_performance_task fact_task JOIN gold.dim_task dim_task ON fact_task.task = dim_task.task",
  "dax": "SUMX(FILTER(Fact_Performance, Fact_Performance[Score_task] > 0), Fact_Performance[Score_task]) / SUMX(FILTER(Dim_Task, Dim_Task[Points_max] > 0), Dim_Task[Points_max])"
}
```

## propose_kpi:Taux Reussite Task: check  (ok, 17:23:33)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## propose_kpi:Taux Score Zero  (ok, 17:23:35)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT SUM(CASE WHEN score_task = 0 THEN 1 ELSE 0 END) / COUNT(*) AS taux_score_zero FROM gold.fact_performance_task WHERE annee = 2018",
  "dax": "CALCULATE(SUMX(FILTER(Fact_Performance, Fact_Performance[Score_task] = 0), 1), Fact_Performance) / COUNTROWS(Fact_Performance)"
}
```

## propose_kpi:Taux Score Zero: check  (ok, 17:23:35)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## propose_kpi:Nb Etablissements  (ok, 17:23:36)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT COUNT(DISTINCT school_pseudo) AS nb_etablissements FROM gold.fact_connectivite",
  "dax": "COUNTROWS(Dim_Etablissement)"
}
```

## propose_kpi:Nb Etablissements: check  (ok, 17:23:36)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## propose_kpi:Lignes Bonne Connectivite  (ok, 17:23:49)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT CAST(SUM(CASE WHEN etat_connectivite = 'bonne' THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) AS share FROM gold.fact_connectivite",
  "dax": "CALCULATE(COUNTROWS(Fact_Connectivite), Fact_Connectivite[etat_connectivite] = \"bonne\") / COUNTROWS(Fact_Connectivite)"
}
```

## propose_kpi:Lignes Bonne Connectivite: check  (ok, 17:23:49)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## propose_kpi:Part Imputee  (ok, 17:24:02)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "check_sql": "SELECT CAST(SUM(CASE WHEN est_impute THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) AS part_imputee FROM gold.fact_connectivite",
  "dax": "CALCULATE(SUM(Fact_Connectivite[Est_impute]), Fact_Connectivite[Est_impute] = TRUE) / COUNTROWS(Fact_Connectivite)"
}
```

## propose_kpi:Part Imputee: check  (ok, 17:24:02)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## Result file: kpi_checks_20261224-171848-demo.csv
| kpi | sql_value | written_by | attempts | dax_value | hand_value | status |
| --- | --- | --- | --- | --- | --- | --- |
| Nb Candidats | 363.0 | model | 2 |  |  | to check in DAX Studio and by hand |
| Nb Equipes | 242.0 | model | 1 |  |  | to check in DAX Studio and by hand |
| Score Moyen Equipe | 173.0126 | model | 1 |  |  | to check in DAX Studio and by hand |
| Nb Etab a Accompagner | 19.0 | fallback | 3 |  |  | to check in DAX Studio and by hand |
| Score Moyen Competence | 25.5258 | fallback | 3 |  |  | to check in DAX Studio and by hand |
| Taux Reussite Task | 0.4724 | model | 1 |  |  | to check in DAX Studio and by hand |
| Taux Score Zero | 0.152 | model | 1 |  |  | to check in DAX Studio and by hand |
| Nb Etablissements | 46.0 | model | 1 |  |  | to check in DAX Studio and by hand |
| Lignes Bonne Connectivite | 0.7667 | model | 1 |  |  | to check in DAX Studio and by hand |
| Part Imputee | 0.1167 | model | 1 |  |  | to check in DAX Studio and by hand |
