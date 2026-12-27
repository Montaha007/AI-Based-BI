# What to run (Windows PowerShell)

Open PowerShell in this folder. Run this line once in every new window:

```powershell
.\.venv\Scripts\Activate.ps1; $env:PYTHONPATH="src"; $env:PYTHONUTF8="1"
```

If PowerShell refuses to run the script, use `.\.venv\Scripts\python.exe` instead of `python` below.
Close the browser and other big programs first: the model needs about 2.5 GB of free memory.

## 1. On the invented data (safe, no real names)

| Step | Command |
|---|---|
| Create the invented files | `python scripts/generate_fake_data.py` |
| Pseudonymise them | `python scripts/pseudonymise_sources.py --raw data/fake/raw --out data/fake/agent_zone --protected data/fake/protected` |
| Leak test | `python scripts/leak_scan.py --names data/fake/protected/mapping.csv --scan data/fake/agent_zone` |
| Start the agents | `python -m aibi.orchestrator run` |
| Answer the imputation pause, then the Gold pause | `python -m aibi.orchestrator resume --run-id <id> --answer yes --by <first name>` |
| See where a run is | `python -m aibi.orchestrator status --run-id <id>` |
| Evaluation questions | `python scripts/run_eval.py` |
| Attempts to get a real name | `python scripts/bypass_tests.py` |
| Check the DAX in Power BI (open the `.pbix` first) | `python scripts/dax_tester.py --db data/kit/aibi.duckdb` |
| Gold as CSV for Power BI | `python scripts/export_gold.py` |

`generate_fake_data.py` also replaces the Gold tables in `data/fake/aibi.duckdb` with a ready-made set. Run it
before the agents, not after.

With 16 GB of RAM or more, use the bigger models: `ollama pull qwen2.5-coder:7b`, `ollama pull llama3.1:8b`, then in `.env`:
`AIBI_MODELS_FILE=models_16gb.yaml`. Results: `docs/09_first_real_runs.md`.

## 2. Demo of the recovery after a failure

```powershell
$env:AIBI_FAIL_AT="quality"; python -m aibi.orchestrator run
```
```powershell
Remove-Item Env:AIBI_FAIL_AT; python -m aibi.orchestrator resume --run-id <id>
```

## 3. On the real data (only the person allowed to see school names)

1. Put the three teacher files in `data/real/`. Git ignores this folder.
2. `python scripts/pseudonymise_sources.py --raw data/real --out data/agent_zone --protected data/protected`
3. Open `data/protected/review_pairs.csv`, write yes or no for each pair, and run step 2 again.
   Compare the number of schools with the 207 of BI 2026 (177 here, explained in `docs/09_first_real_runs.md`).
4. `python scripts/leak_scan.py --names data/protected/mapping.csv --scan data/agent_zone` must find nothing.
   To get suggested answers without any AI: `python scripts/suggest_review.py --file data/protected/review_pairs.csv`.
   Check them all: the script follows fixed rules and can be wrong.
5. In `.env`: `AIBI_INPUT_DIR=data/agent_zone` and `AIBI_DUCKDB_PATH=data/protected/aibi_real.duckdb`
   (already set on this PC since 23 December). To go back to the invented data, use `data/fake/agent_zone` and
   `data/fake/aibi.duckdb`.
6. Run the agents as in part 1.

Never delete `data/protected/hmac_key.txt` after step 2: a new key gives every school a new pseudonym.
`Unnamed: 9` and `code_zipe` are not given to the agents. If you checked one and need it, add `--keep code_zipe`.

## How to read the results

- `written_by` or `origin` = `model`: the local model wrote it and code accepted it.
- `fallback`: the model failed 3 times, so the hand-written SQL of `config/contracts.yaml` was used.
  Say this in the report. It is a result, not something to hide.
- Every try is in `logs/agent_log.jsonl`.

## Databricks copy (done on 23 Dec 2026)
The 19 coded tables are in `workspace.bronze_ai`, `silver_ai` and `gold_ai`. To send them again after a new run:
`python scripts/copy_to_databricks.py --replace`. The BI 2026 tables (`bebras_dw`) are not touched.

Outputs of each agent, readable (real run): `agent_outputs\`, made by `python scripts/export_agent_outputs.py --run-id 20261223-141048-1d4a08`.

## Last proofs (only the person who holds the protected files)
`python scripts/collect_proofs.py` runs the leak scan with the list of names, makes the corrected anomaly report and writes
`proofs.zip`. It stops without a zip if a school name is found. Send the zip privately, never online.
Done on 25 December 2026: no name found. The results are in `evidence/dataset_23_december/`.
