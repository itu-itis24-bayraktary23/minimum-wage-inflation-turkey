English | [Türkçe](README.tr.md)

# Minimum wage hikes and inflation in Türkiye

Every January people in Türkiye ask the same question: will the new minimum wage push prices up? I wanted to see what the data says, and then check it against Mexico.

## Data

**Türkiye**

- **Minimum wage:** gross monthly minimum wage from the Ministry of Labour, 2009 to 2026 (`data/minimum_wage.csv`). Until 2016 it changed twice a year, after that mostly once a year, with extra July hikes in 2022 and 2023.
- **Inflation:** monthly CPI (2003=100) from the Central Bank's EVDS system.
- **Exchange rate:** monthly average USD/TRY, also from EVDS.
- **Price groups:** core goods (clothes, cars, furniture and so on, without food and energy), services, and restaurants and cafes, also from EVDS.

The sample runs from late 2009 to November 2026, 205 months in total.

**Mexico**

- **Minimum wage:** daily general minimum wage from the official CONASAMI tables, 2008 to 2026 (`data/mexico_minimum_wage.csv`). Before late 2015 Mexico had several wage zones; I use zone A, which covers Mexico City. Since 2019 the northern border has its own, higher minimum wage; I use the one for the rest of the country.
- **Inflation:** monthly CPI and its groups from the OECD.
- **Exchange rate:** monthly average USD/MXN from FRED.

## Method

I regress monthly CPI inflation on the minimum wage change this month and in each of the last three months, so I can see how the effect builds up. Two things also move prices a lot, so I control for them:

- the change in the exchange rate against the dollar (same month and three lags)
- month dummies, because January inflation is high every year anyway (tax and price updates)

I also run a version that adds last month's inflation. For Türkiye I run everything again on 2010–2021 and 2022–2026 separately. Standard errors are Newey-West.

## Results for Türkiye

![Effect of a 10% hike](results/effect.png)

If you use all the years together, a 10% minimum wage hike goes with about **1.2 points** of extra inflation in the month it starts, and about **2.9 points** over four months.

But most of that comes from timing. The three biggest hikes (40–55%) all happened in 2022–2024, when inflation was already very high for other reasons. If I look at each period on its own, the effect drops to somewhere between **0.1 and 0.6 points** and is no longer statistically different from zero.

![January hikes and January inflation](results/january.png)

The January chart shows this clearly. Before 2022, a 29% hike (2016) and a 4% hike (2013) came with almost the same January inflation (1.8% and 1.6%). The big jump happens between the two groups, not inside them.

### Which prices move?

If minimum wages push prices up through labour costs, the effect should be bigger where labour is a big part of the cost, like restaurants and services, and small for goods like clothes or cars. So I ran the same model on three price groups.

![Effect by price group](results/sectors.png)

In every period, restaurants and services react more than core goods. Inside 2022–2026, restaurant prices rise about **2 points more** than core goods over four months after a 10% hike, and that gap is statistically significant. Before 2022 the gap points the same way but is too noisy to say much.

## Mexico as a check

Türkiye's problem is that big hikes and high inflation came at the same time. Mexico is a useful contrast. Its minimum wage went up about 4% a year until 2016, then about 10% in 2017, and 12–22% every year since 2019, while inflation stayed in single digits. If big hikes really pushed prices up a lot, Mexico should show it.

![Mexico: January hikes and January inflation](results/mexico_january.png)

It doesn't, really. In January 2019 the minimum wage rose 16% and prices rose 0.1%. January 2017 stands out, but fuel prices were also raised sharply that same month.

![Türkiye and Mexico compared](results/compare.png)

The same model on Mexico gives about **0.4 points** over four months for a 10% hike, and it isn't statistically different from zero. It doesn't change if I drop 2017 or add last month's inflation. That is close to what I get for Türkiye inside each period, and far from the 2.9 points I get when I pool all Turkish years together.

I couldn't repeat the price-group test properly for Mexico. The OECD only gives total goods, which include food and fuel, so that comparison is muddied. The numbers are in `results/mexico.txt` anyway.

## Bottom line

My best guess from both countries: a 10% minimum wage hike adds a few tenths of a point to prices over the next few months, and more in labour-heavy prices like restaurants. None of the overall inflation estimates is statistically significant on its own, but they all land in the same place. The much bigger number you get from Turkish data alone comes from when the hikes happened, not from the hikes themselves.

## Limitations

- There are only about 25 hikes in Türkiye and 18 in Mexico, so there isn't much to learn from.
- The size of each hike is set by looking at past and expected inflation, so cause and effect run both ways.
- 2022–2026 has only seven Turkish hikes, so those numbers can move a lot with one more year of data.
- Turkish services include rent, which had its own legal cap in 2022–2024, so restaurants are the cleaner comparison.
- Mexico is only one comparison. Adding countries like Colombia or Hungary would make this stronger.
- Changes are in log points, which is close to percent for small hikes but not for big ones.

## How to run

```
pip install -r requirements.txt
python fetch_data.py     # Türkiye, needs a free EVDS API key in .env, see .env.example
python fetch_mexico.py   # Mexico, no key needed
python analysis.py
python mexico.py
```

The data files are already in `data/`, so you can skip the two fetch steps. Full tables are in `results/regression.txt`, `results/sectors.txt` and `results/mexico.txt`.
