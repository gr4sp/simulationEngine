"""The numbers the methods article quotes in its validation text, with their Monte Carlo SE (28 Nov, 1 Dec 2026).

R12 point 1 and R13 point 1 (Sandbox/papers/REPO_REQUESTS.md): every number of the Method validation text comes from
this script, on an ensemble's committed summaries (seed_ensemble.py and the scripts after it) and, where named, its
local run folders run_s<seed>/. Each number is a summary over the seeds (median, 5th or 95th percentile, or a statistic
of a series across the seeds). Its Monte Carlo SE is the standard deviation of that summary over B = 2,000 bootstrap
resamples of the seeds, as r11_mc_error.py (Morris, White and Crowther 2019, s. 5.2); each number draws from its own
numpy default_rng(20261128), so a number does not depend on the others. Percentiles by linear interpolation.

Digits rule (Angela, 30 Nov 2026): the MCSE of the median is below one unit of the last printed digit, and the 5th and
95th percentiles take the same digit. "decimals" = the largest d with MCSE(median) < 10^-d (negative: tens, hundreds).
Recorded values (comparators) carry no Monte Carlo error.

Numbers (source file in ENSEMBLE_DIR, unless named):
  price    years with the median annual price below the record; width of the 5-95 % band of the annual price in the
           median year of 1999-2019 and in 2017 (seed_years.csv; record validation_statistics.load_price_comparator);
           mean half-hourly price 1999-2019, record minus simulated (seed_halfhour_years.csv, record_halfhour_years.csv,
           both weighted by each year's half-hours); weighting effect, demand- minus time-weighted monthly price,
           mean over the months 1999-2019 (seed_halfhour_months.csv; record aemo_VIC1_monthly_vwp_199812_202006.csv)
  tariff   all-markets minus primary wholesale price in 2019 (tariff_wholesale_basis.csv)
  imports  mean annual imports 1999-2019 (seed_halfhour_years.csv)
  setter   share of the half-hours of each year in which brown coal sets the price: median over the seeds per year,
           its lowest and highest year 1999-2019 (seed_halfhour_years.csv)
  fuel     coal bias as % of the recorded mean, 2005-04 to 2020-06; tbl:fuel cells (seed_statistics.csv; record
           OpenNEM, validation_statistics.fuel_series); gas and coal output by calendar month in GWh a day, mean over
           the years of each month's GWh / days (seed_fuel_months.csv; record the same way)
  ghge     July-June emissions 2000-2004, median over the seeds minus the inventory (emissions_year_basis.csv);
           calendar-year NSE 2005-2018 and 1999-2018 (seed_statistics.csv, GHGE (annual) and GHGE (annual, full))
  sentout  generation without rooftop solar over AEMO's sent-out energy (CDEII, VIC1, emissions_index.cdeii), July-June
           years 2012-2020 (= 2011-12 to 2019-20), from run_s<seed>/csv/VIC/*MonthlySummary*.csv (R12 point 2)

Usage: python experiments/validation/ensemble_text_numbers.py ENSEMBLE_DIR [ENSEMBLE_DIR ...] [--out FILE.md]
Writes ENSEMBLE_DIR/text_numbers.csv for each ensemble, and the Markdown of all of them to stdout or --out.
"""
import glob
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validation_statistics as vs  # noqa: E402

B, BOOT_SEED = 2000, 20261128
GEN_NO_ROOFTOP = ["System Production Coal", "System Production Water", "System Production Wind",
                  "System Production Gas", "System Production Solar", "System Production Battery"]


def boot_se(m, fn):
    """MCSE of fn(matrix) over B resamples of the seeds (columns of m, or entries of a 1-D m)."""
    m = np.asarray(m, float)
    n = m.shape[-1]
    idx = np.random.default_rng(BOOT_SEED).integers(0, n, size=(B, n))
    return np.std([fn(m[..., i]) for i in idx], axis=0, ddof=1)


def decimals(se):
    return int(np.floor(-np.log10(se))) if se > 0 else 6


class Table:
    def __init__(self):
        self.rows = []

    def per_seed(self, name, unit, x, article=""):
        """Median (5th to 95th percentile) over the seeds of a per-seed value."""
        x = np.asarray(pd.Series(x).dropna(), float)
        r = {"number": name, "unit": unit, "seeds": len(x), "article": article}
        for k, q in (("median", .5), ("p05", .05), ("p95", .95)):
            r[k] = np.quantile(x, q)
            r[k + "_se"] = boot_se(x, lambda s, q=q: np.quantile(s, q))
        r["decimals"] = decimals(r["median_se"])
        self.rows.append(r)

    def across(self, name, unit, m, fn, article=""):
        """A statistic fn of the (rows x seeds) matrix m, e.g. a width or the median series' lowest value."""
        m = np.asarray(m, float)
        r = {"number": name, "unit": unit, "seeds": m.shape[-1], "article": article,
             "median": fn(m), "median_se": boot_se(m, fn)}
        r["decimals"] = decimals(r["median_se"])
        self.rows.append(r)

    def record(self, name, unit, value, article=""):
        self.rows.append({"number": name, "unit": unit, "median": value, "article": article, "decimals": None})

    def info(self, name, unit, text, article=""):
        self.rows.append({"number": name, "unit": unit, "text": text, "article": article})


