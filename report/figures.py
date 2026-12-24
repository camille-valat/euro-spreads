"""Reproduce the five report figures from the notebook's tables."""
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import ScalarFormatter
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform

HERE = Path(__file__).resolve().parent
PLOTS = HERE / "plots"
PLOTS.mkdir(exist_ok=True)
plt.rcParams.update({
    "font.size": 8, "axes.titlesize": 8.5, "legend.fontsize": 7,
    "pdf.fonttype": 42, "axes.linewidth": .55, "axes.axisbelow": True,
    "xtick.major.size": 2, "ytick.major.size": 2, "grid.linewidth": .4,
    "grid.color": ".84", "legend.framealpha": .92,
})


def table(path):
    frame = pd.read_csv(HERE.parent / path, index_col=0)
    frame.index = pd.to_datetime(frame.index)
    return frame


def save(fig, name):
    fig.savefig(PLOTS / f"{name}.pdf", bbox_inches="tight", pad_inches=.025,
                metadata={"CreationDate": None})
    plt.close(fig)


def time_axis(ax, data, years=2):
    ax.set_xlim(data.index[0], data.index[-1])
    ax.xaxis.set_major_locator(mdates.YearLocator(years))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid()


def spreads():
    s = table("data/spreads.csv").clip(lower=1)
    fig, ax = plt.subplots(figsize=(7, 3.04), layout="constrained")
    for country in s:
        french = country == "FR"
        ax.plot(s.index, s[country], label=country, lw=1.5 if french else .72,
                zorder=5 if french else 2)
    ax.set_yscale("log")
    ax.set_ylim(.8, 4500)
    ax.set_yticks([1, 10, 100, 1000])
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.set_ylabel("Spread against Germany (bp, log scale)")
    time_axis(ax, s)
    ax.legend(ncol=5, loc="upper right", columnspacing=1.1)
    ax.set_title("10-year sovereign spreads against Germany, 2000–2026")
    save(fig, "spreads")


def trees():
    changes = table("data/variations_sans_psi.csv")
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(7.1, 2.45), layout="constrained")
    for ax, start, end, title in zip(axes, ["2010-01", "2021-12"], ["2014-12", "2026-11"],
                                    ["Jan 2010 – Dec 2014", "Dec 2021 – Nov 2026"]):
        corr = changes.loc[start:end].corr()
        distance = np.sqrt(2 * (1 - corr.to_numpy()))
        z = linkage(squareform(distance, checks=False), method="average")
        dendrogram(z, labels=list(changes), ax=ax, color_threshold=z[-1, 2] - 1e-9,
                   above_threshold_color="grey",
                   leaf_rotation=0, leaf_font_size=8.5)
        for line in ax.collections:
            line.set_linewidth(.95)
        for label in ax.get_xticklabels():
            if label.get_text() == "FR":
                label.set_weight("bold")
                label.set_color("red")
        ax.axhline(z[-2:, 2].mean(), linestyle=(0, (3, 3)), lw=.8, color=".48")
        ax.set_title(f"{title} (60 months)")
        ax.set_ylim(0, 1.36)
        ax.grid(axis="y")
    axes[0].set_ylabel("Merge distance")
    save(fig, "trees")


def correlations():
    data = table("results/03_fenetres.csv")
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.6, 3.45), sharex=True,
                               height_ratios=(1.65, 1), layout="constrained")
    for ax, key, label, colour in [
        (a, "core", "Core (NL, AT, FI)", "tab:blue"),
        (a, "peri", "Periphery (IT, ES, PT, IE, GR)", "tab:red"),
        (b, "gap", "Gap", "black"),
    ]:
        ax.plot(data.index, data[key], color=colour, lw=1.05, label=label)
        ax.fill_between(data.index, data[f"{key}_low"], data[f"{key}_high"],
                        color=colour, alpha=.15, lw=0)
        time_axis(ax, data)
    a.set_title("France’s correlations with the two reference groups")
    a.set_ylabel("Mean correlation")
    a.legend(loc="lower left", ncol=2)
    b.axhline(0, color=".25", lw=.65)
    b.set_ylabel("Periphery\nminus core")
    b.set_xlabel("End of the 60-month window")
    save(fig, "correlations")


