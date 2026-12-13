"""Hindcast Wright's law and Moore's law from every past origin year."""

import numpy as np
import pandas as pd

from .forecast import RHO, moore_forecast, wright_forecast
from .models import fit_moore, fit_wright_diff


def hindcast(df, window=None, min_years=6, max_horizon=20, rho=RHO):
    """Forecast every later year from every origin year.

    df has columns price and experience, indexed by consecutive years.
    window=None fits on all years up to the origin; an integer fits on that
    many most recent years. Three forecasts are made from each origin:
    wright_known uses the real future production, wright_trend continues the
    average production growth of the fit window, and moore is the time trend.
    """
    years = df.index.to_numpy()
    if np.any(np.diff(years) != 1):
        raise ValueError("years must be consecutive")

    ln_c = np.log(df["price"].to_numpy())
    dlnq = np.diff(np.log(df["experience"].to_numpy()))
    n = len(years)

    rows = []
    for i in range(n):
        if window is None:
            start = 0
        else:
            start = i - window + 1
        if start < 0 or i - start + 1 < min_years:
            continue

        price = df["price"].to_numpy()[start:i + 1]
        experience = df["experience"].to_numpy()[start:i + 1]
        wright = fit_wright_diff(price, experience)
        moore = fit_moore(price)
        trend_growth = np.mean(np.diff(np.log(experience)))

        for tau in range(1, max_horizon + 1):
            j = i + tau
            if j >= n:
                break
            known = dlnq[i:j]
            trend = np.full(tau, trend_growth)
            forecasts = {
                "wright_known": wright_forecast(wright, ln_c[i], known, rho),
                "wright_trend": wright_forecast(wright, ln_c[i], trend, rho),
                "moore": moore_forecast(moore, ln_c[i], tau, rho),
            }
            for model, (mean, sd, dof) in forecasts.items():
                rows.append({
                    "model": model,
                    "origin": int(years[i]),
                    "horizon": tau,
                    "target": int(years[j]),
                    "n_fit": i - start + 1,
                    "mean": mean,
                    "sd": sd,
                    "df": dof,
                    "actual": ln_c[j],
                })
    return pd.DataFrame(rows)
