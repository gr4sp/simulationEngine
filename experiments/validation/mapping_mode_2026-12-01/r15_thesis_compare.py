"""R15 point 3(d): the 2021 mapping-mode series against v0.3.4, year by year.

The closest published series to the thesis figures (ch. 5, section 5.5.1, files of March 2021) is the business-as-usual
run `VICSimDataYear_seed_1621753227017-BAU-1902-2051.csv` in Zenodo 10.5281/zenodo.22172036 (version 3.0 of "GR4SP Suite:
Additional Data and Simulation Results"; MD5 cf5914665a98292d24e8e7fb68b09c51; the seed is a May 2021 clock time).
Version 1.0 (6534191) and 2.0 (8320754) hold no yearly series before 1998 (their VICSimDataYearSummary files start in
1998). The aggregate columns of 1902-1998 are kept in r15/inputs/zenodo22172036_BAU_1902_1998.csv.

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_thesis_compare.py [PATH_TO_ZENODO_CSV]
(with the path, the subset file is rewritten from it). Writes r15/thesis_compare.csv and r15/thesis_compare.md.
"""
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "r15")
SUB = os.path.join(OUT, "inputs", "zenodo22172036_BAU_1902_1998.csv")
COLS = ["Time (Year)", "Consumption (KWh) per household", "Avg Tariff (c/KWh) per household",
        "GHG Emissions (tCO2-e) per household", "Number of Domestic Consumers (households)", "System Production Coal",
        "System Production Water"]


def series(df, share):
    s = pd.DataFrame(index=df["Time (Year)"].astype(int).values)
    s["consumption_gwh"] = (df["System Production Coal"] + df["System Production Water"]).values
    s["tariff"] = df["Avg Tariff (c/KWh) per household"].values
    s["kwh_per_household"] = df["Consumption (KWh) per household"].values
    s["t_per_household"] = df["GHG Emissions (tCO2-e) per household"].values
    s["households"] = df["Number of Domestic Consumers (households)"].values
    # yearly approximation (January households): residential = t/hh x households; total = residential / share
    s["total_mt_approx"] = s.t_per_household * s.households / share.reindex(s.index).values / 1e6
    return s


def main():
    if len(sys.argv) > 1:
        b = pd.read_csv(sys.argv[1])
        b = b[b["Time (Year)"] <= 1998][COLS]
        b.to_csv(SUB, index=False)
    b = pd.read_csv(SUB)
    y = pd.read_csv(os.path.join(HERE, "v0.3.4", "csv", "VIC", "VICSimDataYearSummary_seed_1.csv"))
    y = y[(y["Time (Year)"] >= 1920) & (y["Time (Year)"] <= 1998)]
    share_new = pd.Series(y["Residential Share of Consumption"].values, index=y["Time (Year)"].astype(int).values)
    old = series(b[b["Time (Year)"] >= 1920], pd.Series(0.3, index=range(1900, 1999)))  # 2021: constant 0.3
    new = series(y, share_new)
    c = old.add_suffix("_2021").join(new.add_suffix("_v034"))
    for k in ("consumption_gwh", "tariff", "kwh_per_household", "t_per_household", "households", "total_mt_approx"):
        c[f"{k}_ratio"] = c[f"{k}_v034"] / c[f"{k}_2021"]
    c.index.name = "year"
    c.to_csv(os.path.join(OUT, "thesis_compare.csv"), float_format="%.6g")
    L = ["# R15 point 3(d): the 2021 series (Zenodo 22172036) against v0.3.4, 1920-1998 (written by "
         "`r15_thesis_compare.py`)", "",
         "Ratio v0.3.4 / 2021 (1 = identical). Total emissions approximated from the yearly file as emissions per "
         "household x January households / residential share (2021 run: 0.3 every year).", "",
         "| Year | Consumption (GWh) 2021; v0.3.4 | Tariff (real 2019 c/kWh) 2021; v0.3.4 | Emissions per household "
         "(t CO2-e) 2021; v0.3.4 | Households (count) 2021; v0.3.4 | Total emissions approx. (Mt CO2-e) 2021; v0.3.4 |",
         "|---|---|---|---|---|---|"]
    for yr in [1920, 1925, 1927, 1930, 1940, 1950, 1960, 1966, 1970, 1973, 1980, 1990, 1994, 1997, 1998]:
        r = c.loc[yr]
        L.append(f"| {yr} | {r.consumption_gwh_2021:,.0f}; {r.consumption_gwh_v034:,.0f} | {r.tariff_2021:.1f}; "
                 f"{r.tariff_v034:.1f} | {r.t_per_household_2021:.3f}; {r.t_per_household_v034:.3f} | "
                 f"{r.households_2021:,.0f}; {r.households_v034:,.0f} | {r.total_mt_approx_2021:.2f}; "
                 f"{r.total_mt_approx_v034:.2f} |")
    L += ["", "Years where each ratio differs from 1 by more than 0.1 %:", ""]
    for k in ("consumption_gwh", "tariff", "kwh_per_household", "t_per_household", "households"):
        bad = c.index[(c[f"{k}_ratio"] - 1).abs() > 0.001]
        L.append(f"- `{k}`: {len(bad)} years" + (f" ({bad.min()}-{bad.max()}; ratio {c.loc[bad, k + '_ratio'].min():.3f} "
                                                  f"to {c.loc[bad, k + '_ratio'].max():.3f})" if len(bad) else ""))
    open(os.path.join(OUT, "thesis_compare.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
