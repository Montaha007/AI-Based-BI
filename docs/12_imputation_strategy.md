# Imputation strategy, column by column (Activity 3, step 4)

Results of the run of 23 December 2026 on the connectivity file (`agent_outputs/3_imputation.md`): values were hidden
in complete rows at 5 %, 15 % and 30 %, then imputed with three methods. For these text columns "mean" means the most
frequent value. The table gives the average of the three rates.

| Column | Missing | F1 most frequent | F1 KNN | F1 TF-IDF | Decision |
|---|---|---|---|---|---|
| `couverture` | 9 of 186 rows | 0.15 | **0.43** | 0.33 | **KNN** |
| `qualification` | 9 of 186 rows | 0.34 | 0.75 | **0.84** | **TF-IDF** |
| `connexion` | 140 of 186 rows (75 %) | not tested | not tested | not tested | **not imputed** |
| team total, task and competency scores | few | see below | see below | see below | **not imputed** |

## Why

- **`couverture`: KNN, with caution.** Schools of the same place and type often have the same network, so neighbours
  help. KNN has the best F1 and moves the rate of good connectivity the least: at 30 % hidden, +1.7 points, against
  +5.1 with TF-IDF and +11.3 with the most frequent value. But 0.43 is a weak score: there are many rare values
  ("2G/EDGE", "3G/4G"), and at 30 % the F1 falls to 0.24. An imputed coverage is an estimate, not a fact. We accept it
  because only 9 rows are concerned, each one is flagged, and the report shows the rate before and after.
- **`qualification` (urban / rural): TF-IDF.** The place and the type of school, read as text, say a lot about it. The F1
  stays high when more values are hidden (0.80, 0.96, 0.76), while KNN falls to 0.54 at 30 %. With so few rows, the
  difference at 5 % and 15 % is one or two schools: only the 30 % rate really separates the methods.
- **`connexion`: left empty.** About 75 % is missing. Imputing would invent most of the column, and one value "connecté"
  is enough to make a school "bonne" (rule: connected OR 4G). The missing value is shown as "Non renseigné".
- **Scores: left empty.** A missing score can mean "did not answer", which is information about the pupil. The experiment on
  known team totals gives an error of 73 to 80 points, as large as the spread of the scores (77.5): a guess
  (`evidence/imputation_scores_experiment.csv`).
- **Region and names of schools: not imputed.** A wrong region would move a school to another group. Rows without a
  match stay "Non apparié".

## Limits

- One random draw per rate (fixed seed), on fewer than 190 rows: small differences are not proof.
- Values were hidden at random. Real missing values may not be random (for example schools without a network that did not
  answer), so the real error can be larger.
- F1 counts each rare value as much as a common one. That is why it is low for `couverture` although the accuracy is
  0.62 to 0.78.
