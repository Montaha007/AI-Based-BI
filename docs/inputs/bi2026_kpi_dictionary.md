# BI 2026 KPI dictionary (measures table "Mesures" in Power BI)

| Measure | Profile | Definition (BI 2026 DAX) |
|---|---|---|
| Nb Candidats | national | distinct candidates |
| Nb Equipes | national | distinct teams |
| Score Moyen Equipe | national, director | AVERAGEX(VALUES(Fact_Performance[id_equipe]), CALCULATE(MAX(Fact_Performance[Score_Total_equipe]))) |
| Score Max Equipe / Score Min Equipe | national | max / min team total |
| Score Moyen National | director | Score Moyen Equipe with all filters on schools removed |
| Ecart vs National | director | Score Moyen Equipe - Score Moyen National |
| Statut Etablissement | national, director | "À accompagner" if Score Moyen Equipe < 0.85 x national |
| Nb Etab a Accompagner | national | count of schools with that status |
| Score Moyen Etab Similaires | director | average of schools with the same Type_etablissement |
| Score Moyen Competence | expert | AVERAGE(Fact_Competence[Score_competence]) |
| Score Competence National | expert | same, all schools |
| Ecart Competence vs National | expert, director | difference of the two |
| Desequilibre Profil | expert | STDEVX.P of competency averages of a school |
| Amplitude Profil | expert | max - min competency average |
| Score SR Moyen | expert | average by SR sub-competency |
| Score Moyen Task | expert | average task score |
| Taux Reussite Task | expert | SUM(score) / SUMX(RELATED(Dim_Task[Points_max])) |
| Taux Score Zero | expert | share of task scores equal to 0 |
| Taux Reussite National / Ecart Task vs National | expert | same, all schools, and the gap |
| Nb Etablissements | transformation | DISTINCTCOUNT(Fact_Connectivite[Cle_etab]) |
| Nb Etab Connectes / Non Connectes / Non Renseignes | transformation | Connexion = "Connecté" / "Non connecté" / "Non renseigné" |
| Nb Etab Bonne / Mauvaise | transformation | Etat_connectivite = "Bonne" / "Mauvaise" |
| % Bonne Connectivite | transformation | Nb Etab Bonne / (Nb Etab Bonne + Nb Etab Mauvaise): schools without information are left out |
| % Couverture 4G | transformation | CONTAINSSTRING(couverture d'internet, "4G") share |
| % Bonne 2016 / % Bonne 2017, Evolution Connectivite, Tendance | transformation | year comparison |
| Gold Nb Candidats / Gold Nb Equipes / Gold Score Moyen | check | same numbers read from the Gold tables |

## Known issue to fix in AI-Based BI
Three different "average score" measures exist (Score Moyen Equipe, Gold Score Moyen, Score Moyen
Task). Keep ONE: **Score Moyen Equipe** (team total, BI 2026 reference value 211.50) and say so.

## New measures for AI-Based BI
- Part Imputee (imputed share): share of Fact_Connectivite rows with est_impute = TRUE, shown on the connectivity page
  and on the KPI check page.
- Safe measures: return BLANK() when fewer than 5 schools are in the filter (k >= 5 rule).
