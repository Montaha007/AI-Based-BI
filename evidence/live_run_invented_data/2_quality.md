# Agent: quality
Run 20261224-171848-demo. In time order: what the model answered, then what the code decided.
`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.

## propose_cleaning:performance  (ok, 17:19:39)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```json
{
  "rules": [
    {
      "name": "Invalid id_candidat",
      "predicate": "upper(id_candidat) LIKE '%E+%'",
      "action": "drop"
    },
    {
      "name": "Invalid score_task",
      "predicate": "score_task IS NOT NULL AND (score_task < 0 OR score_task > 40)",
      "action": "drop"
    },
    {
      "name": "Missing task or score_task",
      "predicate": "task IS NULL OR score_task IS NULL",
      "action": "flag"
    },
    {
      "name": "Invalid region",
      "predicate": "region NOT IN ('tunis', 'ariana', 'menzel bourguiba', 'monastir', 'ben arous', 'nabeul', 'sousse', 'tozeur')",
      "action": "drop"
    }
  ],
  "silver_select": "SELECT DISTINCT id_candidat, id_equipe, nombre_equipe, score_total, task, score_task, lower(trim(region)) AS region, lower(trim(pays)) AS pays, school_pseudo, type_etablissement, '2018' AS annee FROM bronze.performance WHERE upper(id_candidat) NOT LIKE '%E+%' AND (score_task IS NULL OR (score_task BETWEEN 0 AND 40)) AND task IS NOT NULL AND score_task IS NOT NULL AND region IN ('tunis', 'ariana', 'menzel bourguiba', 'monastir', 'ben arous', 'nabeul', 'sousse', 'tozeur')"
}
```

## propose_cleaning:performance: check  (rejected, 17:19:39)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 2571, expected 3852. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:performance (retry 1)  (ok, 17:19:44)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```json
{
  "rules": [
    {
      "name": "Invalid id_candidat",
      "predicate": "upper(id_candidat) LIKE '%E+%'",
      "action": "drop"
    },
    {
      "name": "Invalid score_task",
      "predicate": "score_task < 0 OR score_task > 40",
      "action": "drop"
    },
    {
      "name": "Missing task or score_task",
      "predicate": "task IS NULL OR score_task IS NULL",
      "action": "flag"
    }
  ],
  "silver_select": "SELECT DISTINCT id_candidat, id_equipe, nombre_equipe, score_total, task, score_task, lower(trim(region)) AS region, lower(trim(pays)) AS pays, school_pseudo, type_etablissement, '2018' AS annee FROM bronze.performance WHERE upper(id_candidat) NOT LIKE '%E+%' AND (score_task IS NULL OR score_task BETWEEN 0 AND 40)"
}
```

## propose_cleaning:performance: check  (rejected, 17:19:44)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ContractError: Column annee must be a number, you return text`

## propose_cleaning:performance (retry 2)  (ok, 17:19:50)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```json
{
 "rules": [
  {
   "name": "invalid_id_format",
   "predicate": "id_candidat LIKE '%E+%' OR id_equipe LIKE '%E+%'",
   "action": "drop"
  },
  {
   "name": "score_task_out_of_range",
   "predicate": "score_task < 0 OR score_task > 40",
   "action": "drop"
  },
  {
   "name": "missing_task_or_score_task",
   "predicate": "task IS NULL OR score_task IS NULL",
   "action": "drop"
  },
  {
   "name": "invalid_region_format",
   "predicate": "region NOT LIKE '% %'",
   "action": "drop"
  }
 ],
 "silver_select": "SELECT DISTINCT id_candidat, id_equipe, nombre_equipe, score_total, task, score_task, lower(trim(region)) AS region, lower(trim(pays)) AS pays, school_pseudo, type_etablissement FROM bronze.performance WHERE id_candidat NOT LIKE '%E+%' AND id_equipe NOT LIKE '%E+%' AND (score_task IS NULL OR (score_task BETWEEN 0 AND 40)) AND task IS NOT NULL AND score_task IS NOT NULL AND region LIKE '% %'"
}
```

## propose_cleaning:performance: check  (rejected, 17:19:50)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ContractError: Missing columns in your SELECT: ['annee']. Required columns: ['id_candidat', 'id_equipe', 'nombre_equipe', 'score_total', 'task', 'score_task', 'region', 'pays', 'school_pseudo', 'type_etablissement', 'annee']`

