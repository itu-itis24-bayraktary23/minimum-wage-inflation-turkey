"""Downloads Mexican CPI (OECD) and USD/MXN (FRED) into data/mexico.csv. No API key needed."""
import io

import pandas as pd
import requests

OECD = (
    "https://sdmx.oecd.org/public/rest/data/OECD.SDD.TPS,DSD_PRICES_COICOP2018@DF_PRICES_C2018_ALL,1.0/"
    "MEX.M.N.CPI.IX._T+SERV+GD+CP11.N._Z?startPeriod=2008-01&format=csvfile"
)
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXMXUS"
NAMES = {"_T": "cpi", "SERV": "services", "GD": "goods", "CP11": "restaurants"}


def get_csv(url):
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))


def main():
    cpi = get_csv(OECD)
    cpi = cpi.pivot(index="TIME_PERIOD", columns="EXPENDITURE", values="OBS_VALUE").rename(columns=NAMES)
    cpi.index = pd.to_datetime(cpi.index)

    fx = get_csv(FRED)
    fx.columns = ["date", "usdmxn"]
    fx["date"] = pd.to_datetime(fx.date)
    fx["usdmxn"] = pd.to_numeric(fx.usdmxn, errors="coerce")
    fx = fx.set_index("date").usdmxn.resample("MS").mean()

    out = cpi.join(fx, how="left")[["cpi", "services", "goods", "restaurants", "usdmxn"]]
    out.index.name = "date"
    out.to_csv("data/mexico.csv")
    print(f"saved {len(out)} months: {out.index.min():%Y-%m} to {out.index.max():%Y-%m}")


if __name__ == "__main__":
    main()
