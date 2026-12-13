"""Learning rate by start year, saved under results/.

    python scripts/run_start_year.py
"""

from pathlib import Path

from solarcurve import data, plots
from solarcurve.start_year import learning_rate_by_start

RESULTS = Path(__file__).resolve().parent.parent / "results"


def main():
    (RESULTS / "tables").mkdir(parents=True, exist_ok=True)
    # battery uses every year from 1992 here, to show the launch-year effect
    for name, df in (("solar", data.solar()), ("battery", data.battery(start=None))):
        table = learning_rate_by_start(df)
        table.round(4).to_csv(RESULTS / "tables" / f"{name}_learning_rate_by_start.csv", index=False)
        plots.learning_rate_by_start(
            table, f"{name.capitalize()}: learning rate by first year",
            RESULTS / "figures" / f"{name}_learning_rate_by_start.png")
        print(name)
        print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
