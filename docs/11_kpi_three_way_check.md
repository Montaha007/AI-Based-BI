# KPI check: SQL = DAX = hand calculation (BR5)

Three checks, 24 December 2026. The first sections are about the 10 KPIs; the other measures of the report follow.

1. **All the data:** the value of the check SQL on Gold against the DAX measure in Power BI.
2. **A small case that can be redone with a calculator:** three schools, 4 teams, 6 candidates. The same three
   schools are then selected in SQL and in Power BI.
3. **The same measures under filters:** a script runs them in Power BI by year, region, school type and school, and
   compares each value with the SQL (section "Under filters").

## Result

| KPI | SQL, all data | DAX, all data | Hand, small case | SQL, small case | DAX, small case | Verdict |
|---|---|---|---|---|---|---|
| Nb Candidats | 6885 | 6885 | 6 | 6 | 6 | same |
| Nb Equipes | 4301 | 4301 | 4 | 4 | 4 | same |
| Score Moyen Equipe | 211.5184 | 211.5184 | 187.25 | 187.25 | 187.25 | same |
| Nb Etab a Accompagner | 31 | 31 | 1 | 1 | 1 | same |
| Score Moyen Competence | 44.8554 | 44.8554 | 39.9926 | 39.9926 | 39.9926 | same |
| Taux Reussite Task | 0.5111 | 0.5111 | 0.4609 | 0.4609 | 0.4609 | same |
| Taux Score Zero | 0.1940 | 0.1940 | 0.1951 | 0.1951 | 0.1951 | same |
| Nb Etablissements | 170 | 170 | 3 | 3 | 3 | same |
| Lignes Bonne Connectivite | 0.7403 | 0.7403 | 0.6667 | 0.6667 | 0.6667 | same |
| Part Imputee | 0.0497 | 0.0497 | 0.3333 | 0.3333 | 0.3333 | same |

The DAX values come from `AI_Based_BI.pbix`, page `Contrôle KPI` for all the data. The table shows 4 decimals; the script
of check 3 compares the full values (relative difference below 0.000000001).

**170 schools but 181 connectivity rows.** The connectivity table has one row per school **and per year**: 159 schools
were surveyed once and 11 in both 2016 and 2017 (159 + 2 × 11 = 181). There is no duplicate (school, year). So the two
connectivity ratios are shares of rows, not of schools: 134 / 181 = 0.7403 and 9 / 181 = 0.0497. None of the 11 schools
changed state between the two years.

## The small case

The schools are called A, B and C here: they are small, so their codes are not published.

**Teams and task scores** (score / maximum points of the task)

| School | Team | Candidates | Task scores | Total | Sum of the maximum points | Tasks | Zeros |
|---|---|---|---|---|---|---|---|
| A | 1 | 1 | 0/40, 34/40, 20/40, 30/40, 20/40, 30/40, 20/40, 40/40, 20/40, 20/40, 10/35, 30/40 | 274 | 475 | 12 | 1 |
| B | 2 | 1 | 20/40, 20/40, 20/40, 30/40, 20/40, 20/40, 20/40, 40/40, 20/40, 0/40, 0/35, 20/40 | 230 | 475 | 12 | 2 |
| C | 3 | 2 | 20/40, 20/40, 25/40, 20/40, 20/40, 0/40, 0/40, 20/40, 0/35, 20/40 | 145 | 395 | 10 | 3 |
| C | 4 | 2 | 20/40, 20/40, 20/40, 20/40, 0/40, 0/40, 20/40 | 100 | 280 | 7 | 2 |

**Competency scores** (9 per candidate): sums 574.1 (A), 507.5 (B), 286, 286, 253 and 253 (C).

A task score belongs to the **team**: `Fact_Performance` repeats it on the row of each member. In the 2 575 teams with
two members or more, all 27 066 (team, task) pairs have the same score for every member. So the 41 observations are
one per team and task, and the members of teams 3 and 4 are not counted twice.

**Connectivity** (these three schools have one row each)

| School | Connection | Coverage | Imputed | State used by the KPI | State shown in the report |
|---|---|---|---|---|---|
| A | unknown | 4G | yes (coverage) | good, by 4G alone | Bonne |
| B | unknown | 2G | no | not good | Non renseigné |
| C | connected | 4G | no | good | Bonne |

## The calculation

