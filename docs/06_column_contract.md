# Column contract (agreed names, from the real BI 2026 files)

Source -> canonical names live in `config/columns.yaml`. Both of you build against these names.
Real names never appear: `Etablissement` is replaced by `school_pseudo` before Bronze.

## silver.performance (1 row = candidate x task)
| Column | Type | Source column | Rule |
|---|---|---|---|
| id_candidat | string | id_candidat | 18 digits, never a number |
| id_equipe | string | id_equipe | |
| nombre_equipe | int | Nombre_equipe | team size |
| score_total | double | Score_Total_equipe | repeated per team; NULL kept, not imputed |
| task | string | Task | |
| score_task | double | Score_task | 0 to points of the task |
| region | string | Region_etablissement | lower case |
| pays | string | Pays | |
| school_pseudo | string | (pseudonymiser) | ECOLE_XXXXXXXX |
| annee | int | (constant) | 2018 |
| est_impute, methode_imputation, _run_id, _agent | | lineage | |

Two columns of `fichier_merged.csv` are left out: the agents never see them and no KPI uses them.
- `code_zipe`: it looks like the 4-digit postal code of the school. Left out because it helps to re-identify a school.
- `Unnamed: 9`: a column without a title, with two values only (72,036 and 188 rows). It is probably the area of the school
  on the contest platform, but this is not confirmed. BI 2026 dropped it too.

`type_etablissement` (lycee, college, ...) is read from the name in the protected zone and passed with the pseudonym.

## silver.competence (1 row = candidate)
id_candidat (string) + ct_1 .. ct_9 (double), order = competence_id in `config/competence_ref.csv`.
`silver.ref_competence`: competence_id, ct, sr_sub, sr_category.

## silver.couverture (1 row = school x year)
| Column | Type | Source column |
|---|---|---|
| school_pseudo | string | (pseudonymiser) |
| region, pays, gouvernorat | string | Region_etablissement, Pays, Gouvernorat |
| annee | int | Year (2016, 2017) |
| connexion | string | Connexion de l'etablissement (about 70% missing) |
| couverture | string | couverture d'internet (4G, 2G/EDGE, ...) |
| qualification | string | Qualification (urbaine / rural) |
| etat_connectivite | string | code: bonne / mauvaise |
| information_insuffisante | int | code: 0 / 1 |
| est_impute | boolean | true if couverture or qualification was imputed |
| methode_imputation | string | e.g. `couverture:knn,qualification:tfidf` |
