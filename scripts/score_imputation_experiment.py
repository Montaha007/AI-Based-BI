"""Scenario A, numeric part (RMSE, MAE, KS, variance, average score by region) on the TEAM TOTALS.
An experiment on a copy only: student scores are never imputed in the chain (see docs/05).

  python scripts/score_imputation_experiment.py
"""
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aibi.config import env  # noqa: E402
from aibi.imputation_lab.mask import mask_values  # noqa: E402
from aibi.imputation_lab.methods import METHODS  # noqa: E402
from aibi.imputation_lab.run_experiments import run  # noqa: E402
from aibi.config import settings  # noqa: E402
import pandas as pd  # noqa: E402

con = duckdb.connect(str(ROOT / env("AIBI_DUCKDB_PATH")), read_only=True)
df = con.execute("""SELECT f.score_total, e.region, e.type_etablissement, q.nombre_equipe
    FROM gold.fact_performance_equipe f JOIN gold.dim_etablissement e USING (school_pseudo)
    JOIN gold.dim_equipe q USING (id_equipe) WHERE f.score_total IS NOT NULL ORDER BY f.id_equipe""").df()
con.close()
features = ["score_total", "region", "type_etablissement", "nombre_equipe"]
res = run(df, ["score_total"], feature_cols=features)
gap = []
cfg = settings()["imputation"]
truth = df.groupby("region").score_total.mean()
for rate in cfg["mask_rates"]:
    masked, _ = mask_values(df, ["score_total"], rate, cfg["seed"])
    for name, fn in METHODS.items():
        done = fn(masked, ["score_total"], k=cfg["knn_neighbors"], feature_cols=features)
        gap.append({"rate": rate, "method": name, "region_mean_abs_gap": (done.groupby("region").score_total.mean() - truth).abs().mean(),
                    "variance_ratio": done.score_total.var() / df.score_total.var()})
res = res.merge(pd.DataFrame(gap), on=["rate", "method"])
res.to_csv(ROOT / "logs" / "imputation_scores_experiment.csv", index=False)
print(f"{len(df)} teams\n", res.round(3).to_string(index=False))
