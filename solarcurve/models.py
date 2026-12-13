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
