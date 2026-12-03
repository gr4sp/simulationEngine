"""R15: are simulation-mode outputs (from January 1999) unchanged by the R15 fixes? Base case paired with
ensemble_2026-11-28.

Runs: the base case (start 1998-01-01, spot market from 1999-01-01) for seeds 1-100 with the classes of
repair/r15-mapping 2afa817 (r15_sim/cls, untracked copy of build/classes/java/main) and its simulationSettings
(r15_sim/settings; = ensemble_2026-11-28/settings plus historicGasFuels "gas" and historicConsumptionTable
consumption_aes_vic). Runner: seed_ensemble.run (same as the ensemble). Each seed is compared with
ensemble_2026-11-28/run_s<seed> (classes of 28 Nov, v0.3.4 behaviour), file by file, cell by cell.

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_sim_check.py [PARALLEL=8]
Writes r15_sim/run_s<seed>/csv/VIC (runs; untracked), r15/sim_check.csv (largest difference per file, column and
period) and r15/sim_check.md.
"""
import concurrent.futures as cf
import glob
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
VAL = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, VAL)
import seed_ensemble as se  # noqa: E402

OUT = os.path.join(HERE, "r15_sim")
ENS = os.path.join(VAL, "ensemble_2026-11-28")
SEEDS = range(1, 101)
FILES = {"YearSummary": "Time (Year)", "MonthlySummary": "Time (Month)", "MonthlyPrices": None}


def read(d, kind, seed):
    f = glob.glob(os.path.join(d, f"run_s{seed}", "csv", "VIC", f"VICSimData{kind}_seed_{seed}.csv"))
    return pd.read_csv(f[0]) if f else None


def period(df, kind):
    """'1998' (mapped) or 'from 1999' for each row."""
    if kind == "YearSummary":
        y = df["Time (Year)"].astype(int)
    else:
        col = df.columns[0]
        y = pd.to_datetime(df[col]).dt.year
    return np.where(y <= 1998, "1998", "from 1999")


