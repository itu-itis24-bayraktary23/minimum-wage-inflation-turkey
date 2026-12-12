"""Does a minimum wage hike show up in Turkish monthly inflation, and how fast?"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

LAGS = 3
OUT = Path("results")
SECTORS = {"core_goods": "Core goods", "services": "Services", "restaurants": "Restaurants and cafes"}


def load():
    evds = pd.read_csv("data/evds.csv", parse_dates=["date"]).set_index("date")

    mw = pd.read_csv("data/minimum_wage.csv", parse_dates=["start", "end"])
    months = []
    for row in mw.itertuples():
        for d in pd.date_range(row.start, row.end, freq="MS"):
            months.append((d, row.gross_monthly_tl))
    wage = pd.DataFrame(months, columns=["date", "wage"]).set_index("date")

    df = evds.join(wage, how="inner")
    df["infl"] = 100 * np.log(df.cpi).diff()
    for col in SECTORS:
        df[f"infl_{col}"] = 100 * np.log(df[col]).diff()
    df["gap_restaurants"] = df.infl_restaurants - df.infl_core_goods
    df["gap_services"] = df.infl_services - df.infl_core_goods
    df["fx"] = 100 * np.log(df.usdtry).diff()
    df["mw"] = 100 * np.log(df.wage).diff()
    for k in range(1, LAGS + 1):
        df[f"mw_l{k}"] = df.mw.shift(k)
        df[f"fx_l{k}"] = df.fx.shift(k)
    df["infl_l1"] = df.infl.shift(1)
    df["month"] = df.index.month
    return df.dropna()


def fit(df, extra="", y="infl"):
    mw_terms = " + ".join(["mw"] + [f"mw_l{k}" for k in range(1, LAGS + 1)])
    fx_terms = " + ".join(["fx"] + [f"fx_l{k}" for k in range(1, LAGS + 1)])
    formula = f"{y} ~ {mw_terms} + {fx_terms} + C(month){extra}"
    return smf.ols(formula, data=df).fit(cov_type="HAC", cov_kwds={"maxlags": 6})


def cumulative(model):
    rows = []
    names = ["mw"] + [f"mw_l{k}" for k in range(1, LAGS + 1)]
    for k in range(LAGS + 1):
        test = model.t_test(" + ".join(names[: k + 1]) + " = 0")
        lo, hi = test.conf_int()[0]
        rows.append((k, float(test.effect[0]), lo, hi))
    return pd.DataFrame(rows, columns=["months_after", "effect", "low", "high"])


def plot_timeline(df):
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df.index, df.infl, color="#444", lw=1, label="Monthly CPI inflation (%)")
    hikes = df[df.mw > 0]
    ax2 = ax.twinx()
    ax2.bar(hikes.index, hikes.mw, width=25, color="#d1495b", alpha=0.6,
            label="Minimum wage hike (%)")
    ax.set_ylabel("CPI inflation, % per month")
    ax2.set_ylabel("Minimum wage hike, %")
    ax.set_title("Minimum wage hikes and monthly inflation in Türkiye")
    fig.legend(loc="upper left", bbox_to_anchor=(0.08, 0.88), frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "timeline.png", dpi=150)


def plot_january(df):
    jan = df[df.month == 1]
    fig, ax = plt.subplots(figsize=(6, 4.5))
    for (lo, hi), color, label in [(("2010", "2021"), "#2e86ab", "2010-2021"),
                                   (("2022", "2026"), "#d1495b", "2022-2026")]:
        part = jan[lo:hi]
        ax.scatter(part.mw, part.infl, color=color, label=label)
        for d, r in part.iterrows():
            ax.annotate(str(d.year), (r.mw, r.infl), textcoords="offset points",
                        xytext=(4, 3), fontsize=8)
    ax.set_xlabel("January minimum wage hike (log points, about %)")
    ax.set_ylabel("January CPI inflation (%)")
    ax.set_title("January hikes and January inflation")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "january.png", dpi=150)


def plot_effect(results):
    colors = {"2010-2026": "#444", "2010-2021": "#2e86ab", "2022-2026": "#d1495b"}
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    for name, cum in results.items():
        ax.plot(cum.months_after, cum.effect * 10, marker="o", color=colors[name], label=name)
        ax.fill_between(cum.months_after, cum.low * 10, cum.high * 10,
                        color=colors[name], alpha=0.12)
    ax.axhline(0, color="#999", lw=0.8)
    ax.set_xticks(range(LAGS + 1))
    ax.set_xlabel("Months after the hike")
    ax.set_ylabel("Extra CPI inflation, percentage points")
    ax.set_title("Cumulative effect of a 10% minimum wage hike (95% CI)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "effect.png", dpi=150)


def plot_sectors(table):
    periods = list(table.period.unique())
    colors = {"2010-2026": "#444", "2010-2021": "#2e86ab", "2022-2026": "#d1495b"}
    x = np.arange(len(SECTORS))
    width = 0.8 / len(periods)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for i, period in enumerate(periods):
        part = table[table.period == period].set_index("sector").loc[list(SECTORS.values())]
        pos = x + (i - (len(periods) - 1) / 2) * width
        err = [part.effect - part.low, part.high - part.effect]
        ax.bar(pos, part.effect, width, color=colors[period], label=period, yerr=err,
               capsize=3, error_kw={"lw": 0.8, "ecolor": "#666"})
    ax.axhline(0, color="#999", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(SECTORS.values())
    ax.set_ylabel("Extra inflation over 4 months, pp")
    ax.set_title("Effect of a 10% minimum wage hike by price group (95% CI)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "sectors.png", dpi=150)


def sector_table(samples):
    rows = []
    for period, data in samples.items():
        for col, label in SECTORS.items():
            cum = cumulative(fit(data, y=f"infl_{col}")).iloc[-1]
            rows.append((period, label, cum.effect * 10, cum.low * 10, cum.high * 10))
    return pd.DataFrame(rows, columns=["period", "sector", "effect", "low", "high"])


def main():
    OUT.mkdir(exist_ok=True)
    df = load()
    samples = {
        "2010-2026": df,
        "2010-2021": df[:"2021-12"],
        "2022-2026": df["2022-01":],
    }

    effects = {}
    with open(OUT / "regression.txt", "w") as f:
        for name, data in samples.items():
            for label, extra in [("baseline", ""), ("with last month's inflation", " + infl_l1")]:
                model = fit(data, extra)
                cum = cumulative(model)
                if extra == "":
                    effects[name] = cum
                f.write(f"===== {name}, {label}: {len(data)} months =====\n")
                f.write(str(model.summary()) + "\n\n")
                f.write("Cumulative effect of a 10% hike, pp\n")
                f.write((cum.set_index("months_after") * 10).round(2).to_string() + "\n\n")
                print(f"{name:10} {label:28}", (cum.effect * 10).round(2).tolist())

    sectors = sector_table(samples)
    with open(OUT / "sectors.txt", "w") as f:
        f.write("Cumulative effect of a 10% hike after 4 months, pp (baseline model)\n\n")
        f.write(sectors.round(2).to_string(index=False) + "\n\n")
        f.write("Gap against core goods: same model, dependent variable is the difference\n\n")
        for period, data in samples.items():
            for gap in ["gap_services", "gap_restaurants"]:
                cum = cumulative(fit(data, y=gap)).iloc[-1]
                f.write(f"{period}  {gap:16} {cum.effect * 10:6.2f}  "
                        f"[{cum.low * 10:.2f}, {cum.high * 10:.2f}]\n")
    print()
    print(sectors.round(2).to_string(index=False))

    plot_timeline(df)
    plot_january(df)
    plot_effect(effects)
    plot_sectors(sectors)


if __name__ == "__main__":
    main()
