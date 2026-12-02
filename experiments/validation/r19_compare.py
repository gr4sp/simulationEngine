"""R19 points 2-5 (Angela, 2 Dec 2026; option (a) chosen 3 Dec): the original model and v0.3.5 on the same bases.

Models
  original  the pinned run behind the ERSS table, experiments/simulationData/VICSimData{Year,Monthly}Summary_bau19982051.csv
            (one run; its commit, settings and seed are not recorded: r19_comparison_2026-12-03/original_run.md)
  base      the v0.3.5 base case: ensemble_2026-11-28, seeds 1-100 (v0.3.4 runs, identical to v0.3.5 from January 1999,
            mapping_mode_2026-12-01/r15/sim_check.md). Their 1998 System GHG Emissions is 0 (mapping mode wrote none
            before v0.3.5), so the 1998-2018 emissions row takes the v0.3.5 mapping-mode value of 1998
            (r8_lcoe_2026-12-02/check_s1/base), which is the same in every seed (checked on L1's 100 runs below).
  L1, L2    the thesis offer rule on v0.3.5 (r8_lcoe_2026-12-02), seeds 1-100.

Bases
  ERSS      validation_statistics.py of tag v0.1-article (git show), which reproduces the ERSS table on the original:
            monthly price 2005-04 to 2020-06 against the OpenNEM volume-weighted price; annual price as the mean of the
            same months; renewable share 2005-2020, the year summary's full calendar year against OpenNEM's annual
            share; tariffs as today; emissions on calendar years 2005-2018 and 1998-2018 against the Victorian
            inventory. Simulated emissions are each model's own total: the original's (per household x households /
            0.3, as the ERSS table), v0.3.5's System GHG Emissions.
  today     the MethodsX validation table: validation_statistics.py of this branch (monthly price January 1999 to June
            2020 against AEMO VIC1 time-weighted; annual price the mean of the same months; renewable share over the
            record's months; tariffs; emissions on calendar years) plus emissions on July-June years 2005-2018 and
            2000-2018 (seed_ensemble.GHGE_FY). For the ensembles these are the committed seed_statistics.csv. For the
            original the same functions; its July-June emissions are the monthly per household x households / 0.3.

Statistics: MAE, RMSE, MBE (bias), NRMSE (% of the observed mean), NSE. For the ensembles: median (5th to 95th percentile)
[Monte Carlo SE of the median, bootstrap B = 2,000, R11 method] over seeds 1-100, and the best seed (highest NSE) as the
value a selection of one run by fit would report.

Usage (from the repository root):
  python experiments/validation/r19_compare.py BASE_RUNS L1_RUNS L2_RUNS
    BASE_RUNS  folder holding ensemble_2026-11-28's run_s<seed>/ (run folders are not committed)
    L1_RUNS, L2_RUNS  folders holding r8_lcoe_2026-12-02/L1 and L2's run_s<seed>/
Writes experiments/validation/r19_comparison_2026-12-03/r19_compare.md and r19_stats.csv.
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
sys.path.insert(0, HERE)
import validation_statistics as vs  # noqa: E402
from ensemble_text_numbers import boot_se  # noqa: E402

OUT = os.path.join(HERE, "r19_comparison_2026-12-03")
DATA = os.path.join(REPO, "experiments", "simulationData")
SEEDS = list(range(1, 101))
METRICS = [("MAE", "MAE"), ("RMSE", "RMSE"), ("Bias", "MBE"), ("NRMSE", "NRMSE"), ("NSE", "NSE")]
ERSS_ROWS = ["Wholesale price (monthly)", "Wholesale price (annual)", "RE share (annual)", "Tariffs vs Oakley Greenwood",
             "Tariffs vs St Vincent de Paul", "GHGE (annual)", "GHGE (annual, full)"]
TODAY_ROWS = ERSS_ROWS + ["GHGE (annual, July-June)", "GHGE (annual, July-June, full)"]
GHGE_FY = {"GHGE (annual, July-June)": (2005, 2018), "GHGE (annual, July-June, full)": (2000, 2018)}


def old_vs():
    src = subprocess.run(["git", "show", "v0.1-article:experiments/validation/validation_statistics.py"], cwd=REPO,
                         capture_output=True, text=True, check=True).stdout
    p = os.path.join(tempfile.mkdtemp(), "validation_statistics_v01.py")
    open(p, "w", encoding="utf-8").write(src)
    spec = importlib.util.spec_from_file_location("validation_statistics_v01", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.DATA = DATA
    return m


def read_run(d):
    import glob
    y = pd.read_csv(glob.glob(os.path.join(d, "csv", "VIC", "VICSimDataYearSummary_seed_*.csv"))[0],
                    index_col="Time (Year)")
    m = pd.read_csv(glob.glob(os.path.join(d, "csv", "VIC", "VICSimDataMonthlySummary_seed_*.csv"))[0],
                    index_col="Time (Month)")
    m.index = pd.to_datetime(m.index)
    return y, m


def ghge_calendar(y, ghge1998=None):
    """Model's own total emissions by calendar year (Mt CO2-e)."""
    if "System GHG Emissions (tCO2-e)" in y.columns:
        g = y["System GHG Emissions (tCO2-e)"] / 1e6
        if ghge1998 is not None and g.loc[1998] == 0:
            g = g.copy()
            g.loc[1998] = ghge1998
        return g
    return y["GHG Emissions (tCO2-e) per household"] * y["Number of Domestic Consumers (households)"] / 1e6 / 0.3