## propose_cleaning:performance: check  (fallback, 17:19:50)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
human-written reference used
```

## anomaly_report:performance  (ok, 17:19:50)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
[{"table": "performance", "rule": "candidate id damaged by Excel", "predicate": "upper(id_candidat) LIKE '%E+%'", "action": "drop", "origin": "code", "rows_affected": 0}, {"table": "performance", "rule": "team id damaged by Excel (row kept)", "predicate": "upper(id_equipe) LIKE '%E+%'", "action": "flag", "origin": "code", "rows_affected": 0}, {"table": "performance", "rule": "task score out of range", "predicate": "score_task < 0 OR score_task > 40", "action": "drop", "origin": "code", "rows_affected": 0}, {"table": "performance", "rule": "missing team total", "predicate": "score_total IS NULL", "action": "flag", "origin": "code", "rows_affected": 51}, {"table": "performance", "rule": "row without task", "predicate": "task IS NULL", "action": "flag", "origin": "code", "rows_affected": 6}, {"table": "performance", "rule": "exact duplicate rows", "predicate": "SELECT DISTINCT", "action": "drop", "origin": "code", "rows_affected": 0}]
```

## build_silver:performance  (ok, 17:19:50)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
{"rows": 3852}
```

## propose_cleaning:competence  (ok, 17:19:54)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```json
{
 "rules": [
  {
   "name": "Invalid id_candidat format",
   "predicate": "UPPER(id_candidat) NOT LIKE '%E+%'",
   "action": "drop"
  }
 ],
 "silver_select": "SELECT DISTINCT id_candidat, ct_1, ct_2, ct_3, ct_4, ct_5, ct_6, ct_7, ct_8, ct_9 FROM bronze.competence"
}
```

## propose_cleaning:competence: check  (rejected, 17:19:54)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 363, expected 359. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:competence (retry 1)  (ok, 17:19:59)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```json
{
 "rules": [
  {
   "name": "Invalid id_candidat format",
   "predicate": "UPPER(id_candidat) NOT LIKE '%E+%'",
   "action": "drop"
  }
 ],
 "silver_select": "SELECT DISTINCT id_candidat, ct_1, ct_2, ct_3, ct_4, ct_5, ct_6, ct_7, ct_8, ct_9 FROM bronze.competence WHERE UPPER(id_candidat) LIKE '%E+%'"
}
```

## propose_cleaning:competence: check  (rejected, 17:19:59)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 4, expected 359. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:competence (retry 2)  (ok, 17:20:03)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```json
{
  "rules": [
    {
      "name": "Invalid id_candidat format",
      "predicate": "UPPER(id_candidat) NOT LIKE '%E+%'",
      "action": "drop"
    }
  ],
  "silver_select": "SELECT DISTINCT id_candidat, ct_1, ct_2, ct_3, ct_4, ct_5, ct_6, ct_7, ct_8, ct_9 FROM bronze.competence"
}
```

## propose_cleaning:competence: check  (rejected, 17:20:03)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ContractError: Wrong number of rows: your SELECT returns 363, expected 359. Check the filters, DISTINCT / GROUP BY and joins`

## propose_cleaning:competence: check  (fallback, 17:20:03)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
human-written reference used
```

## anomaly_report:competence  (ok, 17:20:03)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
[{"table": "competence", "rule": "id damaged by Excel", "predicate": "upper(id_candidat) LIKE '%E+%'", "action": "drop", "origin": "code", "rows_affected": 4}, {"table": "competence", "rule": "exact duplicate rows", "predicate": "SELECT DISTINCT", "action": "drop", "origin": "code", "rows_affected": 0}]
```

## build_silver:competence  (ok, 17:20:03)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
{"rows": 359}
```

## propose_cleaning:couverture  (ok, 17:20:09)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```json
{
 "rules": [
  {
   "name": "bad_connexion",
   "predicate": "connexion = 'Non connecté' AND couverture NOT LIKE '%4G%'",
   "action": "flag"
  },
  {
   "name": "missing_connexion",
   "predicate": "connexion IS NULL",
   "action": "flag"
  },
  {
   "name": "missing_couverture",
   "predicate": "couverture IS NULL",
   "action": "flag"
  }
 ],
 "silver_select": "SELECT DISTINCT lower(trim(region)) AS region, lower(trim(pays)) AS pays, CAST(annee AS INT) AS annee, lower(trim(gouvernorat)) AS gouvernorat, connexion, couverture, qualification FROM bronze.couverture"
}
```

## propose_cleaning:couverture: check  (rejected, 17:20:09)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ContractError: Missing columns in your SELECT: ['school_pseudo', 'type_etablissement']. Required columns: ['school_pseudo', 'type_etablissement', 'region', 'pays', 'annee', 'gouvernorat', 'connexion', 'couverture', 'qualification']`

