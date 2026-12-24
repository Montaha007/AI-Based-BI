# Power BI: what to do, in order

Work on a COPY of your BI 2026 report (`File > Save as`, for example `AI_Based_BI.pbix`). The tables below hold codes
only, never a school name. The tables have the names of your BI 2026 model; some columns differ and must be mapped again.

## 1. Load the six tables
Folder: `data\gold_export\powerbi` of this repository (made by `python scripts/export_powerbi.py`).

| File | One row per |
|---|---|
| Fact_Performance.csv | candidate and task |
| Fact_Competence.csv | candidate and competency |
| Fact_Connectivite.csv | school and year |
| Dim_Etablissement.csv | school |
| Dim_Task.csv | task |
| Dim_Competence.csv | competency |

`Home > Get data > Text/CSV`, one file at a time, then **Transform data**:
- `id_candidat` and `id_equipe`: type **Text**. They have 18 digits: as numbers they lose digits and the counts are wrong.
- `Score_task`, `Score_Total_equipe`, `Score_competence`, `Points_max`: type **Decimal number**. The files use a decimal
  point: if the numbers look wrong, use `Change type > Using locale > English (United States)`.
- `Est_impute`: type **True/False**.

To keep your existing pages, replace the source of each old query with the new file instead of adding a second table.

## 2. Relationships (Model view), all "one to many", single direction
- `Dim_Etablissement[Cle_etab]` to `Cle_etab` of the three Fact tables
- `Dim_Task[Task]` to `Fact_Performance[Task]`
- `Dim_Competence[Id_competence]` to `Fact_Competence[Id_competence]`

## 3. Measures
Copy each measure of `powerbi\dax\measures_to_paste.dax` (`Modeling > New measure`, one at a time, in the order of the
file: some use the previous ones). Do not paste `model_dax_to_review.dax`: it holds the model's wrong formulas, for the report.

Check with one card per measure, with no filter:

| Measure | Expected |
|---|---|
| Nb Candidats | 6885 |
| Nb Equipes | 4301 |
| Score Moyen Equipe | 211.52 |
| Nb Etab a Accompagner | 31 |
| Score Moyen Competence | 44.86 |
| Taux Reussite Task | 0.511 |
| Taux Score Zero | 0.194 |
| Nb Etablissements | 170 |
| Lignes Bonne Connectivite | 0.740 |
| Part Imputee | 0.050 |

A different value: send the measure name and the value you see. Run in Power BI on 24 December 2026: the 10 values match
(`11_kpi_three_way_check.md`).

## 4. Imputed data (BR8)
Put a card with `Part Imputee` on the connectivity page. Then add the "Safe" measures of
`powerbi\dax\measures_template.dax` (groups of fewer than 5 schools stay blank).

## 5. Row-level security
Follow `powerbi\rls_roles.md`. For the demo, use an INVENTED name table (for example "College Exemple"): the real names
are then never in the file you hand in.

## 6. Screenshots for the report
1. The page with the 10 KPI cards
2. The connectivity page with `Part Imputee`
3. `Modeling > View as`: National (codes only), Directeur (one name), Directeur with an unknown email (no name)
4. The Model view with the relationships

## Optional: read the tables from Databricks instead of the files
The same coded data is in Databricks (catalog `workspace`, schemas `bronze_ai`, `silver_ai`, `gold_ai`). The files of step 1
are simpler: they already have the BI 2026 names and the "fewer than 5 schools" rule, which the `gold_ai` tables do not.
Do not load `bebras_dw` for this project: those BI 2026 tables hold real school names.
