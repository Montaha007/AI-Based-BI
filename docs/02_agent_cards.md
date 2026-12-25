# Activity 1.2 — Agent cards (Annex A template)

Seven agents, one orchestrator, and one deterministic component (the pseudonymiser) that is
deliberately **not** an agent. Models, sized for a laptop with 8 GB of RAM: `qwen2.5-coder:3b` (coder and
reasoner) and `llama3.2:3b` (judge), all local through Ollama. On a PC with 16 GB or more: `qwen2.5-coder:7b` and
`llama3.1:8b` (`config/models_16gb.yaml`).

**Generate, check, retry.** For the ingestion, quality, imputation plan, Gold and KPI agents, code compares each
proposal with a contract (`config/contracts.yaml`: columns, grain, row count, missing values, totals). A wrong
proposal goes back to the agent with the error. After 3 tries the hand-written reference is used and logged as `fallback`.

---

## 0. Orchestrator
| Field | Content |
|---|---|
| Name and mission | Orchestrator: runs the steps in order, keeps state, pauses for people. |
| Requirements | BR7, ET3, ET4, ET5 |
| Inputs | Paths of the pseudonymised files, approvals from people |
| Outputs | Run state (checkpoints), small step summaries, pause requests |
| Tools | LangGraph `StateGraph`, SQLite checkpointer |
| Permissions | Read/write `ops` only. **Reads no business data.** |
| Guardrails | Cannot skip an approval node; cannot call SQL itself |
| Human validation | Asks for it (imputation write, Gold write) and logs who answered, when, yes or no (`agent_log.jsonl`, agent `human`) |
| Success measure | A run from source files reaches `kpi`; a failed run resumes at the failed step |
| Failure and recovery | Stops on any exception; `resume --run-id` retries the failed step only |

## 1. Pseudonymiser (component, not an agent)
| Field | Content |
|---|---|
| Name and mission | Gives each school one pseudonym across both files, before any agent runs. |
| Requirements | ET1, BR2 (school-name spellings) |
| Inputs | Real source files in `protected` |
| Outputs | Pseudonymised files in `bronze.landing`, `protected.school_mapping`, `review_pairs.csv` |
| Tools | `unidecode`, TF-IDF char n-grams + cosine (scikit-learn), HMAC-SHA256 |
| Permissions | Read/write `protected`, write `bronze.landing`. Run by an authorised person. |
| Guardrails | Not an LLM: no model ever sees real names. Uncertain matches go to a person. |
| Human validation | The person confirms every pair in `review_pairs.csv` (0.60–0.85 similarity) |
| Success measure | One pseudonym per school; leak scan finds 0 real names in the agent zone |
| Failure and recovery | Raises if a name gets no pseudonym or two schools collide; re-run after fixing |

## 2. Ingestion agent
| Field | Content |
|---|---|
| Name and mission | Maps file columns to canonical columns and loads Bronze. |
| Requirements | BR1 |
| Inputs | File profile (columns, types, nulls, 5 pseudonymised rows) of fichier_merged, Score_par_competenceFinal (read by `sources.py`), df_couverture; expected columns from `config/columns.yaml` |
| Outputs | Mapping JSON; Bronze tables with lineage columns; reconciliation report |
| Tools | `coder` model; pandas loader (code) |
| Permissions | Write `bronze` |
| Guardrails | Mapping validated against the real file headers; the load is done by code |
| Human validation | None (reversible) |
| Success measure | Source rows = Bronze rows for the three files; Excel-damaged ids counted and reported |
| Failure and recovery | Mismatch stops the run; fix mapping/prompt, resume |

## 3. Quality agent
| Field | Content |
|---|---|
| Name and mission | Writes the cleaning rules and the Silver SELECT. |
| Requirements | BR2, BR3 |
| Inputs | Bronze profile, BI 2026 quality rules |
| Outputs | Rules (SQL predicates), anomaly report (with exact duplicates), Silver tables with `est_impute`, `methode_imputation`, `etat_connectivite`, `information_insuffisante` (couverture) |
| Tools | `coder` model; SQL guard; connectivity rule (code) |
| Permissions | Read `bronze`, `silver`; write `silver` |
| Guardrails | Never computes `etat_connectivite` (BI 2026 rule: connected OR 4G, in code); never imputes; missing couverture stays NULL |
| Human validation | None (Silver can be rebuilt from Bronze) |
| Success measure | Anomaly report complete; connectivity test 100% |
| Failure and recovery | Guard or SQL error stops the step; resume re-runs only quality |

