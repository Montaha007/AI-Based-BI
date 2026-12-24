"""Creates a FAKE dataset in the EXACT layout of the three teacher files, so everything can be built
and tested before touching the real data, and shown to an AI tool. All school names are invented.

Writes, in data/fake/raw/ (the "protected zone" of the fake world):
  fichier_merged.csv              ";"  1 row = 1 candidate x 1 task, same 21 columns as the real file
  Score_par_competenceFinal.csv   ";"  3 header lines (SR category, SR sub-skill, id + CT names)
  df_couverture.csv               ","  1 row = 1 school x 1 year (2016, 2017), connexion mostly missing
with the same traps as the real files: 18-digit ids, a few ids in scientific notation, misspelt
school names across files, two different schools sharing a name in different regions, missing
team scores, missing connectivity fields, an "Unnamed: 9" column.

Also writes data/fake/aibi.duckdb with a ready-made, pseudonymised Gold in the BI 2026 shape
(6 dimensions, 5 facts) so the analyst and evaluator can be built before the real handoff.
Run:  python scripts/generate_fake_data.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

RNG = np.random.default_rng(7)
GOV_REGIONS = {  # governorate -> "regions" as they appear in the source (cities / delegations)
    "tunis": ["tunis", "la marsa"], "ariana": ["ariana"], "ben arous": ["ben arous"],
    "bizerte": ["bizerte", "menzel bourguiba"], "nabeul": ["nabeul", "kelibia"],
    "sousse": ["sousse"], "monastir": ["monastir", "moknine"], "sfax": ["sfax"],
    "kairouan": ["kairouan"], "gabes": ["gabes"], "medenine": ["medenine", "djerba"],
    "tozeur": ["tozeur"], "kasserine": ["kasserine"], "tataouine": ["tataouine"],
}
CT = ["Reformulating problem", "Recursive", "Abstraction and modeling", "Decomposition", "Evaluating",
      " hypothesis generation", "heuristic reasoning", "Data management-processing", "Data management-Representation"]
SR_SUB = ["Design and modeling an experiment or system", "Identifying regularities in pattern of data",
          "Design and modeling an experiment or system", "Reformulating problem", "inference",
          "Predicting result and hypothesis generation", "Probabilistic reasoning", "Graphing", "correlational analysis"]
SR_CAT = ["Hypothetico-deductive reasoning", "Experimental Design", "Experimental Design", "Experimental Design",
          "Hypothetico-deductive reasoning", "Hypothetico-deductive reasoning", "Quantitative", "Data analysis",
          "Data analysis"]
NAMES = ["Les Oliviers", "El Amal", "Ennour", "Les Jasmins", "El Wafa", "Les Palmiers", "Errahma", "El Fajr",
         "Ennasr", "Les Orangers", "El Massira", "Annour", "Les Roses", "El Hidaya", "Essalem", "Les Pins",
         "El Ikhlas", "Ennajah", "Les Lilas", "El Moustakbel"]
KIND = ["lycee", "college", "ecole preparatoire", "ecole primaire"]
TASKS = [(f"Tache {i:02d}", [30, 35, 40][i % 3]) for i in range(1, 25)]


def _id18() -> str:
    return str(RNG.integers(10**17, 10**18 - 1))


def misspell(name: str) -> str:
    ops = [lambda s: s.replace("preparatoire", "prepatratoire"), lambda s: s.upper(),
           lambda s: s.replace(" ", "  ", 1), lambda s: s.replace("ee", "ée"),
           lambda s: s[:-1] if len(s) > 10 else s, lambda s: s.replace("el ", "el-")]
    return ops[int(RNG.integers(len(ops)))](name)


def make_schools(n=48):
    rows = []
    govs = list(GOV_REGIONS)
    for i in range(n):
        gov = govs[i % len(govs)]
        region = GOV_REGIONS[gov][i % len(GOV_REGIONS[gov])]
        name = f"{KIND[i % 4]} {NAMES[i % len(NAMES)].lower()} {region}"
        rows.append({"name": name, "region": region, "gov": gov, "level": RNG.normal(0, 1)})
    # two DIFFERENT schools with the same name in different regions (homonyms, must stay distinct)
    rows.append({"name": "college les oliviers", "region": "tozeur", "gov": "tozeur", "level": -0.5})
    rows.append({"name": "college les oliviers", "region": "tunis", "gov": "tunis", "level": 0.6})
    return pd.DataFrame(rows)


def make_performance(schools: pd.DataFrame):
    rows, comp_rows = [], []
    for _, s in schools.iterrows():
        for _t in range(int(RNG.integers(3, 8))):
            team = _id18()
            size = int(RNG.integers(1, 3))
            members = [_id18() for _ in range(size)]
            skill = s.level + RNG.normal(0, 1)
            done = RNG.choice(len(TASKS), size=int(RNG.integers(8, 14)), replace=False)
            task_scores = {}
            for k in done:
                name, pts = TASKS[k]
                p = 1 / (1 + np.exp(-(skill - (k - 12) / 6)))
                task_scores[name] = float(RNG.binomial(pts // 5, p) * 5)
            total = sum(task_scores.values())
            if RNG.random() < 0.02:
                total = np.nan                      # missing team score (kept as NULL in BI 2026)
            for m in members:
                ct = np.clip(RNG.normal(30 + 15 * skill, 15, size=9), 0, 100).round(1)
                comp_rows.append([m] + list(ct))
                for name, sc in task_scores.items():
                    shown = s["name"] if RNG.random() > 0.08 else misspell(s["name"])
                    rows.append({"id_candidat": m, "id_equipe": team, "num_equipe": int(RNG.integers(1, 40)),
                                 "Nombre_equipe": size, "Score_Total_equipe": total, "Task": name,
                                 "Score_task": sc, "Etablissement": shown, "Region_etablissement": s.region,
                                 "Unnamed: 9": s.gov, "code_zipe": int(RNG.integers(1000, 9999)), "Pays": "Tunisie",
                                 **{c: float(v) for c, v in zip(CT, RNG.integers(0, 15, 9))}})
    perf = pd.DataFrame(rows)
    blank = RNG.choice(len(perf), 12, replace=False)
    perf.loc[blank[:6], "Task"] = None                               # rows without task
    perf.loc[blank[:6], "Score_task"] = np.nan
    perf.loc[blank[6:], CT] = np.nan                                 # CT columns missing
    comp = pd.DataFrame(comp_rows, columns=["id_candidat"] + [c.strip() for c in CT])
    for i in RNG.choice(len(comp), 4, replace=False):                # Excel scientific notation, unrecoverable
        comp.at[i, "id_candidat"] = f"{int(comp.at[i, 'id_candidat']) / 1e17:.5f}E+17".replace(".", ",")
    return perf, comp


def write_competence_file(comp: pd.DataFrame, path: Path):
    header1 = ["Sub skills of RL/SR"] + SR_CAT
    header2 = ["Sub SR"] + SR_SUB
    header3 = ["id_candidat"] + [c.strip() for c in CT]
    lines = [";".join(header1), ";".join(header2), ";".join(header3)]
    for _, r in comp.iterrows():
        lines.append(";".join([str(r.iloc[0])] + [f"{v:.1f}" for v in r.iloc[1:]]))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_couverture(schools: pd.DataFrame):
    rows = []
    for _, s in schools.iterrows():
        if RNG.random() < 0.12:
            continue                                                 # some schools have no survey ("non apparie")
        for year in ([2016, 2017] if RNG.random() < 0.4 else [2017]):
            rows.append({
                "Etablissement": s["name"] if RNG.random() > 0.3 else misspell(s["name"]),
                "Region_etablissement": s.region, "Pays": "Tunisie", "Year": year, "Gouvernorat": s.gov,
                "Connexion de l'etablissement": (RNG.choice(["Connecté", "Non connecté"], p=[0.7, 0.3])
                                                 if RNG.random() < 0.3 else None),
                "couverture d'internet": (RNG.choice(["4G", "3G", "2G/EDGE"], p=[0.7, 0.2, 0.1])
                                          if RNG.random() > 0.05 else None),
                "Qualification": RNG.choice(["urbaine", "rural"]) if RNG.random() > 0.05 else None,
                "Connectivité": 1.0 if RNG.random() < 0.25 else np.nan,
            })
    return pd.DataFrame(rows)


def fake_gold(schools, perf, comp, couv):
    """A pseudonymised Gold in the BI 2026 shape (6 dimensions, 5 facts)."""
    from aibi.rules.connectivity import connectivity_state, information_insuffisante

    schools = schools.copy()
    schools["school_pseudo"] = [f"ECOLE_{i:04d}" for i in range(1, len(schools) + 1)]
    key = {(n, r): p for n, r, p in zip(schools.name, schools.region, schools.school_pseudo)}
    p = perf.copy()
    p["school_pseudo"] = [key.get((n, r)) for n, r in zip(p.Etablissement, p.Region_etablissement)]
    p = p.dropna(subset=["school_pseudo"])              # misspelt rows are dropped in the FAKE gold only
    p["annee"] = 2018
    c = couv.copy()
    c["school_pseudo"] = [key.get((n, r)) for n, r in zip(c.Etablissement, c.Region_etablissement)]
    c = c.dropna(subset=["school_pseudo"]).drop_duplicates(["school_pseudo", "Year"])
    cx, cv = c["Connexion de l'etablissement"], c["couverture d'internet"]
    c["etat_connectivite"] = [connectivity_state(a, b) for a, b in zip(cx, cv)]
    c["information_insuffisante"] = [information_insuffisante(a, b) for a, b in zip(cx, cv)]
    fact_connectivite = c.rename(columns={"Year": "annee", "Gouvernorat": "gouvernorat",
                                          "Connexion de l'etablissement": "connexion",
                                          "couverture d'internet": "couverture", "Qualification": "qualification"})[
        ["school_pseudo", "annee", "gouvernorat", "connexion", "couverture", "qualification",
         "etat_connectivite", "information_insuffisante"]].assign(est_impute=False, methode_imputation=None)
    last = fact_connectivite.sort_values("annee").groupby("school_pseudo").tail(1)
    dim_etab = schools[["school_pseudo", "region", "gov"]].rename(columns={"gov": "gouvernorat"}).assign(pays="tunisie")
    dim_etab["type_etablissement"] = [" ".join(n.split(" ")[:2]) if n.startswith("ecole") else n.split(" ")[0]
                                      for n in schools.name]
    dim_etab = dim_etab.merge(last[["school_pseudo", "annee", "etat_connectivite", "information_insuffisante"]],
                              on="school_pseudo", how="left")
    dim_etab["etat_historique"] = np.where(dim_etab.etat_connectivite.isna(), "non apparie",
                                           np.where(dim_etab.information_insuffisante == 1, "information insuffisante",
                                                    dim_etab.etat_connectivite))
    dim_etab = dim_etab.rename(columns={"annee": "annee_connectivite_reference"}).drop(
        columns=["etat_connectivite", "information_insuffisante"])
    fact_participation = p[["id_candidat", "id_equipe", "school_pseudo", "annee"]].drop_duplicates()
    fact_perf_equipe = p.groupby(["id_equipe", "annee"]).agg(school_pseudo=("school_pseudo", "first"),
                                                             score_total=("Score_Total_equipe", "max")).reset_index()
    fact_perf_task = (p.dropna(subset=["Task"]).groupby(["id_equipe", "Task", "annee"])
                      .agg(school_pseudo=("school_pseudo", "first"), score_task=("Score_task", "max"))
                      .reset_index().rename(columns={"Task": "task"}))
    ref = pd.DataFrame({"competence_id": range(1, 10), "ct": [x.strip() for x in CT], "sr_sub": SR_SUB,
                        "sr_category": SR_CAT})
    long = comp.melt(id_vars="id_candidat", var_name="ct", value_name="score").merge(
        ref[["competence_id", "ct"]], on="ct")
    fact_comp = long.merge(fact_participation, on="id_candidat", how="inner")[
        ["id_candidat", "competence_id", "annee", "id_equipe", "school_pseudo", "score"]]
    return {
        "dim_etablissement": dim_etab,
        "dim_equipe": (p[["id_equipe", "Nombre_equipe"]].drop_duplicates("id_equipe")
                       .rename(columns={"Nombre_equipe": "nombre_equipe"})),
        "dim_candidat": fact_participation[["id_candidat"]].drop_duplicates(),
        "dim_task": pd.DataFrame(TASKS, columns=["task", "points_max"]),
        "dim_temps": pd.DataFrame({"annee": [2016, 2017, 2018]}),
        "dim_competence": ref,
        "fact_participation": fact_participation,
        "fact_performance_equipe": fact_perf_equipe,
        "fact_performance_task": fact_perf_task,
        "fact_competence": fact_comp,
        "fact_connectivite": fact_connectivite,
    }


if __name__ == "__main__":
    out = ROOT / "data" / "fake" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    schools = make_schools()
    perf, comp = make_performance(schools)
    couv = make_couverture(schools)
    perf.to_csv(out / "fichier_merged.csv", sep=";", index=False)
    write_competence_file(comp, out / "Score_par_competenceFinal.csv")
    couv.to_csv(out / "df_couverture.csv", index=False)
    print(f"fichier_merged.csv: {len(perf)} rows | competences: {len(comp)} | couverture: {len(couv)}")

    from aibi.db import DuckDBBackend
    path = os.environ.get("AIBI_DUCKDB_PATH", "")
    db = DuckDBBackend("data/fake/aibi.duckdb" if "real" in path else None)     # never over the real results
    for name, df in fake_gold(schools, perf, comp, couv).items():
        db.register_df("gold", name, df)
        print(f"gold.{name}: {len(df)} rows")
