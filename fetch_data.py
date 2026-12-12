"""Downloads monthly CPI and USD/TRY from the CBRT EVDS service into data/evds.csv.

Needs a free EVDS API key in the EVDS_API_KEY environment variable or in a .env file.
"""
import os
from pathlib import Path

import pandas as pd
import requests

URL = "https://evds3.tcmb.gov.tr/igmevdsms-dis/"
SERIES = {
    "TP.GENENDEKS.T1": "cpi",
    "TP.DK.USD.A.YTL": "usdtry",
    "TP.FE25.OKTG18": "core_goods",
    "TP.FE25.OKTG23": "services",
    "TP.TUKFIY2025.111": "restaurants",
}
START, END = "01-01-2009", "01-12-2026"


def read_key():
    key = os.environ.get("EVDS_API_KEY")
    env = Path(".env")
    if not key and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("EVDS_API_KEY="):
                key = line.split("=", 1)[1].strip()
    if not key:
        raise SystemExit("EVDS_API_KEY not found. Put it in .env (see .env.example).")
    return key


def main():
    params = (
        f"series={'-'.join(SERIES)}&startDate={START}&endDate={END}"
        "&type=json&frequency=5&aggregationTypes=" + "-".join(["avg"] * len(SERIES))
    )
    r = requests.get(URL + params, headers={"key": read_key()}, timeout=60)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["items"])

    df["date"] = pd.to_datetime(df["Tarih"], format="%Y-%m")
    out = df[["date"]].copy()
    for code, name in SERIES.items():
        out[name] = pd.to_numeric(df[code.replace(".", "_")], errors="coerce")
    out = out.dropna()

    Path("data").mkdir(exist_ok=True)
    out.to_csv("data/evds.csv", index=False)
    print(f"saved {len(out)} months: {out.date.min():%Y-%m} to {out.date.max():%Y-%m}")


if __name__ == "__main__":
    main()
