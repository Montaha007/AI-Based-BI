# Agent: imputation
Run 20261224-171848-demo. In time order: what the model answered, then what the code decided.
`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.

## plan:couverture  (ok, 17:20:23)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "targets": ["couverture", "qualification"],
  "features": ["type_etablissement", "region", "gouvernorat"],
  "excluded": [{"column": "connexion", "reason": "70% missing, would invent most of it"}],
  "rationale": "The targets couverture and qualification have few missing values and are best imputed using the type of establishment, region, and governorate. Connexion is excluded due to its high missing rate."
}
```

## plan:couverture: check  (ok, 17:20:23)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
accepted
```

## experiment:couverture  (ok, 17:20:25)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
[{"column": "couverture", "chosen_method": "tfidf", "by": "f1_macro", "value": 0.6656565656565657}, {"column": "qualification", "chosen_method": "knn", "by": "f1_macro", "value": 0.7266106442577032}]
```

## explain  (ok, 17:20:30)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```json
{
  "targets": ["couverture", "qualification"],
  "features": ["gouvernorat", "region", "type_etablissement"],
  "excluded": [{"column": "connexion", "reason": "70% missing, would invent most of it"}],
  "rationale": "The 'tfidf' method performed best for 'couverture' with an F1 macro score of 0.6657, while 'knn' was the best for 'qualification' with an F1 macro score of 0.7266."
}
```

## apply:couverture  (ok, 17:20:35)
Prompt: `v2`. Model: `qwen2.5-coder:7b`.

```text
{"rows": 60, "rows_imputed": 7, "imputed_share": 0.1167, "share_bonne_before": 0.75, "share_bonne_after": 0.7667}
```

## Result file: imputation_choice_20261224-171848-demo.csv
| column | chosen_method | by | value |
| --- | --- | --- | --- |
| couverture | tfidf | f1_macro | 0.6656565656565657 |
| qualification | knn | f1_macro | 0.7266106442577032 |

## Result file: imputation_results_20261224-171848-demo.csv
| rate | method | column | kind | accuracy | f1_macro | good_connectivity_rate_truth | good_connectivity_rate_imputed | good_connectivity_rate_diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.05 | mean | couverture | categorical | 0.6666666666666666 | 0.4 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.05 | mean | qualification | categorical | 0.6666666666666666 | 0.4 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.05 | knn | couverture | categorical | 1.0 | 1.0 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.05 | knn | qualification | categorical | 1.0 | 1.0 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.05 | tfidf | couverture | categorical | 1.0 | 1.0 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.05 | tfidf | qualification | categorical | 1.0 | 1.0 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.15 | mean | couverture | categorical | 0.75 | 0.42857142857142855 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.15 | mean | qualification | categorical | 0.75 | 0.42857142857142855 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.15 | knn | couverture | categorical | 0.75 | 0.6666666666666667 | 0.7735849056603774 | 0.7547169811320755 | -0.018867924528301883 |
| 0.15 | knn | qualification | categorical | 0.625 | 0.6190476190476191 | 0.7735849056603774 | 0.7547169811320755 | -0.018867924528301883 |
| 0.15 | tfidf | couverture | categorical | 0.625 | 0.5636363636363637 | 0.7735849056603774 | 0.7547169811320755 | -0.018867924528301883 |
| 0.15 | tfidf | qualification | categorical | 0.25 | 0.25 | 0.7735849056603774 | 0.7547169811320755 | -0.018867924528301883 |
| 0.3 | mean | couverture | categorical | 0.75 | 0.2857142857142857 | 0.7735849056603774 | 0.8113207547169812 | 0.037735849056603765 |
| 0.3 | mean | qualification | categorical | 0.375 | 0.2727272727272727 | 0.7735849056603774 | 0.8113207547169812 | 0.037735849056603765 |
| 0.3 | knn | couverture | categorical | 0.625 | 0.26666666666666666 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.3 | knn | qualification | categorical | 0.5625 | 0.5607843137254902 | 0.7735849056603774 | 0.7735849056603774 | 0.0 |
| 0.3 | tfidf | couverture | categorical | 0.6875 | 0.43333333333333335 | 0.7735849056603774 | 0.7924528301886793 | 0.018867924528301883 |
| 0.3 | tfidf | qualification | categorical | 0.625 | 0.625 | 0.7735849056603774 | 0.7924528301886793 | 0.018867924528301883 |
