"""Run the hindcasts and save tables and figures under results/.

    python scripts/run_hindcast.py
"""

from pathlib import Path

from solarcurve import data, plots
from solarcurve.evaluate import add_checks, by_horizon
from solarcurve.hindcast import hindcast

RESULTS = Path(__file__).resolve().parent.parent / "results"

DATASETS = {
    "solar": data.solar,
    "battery": data.battery,
}

# None fits on every year up to the origin; 6 is the Lafond et al. window
# of 5 yearly changes.
WINDOWS = {"expanding": None, "rolling6": 6}


def main():
    (RESULTS / "tables").mkdir(parents=True, exist_ok=True)
    for name, load in DATASETS.items():
        df = load()
        span = f"{df.index.min()}-{df.index.max()}"
        for label, window in WINDOWS.items():
            h = add_checks(hindcast(df, window=window))
            table = by_horizon(h)
            h.round(4).to_csv(RESULTS / "tables" / f"{name}_{label}_forecasts.csv", index=False)
            table.round(4).to_csv(RESULTS / "tables" / f"{name}_{label}_by_horizon.csv", index=False)

            title = f"{name.capitalize()} {span}, {label} window"
            plots.error_by_horizon(table, title, RESULTS / "figures" / f"{name}_{label}_error.png")
            plots.coverage_by_horizon(table, title, RESULTS / "figures" / f"{name}_{label}_coverage.png")
            print(f"{name} {label}: {len(h)} forecasts from {h['origin'].nunique()} origins")


if __name__ == "__main__":
    main()