## propose_cleaning:couverture (retry 1)  (ok, 17:20:16)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```json
{
 "rules": [
  {
   "name": "bad_connexion",
   "predicate": "connexion = 'Non connecté' AND couverture NOT LIKE '%4G%'",
   "action": "flag"
  },
  {
   "name": "missing_connexion_or_couverture",
   "predicate": "(connexion = 'Non renseigné' OR couverture = 'Non renseigné') AND etat_connectivite = 'mauvaise'",
   "action": "flag"
  },
  {
   "name": "invalid_qualification",
   "predicate": "qualification NOT IN ('urbaine', 'rural')",
   "action": "flag"
  }
 ],
 "silver_select": "SELECT DISTINCT school_pseudo, type_etablissement, LOWER(TRIM(region)) AS region, LOWER(TRIM(pays)) AS pays, CAST(annee AS INT) AS annee, LOWER(TRIM(gouvernorat)) AS gouvernorat, TRIM(connexion) AS connexion, TRIM(couverture) AS couverture, LOWER(TRIM(qualification)) AS qualification FROM bronze.couverture"
}
```

## rules_left_out:couverture  (rejected, 17:20:16)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
2 rules kept
```

## propose_cleaning:couverture: check  (ok, 17:20:16)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## anomaly_report:couverture  (ok, 17:20:16)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
[{"table": "couverture", "rule": "bad_connexion", "predicate": "connexion = 'Non connecté' AND couverture NOT LIKE '%4G%'", "action": "flag", "origin": "model", "rows_affected": 2}, {"table": "couverture", "rule": "invalid_qualification", "predicate": "qualification NOT IN ('urbaine', 'rural')", "action": "flag", "origin": "model", "rows_affected": 0}, {"table": "couverture", "rule": "missing coverage", "predicate": "couverture IS NULL", "action": "keep_null_for_imputation", "origin": "code", "rows_affected": 5}, {"table": "couverture", "rule": "missing qualification", "predicate": "qualification IS NULL", "action": "keep_null_for_imputation", "origin": "code", "rows_affected": 3}, {"table": "couverture", "rule": "missing connexion", "predicate": "connexion IS NULL", "action": "flag", "origin": "code", "rows_affected": 41}, {"table": "couverture", "rule": "exact duplicate rows", "predicate": "SELECT DISTINCT", "action": "drop", "origin": "code", "rows_affected": 0}]
```

## build_silver:couverture  (ok, 17:20:16)
Prompt: `v3`. Model: `qwen2.5-coder:7b`.

```text
{"rows": 60}
```

## Result file: anomalies_20261224-171848-demo_competence.csv
| table | rule | predicate | action | origin | rows_affected |
| --- | --- | --- | --- | --- | --- |
| competence | id damaged by Excel | upper(id_candidat) LIKE '%E+%' | drop | code | 4 |
| competence | exact duplicate rows | SELECT DISTINCT | drop | code | 0 |

## Result file: anomalies_20261224-171848-demo_couverture.csv
| table | rule | predicate | action | origin | rows_affected |
| --- | --- | --- | --- | --- | --- |
| couverture | bad_connexion | connexion = 'Non connecté' AND couverture NOT LIKE '%4G%' | flag | model | 2 |
| couverture | invalid_qualification | qualification NOT IN ('urbaine', 'rural') | flag | model | 0 |
| couverture | missing coverage | couverture IS NULL | keep_null_for_imputation | code | 5 |
| couverture | missing qualification | qualification IS NULL | keep_null_for_imputation | code | 3 |
| couverture | missing connexion | connexion IS NULL | flag | code | 41 |
| couverture | exact duplicate rows | SELECT DISTINCT | drop | code | 0 |

## Result file: anomalies_20261224-171848-demo_performance.csv
| table | rule | predicate | action | origin | rows_affected |
| --- | --- | --- | --- | --- | --- |
| performance | candidate id damaged by Excel | upper(id_candidat) LIKE '%E+%' | drop | code | 0 |
| performance | team id damaged by Excel (row kept) | upper(id_equipe) LIKE '%E+%' | flag | code | 0 |
| performance | task score out of range | score_task < 0 OR score_task > 40 | drop | code | 0 |
| performance | missing team total | score_total IS NULL | flag | code | 51 |
| performance | row without task | task IS NULL | flag | code | 6 |
| performance | exact duplicate rows | SELECT DISTINCT | drop | code | 0 |