def factors():
    h = pd.read_csv(HERE.parent / "results/05_nmf_H_pays.csv", index_col=0)
    w = table("results/05_nmf_W_mois.csv").asfreq("MS")
    fit = table("results/05_france.csv").asfreq("MS")
    fig = plt.figure(figsize=(7.3, 3.65), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=[1, 1.32])
    a, b, c = [fig.add_subplot(g) for g in (grid[0, 0], grid[0, 1], grid[1, :])]
    a.imshow(h, cmap="Reds", vmin=0, vmax=1, aspect="auto")
    a.set_xticks(range(len(h.columns)), h.columns)
    a.set_yticks([0, 1], h.index)
    for i, row in enumerate(h.to_numpy()):
        for j, value in enumerate(row):
            a.text(j, i, f"{value:.2f}", ha="center", va="center",
                   color="white" if value >= .62 else "black", fontsize=7.1)
    a.get_xticklabels()[h.columns.get_loc("FR")].set_color("red")
    a.set_title("Country weights")
    for factor in ("F1", "F2"):
        b.plot(w.index, w[factor], lw=.95, label=factor)
    b.set_title("Monthly intensities")
    time_axis(b, w, 4)
    b.legend(loc="upper right")
    c.stackplot(fit.index, fit.F1, fit.F2, colors=["tab:blue", "tab:orange"], alpha=.7, labels=["F1", "F2"])
    c.plot(fit.index, fit.observed, color="black", label="Observed spread", lw=1.1)
    c.set_title("Contributions to the French spread")
    c.set_ylabel("Basis points")
    c.legend(loc="upper center", ncol=3)
    time_axis(c, fit)
    save(fig, "nmf")


def betas():
    estimates = pd.read_csv(HERE.parent / "results/06_betas.csv")
    rolling = table("results/06_rolling.csv")
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.45, 2.65), width_ratios=(1, 1.32),
                               layout="constrained")
    order = estimates.iloc[:10].sort_values("beta_huber").country
    for i, (_, rows) in enumerate(estimates.groupby("period", sort=False)):
        rows = rows.set_index("country").loc[order]
        slope = rows.beta_huber
        a.errorbar(slope, np.arange(len(order)) + (i - .5) * .32,
                   xerr=[slope - rows.low, rows.high - slope], lw=.9, capsize=1.5,
                   marker="os"[i], ls="none", ms=3, color=["tab:blue", "tab:orange"][i],
                   label=["2010–14", "Dec 2021–Nov 2026"][i])
    a.set_yticks(range(len(order)), order)
    a.get_yticklabels()[list(order).index("FR")].set_color("red")
    a.set_xscale("log")
    a.set_xticks([2, 5, 10, 20, 50, 100])
    a.xaxis.set_major_formatter(ScalarFormatter())
    a.set_xlabel("bp per index unit (log scale)")
    a.set_title("Huber slopes and 95% intervals")
    a.legend(loc="lower right")
    a.grid(axis="x")
    for key, label, colour in [("FR", "France", "red"),
                               ("core", "Core median", "tab:blue"),
                               ("peri", "Periphery median", "tab:grey")]:
        b.plot(rolling.index, rolling[key], color=colour,
               lw=1.45 if key == "FR" else 1, label=label)
    time_axis(b, rolling, 3)
    b.set_title("Rolling Huber slopes")
    b.set_xlabel("End of the 60-month window")
    b.set_ylabel("bp per index unit")
    b.legend(loc="upper right")
    save(fig, "betas")


if __name__ == "__main__":
    spreads()
    trees()
    correlations()
    factors()
    betas()