def numbers(ens):
    t = Table()
    f = lambda name: os.path.join(ens, name)

    # --- annual price: years below the record, band widths
    years = pd.read_csv(f("seed_years.csv"))
    w = years.pivot(index="year", columns="seed", values="price")
    obs = vs.load_price_comparator().resample("YE").mean()
    obs.index = obs.index.year
    yrs = [y for y in range(1999, 2021) if y in w.index and y in obs.index]
    med = w.median(axis=1)
    below = [y for y in yrs if med[y] < obs[y]]
    t.info("years compared (annual price)", "years", f"{yrs[0]}-{yrs[-1]} ({len(yrs)})")
    t.info("years with the median annual price below the record", "count", f"{len(below)}; at or above: "
           + ", ".join(str(y) for y in yrs if y not in below))
    band = lambda a: np.quantile(a, .95, axis=-1) - np.quantile(a, .05, axis=-1)
    w9919 = w.loc[1999:2019].values
    t.across("annual price band width (5-95 %), median year 1999-2019", "$/MWh", w9919,
             lambda a: np.median(band(a)), "8.8")
    t.across("annual price band width (5-95 %), 2017", "$/MWh", w.loc[[2017]].values, lambda a: band(a)[0], "39.0")

    # --- half-hourly price: mean gap to the record, weighting effect
    hy = pd.read_csv(f("seed_halfhour_years.csv"))
    hy = hy[(hy.year >= 1999) & (hy.year <= 2019)]
    rec = pd.read_csv(f("record_halfhour_years.csv")).set_index("year").loc[1999:2019]
    rec_mean = (rec.mean_price * rec.halfhours).sum() / rec.halfhours.sum()
    hh = pd.Series({y: (366 if y % 4 == 0 else 365) * 48 for y in range(1999, 2020)})
    sim_mean = hy.groupby("seed").apply(lambda g: (g.set_index("year").mean_price * hh).sum() / hh.sum())
    t.record("mean recorded half-hourly price 1999-2019", "$/MWh", rec_mean, "45.69 / 45.7")
    t.per_seed("mean half-hourly price gap 1999-2019, record minus simulated", "$/MWh", rec_mean - sim_mean,
               "12.1 (10.1 to 13.7); text 12 (10 to 14)")
    hm = pd.read_csv(f("seed_halfhour_months.csv"), parse_dates=["month"])
    t.per_seed("weighting effect, demand- minus time-weighted monthly price, mean 1999-2019", "$/MWh",
               (hm.price_demand - hm.price_time).groupby(hm.seed).mean(), "3.4")
    r = vs.load_price_comparator("demand").loc[:"2019-12-01"] - vs.load_price_comparator("time").loc[:"2019-12-01"]
    t.record("weighting effect, record", "$/MWh", r.mean(), "3.8")

    # --- tariff wholesale term
    if os.path.exists(f("tariff_wholesale_basis.csv")):
        tb = pd.read_csv(f("tariff_wholesale_basis.csv"))
        d = tb[tb.year == 2019].set_index("seed")["difference ($/MWh)"]
        t.per_seed("tariff wholesale term lowered by the off-market price, 2019 (primary minus all-markets)",
                   "$/MWh", -d, "0.97 (0.78 to 1.41)")
    else:
        t.info("tariff wholesale term, 2019", "$/MWh", "tariff_wholesale_basis.csv not in this ensemble")

    # --- imports and price setter
    t.per_seed("annual imports, mean 1999-2019", "GWh/yr", hy.groupby("seed").imports_gwh.mean(),
               "20.52 (16.57 to 26.21); text 21")
    s = hy.pivot(index="year", columns="seed", values="setter_Brown Coal") * 100
    smed = s.median(axis=1)
    t.across(f"brown coal sets the price, lowest year of the seed medians ({smed.idxmin()})", "% of half-hours",
             s.values, lambda a: np.median(a, axis=-1).min(), "31.0 (2018); text 31")
    t.across(f"brown coal sets the price, highest year of the seed medians ({smed.idxmax()})", "% of half-hours",
             s.values, lambda a: np.median(a, axis=-1).max(), "75.9 (1999); text 76")

    # --- fuel: coal bias share, tbl:fuel cells, calendar-month output
    st = pd.read_csv(f("seed_statistics.csv"))
    _, month, _, opennem, _ = vs.load_inputs(os.path.join(ens, "run_s1")) if os.path.isdir(f("run_s1")) else \
        vs.load_inputs()
    rec_coal = vs.fuel_series(month, opennem)["Coal generation (monthly)"][1]
    coal_rec_mean = float(np.mean(rec_coal))
    t.record("recorded brown coal output, mean 2005-04 to 2020-06", "GWh/month", coal_rec_mean, "3,842.6")
    cb = st[st.indicator == "Coal generation (monthly)"].set_index("seed").Bias
    t.per_seed("brown coal bias", "GWh/month", cb, "61.0 (50.7 to 70.3); text +61")
    t.per_seed("brown coal bias as % of the recorded mean", "%", 100 * cb / coal_rec_mean, "1.6")
    for ind, metric, unit, art in (
            ("Coal generation (monthly)", "NSE", "-", "0.89 (0.87 to 0.89)"),
            ("Coal generation (monthly)", "RMSE", "GWh/month", "189.9 (181.7 to 199.6)"),
            ("Gas generation (monthly)", "NSE", "-", "-1.35 (-1.71 to -1.07)"),
            ("Gas generation (monthly)", "Bias", "GWh/month", "9.0 (0.4 to 19.6)"),
            ("Gas generation (monthly)", "RMSE", "GWh/month", "156.0 (146.3 to 167.7)"),
            ("Hydro generation (monthly, input)", "NSE", "-", "0.98 (0.97 to 0.99)"),
            ("Hydro generation (monthly, input)", "Bias", "GWh/month", "-3.4 (-4.3 to -2.6)"),
            ("Hydro generation (monthly, input)", "RMSE", "GWh/month", "13.6 (10.8 to 16.9)"),
            ("Rooftop PV generation (monthly, input)", "RMSE", "GWh/month", "9.5"),
            ("RE share (monthly)", "RMSE", "pp", "1.54")):
        t.per_seed(f"tbl:fuel {ind} {metric}", unit, st[st.indicator == ind].set_index("seed")[metric], art)

    fm = pd.read_csv(f("seed_fuel_months.csv"), parse_dates=["month"])
    days = fm.month.dt.days_in_month
    for col, fuel in (("Gas generation (monthly)", "gas"), ("Coal generation (monthly)", "coal")):
        fm["perday"] = fm[col] / days
        cm = fm.groupby([fm.month.dt.month, "seed"]).perday.mean().unstack()  # calendar month x seed
        o = opennem.loc["2005-04-01":"2020-06-01", vs.FUEL_MONTHLY[col][1]].sum(axis=1)
        o = (o / o.index.days_in_month).groupby(o.index.month).mean()
        for mo, nm in ((1, "January"), (4, "April")):
            t.per_seed(f"simulated {fuel} output in {nm}, mean 2005-2020", "GWh/day", cm.loc[mo],
                       {"gas": {1: "7", 4: "2"}}.get(fuel, {}).get(mo, ""))
        t.info(f"recorded {fuel} output by calendar month, 2005-04 to 2020-06", "GWh/day",
               ", ".join(f"{m}: {v:.1f}" for m, v in o.items()),
               {"gas": "3.6 to 5.7", "coal": "about 122 in Apr-May and Sep-Nov, 128 to 131 in summer and winter"}[fuel])

    # --- emissions
    fy = pd.read_csv(f("emissions_year_basis.csv"))
    jj = fy.pivot(index="year", columns="seed", values="july_june").loc[2000:2004]
    inv = pd.read_csv(os.path.join(vs.DATA, "19902018_historic_emissions_Vic.csv"),
                      index_col="Time (Year)")["Hist_GHGE_MtCO2e"].loc[2000:2004].values
    gap = lambda a: inv - np.median(a, axis=-1)
    for y, g in zip(range(2000, 2005), gap(jj.values)):
        t.across(f"July-June emissions {y}, inventory minus seed median", "Mt CO2-e", jj.values,
                 lambda a, i=y - 2000: gap(a)[i])
    t.across("July-June emissions shortfall 2000-2004, smallest year", "Mt CO2-e", jj.values,
             lambda a: gap(a).min(), "2.2")
    t.across("July-June emissions shortfall 2000-2004, largest year", "Mt CO2-e", jj.values,
             lambda a: gap(a).max(), "5.5")
    t.across("July-June emissions shortfall 2000-2004, mean", "Mt CO2-e", jj.values,
             lambda a: gap(a).mean(), "4.0")
    for ind, art in (("GHGE (annual)", "0.69 (2005-2018)"), ("GHGE (annual, full)", "0.37 (1999-2018)")):
        t.per_seed(f"calendar-year emissions NSE, {ind}", "-", st[st.indicator == ind].set_index("seed").NSE, art)

    # --- generation over sent-out energy (R12 point 2)
    files = sorted(glob.glob(os.path.join(ens, "run_s*", "csv", "VIC", "*MonthlySummary*.csv")))
    if files:
        import emissions_index as ei
        so = ei.cdeii_sent_out().loc[2012:2020]  # 2011-12 to 2019-20: the validation period (runs go on to 2050)
        ratio = {}
        for fl in files:
            m = pd.read_csv(fl, parse_dates=["Time (Month)"]).set_index("Time (Month)")
            g = m[GEN_NO_ROOFTOP].sum(axis=1) / 1000.0  # MWh -> GWh
            g = g.groupby(g.index.year + (g.index.month >= 7)).sum()
            ratio[int(re.search(r"run_s(\d+)", fl).group(1))] = g.loc[so.index] / so - 1
        ratio = pd.DataFrame(ratio) * 100  # July-June year x seed, %
        for y in ratio.index:
            t.per_seed(f"generation without rooftop over AEMO sent-out energy, {y - 1}-{str(y)[2:]}", "% above",
                       ratio.loc[y])
        rm = ratio.median(axis=1)
        lo, hi = rm.idxmin(), rm.idxmax()
        t.across(f"generation over sent-out, lowest year of 2011-12 to 2019-20 ({lo - 1}-{str(lo)[2:]})", "% above",
                 ratio.values, lambda a: np.median(a, axis=-1).min(), "7")
        t.across(f"generation over sent-out, highest year of 2011-12 to 2019-20 ({hi - 1}-{str(hi)[2:]})", "% above",
                 ratio.values, lambda a: np.median(a, axis=-1).max(), "11")
    else:
        t.info("generation over sent-out energy", "%", "no run folders run_s<seed>/ for this ensemble")
    return pd.DataFrame(t.rows)


