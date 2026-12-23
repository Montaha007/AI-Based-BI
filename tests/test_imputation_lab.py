import numpy as np
import pandas as pd

from aibi.imputation_lab.mask import mask_values
from aibi.imputation_lab.methods import METHODS
from aibi.imputation_lab.run_experiments import choose_per_column, run


def _df(n=200):
    rng = np.random.default_rng(0)
    region = rng.choice(["Nord", "Centre", "Sud"], n)
    score = np.where(region == "Nord", 4.0, 2.0) + rng.normal(0, 0.3, n)
    couv = np.where(region == "Sud", "2G/EDGE", "4G")
    return pd.DataFrame({"region": region, "score": score, "couverture": couv,
                         "connexion": rng.choice(["Connecté", "Non connecté"], n)})


def test_mask_rate_and_seed():
    df = _df()
    m1, k1 = mask_values(df, ["score"], 0.15, 42)
    m2, k2 = mask_values(df, ["score"], 0.15, 42)
    assert k1["score"].sum() == 30
    assert k1.equals(k2)  # reproducible


def test_methods_fill_everything():
    df = _df()
    masked, _ = mask_values(df, ["score", "couverture"], 0.3, 1)
    for name, fn in METHODS.items():
        out = fn(masked, ["score", "couverture"], k=5)
        assert out[["score", "couverture"]].notna().all().all(), name


def test_knn_beats_mean_when_structure_exists():
    res = run(_df(), ["score", "couverture"], rates=[0.15], seed=3, k=5)
    num = res[res.column == "score"].set_index("method")["rmse"]
    assert num["knn"] < num["mean"]
    picks = choose_per_column(res)
    assert set(picks.column) == {"score", "couverture"}


def test_business_impact_uses_bi2026_rule():
    from aibi.imputation_lab.metrics import business_impact
    truth = pd.DataFrame({"connexion": [None, None, "Connecté"], "couverture": ["4G", "2G/EDGE", "2G/EDGE"]})
    imputed = truth.assign(couverture=["4G", "4G", "2G/EDGE"])
    out = business_impact(truth, imputed)
    assert round(out["good_connectivity_rate_truth"], 3) == round(2 / 3, 3)
    assert out["good_connectivity_rate_imputed"] == 1.0
