"""Ground truth for Scenario A: hide known values on a COPY, keep the truth aside."""
from __future__ import annotations

import numpy as np
import pandas as pd


def mask_values(complete: pd.DataFrame, columns: list[str], rate: float, seed: int):
    """Return (masked copy, boolean mask). Only rows complete on `columns` should be passed in."""
    if complete[columns].isna().any().any():
        raise ValueError("Pass only complete rows: ground truth must be known")
    rng = np.random.default_rng(seed)
    masked = complete.copy()
    mask = pd.DataFrame(False, index=complete.index, columns=columns)
    for col in columns:
        n = int(round(rate * len(complete)))
        if n == 0:
            continue
        rows = rng.choice(complete.index.to_numpy(), size=n, replace=False)
        mask.loc[rows, col] = True
        masked.loc[rows, col] = np.nan
    return masked, mask
