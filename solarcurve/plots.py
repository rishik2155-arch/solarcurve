"""Figures for the hindcast results and the forecasts."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

COLORS = {"moore": "#257de0", "wright_known": "#f47230", "wright_trend": "#00b894"}
NAMES = {
    "moore": "Moore (time trend)",
    "wright_known": "Wright, actual production",
    "wright_trend": "Wright, trend production",
}
TEXT = "#191919"
MUTED = "#666666"


def style(ax):
    ax.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=8, integer=True))


def save(fig, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def error_by_horizon(table, title, path, min_origins=5):
    """Actual RMSE (solid) next to the predicted forecast sd (dashed)."""
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for model, group in table.groupby("model"):
        group = group[group["n_origins"] >= min_origins]
        ax.plot(group["horizon"], group["rmse"], color=COLORS[model], lw=2, marker="o",
                ms=4, label=f"{NAMES[model]}, actual error")
        ax.plot(group["horizon"], group["sd_predicted"], color=COLORS[model], lw=1.5,
                ls="--", label=f"{NAMES[model]}, predicted sd")
    ax.set_xlabel("Forecast horizon (years)")
    ax.set_ylabel("Error in log price")
    ax.set_title(title, loc="left", fontsize=11, color=TEXT)
    ax.legend(frameon=False, fontsize=7.5)
    style(ax)
    save(fig, path)


def coverage_by_horizon(table, title, path, min_origins=5, levels=(50, 80, 95)):
    fig, axes = plt.subplots(1, len(levels), figsize=(12, 3.6), sharey=True)
    for ax, level in zip(axes, levels):
        for model, group in table.groupby("model"):
            group = group[group["n_origins"] >= min_origins]
            ax.plot(group["horizon"], group[f"coverage_{level}"], color=COLORS[model], lw=2,
                    marker="o", ms=4, label=NAMES[model])
        ax.axhline(level / 100, color=TEXT, lw=1, ls="--")
        ax.set_title(f"{level}% interval", fontsize=10, color=TEXT)
        ax.set_xlabel("Forecast horizon (years)")
        ax.set_ylim(0, 1.03)
        style(ax)
    axes[0].set_ylabel("Share of outcomes inside")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9, loc="lower center",
               ncol=len(labels), bbox_to_anchor=(0.5, -0.12))
    fig.suptitle(title, x=0.01, ha="left", fontsize=11, color=TEXT)
    save(fig, path)


def learning_rate_by_start(table, title, path):
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(table["start"], table["lr_levels"] * 100, color="#257de0", lw=2, marker="o", ms=4,
            label="Levels fit")
    ax.plot(table["start"], table["lr_diff"] * 100, color="#f47230", lw=2, marker="o", ms=4,
            label="First-difference fit")
    ax.set_xlabel(f"First year of the sample (last year {table['end'].iloc[0]})")
    ax.set_ylabel("Learning rate (%)")
    ax.set_title(title, loc="left", fontsize=11, color=TEXT)
    ax.legend(frameon=False, fontsize=9)
    style(ax)
    save(fig, path)


def fan_chart(history, fans, title, units, path, history_from=2005):
    """History plus 50/80/95% bands, one panel per scenario.

    fans maps a panel title to a table from outlook.fan.
    """
    from matplotlib.ticker import FuncFormatter

    color = "#f47230"
    fig, axes = plt.subplots(1, len(fans), figsize=(4.2 * len(fans), 3.8), sharey=True)
    past = history.loc[history_from:, "price"]
    last_year = int(history.index.max())
    last_price = float(history["price"].iloc[-1])

    low, high = past.min(), past.max()
    for ax, (name, table) in zip(axes, fans.items()):
        years = [last_year] + list(table["year"])
        for level, alpha in ((95, 0.15), (80, 0.25), (50, 0.4)):
            lo = [last_price] + list(table[f"lo_{level}"])
            hi = [last_price] + list(table[f"hi_{level}"])
            ax.fill_between(years, lo, hi, color=color, alpha=alpha, lw=0, label=f"{level}% interval")
            low = min(low, min(lo))
            high = max(high, max(hi))
        ax.plot(years, [last_price] + list(table["median"]), color=color, lw=2, ls="--",
                label="Median")
        ax.plot(past.index, past.values, color=TEXT, lw=2, marker="o", ms=3, label="Actual")
        ax.set_yscale("log")
        ax.set_title(name, fontsize=10, color=TEXT)
        ax.set_xlabel("Year")
        style(ax)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))

    axes[0].set_ylim(low * 0.8, high * 1.25)
    axes[0].set_ylabel(units)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9, loc="lower center",
               ncol=len(labels), bbox_to_anchor=(0.5, -0.1))
    fig.suptitle(title, x=0.01, ha="left", fontsize=11, color=TEXT)
    save(fig, path)
