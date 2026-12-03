"""R8 point 3, last line (Angela, 28 Nov 2026): do the parameters that PARAMETER_AUDIT_R3.md lists as inactive in the
spot market (priceChangePercentage*, learningCurve, annualInflation) move spot prices again under L1 or L2? One seed.

Each parameter is set as the EMA connector sets it (experiments/connector.py:221-241):
  basePrice+10   priceChangePercentage* = +10 % for every generator type: every basePriceMWh in VIC.yaml and
                 VICfuture.yaml x 1.10 (the connector multiplies each type's base price by 1 + p/100)
  learning0.10   learningCurve 0.05 -> 0.10 (VIC.yaml and VICfuture.yaml)
  inflation0.05  annualInflation 0.033 -> 0.05 (VIC.yaml and VICfuture.yaml)
on the settings of r8_lcoe_2026-12-02/L1 and L2 and of the base case (simulationSettings/). Seed 1, runner
seed_ensemble.run, the v0.3.5 classes. Each run is compared with the same settings unperturbed (L1/L2: their ensemble's
run_s1; base: ensemble_2026-11-28/run_s1, identical from January 1999): annual mean primary spot price, 1999-2019.

Usage: python experiments/validation/r8_params.py WORK_DIR [BASE_ENSEMBLE=experiments/validation/ensemble_2026-11-28]
  WORK_DIR  where the settings copies and runs go (absolute path; not committed)
Writes experiments/validation/r8_lcoe_2026-12-02/r8_params.csv and r8_params.md.
"""
import concurrent.futures as cf
import glob
import os
import re
import shutil
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
sys.path.insert(0, HERE)
import seed_ensemble as se  # noqa: E402

R8 = os.path.join(HERE, "r8_lcoe_2026-12-02")
SEED = 1
PRICE = "Primary Wholesale ($/MWh)"


def edit(text, what):
    out = []
    for line in text.split("\n"):
        m = re.match(r"^(\s*)(basePriceMWh|learningCurve|annualInflation):\s*([-0-9.eE]+)(.*)$", line)
        if m:
            ind, key, val, rest = m.groups()
            if what == "basePrice+10" and key == "basePriceMWh":
                line = f"{ind}{key}: {float(val) * 1.10:.6g}{rest}"
            elif what == "learning0.10" and key == "learningCurve":
                line = f"{ind}{key}: 0.10{rest}"
            elif what == "inflation0.05" and key == "annualInflation":
                line = f"{ind}{key}: 0.05{rest}"
        out.append(line)
    return "\n".join(out)


def make(work, variant, what):
    src = os.path.join(REPO, "simulationSettings") if variant == "base" else os.path.join(R8, variant, "settings")
    d = os.path.join(work, f"{variant}_{what}")
    st = os.path.join(d, "settings")
    if not os.path.exists(st):
        shutil.copytree(src, st)
        for f in ("VIC.yaml", "VICfuture.yaml"):
            p = os.path.join(st, f)
            t = open(p, encoding="utf-8", newline="").read()
            t2 = edit(t, what)
            assert t2 != t, (variant, what, f)
            open(p, "w", encoding="utf-8", newline="").write(t2)
    return d


def annual(d):
    f = glob.glob(os.path.join(d, f"run_s{SEED}", "csv", "VIC", f"VICSimDataMonthlySummary_seed_{SEED}.csv"))[0]
    m = pd.read_csv(f)
    m["year"] = m["Time (Month)"].str[:4].astype(int)
    return m[(m.year >= 1999) & (m.year <= 2019)].groupby("year")[PRICE].mean()


def main():
    work = os.path.abspath(sys.argv[1])
    ens = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, "ensemble_2026-11-28")
    cls = os.path.join(work, "cls")
    if not os.path.exists(cls):
        shutil.copytree(os.path.join(REPO, "build", "classes", "java", "main"), cls)
    jobs = [(v, w) for v in ("base", "L1", "L2") for w in ("basePrice+10", "learning0.10", "inflation0.05")]
    dirs = {j: make(work, *j) for j in jobs}
    with cf.ThreadPoolExecutor(len(jobs)) as ex:
        for j, (_, msg) in zip(jobs, ex.map(lambda j: se.run(dirs[j], SEED, cls), jobs)):
            print(j, msg, flush=True)
    ref = {"base": ens, "L1": os.path.join(R8, "L1"), "L2": os.path.join(R8, "L2")}
    rows = []
    for v, w in jobs:
        a, b = annual(ref[v]), annual(dirs[(v, w)])
        d = b - a
        rows.append({"variant": v, "parameter change": w, "mean price unperturbed 1999-2019 ($/MWh)": a.mean(),
                     "mean price perturbed 1999-2019 ($/MWh)": b.mean(), "mean change ($/MWh)": d.mean(),
                     "largest annual change ($/MWh)": d.abs().max(),
                     "years changed (count of 21)": int((d.abs() > 1e-9).sum())})
    r = pd.DataFrame(rows)
    r.to_csv(os.path.join(R8, "r8_params.csv"), index=False, float_format="%.6g")
    L = ["# R8: do the parameters listed as inactive move spot prices under L1 or L2? (written by `r8_params.py`)", "",
         f"Seed {SEED}, 1999-2019, annual mean of the monthly primary spot price (nominal $/MWh), each run against the "
         "same settings unperturbed. `basePrice+10` = `priceChangePercentage*` +10 % for every generator type (every "
         "`basePriceMWh` x 1.10, as `experiments/connector.py` applies it); `learning0.10` = `learningCurve` 0.05 -> 0.10; "
         "`inflation0.05` = `annualInflation` 0.033 -> 0.05. Settings edited in `VIC.yaml` and `VICfuture.yaml`.", "",
         "| Variant | Parameter change | Mean price unperturbed 1999-2019 ($/MWh) | Mean price perturbed 1999-2019 ($/MWh) "
         "| Mean change ($/MWh) | Largest annual change ($/MWh) | Years changed (count of 21) |",
         "|---|---|---|---|---|---|---|"]
    for _, x in r.iterrows():
        L.append(f"| {x.iloc[0]} | {x.iloc[1]} | {x.iloc[2]:.2f} | {x.iloc[3]:.2f} | {x.iloc[4]:+.2f} | {x.iloc[5]:.2f} | "
                 f"{x.iloc[6]} |")
    open(os.path.join(R8, "r8_params.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
