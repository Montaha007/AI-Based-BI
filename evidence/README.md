# Evidence (23 to 25 December 2026)

| File | What it shows | Data |
|---|---|---|
| `kpi_checks_filled.csv` | the 10 KPIs: SQL against DAX | project dataset |
| `dax_tester.csv` | the 10 KPIs in Power BI under filters: 80 of 80 checks agree | project dataset |
| `dax_tester_report.csv` | the 58 other measures: 290 of 290 checks agree | project dataset |
| `imputation_scores_experiment.csv` | RMSE, MAE, distribution and regional gap for a numeric column | project dataset, on a copy |
| `analyst_24_december/` | questions, SQL, answers and verdicts for the three prompts; the 11 bypass attempts, before and after the fix | project dataset |
| `live_run_invented_data/` | full chain with a live model: console of the recovery demo, output of each agent, human approvals, activity log | invented data |
| `leak_scan_invented_data.txt` | leak scan of the input files, logs, outputs, prompts and documents | invented names |

`dataset_23_december/` was made on 25 December by the person who holds the protected files, with
`python scripts/collect_proofs.py`, about the run of 23 December on the project dataset:

| File | What it shows |
|---|---|
| `leak_scan.txt` | 346 forms of the school names searched in the logs, prompts, Power BI files, documents, outputs and input files of the agents: none found (ET1) |
| `anomaly_report_corrected.csv` | the cleaning rules counted again, with duplicates and the lines really removed (BR2): 171, 17 and 10 |
| `school_names_merged.csv` | 309 spellings became 177 schools |
| `unused_columns.csv` | the two columns left out |
| `databricks_copy.txt` | the 19 tables copied to Databricks, same number of rows on both sides |
| `activity_log.csv` | the 189 calls: agent, prompt version, model, status, fingerprint of the output (ET3). The text of the calls is left out because it holds sample rows about single schools |

Results on the dataset hold school codes, never names.
