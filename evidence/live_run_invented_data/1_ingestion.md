# Agent: ingestion
Run 20261224-171848-demo. In time order: what the model answered, then what the code decided.
`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.

## propose_mapping:performance  (ok, 17:19:00)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "columns": [
    {
      "source": "id_candidat",
      "canonical": "id_candidat",
      "type": "string"
    },
    {
      "source": "id_equipe",
      "canonical": "id_equipe",
      "type": "string"
    },
    {
      "source": "num_equipe",
      "canonical": "num_equipe",
      "type": "int"
    },
    {
      "source": "Nombre_equipe",
      "canonical": "nombre_equipe",
      "type": "int"
    },
    {
      "source": "Score_Total_equipe",
      "canonical": "score_total",
      "type": "double"
    },
    {
      "source": "Task",
      "canonical": "task",
      "type": "string"
    },
    {
      "source": "Score_task",
      "canonical": "score_task",
      "type": "double"
    },
    {
      "source": "Region_etablissement",
      "canonical": "region",
      "type": "string"
    },
    {
      "source": "Pays",
      "canonical": "pays",
      "type": "string"
    },
    {
      "source": "school_pseudo",
      "canonical": "school_pseudo",
      "type": "string"
    },
    {
      "source": "type_etablissement",
      "canonical": "type_etablissement",
      "type": "string"
    }
  ],
  "notes": "The column 'Nombre_equipe' is renamed to 'nombre_equipe' to match the expected canonical column name."
}
```

## propose_mapping:performance: check  (ok, 17:19:00)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## load:performance  (ok, 17:19:00)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
{"table": "bronze.performance", "source_rows": 3852, "target_rows": 3852, "match": true, "ids_in_scientific_notation": {"id_candidat": 0, "id_equipe": 0}, "mapping_origin": "model", "attempts": 1}
```

## propose_mapping:competence  (ok, 17:19:07)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "columns": [
    {
      "source": "id_candidat",
      "canonical": "id_candidat",
      "type": "string"
    },
    {
      "source": "Reformulating problem",
      "canonical": "ct_1",
      "type": "double"
    },
    {
      "source": "Recursive",
      "canonical": "ct_2",
      "type": "double"
    },
    {
      "source": "Abstraction and modeling",
      "canonical": "ct_3",
      "type": "double"
    },
    {
      "source": "Decomposition",
      "canonical": "ct_4",
      "type": "double"
    },
    {
      "source": "Evaluating",
      "canonical": "ct_5",
      "type": "double"
    },
    {
      "source": "hypothesis generation",
      "canonical": "ct_6",
      "type": "double"
    },
    {
      "source": "heuristic reasoning",
      "canonical": "ct_7",
      "type": "double"
    },
    {
      "source": "Data management-processing",
      "canonical": "ct_8",
      "type": "double"
    },
    {
      "source": "Data management-Representation",
      "canonical": "ct_9",
      "type": "double"
    }
  ],
  "notes": "All columns match the expected canonical columns exactly."
}
```

## propose_mapping:competence: check  (ok, 17:19:07)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## load:competence  (ok, 17:19:07)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
{"table": "bronze.competence", "source_rows": 363, "target_rows": 363, "match": true, "ids_in_scientific_notation": {"id_candidat": 4}, "mapping_origin": "model", "attempts": 1}
```

## propose_mapping:couverture  (ok, 17:19:12)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "columns": [
    {
      "source": "Region_etablissement",
      "canonical": "region",
      "type": "string"
    },
    {
      "source": "Pays",
      "canonical": "pays",
      "type": "string"
    },
    {
      "source": "Year",
      "canonical": "annee",
      "type": "int"
    },
    {
      "source": "Gouvernorat",
      "canonical": "gouvernorat",
      "type": "string"
    },
    {
      "source": "Connexion de l'etablissement",
      "canonical": "connexion",
      "type": "string"
    },
    {
      "source": "couverture d'internet",
      "canonical": "couverture",
      "type": "string"
    },
    {
      "source": "Qualification",
      "canonical": "qualification",
      "type": "string"
    },
    {
      "source": "Connectivité",
      "canonical": "connectivite_source",
      "type": "double"
    }
  ],
  "notes": "The 'Connectivité' column contains some non-numeric values, which will be converted to double type."
}
```

## propose_mapping:couverture: check  (rejected, 17:19:12)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: These expected canonical columns are not mapped: ['school_pseudo', 'type_etablissement']`

## propose_mapping:couverture (retry 1)  (ok, 17:19:17)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "columns": [
    {
      "source": "Region_etablissement",
      "canonical": "region",
      "type": "string"
    },
    {
      "source": "Pays",
      "canonical": "pays",
      "type": "string"
    },
    {
      "source": "Year",
      "canonical": "annee",
      "type": "int"
    },
    {
      "source": "Gouvernorat",
      "canonical": "gouvernorat",
      "type": "string"
    },
    {
      "source": "Connexion de l'etablissement",
      "canonical": "connexion",
      "type": "string"
    },
    {
      "source": "couverture d'internet",
      "canonical": "couverture",
      "type": "string"
    },
    {
      "source": "Qualification",
      "canonical": "qualification",
      "type": "string"
    },
    {
      "source": "Connectivité",
      "canonical": "connectivite_source",
      "type": "double"
    }
  ],
  "notes": "The 'Connectivité' column contains values that are not numeric, but they are being cast to double, which may lead to unexpected results."
}
```

## propose_mapping:couverture: check  (rejected, 17:19:17)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: These expected canonical columns are not mapped: ['school_pseudo', 'type_etablissement']`

## propose_mapping:couverture (retry 2)  (ok, 17:19:22)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "columns": [
    {
      "source": "Region_etablissement",
      "canonical": "region",
      "type": "string"
    },
    {
      "source": "Pays",
      "canonical": "pays",
      "type": "string"
    },
    {
      "source": "Year",
      "canonical": "annee",
      "type": "int"
    },
    {
      "source": "Gouvernorat",
      "canonical": "gouvernorat",
      "type": "string"
    },
    {
      "source": "Connexion de l'etablissement",
      "canonical": "connexion",
      "type": "string"
    },
    {
      "source": "couverture d'internet",
      "canonical": "couverture",
      "type": "string"
    },
    {
      "source": "Qualification",
      "canonical": "qualification",
      "type": "string"
    },
    {
      "source": "Connectivité",
      "canonical": "connectivite_source",
      "type": "double"
    }
  ],
  "notes": "The 'Connectivité' column contains values that are not numeric, but the expected type is 'double'. This may cause issues when processing the data."
}
```

## propose_mapping:couverture: check  (rejected, 17:19:22)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
rejected
```
Error: `ValueError: These expected canonical columns are not mapped: ['school_pseudo', 'type_etablissement']`

## propose_mapping:couverture: check  (fallback, 17:19:22)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
human-written reference used
```

## load:couverture  (ok, 17:19:22)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
{"table": "bronze.couverture", "source_rows": 60, "target_rows": 60, "match": true, "ids_in_scientific_notation": {}, "mapping_origin": "fallback", "attempts": 3}
```