def ghge_july_june(m):
    if "System GHG Emissions (tCO2-e)" in m.columns:
        e = m["System GHG Emissions (tCO2-e)"] / 1e6
    else:
        e = m["GHG Emissions (tCO2-e) per household"] * m["Number of Domestic Consumers (households)"] / 1e6 / 0.3
    fy = e.groupby(e.index.year + (e.index.month >= 7))
    s = fy.sum()
    s[fy.size() < 12] = np.nan
    return s


def erss_stats(old, y, m, inputs, ghge1998=None):
    _, _, ghge, opennem, tariffs = inputs
    ind = old.series(y, m, ghge, opennem, tariffs)
    g = ghge_calendar(y, ghge1998)
    obs = ghge[ghge.index > 1997]["Hist_GHGE_MtCO2e"]
    ind["GHGE (annual)"] = (g.reindex(range(2005, 2019)).values, obs.reindex(range(2005, 2019)).values, "2005-2018", "Mt")
    ind["GHGE (annual, full)"] = (g.reindex(range(1998, 2019)).values, obs.reindex(range(1998, 2019)).values,
                                  "1998-2018", "Mt")
    return {k: old.statistics(s, o) for k, (s, o, _, _) in ind.items()}, {k: v[2] for k, v in ind.items()}


def today_stats_original(y, m):
    _, _, ghge, opennem, tariffs = vs.load_inputs()
    ind = vs.series(y, m, ghge, opennem, tariffs)
    out = {k: vs.statistics(s, o) for k, (s, o, _, _) in ind.items()}
    inv = ghge["Hist_GHGE_MtCO2e"]
    fy = ghge_july_june(m)
    for k, (lo, hi) in GHGE_FY.items():
        yrs = range(lo, hi + 1)
        out[k] = vs.statistics(fy.reindex(yrs).values, inv.reindex(yrs).values)
    return out, {k: v[2] for k, v in ind.items()}


def full_today(y):
    """Calendar emissions 1999-2018 against the inventory, for every model (the base runs have no 1998 value, so the
    committed seed_statistics drop 1998 for the base but keep it for L1 and L2; one period for all here)."""
    _, _, ghge, _, _ = vs.load_inputs()
    yrs = range(1999, 2019)
    return vs.statistics(ghge_calendar(y).reindex(yrs).values, ghge["Hist_GHGE_MtCO2e"].reindex(yrs).values)


def summ(x):
    x = pd.Series(x).reindex(SEEDS).dropna().astype(float)
    return (x.median(), x.quantile(0.05), x.quantile(0.95), float(boot_se(x.values, np.median)))


def fmt(v, d):
    return f"{v:.{d}f}"


