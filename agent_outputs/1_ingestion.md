# Agent: ingestion
Run 20261223-141048-1d4a08. In time order: what the model answered, then what the code decided.
`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.

## propose_mapping:performance  (ok, 14:12:36)
```json
{
  "columns": [
    {"source": "id_candidat", "canonical": "id_candidat", "type": "string"},
    {"source": "id_equipe", "canonical": "id_equipe", "type": "string"},
    {"source": "num_equipe", "canonical": "num_equipe", "type": "int"},
    {"source": "Nombre_equipe", "canonical": "nombre_equipe", "type": "int"},
    {"source": "Score_Total_equipe", "canonical": "score_total", "type": "double"},
    {"source": "Task", "canonical": "task", "type": "string"},
    {"source": "Score_task", "canonical": "score_task", "type": "double"},
    {"source": "Region_etablissement", "canonical": "region", "type": "string"},
    {"source": "Pays", "canonical": "pays", "type": "string"},
    {"source": "school_pseudo", "canonical": "school_pseudo", "type": "string"},
    {"source": "type_etablissement", "canonical": "type_etablissement", "type": "string"}
  ],
  "notes": ""
}
```

## propose_mapping:performance: check  (ok, 14:12:36)
```text
accepted
```

## load:performance  (ok, 14:12:42)
```text
{"table": "bronze.performance", "source_rows": 72224, "target_rows": 72224, "match": true, "ids_in_scientific_notation": {"id_candidat": 168, "id_equipe": 127}, "mapping_origin": "model", "attempts": 1}
```

## propose_mapping:competence  (ok, 14:13:40)
```json
{
  "columns": [
    {"source": "id_candidat", "canonical": "id_candidat", "type": "string"},
    {"source": "Reformulating problem", "canonical": "ct_1", "type": "double"},
    {"source": "Recursive", "canonical": "ct_2", "type": "double"},
    {"source": "Abstraction and modeling", "canonical": "ct_3", "type": "double"},
    {"source": "Decomposition", "canonical": "ct_4", "type": "double"},
    {"source": "Evaluating", "canonical": "ct_5", "type": "double"},
    {"source": "hypothesis generation", "canonical": "ct_6", "type": "double"},
    {"source": "heuristic reasoning", "canonical": "ct_7", "type": "double"},
    {"source": "Data management-processing", "canonical": "ct_8", "type": "double"},
    {"source": "Data management-Representation", "canonical": "ct_9", "type": "double"}
  ],
  "notes": ""
}
```

## propose_mapping:competence: check  (ok, 14:13:40)
```text
accepted
```

## load:competence  (ok, 14:13:40)
```text
{"table": "bronze.competence", "source_rows": 6902, "target_rows": 6902, "match": true, "ids_in_scientific_notation": {"id_candidat": 17}, "mapping_origin": "model", "attempts": 1}
```

## propose_mapping:couverture  (ok, 14:15:09)
```json
{
  "columns": [
    {"source": "Region_etablissement", "canonical": "region", "type": "string"},
    {"source": "Pays", "canonical": "pays", "type": "string"},
    {"source": "Year", "canonical": "annee", "type": "int"},
    {"source": "Gouvernorat", "canonical": "gouvernorat", "type": "string"},
    {"source": "Connexion de l'etablissement", "canonical": "connexion", "type": "string"},
    {"source": "couverture d'internet", "canonical": "couverture", "type": "string"},
    {"source": "Qualification", "canonical": "qualification", "type": "string"},
    {"source": "Connectivité", "canonical": "connectivite_source", "type": "double"},
    {"source": "school_pseudo", "canonical": "school_pseudo", "type": "string"},
    {"source": "type_etablissement", "canonical": "type_etablissement", "type": "string"}
  ],
  "notes": "No suspicious values found."
}
```

## propose_mapping:couverture: check  (ok, 14:15:09)
```text
accepted
```

## load:couverture  (ok, 14:15:09)
```text
{"table": "bronze.couverture", "source_rows": 196, "target_rows": 196, "match": true, "ids_in_scientific_notation": {}, "mapping_origin": "model", "attempts": 1}
```
