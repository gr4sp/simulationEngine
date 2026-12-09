"""R23 (Angela, 9 Dec 2026): effect of the SECV tariffs 1991-1998 (scripts/data/tariffshistoric_secv_1991_1998.sql,
replacing the "Baseline Tariff dummy" rows 1876-1883) and of the landfill emission factor 0.062 (VIC.yaml keys
"Landfill Gas" and "Landfill Methane / Landfill Gas", before: Default 0.023).

Runs (seed 1, classes of v0.3.5 = this branch's src, DB-2021-8-21 + consumption_aes_vic on the PG18 service), in
experiments/validation/r23_tariffs_landfill_2026-12-09/ (local only: run outputs and tables are not committed):
  map_before  mapping mode 1920-2000, VIC.yaml of 36ef3a7, dummy tariff rows
  map_lf      mapping mode, landfill keys, dummy tariff rows
  map_all     mapping mode, landfill keys, SECV tariff rows
  base_before release settings (1998-2051), VIC.yaml of 36ef3a7, dummy tariff rows
  base_all    release settings, landfill keys, SECV tariff rows
Each folder's VIC.yaml.diff is its settings against the branch's simulationSettings/VIC.yaml (none: identical).
Dummy rows as they were: tariffshistoric_1876_1883_before.jsonl.

Usage: python experiments/validation/r23_tariffs_landfill.py   -> writes r23_tariffs_landfill_2026-12-09/README.md
"""
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "r23_tariffs_landfill_2026-12-09")
COLS = {"Avg Tariff (c/KWh) per household": "tariff_ckwh", "Primary Wholesale ($/MWh)": "wholesale_mwh",
        "System GHG Emissions (tCO2-e)": "ghg_t"}


def year(run):
    df = pd.read_csv(os.path.join(D, run, "VICSimDataYearSummary_seed_1.csv"))
    return df.set_index("Time (Year)")  # integer years


def month(run):
    return pd.read_csv(os.path.join(D, run, "VICSimDataMonthlySummary_seed_1.csv"))


def cells_differ(a, b):
    a, b = a.align(b, join="inner", axis=None)
    num = a.select_dtypes("number").columns
    d = (a[num] - b[num]).abs() > 1e-9 * (1 + b[num].abs())
    rows = d.any(axis=1)
    return int(d.values.sum()), int(d.size), rows


def table(a, b, years, label_a, label_b):
    out = ["| Year | " + " | ".join(f"{n} {label_a} | {n} {label_b}" for n in
                                     ["Tariff (c/kWh, real 2019)", "Wholesale ($/MWh)", "GHG (Mt CO2-e)"]) + " |",
           "|" + "---|" * 7]
    for y in years:
        ra, rb = a.loc[y], b.loc[y]
        out.append(f"| {y} | {ra[list(COLS)[0]]:.2f} | {rb[list(COLS)[0]]:.2f} | {ra[list(COLS)[1]]:.2f} | "
                   f"{rb[list(COLS)[1]]:.2f} | {ra[list(COLS)[2]] / 1e6:.3f} | {rb[list(COLS)[2]] / 1e6:.3f} |")
    return out


def main():
    lines = ["# R23: SECV tariffs 1991-1998 and landfill emission factor (9 Dec 2026)", "",
             "Written by `experiments/validation/r23_tariffs_landfill.py` from the runs in this folder (seed 1).", ""]
    mb, ml, ma = year("map_before"), year("map_lf"), year("map_all")
    bb, ba = year("base_before"), year("base_all")

    for name, a, b in [("Mapping mode, landfill keys only (map_before -> map_lf)", mb, ml),
                       ("Mapping mode, tariffs only (map_lf -> map_all)", ml, ma),
                       ("Release settings, both changes (base_before -> base_all)", bb, ba)]:
        n, tot, rows = cells_differ(a, b)
        yrs = list(rows[rows].index)
        lines += [f"## {name}", "",
                  f"Year summary: {n} of {tot} numeric cells differ; years with a difference: "
                  f"{(str(yrs[0]) + '-' + str(yrs[-1]) + ' (' + str(len(yrs)) + ' years)') if yrs else 'none'}.", ""]
        cm = [c for c in COLS if c in a.columns]
        if yrs:
            sel = [y for y in yrs if y <= 2000] or yrs[:10]
            if name.startswith("Release"):
                sel = sorted(set([y for y in yrs if y <= 2000] + [2005, 2010, 2019, 2030, 2040]) & set(a.index))
            lines += table(a, b, sel, "before", "after") + [""]
        ma_, mb_ = month(name.split("(")[1].split(" ->")[0]), month(name.split("-> ")[1].rstrip(")"))
        n, tot, rows = cells_differ(ma_, mb_)
        lines += [f"Month summary: {n} of {tot} numeric cells differ.", ""]

    rows = [(1990, "SECV GD&GR + Y&J (thesis row, kept)", None, None, None, None, 13.63958333, 2.00),
            (1991, "SECV 1990-91 App. 15", 11.72, 12.30, 3.21, 14.22, 9.07666667, 1.94),
            (1992, "SECV 1991-92 App. 14", 12.01, 12.61, 3.29, 14.58, 9.30333333, 1.92),
            (1993, "SECV 1992-93 App. 14", 11.87, 12.50, 3.74, 33.93, 9.37, 1.89)] +            [(y, "1993 schedule held", 11.87, 12.50, 3.74, 33.93, 9.37, c)
            for y, c in [(1994, 1.85), (1995, 1.77), (1996, 1.73), (1997, 1.72), (1998, 1.71)]]
    f = lambda v: "" if v is None else f"{v:.2f}"
    lines += ["## Tariff rows entered (tariffshistoric, scripts/data/tariffshistoric_secv_1991_1998.sql)", "",
              "| Year | Source | GD/GR first 1020 kWh/qtr (c/kWh) | GD/GR balance (c/kWh) | Y6/J6 (c/kWh) | "
              "Supply charge ($/quarter, not averaged) | average_dckwh (c/kWh, nominal) | cpi_conversion (-) | "
              "Real 2019 (c/kWh) |", "|" + "---|" * 9]
    for y, src, a, b, c, q, avg, cpi in rows:
        lines.append(f"| {y} | {src} | {f(a)} | {f(b)} | {f(c)} | {f(q)} | {avg:.2f} | {cpi:.2f} | {avg * cpi:.2f} |")
    lines += ["", "1990's average_dckwh also averages its $21.30/quarter minimum charge and a first block of 24.35 "
              "c/kWh (R15, kept as mapped), so part of the 1990-1991 step is the change of columns, not of prices.", ""]
    open(os.path.join(D, "README.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
