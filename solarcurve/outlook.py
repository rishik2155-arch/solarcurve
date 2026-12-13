"""Forecast fans from the last year of data to a target year."""

import numpy as np
import pandas as pd

from .forecast import RHO, interval, moore_forecast, wright_forecast
from .models import fit_moore, fit_wright_diff

LEVELS = (0.5, 0.8, 0.95)


def recent_growth(df, years=5):
    """Average yearly change in ln Q over the last few years."""
    return float(np.mean(np.diff(np.log(df["experience"].to_numpy()))[-years:]))


def fan(df, model, end_year, growth=None, known_dlnq=(), rho=RHO, levels=LEVELS):
    """Median and interval bounds in price units for each future year.

    model is "wright" or "moore". For Wright, known_dlnq holds changes in
    ln Q that are already observed for the first forecast years, and growth
    is the assumed yearly change after that. The fit uses every year in df.
    """
    last_year = int(df.index.max())
    ln_c_last = np.log(df["price"].iloc[-1])
    rows = []
    if model == "wright":
        fit = fit_wright_diff(df["price"], df["experience"])
    elif model == "moore":
        fit = fit_moore(df["price"])
    else:
        raise ValueError("model must be wright or moore")

    for tau in range(1, end_year - last_year + 1):
        if model == "wright":
            path = list(known_dlnq[:tau]) + [growth] * max(0, tau - len(known_dlnq))
            mean, sd, dof = wright_forecast(fit, ln_c_last, np.array(path), rho)
        else:
            mean, sd, dof = moore_forecast(fit, ln_c_last, tau, rho)
        row = {"year": last_year + tau, "median": np.exp(mean)}
        for level in levels:
            lo, hi = interval(mean, sd, dof, level)
            tag = int(round(level * 100))
            row[f"lo_{tag}"] = np.exp(lo)
            row[f"hi_{tag}"] = np.exp(hi)
        rows.append(row)
    return pd.DataFrame(rows)