def fmt(v, d):
    if v is None or pd.isna(v):
        return ""
    return f"{v:.{max(d, 0)}f}" if d is not None else f"{v:.2f}"


def markdown(name, df):
    out = [f"## {name}", "", "| Number | Unit | Median (5 % to 95 %), all digits | MCSE of the median (5 %, 95 %) | "
           "Decimals supported | Printed by the rule | Article |", "|---|---|---|---|---|---|---|"]
    for r in df.itertuples():
        if isinstance(getattr(r, "text", None), str):
            out.append(f"| {r.number} | {r.unit} | {r.text} | | | | {r.article} |")
            continue
        if pd.isna(r.decimals):  # a recorded value
            out.append(f"| {r.number} (record) | {r.unit} | {r.median:.2f} | none | | | {r.article} |")
            continue
        d = int(r.decimals)
        has_q = "p05" in df.columns and not pd.isna(r.p05)
        val = f"{r.median:.4f}" + (f" ({r.p05:.4f} to {r.p95:.4f})" if has_q else "")
        se = f"{r.median_se:.4f}" + (f" ({r.p05_se:.4f}, {r.p95_se:.4f})" if has_q else "")
        nd = max(d, 0)
        rnd = lambda x: f"{round(x, d):.{nd}f}"
        printed = rnd(r.median) + (f" ({rnd(r.p05)} to {rnd(r.p95)})" if has_q else "")
        out.append(f"| {r.number} | {r.unit} | {val} | {se} | {d} | {printed} | {r.article} |")
    return "\n".join(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    out = None
    if "--out" in args:
        out = args[args.index("--out") + 1]
        args = [a for a in args if a not in ("--out", out)]
    parts = [f"Written by `python experiments/validation/ensemble_text_numbers.py "
             f"{' '.join('experiments/validation/' + os.path.basename(os.path.normpath(a)) for a in args)}"
             f"{' --out ' + out.replace(os.sep, '/') if out else ''}`. Bootstrap MCSE: B = {B}, "
             f"numpy default_rng({BOOT_SEED}) per number. Decimals supported: largest d with MCSE(median) < 10^-d "
             "(Angela's rule, 30 Nov 2026); the 5 % and 95 % values take the same digit. 'Article' = the value the "
             "draft or REPO_REQUESTS R12/R13 quotes."]
    for ens in args:
        df = numbers(ens)
        df.to_csv(os.path.join(ens, "text_numbers.csv"), index=False)
        parts.append(markdown(os.path.basename(os.path.normpath(ens)), df))
    text = "\n\n".join(parts) + "\n"
    if out:
        open(out, "w", encoding="utf8").write(text)
    print(text)
