from pathlib import Path

import pandas as pd
import pytest

from solarcurve.data import load_owid, price_and_experience

FIXTURES = Path(__file__).parent / "fixtures"


def test_load_world_last_column():
    s = load_owid("tiny-chart", raw_dir=FIXTURES)
    # the last column has a missing value in 2002
    assert list(s.index) == [2000, 2001, 2003]
    assert s.loc[2003] == 8.0


def test_load_named_column():
    s = load_owid("tiny-chart", column="Price", raw_dir=FIXTURES)
    assert list(s.index) == [2000, 2001, 2002, 2003]


def test_load_other_entity():
    s = load_owid("tiny-chart", column="Price", entity="Germany", raw_dir=FIXTURES)
    assert s.loc[2000] == 99.0


def test_unknown_entity():
    with pytest.raises(ValueError):
        load_owid("tiny-chart", entity="Atlantis", raw_dir=FIXTURES)


def test_experience_is_previous_year_stock():
    price = pd.Series([10.0, 8.0, 6.0], index=[2000, 2001, 2002])
    cumulative = pd.Series([1.0, 2.0, 4.0], index=[2000, 2001, 2002])
    df = price_and_experience(price, cumulative)
    assert list(df.index) == [2001, 2002]
    assert df.loc[2001, "experience"] == 1.0
    assert df.loc[2002, "experience"] == 2.0
