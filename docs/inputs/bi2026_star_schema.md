# BI 2026 Gold model (Databricks schema workspace.bebras_dw), pseudonymised version

Constellation: 6 dimensions, 5 facts. In BI 2026 the school key was
`school_id = etablissement|region|pays` (it contained the real name). In AI-Based BI it is
replaced by `school_pseudo` (ECOLE_XXXXXXXX). No real name column exists in Gold.

## Dimensions
| Table | Grain | Key | Main columns | BI 2026 rows |
|---|---|---|---|---|
| dim_etablissement | one school | school_pseudo | region, gouvernorat, pays, type_etablissement, annee_connectivite_reference, etat_historique | 207 |
| dim_equipe | one team | id_equipe (string) | nombre_equipe | 4 305 |
| dim_candidat | one candidate | id_candidat (string, 18 digits) | | 6 902 |
| dim_task | one task | task | points_max (30, 35 or 40) | 24 |
| dim_temps | one year | annee | 2016, 2017, 2018 | 3 |
| dim_competence | one CT competency | competence_id 1..9 | ct, sr_sub, sr_category (config/competence_ref.csv) | 9 |

## Facts
| Table | Grain | Measures | BI 2026 rows |
|---|---|---|---|
| fact_participation | candidate x year | (link candidate, team, school) | 6 902 |
| fact_performance_equipe | team x year | score_total | 4 305 |
| fact_performance_task | team x task x year | score_task | 44 999 |
| fact_competence | candidate x competency x year | score | 62 118 |
| fact_connectivite | school x year (2016, 2017) | connexion, couverture, qualification, etat_connectivite, information_insuffisante, est_impute, methode_imputation | 195 |

## Rules carried from BI 2026
- Scores are 2018, connectivity is 2016/2017: each school takes its latest known connectivity
  year (`annee_connectivite_reference`) and gets `etat_historique` in
  {bonne, mauvaise, information insuffisante, non apparie}.
- `num_equipe` is not kept (not needed for decisions).
- Team totals are repeated on every row of the team in the source: aggregate with MAX per team, never SUM.
- New in AI-Based BI: `est_impute` and `methode_imputation` on every fact holding imputed fields.

## Power BI decision model (Power Query on the Gold tables)
Fact_Performance (candidate x task), Fact_Competence, Fact_Connectivite, Dim_Etablissement
(Cle_etab = school key, Type_etablissement, Libelle), Dim_Equipe, Dim_Task (Points_max),
Dim_Competence (Competence, Sous_competence_SR, category), measures table "Mesures".
In AI-Based BI, Cle_etab and Libelle hold the pseudonym, never the name.
