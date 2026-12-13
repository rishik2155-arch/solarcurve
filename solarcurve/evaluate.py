"""Score hindcast forecasts by horizon."""

import numpy as np
import pandas as pd

from .forecast import interval

LEVELS = (0.5, 0.8, 0.95)


def add_checks(h, levels=LEVELS):
    """Add the error and, for each level, whether the outcome fell inside."""
    h = h.copy()
    h["error"] = h["actual"] - h["mean"]
    for level in levels:
        lo, hi = interval(h["mean"], h["sd"], h["df"], level)
        tag = int(round(level * 100))
        h[f"inside_{tag}"] = (h["actual"] >= lo) & (h["actual"] <= hi)
        h[f"above_{tag}"] = h["actual"] > hi
    return h


def by_horizon(h, levels=LEVELS):
    """One row per model and horizon with error and coverage statistics.

    rmse and bias are in ln C. sd_predicted is the average forecast sd, so
    rmse / sd_predicted near 1 means the error model has the right spread.
    """
    if "error" not in h.columns:
        h = add_checks(h, levels)
    rows = []
    for (model, horizon), group in h.groupby(["model", "horizon"]):
        row = {
            "model": model,
            "horizon": horizon,
            "n": len(group),
            "n_origins": group["origin"].nunique(),
            "bias": group["error"].mean(),
            "rmse": np.sqrt(np.mean(group["error"] ** 2)),
            "sd_predicted": group["sd"].mean(),
        }
        for level in levels:
            tag = int(round(level * 100))
            row[f"coverage_{tag}"] = group[f"inside_{tag}"].mean()
            row[f"above_{tag}"] = group[f"above_{tag}"].mean()
        rows.append(row)
    return pd.DataFrame(rows)
