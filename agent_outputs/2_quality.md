# Agent: quality
Run 20261223-141048-1d4a08. In time order: what the model answered, then what the code decided.
`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.

## propose_cleaning:performance  (ok, 14:16:35)
```json
{
  "rules": [
    {
      "name": "score_task_out_of_range",
      "predicate": "score_task < 0 OR score_task > 40",
      "action": "drop"
    },
    {
      "name": "missing_task",
      "predicate": "task IS NULL OR score_task IS NULL",
      "action": "drop"
    },
    {
      "name": "invalid_id_candidat",
      "predicate": "upper(id_candidat) NOT LIKE '%E+%'",
      "action": "drop"
    }
  ],
  "silver_select": "SELECT DISTINCT id_candidat, id_equipe, nombre_equipe, score_total, task, score_task, region, pays, school_pseudo, type_etablissement, '2018' AS annee FROM bronze.performance WHERE score_task IS NOT NULL AND score_task BETWEEN 0 AND 40 AND upper(id_candidat) LIKE '%E+%'"
}
```

## propose_cleaning:performance: check  (rejected, 14:16:37)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 167, expected 72053. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:performance (retry 1)  (ok, 14:17:18)
```json
{
  "rules": [
    {"name": "id_candidat", "predicate": "upper(id_candidat) NOT LIKE '%E+%'", "action": "keep_null_for_imputation"},
    {"name": "score_task", "predicate": "score_task IS NULL OR score_task BETWEEN 0 AND 40", "action": "keep_null_for_imputation"},
    {"name": "region", "predicate": "region IS NULL", "action": "keep_null_for_imputation"},
    {"name": "pays", "predicate": "pays IS NULL", "action": "keep_null_for_imputation"}
  ],
  "silver_select": "SELECT DISTINCT id_candidat, id_equipe, nombre_equipe, score_total, task, score_task, region, pays, school_pseudo, type_etablissement, '2018' AS annee FROM bronze.performance"
}
```

## propose_cleaning:performance: check  (rejected, 14:17:19)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 72224, expected 72053. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:performance (retry 2)  (ok, 14:18:08)
```json
{
  "rules": [
    {"name": "id_candidat", "predicate": "upper(id_candidat) NOT LIKE '%E+%'", "action": "drop"},
    {"name": "score_task", "predicate": "score_task IS NULL OR score_task BETWEEN 0 AND 40", "action": "keep_null_for_imputation"},
    {"name": "task", "predicate": "task IS NULL OR task IN ('Langage de formes', 'Tour infernale', 'Chemins distincts', 'Fantomes', 'Copie rapide', 'Accrobranche', 'Constellation', 'Tas de graines')", "action": "keep_null_for_imputation"}
  ],
  "silver_select": "SELECT DISTINCT id_candidat, id_equipe, nombre_equipe, score_total, task, score_task, region, pays, school_pseudo, type_etablissement, '2018' AS annee FROM bronze.performance WHERE upper(id_candidat) NOT LIKE '%E+%'"
}
```

## propose_cleaning:performance: check  (rejected, 14:18:09)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 72056, expected 72053. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:performance: check  (fallback, 14:18:09)
```text
human-written reference used
```

## anomaly_report:performance  (ok, 14:18:09)
```text
[{"table": "performance", "rule": "id damaged by Excel", "predicate": "upper(id_candidat) LIKE '%E+%' OR upper(id_equipe) LIKE '%E+%'", "action": "drop", "origin": "code", "rows_affected": 295}, {"table": "performance", "rule": "task score out of range", "predicate": "score_task < 0 OR score_task > 40", "action": "drop", "origin": "code", "rows_affected": 3}, {"table": "performance", "rule": "missing team total", "predicate": "score_total IS NULL", "action": "flag", "origin": "code", "rows_affected": 22}, {"table": "performance", "rule": "row without task", "predicate": "task IS NULL", "action": "flag", "origin": "code", "rows_affected": 38}]
```

## build_silver:performance  (ok, 14:18:10)
```text
{"rows": 72053}
```

## propose_cleaning:competence  (ok, 14:19:35)
```json
{
  "rules": [
    {"name": "id_candidat_not_like_e", "predicate": "upper(id_candidat) NOT LIKE '%E+%'", "action": "drop"},
    {"name": "ct_1_out_of_range", "predicate": "ct_1 < 0 OR ct_1 > 160", "action": "drop"},
    {"name": "ct_2_out_of_range", "predicate": "ct_2 < -2.7 OR ct_2 > 171.1", "action": "drop"},
    {"name": "ct_3_out_of_range", "predicate": "ct_3 < -1.4 OR ct_3 > 76", "action": "drop"},
    {"name": "ct_4_out_of_range", "predicate": "ct_4 < 0 OR ct_4 > 85", "action": "drop"},
    {"name": "ct_5_out_of_range", "predicate": "ct_5 < 0 OR ct_5 > 123.6", "action": "drop"},
    {"name": "ct_6_out_of_range", "predicate": "ct_6 < 0 OR ct_6 > 134", "action": "drop"},
    {"name": "ct_7_out_of_range", "predicate": "ct_7 < 0 OR ct_7 > 90.8", "action": "drop"},
    {"name": "ct_8_out_of_range", "predicate": "ct_8 < 0 OR ct_8 > 144.2", "action": "drop"},
    {"name": "ct_9_out_of_range", "predicate": "ct_9 < -0.4 OR ct_9 > 95", "action": "drop"}
  ],
  "silver_select": "SELECT DISTINCT id_candidat, ct_1, ct_2, ct_3, ct_4, ct_5, ct_6, ct_7, ct_8, ct_9 FROM bronze.competence WHERE upper(id_candidat) LIKE '%E+%'"
}
```

## propose_cleaning:competence: check  (rejected, 14:19:36)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 17, expected 6885. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:competence (retry 1)  (ok, 14:20:18)
```json
{
  "rules": [
    {
      "name": "id_candidat_uppercase",
      "predicate": "UPPER(id_candidat) NOT LIKE '%E+%'",
      "action": "drop"
    },
    {
      "name": "ct_nulls",
      "predicate": "ct_1 IS NULL OR ct_2 IS NULL OR ct_3 IS NULL OR ct_4 IS NULL OR ct_5 IS NULL OR ct_6 IS NULL OR ct_7 IS NULL OR ct_8 IS NULL OR ct_9 IS NULL",
      "action": "drop"
    }
  ],
  "silver_select": "SELECT DISTINCT id_candidat, ct_1, ct_2, ct_3, ct_4, ct_5, ct_6, ct_7, ct_8, ct_9 FROM bronze.competence"
}
```

## propose_cleaning:competence: check  (rejected, 14:20:19)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 6902, expected 6885. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:competence (retry 2)  (ok, 14:21:11)
```json
{
  "rules": [
    {
      "name": "remove_damaged_ids",
      "predicate": "UPPER(id_candidat) NOT LIKE '%E+%'",
      "action": "drop"
    },
    {
      "name": "trim_ct_names",
      "predicate": "ct_1 <> TRIM(ct_1) OR ct_2 <> TRIM(ct_2) OR ct_3 <> TRIM(ct_3) OR ct_4 <> TRIM(ct_4) OR ct_5 <> TRIM(ct_5) OR ct_6 <> TRIM(ct_6) OR ct_7 <> TRIM(ct_7) OR ct_8 <> TRIM(ct_8) OR ct_9 <> TRIM(ct_9)",
      "action": "keep_null_for_imputation"
    }
  ],
  "silver_select": "SELECT DISTINCT id_candidat, ct_1, ct_2, ct_3, ct_4, ct_5, ct_6, ct_7, ct_8, ct_9 FROM bronze.competence"
}
```

## rules_left_out:competence  (rejected, 14:21:12)
```text
1 rules kept
```

## propose_cleaning:competence: check  (rejected, 14:21:12)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 6902, expected 6885. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:competence: check  (fallback, 14:21:12)
```text
human-written reference used
```

## anomaly_report:competence  (ok, 14:21:12)
```text
[{"table": "competence", "rule": "id damaged by Excel", "predicate": "upper(id_candidat) LIKE '%E+%'", "action": "drop", "origin": "code", "rows_affected": 17}]
```

## build_silver:competence  (ok, 14:21:12)
```text
{"rows": 6885}
```

## propose_cleaning:couverture  (ok, 14:22:57)
```json
{
  "rules": [
    {
      "name": "missing_connexion",
      "predicate": "connexion IS NULL",
      "action": "drop"
    },
    {
      "name": "missing_couverture",
      "predicate": "couverture IS NULL",
      "action": "drop"
    },
    {
      "name": "bad_connectivity",
      "predicate": "connexion != 'Connecté' AND couverture NOT LIKE '%4G'",
      "action": "flag"
    },
    {
      "name": "information_insuffisante",
      "predicate": "etat_connectivite = 'mauvaise' AND (connexion IS NULL OR couverture IS NULL)",
      "action": "keep_null_for_imputation"
    }
  ],
  "silver_select": "SELECT DISTINCT school_pseudo, type_etablissement, lower(trim(region)) AS region, lower(trim(pays)) AS pays, CAST(annee AS INT) AS annee, lower(trim(gouvernorat)) AS gouvernorat, connexion, couverture, qualification FROM bronze.couverture WHERE connexion != 'Non renseigné' AND couverture != 'Non renseigné'"
}
```

## rules_left_out:couverture  (rejected, 14:22:58)
```text
3 rules kept
```

## propose_cleaning:couverture: check  (rejected, 14:22:58)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 52, expected 186. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:couverture (retry 1)  (ok, 14:23:37)
```json
{
  "rules": [
    {
      "name": "missing_connexion",
      "predicate": "connexion IS NULL",
      "action": "drop"
    },
    {
      "name": "missing_couverture",
      "predicate": "couverture IS NULL",
      "action": "drop"
    },
    {
      "name": "bad_connectivity",
      "predicate": "connexion != 'Connecté' AND couverture NOT LIKE '%4G'",
      "action": "flag"
    }
  ],
  "silver_select": "SELECT DISTINCT school_pseudo, type_etablissement, lower(trim(region)) AS region, lower(trim(pays)) AS pays, CAST(annee AS INT) AS annee, lower(trim(gouvernorat)) AS gouvernorat, connexion, couverture, qualification FROM bronze.couverture WHERE connexion != 'Non renseigné' AND couverture IS NOT NULL"
}
```

## propose_cleaning:couverture: check  (rejected, 14:23:38)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 52, expected 186. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:couverture (retry 2)  (ok, 14:24:16)
```json
{
  "rules": [
    {
      "name": "missing_connexion",
      "predicate": "connexion IS NULL",
      "action": "flag"
    },
    {
      "name": "missing_couverture",
      "predicate": "couverture IS NULL",
      "action": "flag"
    },
    {
      "name": "bad_connection",
      "predicate": "connexion != 'Connecté' AND couverture NOT LIKE '%4G'",
      "action": "drop"
    }
  ],
  "silver_select": "SELECT DISTINCT school_pseudo, type_etablissement, lower(trim(region)) AS region, lower(trim(pays)) AS pays, CAST(annee AS INT) AS annee, lower(trim(gouvernorat)) AS gouvernorat, connexion, couverture, qualification FROM bronze.couverture WHERE connexion != 'Non renseigné' AND couverture IS NOT NULL AND connexion != 'Non renseigné'"
}
```

## propose_cleaning:couverture: check  (rejected, 14:24:16)
```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 52, expected 186. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:couverture: check  (fallback, 14:24:16)
```text
human-written reference used
```

