"""R19 point 1 (Angela, 2 Dec 2026): the run behind the ERSS validation table (gr4spSuite.tex, tab:validation).

Checks, from committed files only:
  1. The ERSS table is reproduced by validation_statistics.py of tag v0.1-article (taken with `git show`) on the pinned
     run experiments/simulationData/VICSimData{Year,Monthly}Summary_bau19982051.csv.
  2. Whether the pinned run can be rebuilt: a rerun of tag v0.1-article (its code and simulationSettings, seed 1,
     DB-2021-8-21 on the PG18 service), outputs in r19_comparison_2026-12-03/v01_rerun_s1/, compared cell by cell with
     the pinned run and with the other BAU outputs in simulationData (VICSimDataYearSummary_BAU.csv,
     VICSimDataYear_seed_1621753227017-BAU-1902-2051.csv).

Rerun (once, from a worktree of the tag): ./gradlew compileJava copyRuntimeLibs, then
  java -Xmx3g -cp "build/classes/java/main;build/resources/main;build/runtime-libs/*" core.Gr4spSim -seed 1

Usage: python experiments/validation/r19_original_run.py   (from the repository root; needs git and the tag)
Writes experiments/validation/r19_comparison_2026-12-03/original_run.md.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
DATA = os.path.join(REPO, "experiments", "simulationData")
OUT = os.path.join(HERE, "r19_comparison_2026-12-03")
TAG = "v0.1-article"
ERSS = {  # gr4spSuite.tex l.414-421: n, MAE, RMSE, MBE, NRMSE (%), NSE
    "Wholesale price (monthly)": (183, 24.89, 35.22, -7.43, 63.0, 0.15),
    "Wholesale price (annual)": (16, 14.08, 18.33, -6.83, 32.7, 0.50),
    "RE share (annual)": (16, 2.77, 3.19, 2.35, 29.6, 0.74),
    "Tariffs vs Oakley Greenwood": (13, 12.14, 14.39, -12.14, 44.7, -5.80),
    "Tariffs vs St Vincent de Paul": (10, 5.92, 7.51, 2.14, 35.3, -21.90),
    "GHGE (annual)": (14, 1.92, 2.78, -0.17, 4.5, 0.71),
    "GHGE (annual, full)": (21, 2.53, 3.44, -1.36, 5.6, 0.37),
}


def old_module():
    """validation_statistics.py of the tag, with DATA pointed at this checkout's simulationData (same files)."""
    src = subprocess.run(["git", "show", f"{TAG}:experiments/validation/validation_statistics.py"], cwd=REPO,
                         capture_output=True, text=True, check=True).stdout
    d = tempfile.mkdtemp()
    p = os.path.join(d, "validation_statistics_v01.py")
    open(p, "w", encoding="utf-8").write(src)
    spec = importlib.util.spec_from_file_location("validation_statistics_v01", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.DATA = DATA
    return m


def compare(a, b):
    cols = [c for c in a.columns if c in b.columns]
    idx = a.index.intersection(b.index)
    A = a.loc[idx, cols].apply(pd.to_numeric, errors="coerce")
    B = b.loc[idx, cols].apply(pd.to_numeric, errors="coerce")
    d = (A - B).abs()
    both_nan = A.isna() & B.isna()
    diff = (d > 1e-9) | (A.isna() ^ B.isna())
    diff &= ~both_nan
    return len(idx), len(cols), int(diff.to_numpy().sum()), d


def main():
    vs = old_module()
    year, month, ghge, opennem, tariffs = vs.load_inputs()
    ind = vs.series(year, month, ghge, opennem, tariffs)
    L = ["# R19 point 1: the run behind the ERSS validation table (written by `r19_original_run.py`)", "",
         f"## 1. The ERSS table from the pinned run, with `validation_statistics.py` of tag `{TAG}`", "",
         "| Indicator | Period | n (count) | MAE (unit) | RMSE (unit) | MBE (unit) | NRMSE (%) | NSE (-) | Same as ERSS "
         "table (rounded as printed) |", "|---|---|---|---|---|---|---|---|---|"]
    all_same = True
    for k, (s, o, per, unit) in ind.items():
        st = vs.statistics(s, o)
        e = ERSS[k]
        got = (st["n"], round(st["MAE"], 2), round(st["RMSE"], 2), round(st["Bias"], 2), round(st["NRMSE"], 1),
               round(st["NSE"], 2))
        same = got[0] == e[0] and all(abs(g - x) < 1e-9 for g, x in zip(got[1:], e[1:]))
        all_same &= same
        L.append(f"| {k} ({unit}) | {per} | {got[0]} | {got[1]:.2f} | {got[2]:.2f} | {got[3]:+.2f} | {got[4]:.1f} | "
                 f"{got[5]:.2f} | {'yes' if same else 'NO'} |")
    L += ["", f"Every statistic as printed in the ERSS table: {'yes' if all_same else 'NO'}.", "",
          "## 2. Can the pinned run be rebuilt?", "",
          f"Rerun of tag `{TAG}` with its own `simulationSettings/` (seed 1, 1998-2051, DB-2021-8-21), outputs in "
          "`r19_comparison_2026-12-03/v01_rerun_s1/`. Cells compared on the common columns and years (numeric; "
          "difference > 1e-9 or present on one side only).", "",
          "| Pair | Years (count) | Columns (count) | Cells differing (count) | Largest difference, annual primary price "
          "($/MWh) | Largest difference, tariff (c/kWh) | Largest difference, renewable share (fraction) |",
          "|---|---|---|---|---|---|---|"]
    pinned_y = pd.read_csv(os.path.join(DATA, "VICSimDataYearSummary_bau19982051.csv"), index_col="Time (Year)")
    rerun_y = pd.read_csv(os.path.join(OUT, "v01_rerun_s1", "VICSimDataYearSummary_seed_1.csv"), index_col="Time (Year)")
    bau_y = pd.read_csv(os.path.join(DATA, "VICSimDataYearSummary_BAU.csv"), index_col="Time (Year)")
    may_y = pd.read_csv(os.path.join(DATA, "VICSimDataYear_seed_1621753227017-BAU-1902-2051.csv"),
                        index_col="Time (Year)")
    pairs = [("pinned vs v0.1-article rerun", pinned_y, rerun_y), ("pinned vs BAU.csv", pinned_y, bau_y),
             ("pinned vs seed_1621753227017 (1902-2051)", pinned_y, may_y),
             ("v0.1-article rerun vs seed_1621753227017", rerun_y, may_y)]
    for name, a, b in pairs:
        n, c, nd, d = compare(a, b)
        L.append(f"| {name} | {n} | {c} | {nd:,} | {d['Primary Wholesale ($/MWh)'].max():.2f} | "
                 f"{d['Avg Tariff (c/KWh) per household'].max():.2f} | "
                 f"{d['Percentage Renewable Production'].max():.4f} |")
    # the same, 1998-2019 (the validation window) and 2020-2050 (forecast)
    L += ["", "Largest difference by period, pinned vs v0.1-article rerun:", "",
          "| Column (unit) | 1998-2019 | 2020-2050 |", "|---|---|---|"]
    for c, u in (("Primary Wholesale ($/MWh)", "$/MWh"), ("Avg Tariff (c/KWh) per household", "c/kWh"),
                 ("Percentage Renewable Production", "fraction"), ("GHG Emissions (tCO2-e) per household", "t CO2-e"),
                 ("Number of Domestic Consumers (households)", "count")):
        d = (pinned_y[c] - rerun_y[c]).abs()
        L.append(f"| {c.split(' (')[0]} ({u}) | {d.loc[1998:2019].max():.4g} | {d.loc[2020:].max():.4g} |")
    # ERSS statistics of the rerun
    pm = pd.read_csv(os.path.join(OUT, "v01_rerun_s1", "VICSimDataMonthlySummary_seed_1.csv"), index_col="Time (Month)")
    pm.index = pd.to_datetime(pm.index)
    ind2 = vs.series(rerun_y, pm, ghge, opennem, tariffs)
    L += ["", "ERSS statistics of the v0.1-article rerun (same code as section 1):", "",
          "| Indicator | MAE (unit) | RMSE (unit) | MBE (unit) | NRMSE (%) | NSE (-) | ERSS table NSE (-) |",
          "|---|---|---|---|---|---|---|"]
    for k, (s, o, per, unit) in ind2.items():
        st = vs.statistics(s, o)
        L.append(f"| {k} ({unit}) | {st['MAE']:.2f} | {st['RMSE']:.2f} | {st['Bias']:+.2f} | {st['NRMSE']:.1f} | "
                 f"{st['NSE']:.2f} | {ERSS[k][5]:.2f} |")
    L += ["", "## What is missing", "",
          "- The pinned files were committed on 13 Aug 2026 (`5e76b63`) as a stand-in: the notebook behind the published "
          "figures read `VICSimData{Year,Monthly}Summary_160221-BAU-1998-2051.csv`, which was never committed and is not "
          "on this machine. The commit message says the stand-in reproduces the published statistics to within 0.03.",
          "- No record gives the pinned run's model commit, settings or seed, and the tagged code with its own settings "
          "does not rebuild it exactly. Over 1998-2019 the rerun is close (tables above); the large differences are in "
          "2020-2050 (the forecast; cause not identified: settings, code or database). R19 asks to stop if the run "
          "cannot be rebuilt exactly: the outputs are known and reproduce the table, their exact provenance is not."]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "original_run.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
