import numpy as np
import pytest

from solarcurve.models import fit_moore, fit_wright_diff, fit_wright_levels, learning_rate


def simulate(b, sigma, growth, years, seed):
    """Prices following Wright's law in first differences with normal noise."""
    rng = np.random.default_rng(seed)
    dlnq = growth * np.exp(rng.normal(0.0, 0.2, years))  # positive, noisy growth
    dlnc = -b * dlnq + rng.normal(0.0, sigma, years)
    ln_q = np.concatenate([[0.0], np.cumsum(dlnq)])
    ln_c = np.concatenate([[3.0], 3.0 + np.cumsum(dlnc)])
    return np.exp(ln_c), np.exp(ln_q)


def test_learning_rate_values():
    assert learning_rate(1.0) == pytest.approx(0.5)
    assert learning_rate(0.0) == 0.0
    # b = 0.32 is about a 20% learning rate
    assert learning_rate(0.32) == pytest.approx(0.199, abs=0.001)


def test_levels_exact_line():
    q = np.array([1.0, 2.0, 4.0, 8.0, 16.0])
    c = 100.0 * q ** (-0.4)
    fit = fit_wright_levels(c, q)
    assert fit["b"] == pytest.approx(0.4)
    assert fit["ln_c0"] == pytest.approx(np.log(100.0))
    assert fit["r2"] == pytest.approx(1.0)


def test_diff_recovers_b_and_sigma():
    price, exp = simulate(b=0.4, sigma=0.05, growth=0.3, years=1000, seed=1)
    fit = fit_wright_diff(price, exp)
    assert fit["b"] == pytest.approx(0.4, abs=0.02)
    assert fit["sigma"] == pytest.approx(0.05, abs=0.005)
    assert fit["m"] == 1000


def test_moore_recovers_drift():
    rng = np.random.default_rng(2)
    ln_c = np.concatenate([[2.0], 2.0 + np.cumsum(-0.12 + rng.normal(0, 0.15, 4000))])
    fit = fit_moore(np.exp(ln_c))
    assert fit["mu"] == pytest.approx(-0.12, abs=0.01)
    assert fit["K"] == pytest.approx(0.15, abs=0.01)


def test_sahal_identity():
    # with steady production growth, Wright's drift -b * g equals Moore's mu
    price, exp = simulate(b=0.4, sigma=0.02, growth=0.3, years=1000, seed=3)
    wright = fit_wright_diff(price, exp)
    moore = fit_moore(price)
    g = np.mean(np.diff(np.log(exp)))
    assert -wright["b"] * g == pytest.approx(moore["mu"], abs=0.01)


def test_too_short():
    with pytest.raises(ValueError):
        fit_moore([2.0, 1.0])
    with pytest.raises(ValueError):
        fit_wright_diff([2.0, 1.0], [1.0, 2.0])
