import numpy as np
import pandas as pd
import pytest

from solarcurve.outlook import fan, recent_growth


def sample():
    years = pd.Index(range(2010, 2025), name="year")
    rng = np.random.default_rng(4)
    dlnq = np.full(14, 0.25)
    dlnc = -0.4 * dlnq + rng.normal(0, 0.05, 14)
    experience = np.exp(np.concatenate([[0.0], np.cumsum(dlnq)]))
    price = np.exp(np.concatenate([[2.0], 2.0 + np.cumsum(dlnc)]))
    return pd.DataFrame({"price": price, "experience": experience}, index=years)


def test_recent_growth():
    assert recent_growth(sample()) == pytest.approx(0.25)


def test_fan_years_and_ordering():
    table = fan(sample(), "wright", 2035, growth=0.25)
    assert list(table["year"]) == list(range(2025, 2036))
    for level in (50, 80, 95):
        assert (table[f"lo_{level}"] < table["median"]).all()
        assert (table["median"] < table[f"hi_{level}"]).all()
    # wider levels give wider bands
    assert (table["lo_95"] < table["lo_80"]).all()
    assert (table["lo_80"] < table["lo_50"]).all()


def test_fan_spread_grows():
    table = fan(sample(), "moore", 2035)
    ratio = table["hi_80"] / table["lo_80"]
    assert (np.diff(ratio) > 0).all()


def test_unknown_model():
    with pytest.raises(ValueError):
        fan(sample(), "gompertz", 2030)


def test_known_steps_used_first():
    df = sample()
    plain = fan(df, "wright", 2027, growth=0.25)
    known = fan(df, "wright", 2027, growth=0.25, known_dlnq=[0.5])
    # a larger known first step gives a lower first-year median
    assert known["median"].iloc[0] < plain["median"].iloc[0]
