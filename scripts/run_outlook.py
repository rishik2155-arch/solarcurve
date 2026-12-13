"""Forecast fans to 2035, saved under results/.

    python scripts/run_outlook.py
"""

from pathlib import Path

import pandas as pd

from solarcurve import data, plots
from solarcurve.outlook import fan, recent_growth

RESULTS = Path(__file__).resolve().parent.parent / "results"
END_YEAR = 2035

UNITS = {
    "solar": "Module price, US$ per W (2025 dollars)",
    "battery": "Cell price, US$ per kWh (2024 dollars)",
}


def main():
    (RESULTS / "tables").mkdir(parents=True, exist_ok=True)
    for name, df in (("solar", data.solar()), ("battery", data.battery())):
        growth = recent_growth(df)
        rate = 100 * (2.718281828 ** growth - 1)
        fans = {
            f"Wright, Q grows {rate:.0f}%/yr": fan(df, "wright", END_YEAR, growth),
            f"Wright, Q grows {rate / 2:.0f}%/yr": fan(df, "wright", END_YEAR, growth / 2),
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
        print(name, f"recent growth of Q {rate:.1f}%/yr")


if __name__ == "__main__":
    main()
