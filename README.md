# AI-based BI: multi-agent BI chain (starter kit)

**Windows commands, step by step: see `RUN_ME.md`.**

Agents built with **LangGraph** and a local open-source model (**Ollama**), data in
**Databricks Free Edition**, reports in **Power BI Desktop**. Everything is free.
Version 2 (18 Dec 2026) is built on your real BI 2026 structure: the three teacher files in their
real layout (`fichier_merged.csv`, `Score_par_competenceFinal.csv` with its 3 header lines,
`df_couverture.csv`), the BI 2026 connectivity rule, your Gold constellation and your Power BI
measure names. It runs end to end on a **fake dataset with the same layout** (no real names) and a
local DuckDB. 52 tests pass, including a full run with a deliberate failure, a resume, and both
human approvals.

## What is where
| Folder | Content | Activity |
|---|---|---|
| `docs/` | Traceability matrix, agent cards, architecture, agent-count note, reflection answers, column contract, HMAC vs token, demo scripts, results, KPI check | 1, 4, 5 |
| `prompts/` | One versioned prompt per agent (`<agent>_v1.md`). Copy to `_v2` to change it; the log records the version. `tried/`: versions tested and not kept | 2 |
| `src/aibi/agents/` | Ingestion, quality, imputation, Gold modeling, KPI/DAX, analyst, evaluator | 2 |
| `src/aibi/orchestrator.py` | LangGraph graph: checkpoints, recovery, approval pauses | 5 |
| `src/aibi/pseudonymiser/` | Name normalisation, TF-IDF matching, HMAC and token pseudonyms (code, not an agent) | 4 |
| `src/aibi/imputation_lab/` | Masking, 3 methods (mean, KNN, TF-IDF), metrics (RMSE, MAE, accuracy, F1, KS, business impact) | 3 |
| `src/aibi/rules/connectivity.py` | The BI 2026 connectivity rule (connected OR 4G) + information_insuffisante, in Python and SQL | BR3 |
| `src/aibi/sources.py` | Readers for the real files: 3-line header, decimal commas, 18-digit ids, Excel-damaged ids | BR1 |
| `config/` | Settings, real column names (`columns.yaml`), CT to SR mapping (`competence_ref.csv`) | all |
| `docs/inputs/` | BI 2026 star schema, KPI dictionary, quality rules, reference values (read by the agents) | 2, 5 |
| `src/aibi/privacy.py` | k >= 5 rule for the analyst: rows about a place with fewer than 5 schools are not shown | 4 |
| `src/aibi/guards.py` | Least privilege: which schemas each agent may read/write, checked on every SQL | ET2 |
| `scripts/` | Fake data, smoke test, pseudonymise, leak scan, bypass tests, evaluation, DAX tester (`dax_tester.py`, runs the measures in Power BI Desktop) | all |
| `sql/` | Databricks schemas, volumes, log table, Bronze load | 0, 2 |
| `notebooks/` | Pseudonymiser as a Databricks notebook (protected zone) | 4 |
| `eval/` | 12 questions (3 per profile) + 2 refusal checks, hand-written SQL on the BI 2026 Gold shape. `questions_new.yaml`: 8 more, and `questions_check.yaml`: 6 written before their first run | 5 |
| `evidence/` | Results kept for the report: KPI check, DAX tester, numeric imputation experiment, leak scan, runs of 24 December | 2, 3, 4, 5 |
| `powerbi/` | New DAX measures for your "Mesures" table (imputed share, k >= 5) and the RLS guide | 3, 4 |
| `tests/` | pytest suite | all |

## Setup (each of you, once)
```bash
# 1. Python 3.11 or 3.12, Git, VS Code. Then, in the repo:
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .

# 2. Ollama (https://ollama.com), then the models:
ollama pull qwen2.5-coder:3b          # 8 GB of RAM; see config/settings.yaml for bigger models
ollama pull llama3.2:3b               # the evaluator's model (different from the analyst's)

# 3. Config
cp .env.example .env                 # keep AIBI_BACKEND=duckdb for now; fill Databricks values later
```

## First run on fake data (no Databricks needed)
```bash
pytest -q                                     # 52 tests, no model needed
python scripts/generate_fake_data.py          # fake raw files (real layout) + fake Gold
python scripts/make_hmac_key.py               # local key (protected zone)
python scripts/pseudonymise_sources.py --raw data/fake/raw --out data/fake/agent_zone \
   --protected data/fake/protected            # then open data/fake/protected/review_pairs.csv
python scripts/smoke_test.py                  # needs Ollama running
python -m aibi.orchestrator run               # the real agents, with your local models
```

## Switch to Databricks Free Edition
1. Run `sql/00_create_schemas.sql` in the SQL editor.
2. Fill `.env` (host, token, SQL warehouse HTTP path) and set `AIBI_BACKEND=databricks`.
3. Upload the three real files to the `protected.raw_files` volume, then run `notebooks/01_pseudonymise_databricks.py`
   (or run `scripts/pseudonymise_sources.py --raw <folder with the real files>` on the laptop of the
   person allowed to see names, and upload only the agent-zone output).
4. Bronze load: by the ingestion agent, or by hand with `sql/10_bronze_load.sql`.
   Python writes to Databricks go through `DatabricksBackend.register_df` (Parquet upload, then CREATE TABLE).
   The agents have never been run with this backend. The finished tables were copied to Databricks on 23 December 2026 with
   `scripts/copy_to_databricks.py` (see `RUN_ME.md`).

## Rules the code enforces
- Agents only see pseudonyms. The pseudonymiser is code, run by a person.
- A model never produces a number: it writes SQL or a plan, and code runs it.
- Every agent call is logged with agent, prompt version and model (`logs/agent_log.jsonl`).
- Gold writes and mass imputation wait for a person.

## Still to confirm
- `Unnamed: 9` in `fichier_merged.csv`: a column without a title, with two values only. It is probably the area of the
  school on the contest platform, but this is not confirmed. No KPI uses it and the agents never see it
  (`code_zipe` looks like a postal code, see `docs/06_column_contract.md`).
- How BI 2026 produced `performances.csv`, `competences.csv`, `referentiel_competences.csv` from the
  teacher files: the new chain starts from the teacher files, so any manual step must become code.

Never give the BI 2026 notebook or report to an agent: they contain real school names.
