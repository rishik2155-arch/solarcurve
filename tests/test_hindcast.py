import numpy as np
import pandas as pd
import pytest

from solarcurve.hindcast import hindcast


def simulated(years=30, seed=0):
    rng = np.random.default_rng(seed)
    dlnq = 0.3 * np.exp(rng.normal(0, 0.2, years - 1))
    dlnc = -0.4 * dlnq + rng.normal(0, 0.1, years - 1)
    ln_q = np.concatenate([[0.0], np.cumsum(dlnq)])
    ln_c = np.concatenate([[1.0], 1.0 + np.cumsum(dlnc)])
    index = pd.Index(range(2000, 2000 + years), name="year")
    return pd.DataFrame({"price": np.exp(ln_c), "experience": np.exp(ln_q)}, index=index)


def test_columns_and_targets():
    h = hindcast(simulated(), max_horizon=5)
    assert set(h["model"]) == {"wright_known", "wright_trend", "moore"}
    assert (h["target"] == h["origin"] + h["horizon"]).all()
    # the first origin needs min_years = 6 years of data
    assert h["origin"].min() == 2005
    assert h["horizon"].max() == 5


def test_expanding_window_grows():
    h = hindcast(simulated(years=12), max_horizon=1)
    assert list(h.loc[h["model"] == "moore", "n_fit"]) == [6, 7, 8, 9, 10, 11]


def test_rolling_window_fixed():
    h = hindcast(simulated(years=20), window=8, max_horizon=2)
    assert (h["n_fit"] == 8).all()
    assert h["origin"].min() == 2007


def test_actual_is_log_price():
    df = simulated()
    h = hindcast(df, max_horizon=3)
    row = h.iloc[0]
    assert row["actual"] == pytest.approx(np.log(df.loc[row["target"], "price"]))


def test_gap_in_years_rejected():
    df = simulated().drop(index=2010)
    with pytest.raises(ValueError):
        hindcast(df)
