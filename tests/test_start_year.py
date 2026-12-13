import numpy as np
import pandas as pd
import pytest

from solarcurve.start_year import learning_rate_by_start


def test_constant_learning_rate_every_start():
    years = pd.Index(range(2000, 2020), name="year")
    experience = np.exp(0.3 * np.arange(20))
    price = experience ** np.log2(0.8)  # exactly 20% per doubling
    df = pd.DataFrame({"price": price, "experience": experience}, index=years)
    table = learning_rate_by_start(df, min_years=5)
    assert np.allclose(table["lr_levels"], 0.2)
    assert np.allclose(table["lr_diff"], 0.2)
    assert table["start"].min() == 2000
    assert table["start"].max() == 2015
    assert (table["end"] == 2019).all()
