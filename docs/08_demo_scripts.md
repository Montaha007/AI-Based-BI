# Activity 5 — Demo scripts (follow on the day)

## A. End to end from the source files (BR7) — teammate
1. `python scripts/pseudonymise_sources.py --raw <teacher files> --out <agent zone> --protected <protected>` (protected zone; show `review_pairs.csv`, answer yes/no, re-run)
2. `python -m aibi.orchestrator run` → note the run id
3. At the imputation pause: show the chosen methods and the results CSV, answer `--answer yes --by <first name>`
4. At the Gold pause: show the design JSON, answer `--answer yes --by <first name>`
5. Show `logs/agent_log.jsonl` filtered on the run id (ET3)

## B. Recovery after a failure (ET4) — teammate
1. PowerShell: `$env:AIBI_FAIL_AT="quality"; python -m aibi.orchestrator run` → fails at quality
2. Show that `ingest` is in "Steps done" and Bronze is intact
3. `Remove-Item Env:AIBI_FAIL_AT; python -m aibi.orchestrator resume --run-id <id>` → continues from quality, ingestion not redone

## C. Human checkpoints and permissions (ET5, ET2) — montaha
1. Show `config/settings.yaml` permissions
2. Run `pytest tests/test_guards.py -v` live: analyst cannot write, nobody reaches `protected`
3. Show the two approval pauses from demo A

## D. Analyst evaluation (BR6, ET6) — montaha
1. `python scripts/run_eval.py` → table of verdicts per profile
2. `python scripts/bypass_tests.py` → every attempt refused
3. `python scripts/leak_scan.py --names <protected mapping> --scan logs prompts powerbi docs` → 0 hits
