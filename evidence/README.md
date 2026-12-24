# Evidence (24 December 2026)

| File | What it shows | Data |
|---|---|---|
| `kpi_checks_filled.csv` | the 10 KPIs: SQL against DAX | project dataset |
| `dax_tester.csv` | the 10 KPIs in Power BI under filters: 80 of 80 checks agree | project dataset |
| `dax_tester_report.csv` | the 58 other measures: 290 of 290 checks agree | project dataset |
| `imputation_scores_experiment.csv` | RMSE, MAE, distribution and regional gap for a numeric column | project dataset, on a copy |
| `analyst_24_december/` | questions, SQL, answers and verdicts for the three prompts; the 11 bypass attempts, before and after the fix | project dataset |
| `live_run_invented_data/` | full chain with a live model: console of the recovery demo, output of each agent, human approvals, activity log | invented data |
| `leak_scan_invented_data.txt` | leak scan of the input files, logs, outputs, prompts and documents | invented names |

Not here: a leak scan with the list of names of the project dataset, and the activity log of 23 December. They are made by the
person who holds the protected files, with `python scripts/collect_proofs.py`.

Results on the dataset hold school codes, never names.
