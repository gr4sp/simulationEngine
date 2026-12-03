"""R18 point 1 (Angela, 2 Dec 2026): do the R16 price-event runs (v0.3.4, price_events_2026-12-01) hold for v0.3.5?

v0.3.5 changed mapping mode only (R15: Generation, Spm, LoadData, SaveData; settings historicGasFuels and
historicConsumptionTable), and the base case's simulation-mode outputs are unchanged from January 1999 in 100 seeds
(mapping_mode_2026-12-01/r15/sim_check.md). This checks the same for the event runs directly: each event's settings are
rebuilt from the v0.3.5 simulationSettings/ with price_events_settings.py, run on the v0.3.5 classes for the given seeds
(runner: seed_ensemble.run, as the ensembles), and compared cell by cell with the v0.3.4 run of the same event and seed.

Usage (from the repository root; build first: ./gradlew compileJava copyRuntimeLibs):
  python experiments/validation/price_events_v035_check.py V034_EVENTS_DIR WORK_DIR [SEEDS=1,42] [PARALLEL=4]
  V034_EVENTS_DIR  the v0.3.4 event runs (<event>/run_s<seed>/csv/VIC); their run folders are not committed
  WORK_DIR         where the v0.3.5 settings and runs go (absolute path; not committed)
Writes experiments/validation/price_events_2026-12-01/v035_check.md.
"""
import concurrent.futures as cf
import glob
import os
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
sys.path.insert(0, HERE)
import seed_ensemble as se  # noqa: E402

EVENTS = ["nocarbon", "hazelwood", "gas2015", "hazelwood_gas2015"]
FILES = ["YearSummary", "MonthlySummary", "MonthlyPrices"]


def read(d, kind, seed):
    f = glob.glob(os.path.join(d, f"run_s{seed}", "csv", "VIC", f"VICSimData{kind}_seed_{seed}.csv"))
    return pd.read_csv(f[0]) if f else None


def years(df, kind):
    return df["Time (Year)"].astype(int) if kind == "YearSummary" else pd.to_datetime(df[df.columns[0]]).dt.year


def main():
    v034, work = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    seeds = [int(s) for s in (sys.argv[3] if len(sys.argv) > 3 else "1,42").split(",")]
    par = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    if not os.path.exists(os.path.join(work, EVENTS[0], "settings")):
        subprocess.run([sys.executable, os.path.join(HERE, "price_events_settings.py"),
                        os.path.join(REPO, "simulationSettings"), work], check=True)
    cls = os.path.join(work, "cls")
    if not os.path.exists(cls):
        import shutil
        shutil.copytree(os.path.join(REPO, "build", "classes", "java", "main"), cls)
    jobs = [(e, s) for e in EVENTS for s in seeds]
    with cf.ThreadPoolExecutor(par) as ex:
        for (e, s), (_, msg) in zip(jobs, ex.map(lambda j: se.run(os.path.join(work, j[0]), j[1], cls), jobs)):
            print(e, s, msg, flush=True)

    rows = []
    for e, s in jobs:
        for kind in FILES:
            a, b = read(os.path.join(v034, e), kind, s), read(os.path.join(work, e), kind, s)
            assert a is not None and b is not None, (e, s, kind)
            assert list(a.columns) == list(b.columns) and len(a) == len(b), (e, s, kind)
            m = (years(a, kind) >= 1999).values
            num = [c for c in a.columns[1:] if pd.api.types.is_numeric_dtype(a[c])]
            other = [c for c in a.columns[1:] if c not in num]
            d = (b.loc[m, num] - a.loc[m, num]).abs()
            ne = sum(int((a.loc[m, c].astype(str) != b.loc[m, c].astype(str)).sum()) for c in other)
            rows.append({"event": e, "seed": s, "file": kind, "cells": int(m.sum()) * (len(num) + len(other)),
                         "cells_differing": int((d > 0).to_numpy().sum()) + ne,
                         "max_abs_diff": float(np.nanmax(d.to_numpy())) if len(num) else 0.0})
    r = pd.DataFrame(rows)
    L = ["# R16 price-event runs on v0.3.5 against v0.3.4 (written by `price_events_v035_check.py`)", "",
         f"Each event's settings rebuilt from the v0.3.5 `simulationSettings/` by `price_events_settings.py`, run on the "
         f"v0.3.5 classes, seeds {', '.join(map(str, seeds))}, and compared with the v0.3.4 run of the same event and "
         "seed in this folder's runs. Every cell of the year summary, the monthly summary and the monthly prices from "
         "January 1999 (simulation mode); 1998 is mapping mode, which v0.3.5 changed on purpose (R15).", "",
         "| Event | Seed | File | Cells compared from 1999 (count) | Cells differing (count) | Largest absolute "
         "difference (column's unit) |", "|---|---|---|---|---|---|"]
    for _, x in r.iterrows():
        L.append(f"| {x.event} | {x.seed} | {x.file} | {x.cells:,} | {x.cells_differing} | {x.max_abs_diff:g} |")
    L += ["", f"Total: {int(r.cells.sum()):,} cells, {int(r.cells_differing.sum())} differing.", ""]
    out = os.path.join(HERE, "price_events_2026-12-01", "v035_check.md")
    open(out, "w", encoding="utf8").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
