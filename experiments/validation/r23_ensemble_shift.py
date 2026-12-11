"""R23 (9 Dec 2026): what the v0.3.6 rerun of the 100-seed ensemble will change.

Checked first (seeds 2 and 42 rerun on this branch's settings and DB, compared with ensemble_2026-11-28): from January
1999 only the two GHG columns differ, and by the same amount in every seed (|difference between seeds| < 1e-7 t): the
landfill factor 0.062 instead of 0.023 on off-market landfill units that run at their capacity factor.
So the rerun's outputs are ensemble_2026-11-28 plus that fixed shift. This script builds that shifted ensemble from the
local run folders of ensemble_2026-11-28 (shift taken from r23_tariffs_landfill_2026-12-09 base_before -> base_all,
seed 1; that folder is local only), runs seed_ensemble.py on it (no model run: every seed is "done before") and lists the summary cells that change
at two decimals.

Usage: python experiments/validation/r23_ensemble_shift.py OUT_DIR [ENSEMBLE_DIR]
  ENSEMBLE_DIR: the folder holding ensemble_2026-11-28's run_s*/ (untracked; default this folder's ensemble_2026-11-28)
"""
import os
import shutil
import subprocess
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
E = os.path.join(HERE, "ensemble_2026-11-28")
D = os.path.join(HERE, "r23_tariffs_landfill_2026-12-09")
COLS = ["GHG Emissions (tCO2-e) per household", "System GHG Emissions (tCO2-e)"]


def main():
    out = sys.argv[1]
    e = sys.argv[2] if len(sys.argv) > 2 else E
    for sub in ("settings", "cls"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    delta = {}
    for kind, t in (("YearSummary", "Time (Year)"), ("MonthlySummary", "Time (Month)")):
        a = pd.read_csv(os.path.join(D, "base_before", f"VICSimData{kind}_seed_1.csv"))
        b = pd.read_csv(os.path.join(D, "base_all", f"VICSimData{kind}_seed_1.csv"))
        d = b[COLS] - a[COLS]
        d[~(a[t].astype(str) >= "1999")] = 0
        delta[kind] = d.values
    for s in range(1, 101):
        src, dst = os.path.join(e, f"run_s{s}", "csv", "VIC"), os.path.join(out, f"run_s{s}", "csv", "VIC")
        os.makedirs(dst, exist_ok=True)
        shutil.copy(os.path.join(src, f"VICSimDataMonthlyPrices_seed_{s}.csv"), dst)
        for kind in ("YearSummary", "MonthlySummary"):
            x = pd.read_csv(os.path.join(src, f"VICSimData{kind}_seed_{s}.csv"))
            x[COLS] = x[COLS] + delta[kind]
            x.to_csv(os.path.join(dst, f"VICSimData{kind}_seed_{s}.csv"), index=False)
    subprocess.run([sys.executable, os.path.join(HERE, "seed_ensemble.py"), out, "100"], check=True,
                   stdout=subprocess.DEVNULL)
    a = pd.read_csv(os.path.join(E, "seed_summary.csv"))
    b = pd.read_csv(os.path.join(out, "seed_summary.csv"))
    m = a.merge(b, on=["indicator", "metric"], suffixes=("_old", "_new"))
    lines = ["| Indicator | Metric | Cell | ensemble_2026-11-28 | v0.3.6 (shifted) |", "|---|---|---|---|---|"]
    for _, r in m.iterrows():
        for k in ("seed42", "median", "p05", "p95"):
            o, n = round(r[k + "_old"], 2), round(r[k + "_new"], 2)
            if o != n:
                lines.append(f"| {r.indicator} | {r.metric} | {k} | {o:.2f} | {n:.2f} |")
    txt = (f"{len(lines) - 2} of {len(m) * 4} summary cells change at two decimals (all GHGE rows; units Mt, NRMSE %, "
           f"NSE -):\n\n" + "\n".join(lines) + "\n")
    open(os.path.join(out, "shift_changes.md"), "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
