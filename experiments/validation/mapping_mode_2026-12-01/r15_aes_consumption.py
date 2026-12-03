"""R15: does the Australian Energy Statistics hold Victoria's electricity consumption for 1990-1998?

AES 2020 Table F ("Energy consumption in Victoria, by industry and fuel type"), as kept in the repository by
scripts/data/residential_electricity_vic.py in simulationSettings/residential_electricity_VIC.csv (financial years ending
30 June, FY1974-FY2019; TWh). Compared with the model's input generation_consumption_historic (r15/inputs), summed over
the same financial years.

AES columns: total_twh = electricity consumed by all sectors; electricity_sector_twh = Division D (power stations' own
use and network losses); final_twh = total minus Division D. The model column total_consumption_gwh is the sum of the
recorded generation by fuel (brown coal + hydro + gas; imports and exports 0 before 1999).

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_aes_consumption.py
Writes r15/aes_consumption.csv and r15/aes_consumption.md.
"""
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
OUT = os.path.join(HERE, "r15")


def main():
    g = pd.read_csv(os.path.join(OUT, "inputs", "generation_consumption_historic.csv"), parse_dates=["date"])
    g["fy"] = g.date.dt.year + (g.date.dt.month >= 7)
    n = g.groupby("fy").size()
    a = g.groupby("fy")[["total_consumption_gwh"]].sum()
    a = a[n == 12]
    r = pd.read_csv(os.path.join(REPO, "simulationSettings", "residential_electricity_VIC.csv"), comment="#")
    r = r.set_index("fy")[["total_twh", "electricity_sector_twh", "final_twh"]] * 1000
    r.columns = ["aes_total_gwh", "aes_electricity_sector_gwh", "aes_final_gwh"]
    c = a.join(r, how="inner")
    c["model_over_aes_total"] = c.total_consumption_gwh / c.aes_total_gwh
    c["model_over_aes_final"] = c.total_consumption_gwh / c.aes_final_gwh
    c.index.name = "fy"
    c.to_csv(os.path.join(OUT, "aes_consumption.csv"), float_format="%.6g")
    rec = c.loc[1974:1989]
    L = ["# R15: Victoria's electricity consumption in the AES and in the model input (written by "
         "`r15_aes_consumption.py`)", "",
         f"AES 2020 Table F covers FY{c.index.min()}-FY{r.index.max()} (financial years ending 30 June), so 1990-1998 "
         "is in it. It is consumption by sector, not generation: total = all sectors; final = total minus Division D "
         "(power stations' own use and network losses).", "",
         f"Model input / AES total in FY1974-FY1989 (recorded generation): {rec.model_over_aes_total.min():.3f} to "
         f"{rec.model_over_aes_total.max():.3f} (mean {rec.model_over_aes_total.mean():.3f}); "
         f"model input / AES final: {rec.model_over_aes_final.min():.3f} to {rec.model_over_aes_final.max():.3f} "
         f"(mean {rec.model_over_aes_final.mean():.3f}).", "",
         "| Financial year | Model input (GWh) | AES total (GWh) | AES Division D (GWh) | AES final (GWh) | "
         "Model / AES total (ratio) | Model / AES final (ratio) |", "|---|---|---|---|---|---|---|"]
    for fy, x in c.loc[1985:1999].iterrows():
        L.append(f"| FY{fy} | {x.total_consumption_gwh:,.0f} | {x.aes_total_gwh:,.0f} | "
                 f"{x.aes_electricity_sector_gwh:,.0f} | {x.aes_final_gwh:,.0f} | {x.model_over_aes_total:.3f} | "
                 f"{x.model_over_aes_final:.3f} |")
    open(os.path.join(OUT, "aes_consumption.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
