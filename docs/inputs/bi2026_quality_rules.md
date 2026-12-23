# BI 2026 quality and cleaning rules (from the report and the ETL notebook, no names)

## Performance file (fichier_merged.csv, ";", 1 row = candidate x task)
1. Ids (id_candidat, id_equipe) are 18-digit numbers: read as STRING. Never cast to double.
2. 17 ids were damaged by Excel (scientific notation like 1,82593E+14): unrecoverable, report and exclude.
3. Score_Total_equipe is repeated on every row of the team: one value per team (MAX), never SUM.
4. 17 teams have a missing Score_Total_equipe: kept as NULL, NOT imputed (BI 2026 decision).
5. Rows without Task / Score_task: kept for participation counts, excluded from task facts.
6. Task scores must be between 0 and Points_max of the task (30, 35 or 40).
7. School names have spelling variants and aliases: in BI 2026 fixed by hand in the notebook;
   in AI-Based BI fixed in the protected zone (TF-IDF matching + a person answers review_pairs.csv),
   blocked by region so that homonyms in two regions stay two schools.
8. Text: trim spaces, lower case for region and governorate, remove accents only for matching.
9. Exact duplicate rows removed.

## Competence file (Score_par_competenceFinal.csv, ";")
10. Three header lines: SR category, SR sub-skill, then id_candidat + 9 CT names. Read with
    aibi.sources.read_competence_file, never by hand.
11. Decimal commas converted to dots.
12. Some CT names have leading spaces or different case in the two files (" hypothesis generation"):
    trim and match case-insensitively.

## Connectivity file (df_couverture.csv, ",", 1 row = school x year, 2016 and 2017)
13. Connectivity rule (BR3): bonne if Connexion = "Connecté" OR couverture d'internet contains 4G,
    otherwise mauvaise. Computed by code (aibi.rules.connectivity), never by a model.
14. information_insuffisante = 1 when the state is mauvaise only because connexion or couverture is
    missing (shown as "Non renseigné", not as a real bad connection).
15. "Qualification" is urbaine / rural (the setting), NOT the network quality.
16. About 71% of schools have no Connexion value: not imputed (too much would be invented).
17. Schools of the scores file not found in the connectivity file: etat_historique = "non apparie".

## Observed BI 2026 numbers on these rules
136 schools bonne, 6 mauvaise with full information, 53 mauvaise because of missing information.
