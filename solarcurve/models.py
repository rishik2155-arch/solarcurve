"""Wright's law and Moore's law fits."""

import numpy as np


def learning_rate(b):
    """Share by which cost falls when cumulative production doubles."""
    return 1.0 - 2.0 ** (-b)


def fit_wright_levels(price, experience):
    """Fit ln C_t = ln C_0 - b ln Q_t + e_t by ordinary least squares.

    Returns a dict with ln_c0, b, the learning rate, R squared and the
    residual standard deviation.
    """
    y = np.log(np.asarray(price, dtype=float))
    x = np.log(np.asarray(experience, dtype=float))
    n = len(y)
    if n < 3:
        raise ValueError("need at least 3 years")

    # design matrix with a constant and ln Q
    X = np.column_stack([np.ones(n), x])
    coef, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    ln_c0 = coef[0]
    b = -coef[1]

    fitted = X @ coef
    resid = y - fitted
    r2 = 1.0 - np.sum(resid**2) / np.sum((y - y.mean()) ** 2)
    sigma = np.sqrt(np.sum(resid**2) / (n - 2))

    return {
        "ln_c0": ln_c0,
        "b": b,
        "learning_rate": learning_rate(b),
        "r2": r2,
        "sigma": sigma,
        "n": n,
    }


def fit_wright_diff(price, experience):
    """Fit Wright's law in first differences (Lafond et al. 2018).

    dlnC_t = -b dlnQ_t + eta_t, fitted by least squares through the origin:
    b = -sum(X Y) / sum(X^2), with Y = dlnC and X = dlnQ.
    sigma is the standard deviation of eta with m - 1 degrees of freedom,
    where m is the number of yearly changes.
    """
    Y = np.diff(np.log(np.asarray(price, dtype=float)))
    X = np.diff(np.log(np.asarray(experience, dtype=float)))
    m = len(Y)
    if m < 2:
        raise ValueError("need at least 3 years")

    b = -np.sum(X * Y) / np.sum(X**2)
    resid = Y + b * X
    sigma = np.sqrt(np.sum(resid**2) / (m - 1))

    return {
        "b": b,
        "learning_rate": learning_rate(b),
        "sigma": sigma,
        "m": m,
        "past_x": X,
    }


def fit_moore(price):
    """Fit Moore's law as a random walk with drift (Farmer & Lafond 2016).

    dlnC_t = mu + n_t. mu is the mean yearly change in log price and K is
    its standard deviation with m - 1 degrees of freedom.
    """
    Y = np.diff(np.log(np.asarray(price, dtype=float)))
    m = len(Y)
    if m < 2:
        raise ValueError("need at least 3 years")

    mu = np.mean(Y)
    K = np.std(Y, ddof=1)
    return {
        "mu": mu,
        "annual_change": np.exp(mu) - 1.0,
        "K": K,
        "m": m,
    }
