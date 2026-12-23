# Activity 1.3 — Architecture

**Type:** orchestrator–workers, with a generator–critic pair (analyst ↔ evaluator) and human
checkpoints. Sequential at heart because each layer needs the previous one; an orchestrator
adds state, recovery and approvals that a plain sequence would not have.

```mermaid
flowchart TB
  subgraph PZ["PROTECTED ZONE: real names, authorised people only"]
    RAW["Teacher files<br/>fichier_merged, Score_par_competence, df_couverture"] --> PS["Pseudonymiser<br/>(code, not an agent)<br/>normalise, TF-IDF match, HMAC"]
    KEY[("Secret scope / mapping")] --> PS
    PS -. uncertain pairs .-> HUM0{{"Person confirms matches"}}
  end
  PS == "only pseudonyms cross" ==> ING
  subgraph AZ["AGENT ZONE: pseudonyms only"]
    ORCH["Orchestrator<br/>state, checkpoints, approvals<br/>reads no data"]
    ING["Ingestion agent<br/>Bronze + reconciliation"] --> QUAL["Quality agent<br/>Silver + anomaly report"]
    QUAL --> IMP["Imputation agent<br/>experiments (scikit-learn)"]
    IMP --> H1{{"Human approves<br/>mass imputation"}}
    H1 --> GOLD["Gold modeling agent<br/>star schema"]
    GOLD --> H2{{"Human approves<br/>Gold write"}}
    H2 --> KPI["KPI/DAX agent<br/>dictionary + measures"]
    KPI --> PBI["Power BI<br/>RLS, k ≥ 5, imputed share"]
    KPI --> AN["Analyst agent<br/>questions on Gold"]
    AN <--> EV["Evaluator agent<br/>verdicts vs hand SQL"]
  end
  ORCH -.-> ING & QUAL & IMP & GOLD & KPI
```

## Where the boundary sits
Names are normalised, matched (TF-IDF) and pseudonymised **inside the protected zone, before
cleaning by agents**. This resolves the Scenario A × B conflict: TF-IDF needs real names, so it
runs there, as code, and the agents only ever see `ECOLE_XXXXXXXX`. Two spellings of one school
get one pseudonym because matching happens before hashing.

## If the volume is multiplied by 100
- Replace pandas loaders with Spark (`read_files`, Delta) and run the cleaning SQL on the warehouse.
- Pseudonymiser: blocking by governorate before TF-IDF to keep comparisons linear.
- KNN imputation: approximate neighbours or per-region models.
- Agents still see only profiles and samples, so their prompts do not grow with the data.
