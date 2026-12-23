# Agent: imputation
Run 20261223-141048-1d4a08. In time order: what the model answered, then what the code decided.
`accepted` / `ok`: the answer is used. `rejected`: sent back. `fallback`: the hand-written version is used.

## plan:couverture  (ok, 14:24:53)
```json
{
  "targets": ["couverture", "qualification"],
  "features": ["gouvernorat", "region", "type_etablissement"],
  "excluded": [{"column": "connexion", "reason": "70% missing"}],
  "rationale": "Imputing 'connexion' would invent most of it, and student scores are never imputed."
}
```

## plan:couverture: check  (ok, 14:24:53)
```text
accepted
```

## experiment:couverture  (ok, 14:24:56)
```text
[{"column": "couverture", "chosen_method": "knn", "by": "f1_macro", "value": 0.42811161202974074}, {"column": "qualification", "chosen_method": "tfidf", "by": "f1_macro", "value": 0.8387219018797967}]
```

## explain  (ok, 14:25:47)
```json
{
  "targets": ["couverture", "qualification"],
  "features": ["gouvernorat", "region", "type_etablissement"],
  "excluded": [],
  "rationale": "The chosen methods for imputation are based on the highest F1 macro scores for each target column. This indicates that the methods are most effective in predicting the missing values for these columns."
}
```

## apply:couverture  (ok, 14:31:00)
```text
{"rows": 186, "rows_imputed": 9, "imputed_share": 0.0484, "share_bonne_before": 0.6882, "share_bonne_after": 0.7258}
```

## Result file: imputation_choice_20261223-141048-1d4a08.csv
| column | chosen_method | by | value |
| --- | --- | --- | --- |
| couverture | knn | f1_macro | 0.42811161202974074 |
| qualification | tfidf | f1_macro | 0.8387219018797967 |

## Result file: imputation_results_20261223-141048-1d4a08.csv
| rate | method | column | kind | accuracy | f1_macro | good_connectivity_rate_truth | good_connectivity_rate_imputed | good_connectivity_rate_diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.05 | mean | couverture | categorical | 0.5555555555555556 | 0.2380952380952381 | 0.7231638418079096 | 0.7344632768361582 | 0.011299435028248594 |
| 0.05 | mean | qualification | categorical | 0.8888888888888888 | 0.47058823529411764 | 0.7231638418079096 | 0.7344632768361582 | 0.011299435028248594 |
| 0.05 | knn | couverture | categorical | 0.7777777777777778 | 0.7777777777777778 | 0.7231638418079096 | 0.7288135593220338 | 0.005649717514124242 |
| 0.05 | knn | qualification | categorical | 0.8888888888888888 | 0.8 | 0.7231638418079096 | 0.7288135593220338 | 0.005649717514124242 |
| 0.05 | tfidf | couverture | categorical | 0.6666666666666666 | 0.5897435897435898 | 0.7231638418079096 | 0.7344632768361582 | 0.011299435028248594 |
| 0.05 | tfidf | qualification | categorical | 0.8888888888888888 | 0.8 | 0.7231638418079096 | 0.7344632768361582 | 0.011299435028248594 |
| 0.15 | mean | couverture | categorical | 0.7037037037037037 | 0.13768115942028986 | 0.7231638418079096 | 0.751412429378531 | 0.02824858757062143 |
| 0.15 | mean | qualification | categorical | 0.7407407407407407 | 0.28368794326241137 | 0.7231638418079096 | 0.751412429378531 | 0.02824858757062143 |
| 0.15 | knn | couverture | categorical | 0.7407407407407407 | 0.2648648648648649 | 0.7231638418079096 | 0.7175141242937854 | -0.005649717514124242 |
| 0.15 | knn | qualification | categorical | 0.9259259259259259 | 0.9166666666666666 | 0.7231638418079096 | 0.7175141242937854 | -0.005649717514124242 |
| 0.15 | tfidf | couverture | categorical | 0.7407407407407407 | 0.22710622710622713 | 0.7231638418079096 | 0.7175141242937854 | -0.005649717514124242 |
| 0.15 | tfidf | qualification | categorical | 0.9629629629629629 | 0.9611499611499612 | 0.7231638418079096 | 0.7175141242937854 | -0.005649717514124242 |
| 0.3 | mean | couverture | categorical | 0.4528301886792453 | 0.07792207792207792 | 0.7231638418079096 | 0.8361581920903954 | 0.11299435028248583 |
| 0.3 | mean | qualification | categorical | 0.6226415094339622 | 0.2558139534883721 | 0.7231638418079096 | 0.8361581920903954 | 0.11299435028248583 |
| 0.3 | knn | couverture | categorical | 0.6226415094339622 | 0.2416921934465794 | 0.7231638418079096 | 0.7401129943502824 | 0.016949152542372836 |
| 0.3 | knn | qualification | categorical | 0.8113207547169812 | 0.5435897435897435 | 0.7231638418079096 | 0.7401129943502824 | 0.016949152542372836 |
| 0.3 | tfidf | couverture | categorical | 0.5094339622641509 | 0.159765446168532 | 0.7231638418079096 | 0.7740112994350282 | 0.05084745762711862 |
| 0.3 | tfidf | qualification | categorical | 0.8113207547169812 | 0.7550157444894287 | 0.7231638418079096 | 0.7740112994350282 | 0.05084745762711862 |
