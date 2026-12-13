"""Load the cached OWID files into tidy yearly series."""

from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

# First year used for batteries. In 1992-1994 cumulative production grows
# 9 to 13 times a year from almost nothing, and those years dominate a
# fit on yearly changes (see notes/data.md).
BATTERY_START = 1995


def load_owid(chart, column=None, entity="World", raw_dir=RAW_DIR):
    """Read one cached OWID chart and return a float Series indexed by year.

    If column is None the last column of the file is used.
    Rows with missing values are dropped.
    """
    df = pd.read_csv(Path(raw_dir) / f"{chart}.csv")
    df = df[df["Entity"] == entity]
    if df.empty:
        raise ValueError(f"no rows for {entity} in {chart}")
    if column is None:
        column = df.columns[-1]

    series = df.set_index("Year")[column].dropna().astype(float)
    series.index.name = "year"
    series.name = column
    return series.sort_index()


def price_and_experience(price, cumulative):
    """Join a price series with cumulative production Q.

    Experience for year t is the cumulative stock at the end of year t-1,
    as in Lafond et al. (2018). Only years with both values are kept.
    """
    experience = cumulative.copy()
    experience.index = experience.index + 1
    df = pd.DataFrame({"price": price, "experience": experience}).dropna()
    return df


def solar(start=None, raw_dir=RAW_DIR):
    """Module price (US$/W) against cumulative installed solar capacity (GW)."""
    price = load_owid("solar-pv-prices", raw_dir=raw_dir)
    capacity = load_owid("installed-solar-pv-capacity", raw_dir=raw_dir)
    df = price_and_experience(price, capacity)
    if start is not None:
        df = df.loc[start:]
    return df


def battery(start=BATTERY_START, raw_dir=RAW_DIR):
    """Li-ion cell price (US$/kWh) against cumulative cell production (GWh)."""
    price = load_owid("price-of-lithium-ion-battery-cells", raw_dir=raw_dir)
    production = load_owid(
        "battery-price-vs-cumulative-production",
        column="Cumulative production of lithium-ion batteries",
        raw_dir=raw_dir,
    )
    df = price_and_experience(price, production)
    if start is not None:
        df = df.loc[start:]
    return df
