"""Forecast fans to 2035, saved under results/.

    python scripts/run_outlook.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

from solarcurve import data, plots
from solarcurve.outlook import fan, recent_growth

RESULTS = Path(__file__).resolve().parent.parent / "results"
END_YEAR = 2035

UNITS = {
    "solar": "Module price, US$ per W (2025 dollars)",
    "battery": "Cell price, US$ per kWh (2024 dollars)",
}


def known_steps(name, df):
    """Changes in ln Q already observed after the last price year.

    The fit pairs each price with the stock at the end of the year before,
    so for solar the end-2025 capacity is already known for the 2026 step.
    """
    if name != "solar":
        return []
    capacity = data.load_owid("installed-solar-pv-capacity")
    last_stock = df["experience"].iloc[-1]
    later = capacity[capacity.index >= int(df.index.max())]
    return list(np.diff(np.log([last_stock] + list(later.values))))


def main():
    (RESULTS / "tables").mkdir(parents=True, exist_ok=True)
    for name, df in (("solar", data.solar()), ("battery", data.battery())):
        growth = recent_growth(df)
        known = known_steps(name, df)
        rate = 100 * (2.718281828 ** growth - 1)
        fans = {
            f"Wright, Q grows {rate:.0f}%/yr": fan(df, "wright", END_YEAR, growth, known),
            f"Wright, Q grows {rate / 2:.0f}%/yr": fan(df, "wright", END_YEAR, growth / 2, known),
            "Moore, time trend": fan(df, "moore", END_YEAR),
        }
        tables = []
        for scenario, table in fans.items():
            table = table.copy()
            table.insert(0, "scenario", scenario)
            tables.append(table)
        pd.concat(tables).round(4).to_csv(RESULTS / "tables" / f"{name}_outlook_{END_YEAR}.csv", index=False)

        span = f"{df.index.min()}-{df.index.max()}"
        plots.fan_chart(df, fans, f"{name.capitalize()}: forecasts to {END_YEAR}, fitted on {span}",
                        UNITS[name], RESULTS / "figures" / f"{name}_outlook_{END_YEAR}.png")
        print(name, f"recent growth of Q {rate:.1f}%/yr, known steps {np.round(known, 3)}")


if __name__ == "__main__":
    main()