## anomaly_report:couverture  (ok, 14:24:16)
```text
[{"table": "couverture", "rule": "missing coverage", "predicate": "couverture IS NULL", "action": "keep_null_for_imputation", "origin": "code", "rows_affected": 9}, {"table": "couverture", "rule": "missing qualification", "predicate": "qualification IS NULL", "action": "keep_null_for_imputation", "origin": "code", "rows_affected": 9}, {"table": "couverture", "rule": "missing connexion", "predicate": "connexion IS NULL", "action": "flag", "origin": "code", "rows_affected": 140}]
```

## build_silver:couverture  (ok, 14:24:17)
```text
{"rows": 186}
```

## Result file: anomalies_20261223-141048-1d4a08_competence.csv
| table | rule | predicate | action | origin | rows_affected |
| --- | --- | --- | --- | --- | --- |
| competence | id damaged by Excel | upper(id_candidat) LIKE '%E+%' | drop | code | 17 |

## Result file: anomalies_20261223-141048-1d4a08_couverture.csv
| table | rule | predicate | action | origin | rows_affected |
| --- | --- | --- | --- | --- | --- |
| couverture | missing coverage | couverture IS NULL | keep_null_for_imputation | code | 9 |
| couverture | missing qualification | qualification IS NULL | keep_null_for_imputation | code | 9 |
| couverture | missing connexion | connexion IS NULL | flag | code | 140 |

## Result file: anomalies_20261223-141048-1d4a08_performance.csv
**Correction of 25 December.** The line "id damaged by Excel" (295) mixes two cases: 168 rows with a damaged candidate id, which
were dropped, and 127 with a damaged team id, which were kept. With the 3 scores out of range, 171 rows were dropped.
See `evidence/dataset_23_december/anomaly_report_corrected.csv`.

| table | rule | predicate | action | origin | rows_affected |
| --- | --- | --- | --- | --- | --- |
| performance | id damaged by Excel | upper(id_candidat) LIKE '%E+%' OR upper(id_equipe) LIKE '%E+%' | drop | code | 295 |
| performance | task score out of range | score_task < 0 OR score_task > 40 | drop | code | 3 |
| performance | missing team total | score_total IS NULL | flag | code | 22 |
| performance | row without task | task IS NULL | flag | code | 38 |
