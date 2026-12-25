"""Same test as dax_tester.py, for all the other calculated measures of the report (AI_Based_BI.pbix):
the BI 2026 measures, the imputation measures (BR8) and the versions that hide groups of fewer than 5 schools.

Each value of Power BI is compared with a second calculation, written here in pandas from the Gold tables:
in total, by governorate, by school type, by governorate and type together, and for each school alone.

  python scripts/dax_tester_report.py --db data/kit/aibi.duckdb --out evidence/dax_tester_report.csv

Only counts are written. Labels, colours and the control page (measures that only show another measure) are not tested.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dax_tester import ROOT, compare, label, run_dax  # noqa: E402

K = 5
G, T, S = "Dim_Etablissement[Gouvernorat]", "Dim_Etablissement[Type_etablissement]", "Dim_Etablissement[Cle_etab]"
CUTS = {"total": [], "by governorate": [G], "by type": [T], "by governorate and type": [G, T], "by school": [S]}
KEYS = {"total": [], "by governorate": ["gouvernorat"], "by type": ["type_etablissement"],
        "by governorate and type": ["gouvernorat", "type_etablissement"], "by school": ["school_pseudo"]}


class Gold:
    def __init__(self, db: str):
        con = duckdb.connect(db, read_only=True)
        q = lambda t: con.execute(f"SELECT * FROM gold.{t}").df()  # noqa: E731
        self.etab, self.team, self.part = q("dim_etablissement"), q("fact_performance_equipe"), q("fact_participation")
        self.task = q("fact_performance_task").merge(q("dim_task"), on="task", how="left")
        self.comp = q("fact_competence").merge(q("dim_competence"), on="competence_id")
        self.conn = q("fact_connectivite")
        self.conn["connexion"] = self.conn.connexion.str.lower()     # Gold holds "connecté" and "Connecté"
        self.conn["shown"] = np.where(self.conn.information_insuffisante, "?", self.conn.etat_connectivite)
        con.close()


class Group:
    """The figures of one group of schools (None = all of them)."""

    def __init__(self, g: Gold, schools=None):
        self.g, self.all = g, schools is None
        self.schools = set(g.etab.school_pseudo) if schools is None else set(schools)
        f = lambda d: d if self.all else d[d.school_pseudo.isin(self.schools)]  # noqa: E731
        self.team, self.part, self.task, self.comp, self.conn = map(f, (g.team, g.part, g.task, g.comp, g.conn))

    # numbers of schools
    def n_perf(self): return self.part.school_pseudo.nunique()
    def n_conn(self, mask=None): return (self.conn if mask is None else self.conn[mask]).school_pseudo.nunique()
    def state(self, s, d=None): return (self.conn if d is None else d).query("shown == @s").school_pseudo.nunique()

    # scores
    def score(self): return self.team.score_total.mean()
    def rate(self): return ratio(self.task.score_task.sum(), self.task.points_max[self.task.score_task.notna()].sum())
    def zero(self): return ratio((self.task.score_task == 0).sum(), self.task.score_task.notna().sum())
    def by_comp(self): return self.comp.groupby("ct").score.mean()
    def support(self):
        m = self.team.groupby("school_pseudo").score_total.mean()
        return int((m < 0.85 * self.g.team.score_total.mean()).sum())

    def similar(self):
        types = set(self.g.etab[self.g.etab.school_pseudo.isin(self.schools)].type_etablissement)
        return Group(self.g, self.g.etab[self.g.etab.type_etablissement.isin(types)].school_pseudo)

    # connectivity
    def good(self, d=None):
        b, m = self.state("bonne", d), self.state("mauvaise", d)
        return ratio(b, b + m)

    def known(self, d=None): return self.state("bonne", d) + self.state("mauvaise", d)
    def year(self, y): return self.conn[self.conn.annee == y]
    def rows_good(self, imputed=True):
        d = self.conn if imputed else self.conn[~self.conn.est_impute]
        return ratio((d.etat_connectivite == "bonne").sum(), len(self.conn))


def ratio(a, b): return a / b if b else np.nan
def minus(a, b): return np.nan if pd.isna(a) or pd.isna(b) else a - b
def count(x, n): return n if n >= K or x.all else np.nan


NAT = lambda x: Group(x.g)  # noqa: E731
SR = lambda x: x.comp.groupby("sr_sub").score.mean().mean()  # noqa: E731
EVO = lambda x: minus(x.good(x.year(2017)), x.good(x.year(2016)))  # noqa: E731
IMPACT = lambda x: minus(x.rows_good(), x.rows_good(False))  # noqa: E731
MEASURES = {
    "Score Max Equipe": lambda x: x.team.score_total.max(),
    "Score Min Equipe": lambda x: x.team.score_total.min(),
    "Score Moyen National": lambda x: NAT(x).score(),
    "Ecart vs National": lambda x: minus(x.score(), NAT(x).score()),
    "Statut Etablissement": lambda x: np.nan if pd.isna(x.score()) else 1 if x.score() < 0.85 * NAT(x).score() else 2,
    "Score Moyen Etab Similaires": lambda x: x.similar().score(),
    "Score Competence National": lambda x: NAT(x).comp.score.mean(),
    "Ecart Competence vs National": lambda x: minus(x.comp.score.mean(), NAT(x).comp.score.mean()),
    "Desequilibre Profil": lambda x: x.by_comp().std(ddof=0),
    "Amplitude Profil": lambda x: x.by_comp().max() - x.by_comp().min(),
    "Score SR Moyen": SR,
    "Nb Etab Connectes": lambda x: x.n_conn(x.conn.connexion == "connecté"),
    "Nb Etab Non Connectes": lambda x: x.n_conn(x.conn.connexion == "non connecté"),
    "Nb Etab Non Renseignes": lambda x: x.n_conn(x.conn.connexion.isna()),
    "Nb Etab Bonne": lambda x: x.state("bonne"),
    "Nb Etab Mauvaise": lambda x: x.state("mauvaise"),
    "% Bonne Connectivite": lambda x: x.good(),
    "% Couverture 4G": lambda x: ratio(x.n_conn(x.conn.couverture.fillna("").str.upper().str.contains("4G")), x.n_conn()),
    "% Bonne 2016": lambda x: x.good(x.year(2016)),
    "% Bonne 2017": lambda x: x.good(x.year(2017)),
    "Evolution Connectivite": EVO,
    "Tendance": lambda x: 9 if pd.isna(EVO(x)) else 1 if EVO(x) > 0 else 2 if EVO(x) < 0 else 3,
    "Score Moyen par Exercice": lambda x: x.task.score_task.mean(),
    "Tri plus faibles": lambda x: x.score() if x.score() > 0 else 1_000_000,
    "Taux Reussite National": lambda x: NAT(x).rate(),
    "Ecart Task vs National": lambda x: minus(x.rate(), NAT(x).rate()),
    "Nb Etab Imputes": lambda x: x.n_conn(x.conn.est_impute),
    "% Bonne Connectivite (hors imputees)": lambda x: x.good(x.conn[~x.conn.est_impute]),
    "Ecart Bonne Connectivite du a l imputation": lambda x: (x.good() if pd.notna(x.good()) else 0) - (lambda v: v if pd.notna(v) else 0)(x.good(x.conn[~x.conn.est_impute])),
    "Lignes Bonne avant imputation": lambda x: x.rows_good(False),
    "Impact imputation": IMPACT,
    "Nb Etab Contexte": lambda x: x.n_perf(),
}
perf = lambda f: lambda x: f(x) if x.n_perf() >= K else np.nan  # noqa: E731
conn = lambda f: lambda x: f(x) if x.n_conn() >= K else np.nan  # noqa: E731
good_k = lambda x, d=None: x.good(d) if x.known(d) >= K else np.nan  # noqa: E731
SAFE = {
    **{n: perf(MEASURES[n]) for n in ("Score Max Equipe", "Score Min Equipe", "Score SR Moyen", "Desequilibre Profil", "Score Moyen par Exercice")},
    "Score Moyen Equipe": perf(lambda x: x.score()), "Score Moyen Competence": perf(lambda x: x.comp.score.mean()),
    "Taux Reussite Task": perf(lambda x: x.rate()), "Taux Score Zero": perf(lambda x: x.zero()),
    "Nb Candidats": perf(lambda x: x.part.id_candidat.nunique()),
    "Nb Equipes": lambda x: x.team.id_equipe.nunique() if x.n_perf() >= K or x.all else np.nan,
    "% Couverture 4G": conn(MEASURES["% Couverture 4G"]), "Part Imputee": conn(lambda x: x.conn.est_impute.mean()),
    "Lignes Bonne Connectivite": conn(lambda x: x.rows_good()), "Lignes Bonne avant imputation": conn(lambda x: x.rows_good(False)),
    "Impact imputation": conn(IMPACT), "% Bonne Connectivite": good_k,
    "% Bonne 2016": lambda x: good_k(x, x.year(2016)), "% Bonne 2017": lambda x: good_k(x, x.year(2017)),
    "Evolution Connectivite": lambda x: minus(good_k(x, x.year(2017)), good_k(x, x.year(2016))),
    "Nb Etablissements": lambda x: count(x, x.n_conn()),
    **{n: (lambda f: lambda x: count(x, f(x)))(MEASURES[n]) for n in ("Nb Etab Connectes", "Nb Etab Non Connectes", "Nb Etab Non Renseignes")},
    "Nb Etab a Accompagner": lambda x: count(x, x.support()),
    "Score Moyen Etab Similaires": lambda x: x.similar().score() if x.similar().n_perf() >= K else np.nan,
}
MEASURES |= {f"{n} (Safe)": f for n, f in SAFE.items()}
TEXT = {    # measures that show a text: compared through a number
    "Statut Etablissement": 'SWITCH ( [Statut Etablissement], "À accompagner", 1, "Satisfaisant", 2 )',
    "Tendance": 'SWITCH ( [Tendance], "Donnée manquante", 9, "▲ Progression", 1, "▼ Recul", 2, "= Stable", 3 )'}


def dax(measure: str, cols: list[str]) -> str:
    v = TEXT.get(measure, f"[{measure}]")
    if not cols:
        return f'EVALUATE ROW ( "g", "all", "v", {v} )'
    # every group is one choice in the slicers
    key = ' & "|" & '.join(cols)
    return f'EVALUATE SELECTCOLUMNS ( SUMMARIZECOLUMNS ( {", ".join(cols)}, "@v", {v} ), "g", {key}, "v", [@v] )'


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "data" / "kit" / "aibi.duckdb"))
    ap.add_argument("--out", default=str(ROOT / "evidence" / "dax_tester_report.csv"))
    a = ap.parse_args()
    g = Gold(a.db)
    groups = {"total": {"all": Group(g)}}
    for cut, keys in KEYS.items():
        if keys:
            groups[cut] = {label("|".join(map(str, k))): Group(g, d.school_pseudo) for k, d in g.etab.groupby(keys)}
    got = run_dax([{"id": f"{m}|{c}", "dax": dax(m, cols)} for m in MEASURES for c, cols in CUTS.items()])
    rows, shown_small = [], 0
    for m, f in MEASURES.items():
        for cut in CUTS:
            ref = {k: (None if pd.isna(v := f(x)) else float(v)) for k, x in groups[cut].items()}
            seen = {label(k): v for k, v in got[f"{m}|{cut}"].items()}
            # a group with no data at all is not listed by Power BI: only the national figures would repeat there
            seen = {k: v for k, v in seen.items() if k in ref}
            ref = {k: v for k, v in ref.items() if k in seen or (v and not m.endswith("National") and "Similaires" not in m and m not in ("Tri plus faibles", "Tendance"))}
            n, bad = compare(ref, seen)
            if m.startswith("%"):       # for a rate, 0 % and "nothing" are not the same answer
                bad += sum(1 for k in seen if (seen[k] is None) != (ref[k] is None))
            hidden = sum(1 for k in seen if seen[k] is None)
            if m.endswith("(Safe)") and "Similaires" not in m:      # no value may appear for a group of fewer than 5 schools
                shown_small += sum(1 for k, v in seen.items() if v is not None and len(groups[cut][k].schools) < K)
            rows.append({"measure": m, "cut": cut, "groups": n, "hidden": hidden, "different": bad, "result": "same" if bad == 0 else "DIFFERENT"})
    df = pd.DataFrame(rows)
    df.to_csv(a.out, index=False)
    print(df.pivot(index="measure", columns="cut", values="different")[list(CUTS)].loc[list(MEASURES)].to_string())
    print(f"{(df.different == 0).sum()}/{len(df)} checks agree, {df.measure.nunique()} measures. "
          f"Values shown by a (Safe) measure for a group of fewer than {K} schools: {shown_small}")
    return int((df.different > 0).any() or shown_small > 0)


if __name__ == "__main__":
    sys.exit(main())
