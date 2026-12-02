"""R15 fixes (2 Dec 2026): mapping mode 1920-1998 with the repair/r15-mapping classes, two gas cases, against v0.3.4.

Fixes (branch repair/r15-mapping, commit bc910ed):
  1. tariffs dated before 14 Feb 1966 x 5/6 (pence to cents; LoadData.selectTariffs);
  2. each fuel's recorded generation counted once: shared among that fuel's units of the whole system by nameplate
     capacity, each SPM keeping its own units' share (Generation.CDEFuelType, Spm.computeIndicators);
  3. recorded gas (gas_ocgt_gwh + gas_steam_gwh) matched to units by a fuel-name pattern (VIC.yaml historicGasFuels).

Cases (only historicGasFuels differs):
  gas_any      "gas"               every fuel name containing gas: Gas, Gas Pipeline, Landfill Methane / Landfill Gas
  gas_natural  "^Gas( Pipeline)?$" natural and town gas only

The classes are r15_fixes/cls (build/classes/java/main of bc910ed) and the settings r15_fixes/settings (simulationSettings
of bc910ed); only startDate, endDate and historicGasFuels are edited in the copied VIC.yaml. Seed 1, 1920-01-01 to
2000-01-01, as the v0.3.4 run in v0.3.4/ (mapping_mode_check.py).

Hand check, fixed rule (same terms as r15_emissions.py, units from r15/inputs):
  e_s = sum_f [ sum_{i in f, s} C_i EF_i / sum_{i in f, system} C_i ] x G_f / T
  k_1 = e_9 / [(1-l_9)(1-l_7)(1-l_5)(1-l_6)(1-l_1)] + e_5 / [(1-l_5)(1-l_6)(1-l_1)] + e_6 / [(1-l_6)(1-l_1)]

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_fixes.py
Writes r15_fixes/<case>/csv (runs), r15/fixes_by_year.csv, r15/fixes_check.csv (monthly), r15/fixes.md.
"""
import glob
import os
import re
import shutil
import subprocess
import sys

import warnings

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
FIX = os.path.join(HERE, "r15_fixes")
OUT = os.path.join(HERE, "r15")
INP = os.path.join(OUT, "inputs")
sys.path.insert(0, HERE)
import r15_emissions as em  # noqa: E402  (units(), losses(): same inputs and settings rules)

CASES = {"gas_any": "gas", "gas_natural": "^Gas( Pipeline)?$"}
START, END = "1920-01-01", "2000-01-01"
FIRST, LAST = 1920, 1998
warnings.filterwarnings("ignore", "This pattern is interpreted as a regular expression")
FUELS = {k: v for k, v in em.FUELS.items() if not k.startswith("gas")}
GAS_COLS = ("gas_steam_gwh", "gas_ocgt_gwh")


