"""Same model for Mexico, where big minimum wage hikes came with fairly low inflation."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis import LAGS, cumulative, fit

OUT = Path("results")
GROUPS = {"goods": "Goods", "services": "Services", "restaurants": "Restaurants"}


def load():
    df = pd.read_csv("data/mexico.csv", parse_dates=["date"]).set_index("date")
    wage = pd.read_csv("data/mexico_minimum_wage.csv", parse_dates=["start"]).set_index("start")
    df["wage"] = wage.daily_mxn.reindex(df.index, method="ffill")

    df["infl"] = 100 * np.log(df.cpi).diff()
    df["fx"] = 100 * np.log(df.usdmxn).diff()
    df["mw"] = 100 * np.log(df.wage).diff()
    for col in GROUPS:
        df[f"infl_{col}"] = 100 * np.log(df[col]).diff()
    df["gap_restaurants"] = df.infl_restaurants - df.infl_goods
    for k in range(1, LAGS + 1):
        df[f"mw_l{k}"] = df.mw.shift(k)
        df[f"fx_l{k}"] = df.fx.shift(k)
    df["infl_l1"] = df.infl.shift(1)
    df["month"] = df.index.month
    return df.dropna(subset=["infl", "mw_l3", "fx_l3"])


def four_months(data, y="infl"):
    data = data.dropna(subset=[y])
    row = cumulative(fit(data, y=y)).iloc[-1]
    return row.effect * 10, row.low * 10, row.high * 10


def plot_january(df):
    jan = df[df.month == 1]
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.scatter(jan.mw, jan.infl, color="#3a7d44")
    for d, r in jan.iterrows():
        ax.annotate(str(d.year), (r.mw, r.infl), textcoords="offset points",
                    xytext=(4, 3), fontsize=8)
    ax.set_xlabel("January minimum wage hike (log points, about %)")
    ax.set_ylabel("January CPI inflation (%)")
    ax.set_title("Mexico: January hikes and January inflation")
    fig.tight_layout()
    fig.savefig(OUT / "mexico_january.png", dpi=150)


def plot_compare(mexico):
    import analysis

    tr = analysis.load()
    bars = [
        ("Türkiye, 2010-2026", tr),
        ("Türkiye, 2010-2021", tr[:"2021-12"]),
        ("Türkiye, 2022-2026", tr["2022-01":]),
        ("Mexico, 2009-2026", mexico),
    ]
    labels, effects, lows, highs = [], [], [], []
    for label, data in bars:
        e, lo, hi = four_months(data)
        labels.append(label)
        effects.append(e)
        lows.append(e - lo)
        highs.append(hi - e)

    fig, ax = plt.subplots(figsize=(7, 3.6))
    colors = ["#444", "#2e86ab", "#d1495b", "#3a7d44"]
    y = np.arange(len(labels))[::-1]
    ax.barh(y, effects, color=colors, xerr=[lows, highs], capsize=3,
            error_kw={"lw": 0.8, "ecolor": "#666"})
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.axvline(0, color="#999", lw=0.8)
    ax.set_xlabel("Extra CPI inflation over 4 months, pp")
    ax.set_title("Effect of a 10% minimum wage hike (95% CI)")
    fig.tight_layout()
    fig.savefig(OUT / "compare.png", dpi=150)


def main():
    df = load()
    rows = []
    for y, label in [("infl", "All prices")] + [(f"infl_{c}", n) for c, n in GROUPS.items()] \
            + [("gap_restaurants", "Restaurants minus goods")]:
        rows.append((label, *four_months(df, y)))
    with_lag = cumulative(fit(df, " + infl_l1")).iloc[-1]
    rows.append(("All prices, with last month's inflation",
                 with_lag.effect * 10, with_lag.low * 10, with_lag.high * 10))
    table = pd.DataFrame(rows, columns=["prices", "effect", "low", "high"])

    with open(OUT / "mexico.txt", "w") as f:
        f.write(f"Mexico, {df.index.min():%Y-%m} to {df.index.max():%Y-%m}, {len(df)} months\n")
        f.write("Cumulative effect of a 10% hike after 4 months, pp\n\n")
        f.write(table.round(2).to_string(index=False) + "\n")
    print(table.round(2).to_string(index=False))

    plot_january(df)
    plot_compare(df)


if __name__ == "__main__":
    main()