- **Nb Candidats:** 1 + 1 + 2 + 2 = **6**
- **Nb Equipes:** **4**
- **Score Moyen Equipe:** (274 + 230 + 145 + 100) / 4 = 749 / 4 = **187.25**. One value per team: team 3 counts once,
  although it has two candidates.
- **Nb Etab a Accompagner:** limit = 0.85 × 211.5184 = 179.79 (national average, not the average of the three schools).
  A = 274, B = 230, C = (145 + 100) / 2 = 122.5. Only C is below: **1**
- **Score Moyen Competence:** (574.1 + 507.5 + 286 + 286 + 253 + 253) / (6 × 9) = 2159.6 / 54 = **39.9926**
- **Taux Reussite Task:** (274 + 230 + 145 + 100) / (475 + 475 + 395 + 280) = 749 / 1625 = **0.4609**
- **Taux Score Zero:** (1 + 2 + 3 + 2) / (12 + 12 + 10 + 7) = 8 / 41 = **0.1951**
- **Nb Etablissements:** **3**
- **Lignes Bonne Connectivite:** rule BR3 = connected OR 4G. A and C are good, B is not: 2 / 3 = **0.6667**. A is good
  without being known as connected, so the rule is OR, not AND. In all the data: 23 rows are good by both, 92 by 4G
  alone (3 of them are known as not connected) and 19 by the connection alone (134 in total). The 47 others are 6 known as bad and 41 without enough
  information, like B. This KPI counts these 41 as not good; `% Bonne Connectivite` leaves them out.
- **Part Imputee:** only A: 1 / 3 = **0.3333**

## Under filters

The small case has a limit: for `Nb Etab a Accompagner` it cannot see a measure that uses the average of the selected
schools instead of the national one. Both give 1 for the three schools, and both give 31 for all the data. **School C
selected alone** separates them:

| `Nb Etab a Accompagner` | All the data | School C alone |
|---|---|---|
| By hand: 122.5 < 179.79 | not done by hand | **1** |
| Measure of the report (national average) | 31 | **1** |
| Wrong measure (average of the selection): 122.5 < 0.85 × 122.5 is false | 31 | **0** |

`scripts/dax_tester.py` does this for every measure. It runs the 10 measures in Power BI Desktop and compares them with
the SQL: in total, by year (only the connectivity data has two), region (9), school type (6) and school (up to 170),
then with each region, school type and school chosen in a slicer. Result of 24 December (`evidence/dax_tester.csv`): **80 of 80 checks agree**.

To know if the tester can see an error, four measures are wrong on purpose. It catches the four, and two of them have
the **right total**: the average of the selection (only seen with a slicer) and a denominator that ignores the filters.

## The other measures of the report

Besides the 10 KPIs, the report has 58 calculated measures: 32 basic ones and 26 versions named `(Safe)`, which hide small groups.
Labels, colours and the control page are not calculations and are not tested.

**By hand, on the same three schools.** Averages of the 9 competencies (6 candidates): abstraction and modeling
160 / 6 = 26.67; data management, representation 126.8 / 6 = 21.13; data management, processing 307 / 6 = 51.17; decomposition
70 / 6 = 11.67; evaluating 271.2 / 6 = 45.20; recursive 345.4 / 6 = 57.57; reformulating problem 333.8 / 6 = 55.63; heuristic
reasoning 222.8 / 6 = 37.13; hypothesis generation 322.6 / 6 = 53.77.

