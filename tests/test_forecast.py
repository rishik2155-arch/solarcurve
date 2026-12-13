import numpy as np
import pytest

from solarcurve.forecast import (
    error_variance,
    interval,
    moore_forecast,
    moore_variance_closed_form,
    wright_forecast,
)
from solarcurve.models import fit_moore, fit_wright_diff


@pytest.mark.parametrize("rho", [0.0, 0.19, 0.63])
@pytest.mark.parametrize("m", [5, 20])
@pytest.mark.parametrize("tau", [1, 5, 15])
def test_matches_moore_closed_form(rho, m, tau):
    general = error_variance(0.15, np.ones(m), float(tau), tau, rho)
    closed = moore_variance_closed_form(0.15, m, tau, rho)
    assert general == pytest.approx(closed, rel=1e-12)


def test_no_autocorrelation_case():
    x = np.array([0.3, 0.2, 0.4, 0.25])
    v = error_variance(0.1, x, 1.5, 3, rho=0.0)
    assert v == pytest.approx(0.1**2 * (3 + 1.5**2 / np.sum(x**2)))


def test_wright_mean():
    fit = {"b": 0.4, "sigma": 0.1, "m": 4, "past_x": np.array([0.3, 0.3, 0.3, 0.3])}
    mean, sd, df = wright_forecast(fit, 1.0, [0.5, 0.5])
    assert mean == pytest.approx(1.0 - 0.4 * 1.0)
    assert df == 3
    assert sd > 0


def test_interval_symmetric():
    lo, hi = interval(2.0, 0.5, 10, 0.8)
    assert (lo + hi) / 2 == pytest.approx(2.0)
    assert hi - lo == pytest.approx(2 * 1.3722 * 0.5, abs=1e-3)


def test_wright_interval_coverage_on_simulated_data():
    # many short windows from a known Wright process with iid noise
    rng = np.random.default_rng(7)
    inside = 0
    trials = 2000
    for _ in range(trials):
        dlnq = 0.3 * np.exp(rng.normal(0, 0.2, 13))
        dlnc = -0.4 * dlnq + rng.normal(0, 0.1, 13)
        ln_q = np.concatenate([[0.0], np.cumsum(dlnq)])
        ln_c = np.concatenate([[0.0], np.cumsum(dlnc)])
        fit = fit_wright_diff(np.exp(ln_c[:11]), np.exp(ln_q[:11]))
        mean, sd, df = wright_forecast(fit, ln_c[10], dlnq[10:13], rho=0.0)
        lo, hi = interval(mean, sd, df, 0.8)
        inside += lo <= ln_c[13] <= hi
    assert inside / trials == pytest.approx(0.8, abs=0.03)


def test_moore_sd_grows_with_horizon():
    rng = np.random.default_rng(3)
    price = np.exp(np.cumsum(rng.normal(-0.1, 0.1, 15)))
    fit = fit_moore(price)
    sds = [moore_forecast(fit, 0.0, tau)[1] for tau in range(1, 12)]
    assert all(later > earlier for earlier, later in zip(sds, sds[1:]))
