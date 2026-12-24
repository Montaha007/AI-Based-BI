# Row-level security (Scenario B) in Power BI Desktop (free)

## Model (your BI 2026 model, adapted)
- `Dim_Etablissement[Cle_etab]` and `[Libelle]` hold **pseudonyms only** (ECOLE_XXXXXXXX).
  In BI 2026 `Cle_etab` was `school_id = etablissement|region|pays`: point the Power Query
  step to `gold.dim_etablissement.school_pseudo` instead. Every page uses these columns.
- `Ecole_Noms` is a small separate table: `Cle_etab`, `Nom_reel`, `Email_directeur`.
  Load it from `protected.school_mapping` with the **authorised** account only (never from Gold).
  Relationship: `Ecole_Noms[Cle_etab]` many to one `Dim_Etablissement[Cle_etab]`, single direction
  (Ecole_Noms filters nothing else). Not 1 to 1: Power BI makes a 1 to 1 relationship filter both ways, so the
  role would also hide the other schools. Hide the table from report view.
- Only one visual (the director page title card, measure `[Titre Ecole]`) shows `Nom_reel`.

## Roles (Modeling > Manage roles)
| Role | Table | DAX filter | Effect |
|---|---|---|---|
| Directeur | Ecole_Noms | `[Email_directeur] = USERPRINCIPALNAME()` | sees the real name of their own school only |
| Directeur | Dim_Etablissement | `[Cle_etab] IN VALUES ( Ecole_Noms[Cle_etab] )` *(optional)* | restrict all pages to their school, or leave it off so they can compare with pseudonymised peers |
| National | Ecole_Noms | `FALSE()` | sees no real name at all, only pseudonyms |
| Expert / Transformation | Ecole_Noms | `FALSE()` | same as National |

## Test (Modeling > View as)
1. View as **National**: every school shows as ECOLE_..., the title card shows the pseudonym.
2. View as **Directeur** + *Other user* = a director email from the table: only that school's
   name appears; other schools stay pseudonyms.
3. View as **Directeur** + an email not in the table: no real name anywhere.
Take a screenshot of each for the report (BR7 / ET1 evidence).

## k >= 5 rule
Use the `(Safe)` measures from `dax/measures_template.dax` on national and regional pages, and
show `region` instead of `gouvernorat` where a governorate has fewer than 5 schools.

Note: RLS is enforced when the report is published to the Power BI service (paid). In Desktop,
"View as" is how you demonstrate it for free; say so in the report.