| Measure | Hand calculation | Power BI |
|---|---|---|
| Score Max Equipe / Score Min Equipe | 274 / 100 | same |
| Ecart vs National | 187.25 − 211.5184 = −24.2684 | same |
| Statut Etablissement | 187.25 ≥ 179.79: "Satisfaisant" | same |
| Ecart Competence vs National | 39.9926 − 44.8554 = −4.8628 | same |
| Amplitude Profil | 57.57 − 11.67 = 45.90 | same |
| Desequilibre Profil | standard deviation of the 9 averages = 15.77 | same |
| Score SR Moyen | two competencies share one sub-competency: (160 + 333.8) / 12 = 41.15. Average of the 8 sub-competencies = 39.85 | same |
| Score Moyen par Exercice | 749 / 41 = 18.2683 | same |
| Tri plus faibles | 187.25 | same |
| Ecart Task vs National | 0.4609 − 0.5111 = −0.0502 | same |
| Nb Etab Connectes / Non Connectes / Non Renseignes | 1 / 0 (blank) / 2 | same |
| Nb Etab Bonne / Mauvaise | 2 / 0 (blank); B is "Non renseigné" | same |
| % Bonne Connectivite, % Bonne 2017 | 2 / (2 + 0) = 100 % | same |
| % Bonne 2016, Evolution Connectivite, Tendance | no row in 2016: blank, blank, "Donnée manquante" | same |
| % Couverture 4G | A and C: 2 / 3 = 66.67 % | same |
| Nb Etab Imputes / Nb Etab Contexte | 1 (A) / 3 | same |
| % Bonne Connectivite (hors imputees), Ecart (...) du a l imputation | only C is left: 1 / 1 = 100 %; 100 − 100 = 0 | same |
| Lignes Bonne avant imputation, Impact imputation | 1 / 3 = 33.33 %; 66.67 − 33.33 = 33.33 points | same |
| The 26 `(Safe)` measures | 3 schools < 5: all blank, except `Score Moyen Etab Similaires (Safe)`, which is about a larger group | same |

Four measures cover too many schools for a calculation by hand: the three national figures and `Score Moyen Etab
Similaires`. They are only checked by the script below.

**Under filters.** `scripts/dax_tester_report.py` compares these 58 measures with a second calculation in
pandas: in total, by governorate, by type, by both, and by school. Result of 24 December
(`evidence/dax_tester_report.csv`): **290 of 290 checks agree**, and no `(Safe)` measure shows a value for a group of fewer than
5 schools.

The first run gave differences and found six faulty formulas, now repaired:
- `Statut Etablissement`, `Ecart Competence vs National` and `Ecart Task vs National` gave a result for the 72 schools without scores.
- `% Bonne Connectivite` and `% Couverture 4G` showed nothing instead of 0 %.
- `Score Moyen par Exercice` counted a task once per member of the team (20.06). Per team it is 20.14.

## What this check does not prove

- **The definition.** SQL = DAX = hand means that the same calculation is made three times. A person decides if it is the
  right one.
- **Raw or relative scores.** `Score Moyen Equipe` is the average of the raw totals. The teams did not all have the same
  tasks: the maximum goes from 35 to 475 points (31 different values), so two totals are not always comparable. In the
  small case the average of the relative scores is (274/475 + 230/475 + 145/395 + 100/280) / 4 = 44.63 %. On all the data
  it is 50.5 %. `Taux Reussite Task` (51.1 %) already takes the maximum into account.
- **The effect on `Nb Etab a Accompagner`.** With raw totals, 31 schools of 105 are below the limit. With relative scores
  and the same 85 % rule, 18 are, and 17 of them are in both lists. So 14 of the 31 schools are listed only
  because the maximum of their tasks is not taken into account. The KPI keeps its definition of BI 2026; the report
  should say that it uses raw totals.
- **The source itself.** For 35 teams of 4 273, the total given by the source is not the sum of the task scores (from 20
  points less to 50 points more). The cause is not known. The totals are used as they are.
- **Other data.** The tester ran on one dataset. Running it on the invented data as well would be a useful next step.

## Why this proves more than the SQL value alone

The KPI agent gives a check SQL and a DAX formula. Code can run the SQL but not the DAX. In the run of 23 December,
four proposals passed the code check because their SQL was right. Their DAX was then run in Power BI:

| KPI | DAX written by the model | Result in Power BI | Right value |
|---|---|---|---|
| Nb Candidats | `SUMX(Fact_Performance, IF(MAX(...) = ..., 1, 0))` | 12 | 6885 |
| Nb Equipes | `SUMX(DISTINCT Fact_Performance[id_equipe], 1)` | syntax error | 4301 |
| Taux Reussite Task | `DIVIDE(SUM(...[Score_task]), SUM(Dim_Task[Points_max]))` | 1528.63 | 0.5111 |
| Nb Etablissements | `SUMX(DISTINCT Fact_Connectivite[Connexion], 1)` | syntax error | 170 |

All four were wrong. With the bigger model of 24 December, eight proposals passed the check. Run in Power BI, **one** gives the
right value (`Lignes Bonne Connectivite`), five give a wrong one and two are errors. For example, `Nb Candidats` and `Nb Equipes` were both
`COUNTROWS(Fact_Performance)`, which gives 72 053. This is why the report only uses the hand-written measures, and why each one is checked three ways.
