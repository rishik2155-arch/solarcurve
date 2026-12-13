"""Forecast means and intervals for Wright's law and Moore's law.

All forecasts are for ln C. Intervals use a Student t distribution with
m - 1 degrees of freedom (Farmer & Lafond 2016, Lafond et al. 2018).
"""

import numpy as np
from scipy import stats

# Pooled autocorrelation used by Way et al. (2022), from Lafond et al. (2018).
RHO = 0.19


def error_variance(sigma, past_x, future_x_sum, tau, rho=RHO):
    """Variance of the ln C forecast error (Lafond et al. 2018, eq. 20).

    Noise is eta_t = u_t + rho u_{t-1}, so sigma_u^2 = sigma^2 / (1 + rho^2).
    H_j = -(sum of future X) * X_j / (sum of past X^2) carries the error
    from estimating b. With rho = 0 this reduces to
    sigma^2 * (tau + (sum of future X)^2 / sum of past X^2).
    Moore's law is the case where every X equals 1.
    """
    past_x = np.asarray(past_x, dtype=float)
    H = -future_x_sum * past_x / np.sum(past_x**2)

    total = rho**2 * H[0] ** 2
    for j in range(len(H) - 1):
        total += (H[j] + rho * H[j + 1]) ** 2
    total += (rho + H[-1]) ** 2
    total += (tau - 1) * (1 + rho) ** 2 + 1

    sigma_u2 = sigma**2 / (1 + rho**2)
    return sigma_u2 * total


def moore_variance_closed_form(K, m, tau, theta):
    """Farmer & Lafond (2016) formula for Moore's law with MA(1) noise."""
    sigma_v2 = K**2 / (1 + theta**2)
    A = tau + tau**2 / m
    return sigma_v2 * (-2 * theta + (1 + 2 * (m - 1) * theta / m + theta**2) * A)


def wright_forecast(fit, ln_c_last, future_dlnq, rho=RHO):
    """Forecast ln C after the given path of future yearly changes in ln Q.

    Returns (mean, sd, degrees of freedom).
    """
    future_dlnq = np.asarray(future_dlnq, dtype=float)
    tau = len(future_dlnq)
    s = np.sum(future_dlnq)
    mean = ln_c_last - fit["b"] * s
    var = error_variance(fit["sigma"], fit["past_x"], s, tau, rho)
    return mean, np.sqrt(var), fit["m"] - 1


def moore_forecast(fit, ln_c_last, tau, rho=RHO):
    """Forecast ln C tau years ahead with Moore's law.

    Uses the same autocorrelation as Wright so the two are compared on
    equal terms. Returns (mean, sd, degrees of freedom).
    """
    mean = ln_c_last + fit["mu"] * tau
    var = error_variance(fit["K"], np.ones(fit["m"]), float(tau), tau, rho)
    return mean, np.sqrt(var), fit["m"] - 1


def interval(mean, sd, df, level):
    """Central interval for ln C, for example level=0.9 gives 5% to 95%."""
    q = stats.t.ppf(0.5 + level / 2.0, df)
    return mean - q * sd, mean + q * sd