def run(case, pattern, seed=1, cls="cls", settings="settings"):
    d = os.path.join(FIX, case)
    if glob.glob(os.path.join(d, "csv", "VIC", "VICSimDataYearSummary_seed_*.csv")):
        return d
    shutil.rmtree(d, ignore_errors=True)
    for sub in ("csv", "plots", "logs"):
        os.makedirs(os.path.join(d, sub))
    st = os.path.join(d, "simulationSettings")
    shutil.copytree(os.path.join(FIX, settings), st)
    y = open(os.path.join(st, "VIC.yaml"), encoding="utf8").read()
    y, n1 = re.subn(r"(?m)^(\s*startDate:)\s*\S+", rf"\g<1> {START}", y, count=1)
    y, n2 = re.subn(r"(?m)^(\s*endDate:)\s*\S+", rf"\g<1> {END}", y, count=1)
    y, n3 = re.subn(r'(?m)^historicGasFuels:.*$', f'historicGasFuels: "{pattern}"', y, count=1)
    assert n1 == n2 == n3 == 1
    open(os.path.join(st, "VIC.yaml"), "w", encoding="utf8").write(y)
    cp = f"{os.path.join(FIX, cls)};{REPO}/build/resources/main;{REPO}/build/runtime-libs/*"
    with open(os.path.join(d, "stdout.txt"), "w") as log:
        subprocess.run(["java", "-Xmx3g", "-cp", cp, "core.Gr4spSim", "-seed", str(seed)], cwd=d, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    for keep in ("plots", "logs"):
        shutil.rmtree(os.path.join(d, keep), ignore_errors=True)
    return d


def read(d, kind):
    f = glob.glob(os.path.join(d, "csv", "VIC", f"VICSimData{kind}_seed_*.csv"))[0]
    return pd.read_csv(f)


def hand_k1(day, row, g, loss_at, gas_re):
    act = g[(g.start <= day) & (g.end > day)]
    T = sum(row[c] for c in em.FUELS) + row["exports_gwh"]
    gas_g = sum(row[c] for c in GAS_COLS)
    e = {}
    for s in (9, 5, 6):
        cde = 0.0
        for col, fuel in FUELS.items():
            if row[col] > 0:
                sysu = act[act.fuel_type.str.lower() == fuel.lower()]
                if sysu.nameplate_capacity_mw.sum() > 0:
                    u = sysu[sysu.spm == s]
                    cde += (u.nameplate_capacity_mw * u.ef).sum() / sysu.nameplate_capacity_mw.sum() * row[col] * 1000
        if gas_g > 0:
            sysu = act[act.fuel_type.str.contains(gas_re, case=False, regex=True)]
            if sysu.nameplate_capacity_mw.sum() > 0:
                u = sysu[sysu.spm == s]
                cde += (u.nameplate_capacity_mw * u.ef).sum() / sysu.nameplate_capacity_mw.sum() * gas_g * 1000
        e[s] = cde / (T * 1000) if T > 0 else 0.0  # imports are 0 in 1920-1998
    l = {s: loss_at(s, day) for s in (1, 6, 5, 7, 9)}
    f1 = 1 / (1 - l[1])
    f6 = f1 / (1 - l[6])
    f5 = f6 / (1 - l[5])
    f9 = f5 / (1 - l[7]) / (1 - l[9])
    return e[9] * f9 + e[5] * f5 + e[6] * f6, e


def yearly(d):
    y = read(d, "YearSummary")
    y = y[(y["Time (Year)"] >= FIRST) & (y["Time (Year)"] <= LAST)].copy()
    m = read(d, "MonthlySummary")
    m["date"] = pd.to_datetime(m["Time (Month)"])
    m = m[(m.date.dt.year >= FIRST) & (m.date.dt.year <= LAST)].copy()
    m["res_t"] = m["GHG Emissions (tCO2-e) per household"] * m["Number of Domestic Consumers (households)"]
    m["k1"] = m["GHG Emissions (tCO2-e) per household"] / (m["Consumption (KWh) per household"] / 1000.0)
    return y.set_index(y["Time (Year)"].astype(int)), m.set_index("date")


def main():
    dirs = {c: run(c, p) for c, p in CASES.items()}
    dirs = {"v0.3.4": os.path.join(HERE, "v0.3.4"), **dirs}
    Y, M = {}, {}
    for c, d in dirs.items():
        Y[c], M[c] = yearly(d)

    g = em.units()
    loss_at = em.losses()
    h = pd.read_csv(os.path.join(INP, "generation_consumption_historic.csv"), parse_dates=["date"])
    h = h[(h.date.dt.year >= FIRST) & (h.date.dt.year <= LAST)].set_index("date")
    rows = []
    for day, r in h.iterrows():
        t = {"date": day.date(), "year": day.year, "total_consumption_gwh": r.total_consumption_gwh,
             "gas_gwh": r.gas_steam_gwh + r.gas_ocgt_gwh}
        for c, p in CASES.items():
            k, e = hand_k1(day, r, g, loss_at, p)
            t[f"hand_k1_{c}"] = k
            t[f"model_k1_{c}"] = M[c].loc[day, "k1"]
            t[f"total_t_{c}"] = r.total_consumption_gwh * 1000 * M[c].loc[day, "k1"]
        t["model_k1_v0.3.4"] = M["v0.3.4"].loc[day, "k1"]
        t["total_t_v0.3.4"] = r.total_consumption_gwh * 1000 * t["model_k1_v0.3.4"]
        rows.append(t)
    d = pd.DataFrame(rows)
    for c in CASES:
        d[f"diff_k1_{c}"] = d[f"hand_k1_{c}"] - d[f"model_k1_{c}"]
    d.to_csv(os.path.join(OUT, "fixes_check.csv"), index=False, float_format="%.6g")

    yb = d.groupby("year").agg(total_consumption_gwh=("total_consumption_gwh", "sum"), gas_gwh=("gas_gwh", "sum"),
                               **{f"total_mt_{c}": (f"total_t_{c}", lambda s: s.sum() / 1e6)
                                  for c in ["v0.3.4", *CASES]})
    for c in ["v0.3.4", *CASES]:
        yb[f"tariff_{c}"] = Y[c]["Avg Tariff (c/KWh) per household"]
        yb[f"res_mt_{c}"] = M[c].groupby(M[c].index.year).res_t.sum() / 1e6
        yb[f"t_per_household_{c}"] = Y[c]["GHG Emissions (tCO2-e) per household"]
        yb[f"intensity_{c}"] = yb[f"total_mt_{c}"] * 1e6 / (yb.total_consumption_gwh * 1000)
    yb["tariff_ratio"] = yb["tariff_gas_any"] / yb["tariff_v0.3.4"]
    yb["total_ratio_gas_any"] = yb["total_mt_gas_any"] / yb["total_mt_v0.3.4"]
    yb.index.name = "year"
    yb.to_csv(os.path.join(OUT, "fixes_by_year.csv"), float_format="%.6g")

    # checks
    other = [c for c in Y["v0.3.4"].columns if c.startswith(("Consumption (KWh)", "Number of Domestic"))]
    same = {c: float((Y["gas_any"][c] - Y["v0.3.4"][c]).abs().max()) for c in other}
    pre = yb.loc[:1966, "tariff_ratio"]
    post = yb.loc[1967:, "tariff_ratio"]
    L = ["# R15 fixes: mapping mode 1920-1998 before and after (written by `r15_fixes.py`)", "",
         "Classes: branch `repair/r15-mapping` commit bc910ed (1. tariffs before 14 Feb 1966 x 5/6, pence to cents; "
         "2. each fuel's recorded generation counted once; 3. recorded gas matched to units by the fuel-name pattern "
         "`historicGasFuels`). Seed 1, 1920-01-01 to 2000-01-01. Cases: `gas_any` = \"gas\" (Gas, Gas Pipeline, "
         "Landfill Methane / Landfill Gas); `gas_natural` = \"^Gas( Pipeline)?$\". v0.3.4 = the run in `v0.3.4/`.", "",
         "## Checks", "",
         f"- Tariff, fixed / v0.3.4: 1920-1966 {pre.min():.6f} to {pre.max():.6f} (5/6 = {5 / 6:.6f}); "
         f"1967-1998 {post.min():.6f} to {post.max():.6f}.",
         "- Consumption per household and households, largest difference to v0.3.4: "
         + "; ".join(f"`{k}` {v:.3g}" for k, v in same.items()) + "."]
    for c in CASES:
        L.append(f"- `{c}`: intensity k_1 recomputed by hand with the fixed rule in every month 1920-1998: largest "
                 f"difference to the model {d[f'diff_k1_{c}'].abs().max():.2e} t CO2-e/MWh "
                 f"(relative {(d[f'diff_k1_{c}'] / d[f'model_k1_{c}']).abs().max():.1e}).")
    gdiff = (yb["total_mt_gas_any"] - yb["total_mt_gas_natural"]).abs()
    L.append(f"- `gas_any` vs `gas_natural`: total emissions differ in {int((gdiff > 1e-9).sum())} years "
             + (f"({gdiff[gdiff > 1e-9].index.min()}-{gdiff[gdiff > 1e-9].index.max()}, largest {gdiff.max():.4f} Mt "
                f"CO2-e)" if (gdiff > 1e-9).any() else "") + ".")
    L += ["", "## Decade means", "",
          "Total emissions = total consumption x k_1 (monthly, summed). Residential = emissions per household x "
          "households (monthly, summed). Decade means of yearly values.", "",
          "| Decade | Tariff v0.3.4 (real 2019 c/kWh) | Tariff fixed (real 2019 c/kWh) | Total v0.3.4 (Mt CO2-e/yr) | "
          "Total gas_any (Mt CO2-e/yr) | Total gas_natural (Mt CO2-e/yr) | Residential v0.3.4 (Mt CO2-e/yr) | "
          "Residential gas_any (Mt CO2-e/yr) | Intensity v0.3.4 (t CO2-e/MWh) | Intensity gas_any (t CO2-e/MWh) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for d0 in range(1920, 1999, 10):
        r = yb.loc[d0:min(d0 + 9, LAST)]
        L.append(f"| {d0}s | {r['tariff_v0.3.4'].mean():.1f} | {r['tariff_gas_any'].mean():.1f} | "
                 f"{r['total_mt_v0.3.4'].mean():.2f} | {r['total_mt_gas_any'].mean():.2f} | "
                 f"{r['total_mt_gas_natural'].mean():.2f} | {r['res_mt_v0.3.4'].mean():.2f} | "
                 f"{r['res_mt_gas_any'].mean():.2f} | {r['intensity_v0.3.4'].mean():.3f} | "
                 f"{r['intensity_gas_any'].mean():.3f} |")
    L += ["", "## Selected years", "",
          "| Year | Tariff v0.3.4 (real 2019 c/kWh) | Tariff fixed (real 2019 c/kWh) | Total v0.3.4 (Mt CO2-e) | "
          "Total gas_any (Mt CO2-e) | Total gas_natural (Mt CO2-e) | Gas generation (GWh) | Emissions per household "
          "v0.3.4 (t CO2-e) | Emissions per household gas_any (t CO2-e) |", "|---|---|---|---|---|---|---|---|---|"]
    for yr in (1920, 1930, 1940, 1950, 1960, 1966, 1967, 1970, 1979, 1980, 1985, 1990, 1993, 1995, 1998):
        r = yb.loc[yr]
        L.append(f"| {yr} | {r['tariff_v0.3.4']:.1f} | {r['tariff_gas_any']:.1f} | {r['total_mt_v0.3.4']:.2f} | "
                 f"{r['total_mt_gas_any']:.2f} | {r['total_mt_gas_natural']:.2f} | {r.gas_gwh:,.0f} | "
                 f"{r['t_per_household_v0.3.4']:.3f} | {r['t_per_household_gas_any']:.3f} |")
    open(os.path.join(OUT, "fixes.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