def main():
    base_runs, l1_runs, l2_runs = (os.path.abspath(a) for a in sys.argv[1:4])
    old = old_vs()
    inputs = vs.load_inputs()

    # 1998 emissions of v0.3.5's mapping mode, the same in every seed
    l1_1998 = [read_run(os.path.join(l1_runs, f"run_s{s}"))[0].loc[1998, "System GHG Emissions (tCO2-e)"] for s in SEEDS]
    assert max(l1_1998) == min(l1_1998), "1998 emissions differ between seeds"
    yb = pd.read_csv(os.path.join(HERE, "r8_lcoe_2026-12-02", "check_s1", "base", "VICSimDataYearSummary_seed_1.csv"),
                     index_col="Time (Year)")
    ghge1998 = yb.loc[1998, "System GHG Emissions (tCO2-e)"] / 1e6
    assert abs(ghge1998 * 1e6 - l1_1998[0]) < 1e-3

    rows = []
    # original
    yo = pd.read_csv(os.path.join(DATA, "VICSimDataYearSummary_bau19982051.csv"), index_col="Time (Year)")
    mo = pd.read_csv(os.path.join(DATA, "VICSimDataMonthlySummary_bau19982051.csv"), index_col="Time (Month)")
    mo.index = pd.to_datetime(mo.index)
    e, periods_erss = erss_stats(old, yo, mo, inputs)
    t, periods_today = today_stats_original(yo, mo)
    t["GHGE (annual, full)"] = full_today(yo)
    periods_today["GHGE (annual, full)"] = "1999-2018"
    for basis, st in (("ERSS", e), ("today", t)):
        for k, v in st.items():
            rows.append({"model": "original", "basis": basis, "indicator": k, "seed": 0, **v})
    # ensembles
    for model, runs, statdir in (("base", base_runs, os.path.join(HERE, "ensemble_2026-11-28")),
                                 ("L1", l1_runs, os.path.join(HERE, "r8_lcoe_2026-12-02", "L1")),
                                 ("L2", l2_runs, os.path.join(HERE, "r8_lcoe_2026-12-02", "L2"))):
        for s in SEEDS:
            y, m = read_run(os.path.join(runs, f"run_s{s}"))
            st, _ = erss_stats(old, y, m, inputs, ghge1998 if model == "base" else None)
            for k, v in st.items():
                rows.append({"model": model, "basis": "ERSS", "indicator": k, "seed": s, **v})
            rows.append({"model": model, "basis": "today", "indicator": "GHGE (annual, full)", "seed": s,
                         **full_today(y)})
        ss = pd.read_csv(os.path.join(statdir, "seed_statistics.csv"))
        ss = ss[ss.seed.isin(SEEDS) & ss.indicator.isin(TODAY_ROWS) & (ss.indicator != "GHGE (annual, full)")]
        for _, r in ss.iterrows():
            rows.append({"model": model, "basis": "today", "indicator": r.indicator, "seed": int(r.seed),
                         **{k: r[k] for k in ("n", "MAE", "RMSE", "Bias", "NRMSE", "NSE", "r")}})
    R = pd.DataFrame(rows)
    os.makedirs(OUT, exist_ok=True)
    R.to_csv(os.path.join(OUT, "r19_stats.csv"), index=False, float_format="%.6g")

    # check: the original on the ERSS basis = the ERSS table (original_run.md)
    L = ["# R19: the original model and v0.3.5 on the same bases (written by `r19_compare.py`)", "",
         "Original = the pinned run behind the ERSS table (`simulationData/*_bau19982051.csv`; Angela, 3 Dec: option (a); "
         "its commit, settings and seed are not recorded, see `original_run.md`). Base = v0.3.5 base case "
         "(`ensemble_2026-11-28`), L1 and L2 = the thesis offer rule on v0.3.5 (`r8_lcoe_2026-12-02`), seeds 1-100 each. "
         "Ensemble cells: median (5th to 95th percentile) [Monte Carlo SE of the median]; best seed = the highest NSE "
         "of the 100 (what choosing one run by its fit would report). Bases: see the script's docstring. Units: price "
         "$/MWh, renewable share pp, tariff c/kWh, emissions Mt CO2-e, NRMSE % of the observed mean, NSE none.", ""]
    dec = {"MAE": 2, "RMSE": 2, "Bias": 2, "NRMSE": 1, "NSE": 2}
    for basis, inds, periods in (("ERSS", ERSS_ROWS, periods_erss), ("today", TODAY_ROWS, periods_today)):
        L += [f"## {'ERSS basis (the ERSS table periods and comparators)' if basis == 'ERSS' else 'Today' + chr(39) + 's basis (the MethodsX validation table)'}", ""]
        for met, lab in METRICS:
            L += [f"### {lab}", "",
                  f"| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | "
                  f"L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |", "|---|---|---|---|---|---|---|"]
            for k in inds:
                sub = R[(R.basis == basis) & (R.indicator == k)]
                o = sub[sub.model == "original"][met]
                cells = []
                for model in ("base", "L1", "L2"):
                    x = sub[sub.model == model].set_index("seed")[met]
                    if x.empty:
                        cells.append("-")
                        continue
                    md, lo, hi, se = summ(x)
                    cells.append(f"{fmt(md, dec[met])} ({fmt(lo, dec[met])} to {fmt(hi, dec[met])}) [{se:.{dec[met] + 1}f}]")
                    if model == "base":
                        nse = sub[sub.model == "base"].set_index("seed")["NSE"]
                        best = int(nse.idxmax())
                        cells.append(f"{fmt(x.loc[best], dec[met])} (seed {best})")
                per = periods.get(k, "July-June " + "-".join(map(str, GHGE_FY.get(k, ("", "")))))
                unit = vs_unit(k)
                L.append(f"| {k} ({unit}) | {per} | {fmt(o.iloc[0], dec[met]) if len(o) else '-'} | " + " | ".join(cells)
                         + " |")
            L.append("")

    # Point 5: one table (medians for the ensembles), NSE and MBE
    def med(model, basis, k, met):
        x = R[(R.model == model) & (R.basis == basis) & (R.indicator == k)].set_index("seed")[met]
        if model == "original":
            return x.iloc[0] if len(x) else np.nan
        return x.reindex(SEEDS).median() if len(x) else np.nan

    for met, lab in (("NSE", "NSE (-)"), ("Bias", "MBE (indicator's unit)")):
        L += [f"## One table (point 5): {lab}", "",
              "Rows: indicators; the ERSS basis on the ERSS periods, today's on the MethodsX periods (the July-June "
              "emissions rows exist on today's basis only). Ensembles: median over seeds 1-100.", "",
              "| Indicator (unit) | Original, ERSS basis | Original, today's basis | v0.3.5, ERSS basis | v0.3.5, today's "
              "basis | L1, ERSS basis | L1, today's basis | L2, ERSS basis | L2, today's basis |",
              "|---|---|---|---|---|---|---|---|---|"]
        for k in TODAY_ROWS:
            c = []
            for model in ("original", "base", "L1", "L2"):
                for basis in ("ERSS", "today"):
                    v = med(model, basis, k, met)
                    c.append("-" if pd.isna(v) else f"{v:.2f}")
            L.append(f"| {k} ({vs_unit(k)}) | " + " | ".join(c) + " |")
        L.append("")

    # Three causes (point 4)
    L += ["## Three causes of the difference (point 4)", "",
          "Total = the original minus the v0.3.5 base's median. Offer rule = L1 minus the v0.3.5 base, paired seed by "
          "seed (same inputs; the thesis rule against short-run cost). Inputs = the original minus L1's median (same "
          "rule; the original's inputs against v0.3.5's, and one run against a median). Selection = the base's best seed "
          "(highest NSE) minus its median (what choosing one run by its fit adds). NSE has no unit; MBE is in the "
          "indicator's unit.", "",
          "| Indicator | Basis | Statistic | Total: original - base median | Offer rule: L1 - base, paired median [MCSE] "
          "| Inputs: original - L1 median | Selection: base best seed - base median |",
          "|---|---|---|---|---|---|---|"]
    for k in ("Wholesale price (monthly)", "Wholesale price (annual)", "RE share (annual)",
              "Tariffs vs Oakley Greenwood", "GHGE (annual)"):
        for basis in ("ERSS", "today"):
            for met in ("NSE", "Bias"):
                b_ = R[(R.model == "base") & (R.basis == basis) & (R.indicator == k)].set_index("seed")
                l1 = R[(R.model == "L1") & (R.basis == basis) & (R.indicator == k)].set_index("seed")[met]
                o = med("original", basis, k, met)
                d = (l1 - b_[met]).reindex(SEEDS).dropna()
                best = int(b_["NSE"].idxmax())
                L.append(f"| {k} ({vs_unit(k)}) | {basis} | {'NSE' if met == 'NSE' else 'MBE'} | "
                         f"{o - b_[met].median():+.2f} | {d.median():+.2f} [{boot_se(d.values, np.median):.3f}] | "
                         f"{o - l1.median():+.2f} | {b_[met].loc[best] - b_[met].median():+.2f} |")
    L.append("")
    open(os.path.join(OUT, "r19_compare.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


def vs_unit(k):
    if "price" in k:
        return "$/MWh"
    if "RE share" in k:
        return "pp"
    if "Tariff" in k:
        return "c/kWh"
    return "Mt"


if __name__ == "__main__":
    main()
