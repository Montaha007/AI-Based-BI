# Activity 1.1 — Traceability matrix

Each requirement has one agent that is **responsible** (R) and, where useful, one that **checks** (C).
No agent checks its own work.

| Req. | Requirement (short) | Responsible | Checked by | Justification | Proof (where in the kit) |
|---|---|---|---|---|---|
| BR1 | Integrate both sources, no loss, no duplicate | Ingestion agent | Evaluator (code) | Loading needs file access and write on Bronze only; reconciliation is a count done by code | `IngestionAgent.load()` reconciliation report; `test_pipeline_end_to_end` |
| BR2 | Reliable data: missing, duplicates, out of range, misspellings treated and traced | Quality agent (+ pseudonymiser for school-name spellings) | Evaluator | Rules need the Bronze profile and write on Silver; name spellings need real names, so they are fixed in the protected zone | Anomaly report (`evidence/dataset_23_december/anomaly_report_corrected.csv`), lineage columns `_run_id`, `_agent` |
| BR3 | Connectivity state per the business rule | Deterministic code called by the Quality agent | pytest | A business rule must never depend on a model; the agent only places the column | `rules/connectivity.py`, `test_connectivity_rule.py` (Python = SQL on every combination) |
| BR4 | Dimensional model for the four profiles | Gold modeling agent | Human approval + Evaluator | Different permission (write Gold) and a human checkpoint before writing | Design JSON in `logs/`, compared with BI 2026 model |
| BR5 | KPIs computed once and consistently | KPI/DAX agent | Human (SQL = DAX = hand) | One definition of "average score"; each measure carries a check SQL | `measures_to_paste.dax`, `kpi_checks_<run>.csv`, `docs/11_kpi_three_way_check.md` |
| BR6 | Natural-language questions on Gold | Analyst agent | Evaluator agent | Read-only on Gold; must be judged by another agent | `scripts/run_eval.py`, `eval/questions.yaml` |
| BR7 | Replay the chain for a new campaign | Orchestrator | Human (demo) | Only the orchestrator knows the order and the state | `python -m aibi.orchestrator run` from the source files |
| BR8 | Measure the impact of imputed data | Imputation agent | Evaluator + human approval | Different tools (scikit-learn), different failure mode, human checkpoint before mass write | `imputation_results_<run>.csv`, `business_impact()`, `docs/12_imputation_strategy.md`, Power BI `Part Imputee` |
| ET1 | Agents never see a real school name | Pseudonymiser (code, protected zone) | Leak scan (human) + bypass tests | Names are replaced before any agent runs; analyst refuses in code and prompt | `evidence/dataset_23_december/leak_scan.txt` (no name found), `scripts/bypass_tests.py`, `AnalystAgent.REIDENTIFY` |
| ET2 | Least privilege | Every agent (config) | `guards.py` | Each agent's schemas are listed in `settings.yaml` and enforced on every SQL statement | `config/settings.yaml: permissions`, `test_guards.py` |
| ET3 | Every transformation logged, attributable to agent + prompt version | Orchestrator / BaseAgent | Human | Logging is built into the base agent, so no agent can skip it | `logs/agent_log.jsonl`, `ops.agent_log`, `evidence/dataset_23_december/activity_log.csv`, `prompts/<agent>_vN.md` |
| ET4 | Recovery without restarting everything | Orchestrator | Human (demo) | Checkpoint after each step (LangGraph SQLite checkpointer) | `AIBI_FAIL_AT=quality` demo; end-to-end test |
| ET5 | Human validation for irreversible/sensitive actions | Orchestrator | — | Pauses (`interrupt`) before mass imputation and Gold write; re-identification is never automated | `approve_imputation`, `approve_gold` nodes; who answered and when: `agent_log.jsonl`, agent `human` |
| ET6 | Continuous evaluation of agent answers | Evaluator agent | Human (hand-written SQL) | Verdict computed by code against SQL written by a person; judge model differs from analyst model | `agents/evaluator.py`, `eval/expected/*.sql` |