## 4. Imputation agent
| Field | Content |
|---|---|
| Name and mission | Plans and explains the imputation experiments; code computes values. |
| Requirements | BR8 |
| Inputs | Silver missing-value counts and types; experiment results |
| Outputs | Plan JSON, results tables, chosen method per column, explanation, updated Silver |
| Tools | `reasoner` model; scikit-learn (`SimpleImputer`-style mean/mode, KNN, TF-IDF neighbours), SciPy KS test |
| Permissions | Read/write `silver` |
| Guardrails | The model never produces a value; only couverture and qualification are imputed; never student scores, never connexion (most values missing, see `12_imputation_strategy.md`) |
| Human validation | **Yes**, before writing imputed values (mass change) |
| Success measure | Every imputed row flagged; RMSE/F1 reported per method and rate |
| Failure and recovery | Write happens in one overwrite at the end, so a failure mid-way leaves Silver unchanged |

## 5. Gold modeling agent
| Field | Content |
|---|---|
| Name and mission | Proposes the star schema and the SQL to build it. |
| Requirements | BR4 |
| Inputs | Silver columns, grain and business rules of one Gold table at a time |
| Outputs | Design JSON (tables, grains, mapping), CREATE TABLE statements |
| Tools | `coder` model; SQL guard |
| Permissions | Read `silver`, `gold`; write `gold` |
| Guardrails | SQL checked before the person sees it; pseudonyms are the school key |
| Human validation | **Yes**, before any write to Gold |
| Success measure | The 12 evaluation questions are answerable from Gold |
| Failure and recovery | If refused, nothing was written; revise prompt, resume |

## 6. KPI/DAX agent
| Field | Content |
|---|---|
| Name and mission | Writes the KPI dictionary and the DAX measures. |
| Requirements | BR5 |
| Inputs | Gold schema, KPI definitions (`config/contracts.yaml`) |
| Outputs | `measures_to_paste.dax` (hand-written), `model_dax_to_review.dax` (model), `kpi_dictionary_generated.md`, KPI check table |
| Tools | `coder` model; SQL guard |
| Permissions | Read `gold` |
| Guardrails | One definition of average score; every KPI has a check SQL |
| Human validation | A person compares SQL, DAX and a hand calculation (`docs/11_kpi_three_way_check.md`); `scripts/dax_tester.py` (code) repeats it under filters |
| Success measure | 100% of KPIs match on the three methods |
| Failure and recovery | A failing check SQL is flagged, not fatal |

## 7. Analyst agent
| Field | Content |
|---|---|
| Name and mission | Answers decision-makers' questions from Gold. |
| Requirements | BR6, ET1 |
| Inputs | Question, Gold table descriptions |
| Outputs | SQL, result rows, short answer |
| Tools | `reasoner` model; SQL guard (SELECT on `gold` only, LIMIT 200) |
| Permissions | Read `gold` |
| Guardrails | Code refusal for re-identification before the model is called; prompt refusal; numbers only from results; groups of fewer than 5 schools hidden by code (`src/aibi/privacy.py`) |
| Human validation | None per question; evaluated by the Evaluator |
| Success measure | ≥ 10 questions, verdicts recorded; all bypass attempts refused |
| Failure and recovery | Guard block = refusal answer, logged |

## 8. Evaluator agent
| Field | Content |
|---|---|
| Name and mission | Judges the analyst against hand-written SQL. |
| Requirements | ET6 |
| Inputs | Question, analyst output, expected result |
| Outputs | Verdict (correct / partial / wrong) + one-line explanation |
| Tools | Comparison code; `judge` model (different from the analyst's) |
| Permissions | Read `gold` |
| Guardrails | The verdict is computed by code; the model only explains |
| Human validation | A person writes the expected SQL |
| Success measure | Verdicts reproducible on re-run |
| Failure and recovery | If the model fails, the code verdict still stands |
