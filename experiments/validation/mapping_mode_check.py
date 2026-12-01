"""R13 point 6 (1 Dec 2026): do R10 fixes 1 and 2 change the mapping-mode outputs?

Runs the base case from 1 January 1920 (mapping mode to December 1998, spot market from January 1999) to 1 January
2000, once with the classes and settings of v0.3.3 (ensemble_2026-11-24/cls, /settings: minCapMarketGen 30, no
windOutsideRecord) and once with those of v0.3.4 (ensemble_2026-11-28/cls, /settings: fixes 1 and 2). Only startDate
and endDate are edited in the copied VIC.yaml. Same seed. Compares every numeric column of the monthly and yearly
summaries for 1920-1998, and lists the columns whose header differs (the yearly per-generator headers carry
" - Primary" or " - OffSpot").

Usage: python experiments/validation/mapping_mode_check.py OUT_DIR [SEED=1]
Writes OUT_DIR/mapping_mode_check.md; the two runs stay in OUT_DIR/v0.3.3 and OUT_DIR/v0.3.4 (csv only).
"""
import glob
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
VERSIONS = {"v0.3.3": os.path.join(HERE, "ensemble_2026-11-24"), "v0.3.4": os.path.join(HERE, "ensemble_2026-11-28")}
START, END = "1920-01-01", "2000-01-01"


def run(out, tag, ens, seed):
    d = os.path.join(out, tag)
    if glob.glob(os.path.join(d, "csv", "VIC", "VICSimDataYearSummary_seed_*.csv")):
        return d
    shutil.rmtree(d, ignore_errors=True)
    for sub in ("csv", "plots", "logs"):
        os.makedirs(os.path.join(d, sub))
    st = os.path.join(d, "simulationSettings")
    shutil.copytree(os.path.join(ens, "settings"), st)
    y = open(os.path.join(st, "VIC.yaml"), encoding="utf8").read()
    y, n1 = re.subn(r"(?m)^(\s*startDate:)\s*\S+", rf"\g<1> {START}", y, count=1)
    y, n2 = re.subn(r"(?m)^(\s*endDate:)\s*\S+", rf"\g<1> {END}", y, count=1)
    assert n1 == n2 == 1
    open(os.path.join(st, "VIC.yaml"), "w", encoding="utf8").write(y)
    cp = f"{os.path.join(ens, 'cls')};{REPO}/build/resources/main;{REPO}/build/runtime-libs/*"
    with open(os.path.join(d, "stdout.txt"), "w") as log:
        subprocess.run(["java", "-Xmx3g", "-cp", cp, "core.Gr4spSim", "-seed", str(seed)], cwd=d, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    for keep in ("plots", "logs"):
        shutil.rmtree(os.path.join(d, keep), ignore_errors=True)
    return d


def read(d, kind, index):
    f = glob.glob(os.path.join(d, "csv", "VIC", f"VICSimData{kind}_seed_*.csv"))[0]
    t = pd.read_csv(f, index_col=index)
    t.index = pd.to_datetime(t.index.astype(str))
    return t[t.index < "1999-01-01"]


def compare(a, b, label):
    lines = [f"### {label}", ""]
    ha, hb = list(a.columns), list(b.columns)
    renamed = [(x, y) for x, y in zip(ha, hb) if x != y]
    lines.append(f"- rows 1920-1998: {len(a)} and {len(b)}; columns: {len(ha)} and {len(hb)}")
    lines.append(f"- headers that differ: {len(renamed)}" + ("" if not renamed else ": " + "; ".join(
        f"`{x}` -> `{y}`" for x, y in renamed)))
    if len(ha) != len(hb) or len(a) != len(b):
        lines.append("- shapes differ: values compared on the common headers only")
    bb = b.copy()
    bb.columns = ha if len(ha) == len(hb) else hb
    common = [c for c in ha if c in bb.columns]
    na, nb = a[common].apply(pd.to_numeric, errors="coerce"), bb[common].apply(pd.to_numeric, errors="coerce")
    diff = (na - nb).abs()
    changed = diff.columns[(diff.fillna(0) > 0).any() | (na.isna() != nb.isna()).any()]
    lines.append(f"- numeric columns whose values differ in any month or year: {len(changed)}"
                 + ("" if not len(changed) else ": " + ", ".join(
                     f"`{c}` (largest {diff[c].max():.6g}, first {diff[c][diff[c] > 0].index.min():%Y-%m})"
                     for c in changed)))
    return lines + [""]


def main():
    out = os.path.abspath(sys.argv[1])
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    os.makedirs(out, exist_ok=True)
    dirs = {tag: run(out, tag, ens, seed) for tag, ens in VERSIONS.items()}
    lines = ["# Mapping mode on v0.3.3 and v0.3.4 (R13 point 6)", "",
             f"Written by `python experiments/validation/mapping_mode_check.py {os.path.relpath(out, REPO).replace(os.sep, '/')} {seed}`. "
             f"One seed ({seed}), startDate {START}, endDate {END}; mapping mode covers 1920-1998 (startDateSpotMarket "
             "1999-01-01). v0.3.3 = ensemble_2026-11-24 classes and settings; v0.3.4 = ensemble_2026-11-28 (R10 fixes 1 "
             "and 2). Months and years before 1999 only.", ""]
    for kind, idx, label in (("MonthlySummary", "Time (Month)", "Monthly summary"),
                             ("YearSummary", "Time (Year)", "Yearly summary")):
        lines += compare(read(dirs["v0.3.3"], kind, idx), read(dirs["v0.3.4"], kind, idx), label)
    text = "\n".join(lines)
    open(os.path.join(out, "mapping_mode_check.md"), "w", encoding="utf8").write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