def main():
    par = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    cls = os.path.join(OUT, "cls")
    with cf.ThreadPoolExecutor(par) as ex:
        for seed, status in ex.map(lambda s: se.run(OUT, s, cls), SEEDS):
            if status != "done before":
                print(seed, status, flush=True)

    rows = []
    for seed in SEEDS:
        for kind in FILES:
            a, b = read(ENS, kind, seed), read(OUT, kind, seed)
            assert a is not None and b is not None, (seed, kind)
            assert list(a.columns) == list(b.columns) and len(a) == len(b), (seed, kind)
            assert (a.iloc[:, 0].astype(str) == b.iloc[:, 0].astype(str)).all(), (seed, kind)
            per = period(a, kind)
            num = [c for c in a.columns[1:] if pd.api.types.is_numeric_dtype(a[c])]
            other = [c for c in a.columns[1:] if c not in num]
            for p in ("1998", "from 1999"):
                m = per == p
                if not m.any():
                    continue
                for c in num:
                    d = (b.loc[m, c] - a.loc[m, c]).abs()
                    rows.append({"seed": seed, "file": kind, "period": p, "column": c, "max_abs_diff": d.max(),
                                 "cells_differing": int((d > 0).sum()), "cells": int(m.sum())})
                for c in other:
                    rows.append({"seed": seed, "file": kind, "period": p, "column": c,
                                 "max_abs_diff": np.nan,
                                 "cells_differing": int((a.loc[m, c].astype(str) != b.loc[m, c].astype(str)).sum()),
                                 "cells": int(m.sum())})
    r = pd.DataFrame(rows)
    s = r.groupby(["file", "period", "column"]).agg(max_abs_diff=("max_abs_diff", "max"),
                                                    cells_differing=("cells_differing", "sum"),
                                                    cells=("cells", "sum"), seeds_differing=(
            "cells_differing", lambda v: int((v > 0).sum()))).reset_index()
    s.to_csv(os.path.join(HERE, "r15", "sim_check.csv"), index=False, float_format="%.6g")

    # 1998 in detail, seed 1 (mapped; the same in every seed): consumption, tariff by month
    a, b = read(ENS, "MonthlySummary", 1), read(OUT, "MonthlySummary", 1)
    ya, yb = read(ENS, "YearSummary", 1), read(OUT, "YearSummary", 1)
    m98 = pd.to_datetime(a["Time (Month)"]).dt.year == 1998
    hh = "Number of Domestic Consumers (households)"
    kwh, tar = "Consumption (KWh) per household", "Avg Tariff (c/KWh) per household"
    late = s[s.period == "from 1999"]
    L = ["# R15: simulation mode with the fixes, paired with ensemble_2026-11-28 (written by `r15_sim_check.py`)", "",
         "Base case, start 1998-01-01, seeds 1-100: classes repair/r15-mapping 2afa817 and its settings (the ensemble's "
         "plus `historicGasFuels: \"gas\"` and `historicConsumptionTable: consumption_aes_vic`) against "
         "`ensemble_2026-11-28/run_s<seed>` (28 Nov classes). Every numeric cell of the year summary, the monthly "
         "summary and the monthly prices compared; 1998 is mapping mode, 1999 on simulation mode.", "",
         "## From January 1999", "",
         f"- Cells compared: {int(late.cells.sum()):,} over {late.column.nunique()} columns x 3 files x 100 seeds. "
         f"Cells that differ: {int(late.cells_differing.sum())}; largest absolute difference "
         f"{late.max_abs_diff.max():g}.", ""]
    if late.cells_differing.sum():
        L += ["| File | Column | Cells differing (count) | Seeds (count) | Largest difference (column's unit) |",
              "|---|---|---|---|---|"]
        for _, x in late[late.cells_differing > 0].iterrows():
            L.append(f"| {x.file} | {x.column} | {x.cells_differing} | {x.seeds_differing} | {x.max_abs_diff:g} |")
        L.append("")
    early = s[(s.period == "1998") & (s.cells_differing > 0)]
    L += ["## 1998 (mapping mode)", "", "Columns that differ in 1998 (all seeds):", "",
          "| File | Column | Cells differing (count) | Seeds (count) | Largest difference (column's unit) |",
          "|---|---|---|---|---|"]
    for _, x in early.iterrows():
        L.append(f"| {x.file} | {x.column} | {x.cells_differing} | {x.seeds_differing} | {x.max_abs_diff:g} |")
    ca = (a.loc[m98, kwh] / 1000 * a.loc[m98, hh]).values
    cb = (b.loc[m98, kwh] / 1000 * b.loc[m98, hh]).values
    L += ["", "1998 by month, seed 1:", "",
          "| Month | Tariff ensemble (real 2019 c/kWh) | Tariff R15 (real 2019 c/kWh) | Residential consumption ensemble "
          "(MWh) | Residential consumption R15 (MWh) | Total production ensemble (GWh) | Total production R15 (GWh) | "
          "Emissions per household ensemble (t CO2-e) | Emissions per household R15 (t CO2-e) |",
          "|---|---|---|---|---|---|---|---|---|"]
    tot_a = (a.loc[m98, "System Production Coal"] + a.loc[m98, "System Production Water"]).values  # GWh (old format)
    tot_b = (b.loc[m98, ["System Production Coal", "System Production Water", "System Production Gas"]].sum(axis=1)
             / 1000).values  # MWh -> GWh (new format)
    ghg = "GHG Emissions (tCO2-e) per household"
    for i, (_, ra) in enumerate(a[m98].iterrows()):
        rb = b[m98].iloc[i]
        L.append(f"| {ra['Time (Month)'][:7]} | {ra[tar]:.4f} | {rb[tar]:.4f} | {ca[i]:,.0f} | {cb[i]:,.0f} | "
                 f"{tot_a[i]:,.1f} | {tot_b[i]:,.1f} | {ra[ghg]:.4f} | {rb[ghg]:.4f} |")
    r98a, r98b = ya[ya["Time (Year)"] == 1998].iloc[0], yb[yb["Time (Year)"] == 1998].iloc[0]
    L += ["", f"Year 1998: total production {tot_a.sum():,.1f} GWh (ensemble, database) vs {tot_b.sum():,.1f} GWh "
          f"(R15, AES rebuild); emissions per household {r98a[ghg]:.4f} vs {r98b[ghg]:.4f} t CO2-e; System GHG "
          f"Emissions {r98a['System GHG Emissions (tCO2-e)']:,.0f} vs {r98b['System GHG Emissions (tCO2-e)']:,.0f} "
          f"t CO2-e; tariff {r98a[tar]:.4f} vs {r98b[tar]:.4f} c/kWh.", ""]
    open(os.path.join(HERE, "r15", "sim_check.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
