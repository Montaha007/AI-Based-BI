# Draft answers to the reflection questions

Drafts to adapt with your own results. Replace bracketed parts after your runs.

## Activity 1
- **Is the orchestrator an agent like the others?** No. It decides order and waits for people, but it reads no business data and writes only run state (`ops`). Its permission set is the smallest.
- **Who checks each agent's work, and how do we avoid self-validation?** Code checks first (SQL guard, reconciliation counts, pytest for the connectivity rule). The evaluator judges the analyst with a different model and a code-computed verdict against SQL written by a person. People approve Gold writes and mass imputation.
- **Is imputation the quality agent's job or a separate agent?** Separate: different tools, different failure mode, a human checkpoint in between, and instructions that would become too long together.
- **Anonymise before or after cleaning?** Name cleaning (normalisation and matching) must happen before pseudonymisation, otherwise two spellings get two pseudonyms and joins between the two files break. In BI 2026 the alias fixes were hard-coded by hand in the notebook; in AI-Based BI they become matching code + a person answering review_pairs.csv, blocked by region so that two schools with the same name in two regions are not merged. So: name normalisation and matching first, in the protected zone, by code; then pseudonymisation; then agent-side cleaning of everything else.
- **Volume × 100?** See `03_architecture.md`: Spark everywhere, blocking for matching, approximate KNN; prompts do not grow because agents see profiles, not data.

## Activity 2
- **Mistakes agents made** — see the six real examples in `09_first_real_runs.md` (inverted filter, missing values dropped, columns of another table, wrong grain, a sentence not backed by the query). Add those of your runs on the real data.
- **Missing context** — the BI 2026 quality rules, the exact column contract, the score range (0 to max per task, 30/35/40), the grain of the scores file (candidate x task, with the team total repeated on every row), the 3-line header of the competence file, and the fact that "Qualification" is urbaine/rural and not the network (a model would guess wrong; BI 2026 found it by profiling).
- **Concrete BI 2026 traps an agent would fall into** — reading 18-digit ids as numbers (they lose digits), summing `Score_Total_equipe` per candidate instead of taking one value per team, treating the 17 Excel-damaged ids (1,82593E+14) as valid, reading " hypothesis generation" (leading space) as a different competency.
- **Proving a DAX measure is right** — compute it three ways (check SQL, DAX Studio, by hand on a small case). If two agents computed "average score" differently (mean of task scores versus mean of team totals), every comparison between pages would be wrong; hence one definition in the dictionary, reused everywhere. Real example from BI 2026: the model had three average-score measures (Score Moyen Equipe, Gold Score Moyen, Score Moyen Task); we keep Score Moyen Equipe (211.50) as the only "average score" and rename the others.

## Activity 3
- **Is imputing student scores legitimate?** Usually not: a missing score often means "did not answer", which is information. BI 2026 kept the 17 missing team totals as NULL; we keep that choice. We impute contextual fields only: couverture and qualification in df_couverture.csv. We do NOT impute "Connexion de l'etablissement": about 71% is missing, so imputing would invent most of the column and could flip many schools to "bonne".
- **Business impact to report** — the % of schools in "bonne" connectivity before and after imputation (`good_connectivity_rate_diff`), and the average team score by etat_historique (BI 2026: bonne 216.70, mauvaise 196.53).
- **Effect of the mean** — shrinks variance and weakens correlations (every imputed row gets the same value). KNN keeps local structure and so less of that bias, but can still pull values towards dense groups.
- **Why normalise before KNN?** Distances are dominated by the column with the largest scale. Categorical variables must be one-hot encoded (or use a text similarity such as TF-IDF), not given arbitrary numbers.
- **Can every method impute every type?** Mean: numbers only (mode for categories). KNN: numbers and categories (majority vote). TF-IDF: text-like fields; for numbers it only works through the neighbours' values.
- **Leakage** — learn neighbours and statistics only from observed values of the masked copy, never from the hidden truth; when you evaluate, fit on training rows only.
- **Should a decision-maker know?** Yes: Power BI shows `Imputed Share` on every page and a before/after page.

## Activity 4
- **Pseudonymisation vs anonymisation** — our data is pseudonymised, not anonymous: with the key or mapping, and with quasi-identifiers (governorate, school type, size), schools can be re-identified. GDPR still applies to pseudonymised data.
- **Why is an unkeyed hash weak?** The list of schools is public: hash every name and compare. HMAC with a secret key prevents this.
- **Stable pseudonyms across campaigns?** Yes for comparisons over time; the risk is that linking campaigns accumulates quasi-identifiers. Rotate the key if a campaign must not be linked.
- **Who holds the secret?** The authorised person (protected zone), never an agent.
- **Quasi-identifiers** — governorate, region, school type, number of candidates, connectivity profile. Hence k ≥ 5 and region-level generalisation.
- **Law** — GDPR (EU) and Tunisian Organic Law no. 2004-63 on personal data. Check the current texts before quoting them.

## Activity 5
- **Recoverable if ingestion fails? If imputation fails mid-batch?** Yes: checkpoints after each step; imputation writes in one overwrite at the end, so a mid-batch failure leaves Silver unchanged.
- **Never without human validation** — writing Gold, mass imputation, any re-identification, deleting data.
- **In hindsight** — [after your runs: which agent you would merge or add].
