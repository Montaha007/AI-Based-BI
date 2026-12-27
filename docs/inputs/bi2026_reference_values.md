# BI 2026 reference values (Spark SQL on Gold, from the report)

The AI-Based BI chain must find the same numbers on the real data (after pseudonymisation),
or explain each difference (imputation, alias fixes, corrupted ids).

| Check | BI 2026 value |
|---|---|
| Teams | 4 305 |
| Candidates | 6 902 |
| Average team total score (Score Moyen Equipe) | 211.50 |
| Lowest average task scores | Poésie 6.53, Tas de graines 8.02 (the BI 2026 Databricks table gives 6.82, checked 23 Dec 2026), Remplacements 11.40 |
| Highest average task score | Différence de taille 31.80 |
| Connectivity 2016 | 56 bonne, 11 mauvaise |
| Connectivity 2017 | 80 bonne, 48 mauvaise |
| Average team score by etat_historique | bonne 216.70 (3 145 teams), information insuffisante 200.71 (335), mauvaise 196.53 (275), non apparie 195.29 (533) |
| Gold rows | dim_etablissement 207, dim_task 24, fact_performance_task 44 999, fact_competence 62 118, fact_connectivite 195 (differences explained in `docs/09_first_real_runs.md`) |
