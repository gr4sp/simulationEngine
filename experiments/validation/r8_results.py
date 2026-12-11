"""R8 point 3 (Angela, 28 Nov 2026; R18 point 2, 2 Dec 2026): results of L1 and L2 beside the base case.

L1 and L2 (r8_lcoe_2026-12-02, seeds 1-100 and 42, v0.3.5) are paired seed by seed with the base case ensemble_2026-11-28
(v0.3.4 runs, identical to v0.3.5 from January 1999: mapping_mode_2026-12-01/r15/sim_check.md). Every number is a
median and 5th-95th percentile over seeds 1-100 (seed 42 is a reference seed and is left out, as in r11_mc_error.py),
with the Monte Carlo SE of the median: the standard deviation of the median over B = 2,000 bootstrap resamples of the
seeds (ensemble_text_numbers.boot_se, R11 method). Paired differences (variant minus base, seed by seed) get the same
summary.

Inputs, all written by committed scripts:
  <dir>/seed_statistics.csv, seed_years.csv, seed_fuel_months.csv   seed_ensemble.py
  <dir>/seed_price_duration.csv, seed_halfhour_years.csv            seed_price_duration.py (and record_*.csv)
  <dir>/tariff_wholesale_basis.csv                                   tariff_wholesale_basis.py
  r8_lcoe_2026-12-02/check_s1/<variant>/offer_rules_log.csv[.gz] r8_lcoe.py check (seed 1): capacity by fuel,
                                                                     offer prices and dispatch per unit and month
Record: AEMO VIC1 monthly prices and OpenNEM generation by fuel (validation_statistics.load_price_comparator,
load_inputs), as in the article's tables.

Usage: python experiments/validation/r8_results.py [BASE_DIR=experiments/validation/ensemble_2026-11-28] [R8_ROOT=experiments/validation/r8_lcoe_2026-12-02]
Writes r8_lcoe_2026-12-02/r8_results.md and r8_results_*.csv.
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validation_statistics as vs  # noqa: E402
from ensemble_text_numbers import boot_se  # noqa: E402

R8 = os.path.join(HERE, "r8_lcoe_2026-12-02")
SEEDS = list(range(1, 101))
FIRST, LAST = 1999, 2019
EXC = [0.1, 1.0, 5.0, 10.0, 25.0, 50.0, 75.0, 90.0, 99.0]
FUELS = {"Coal": ("Coal generation (monthly)", ["Brown Coal"]),
         "Gas": ("Gas generation (monthly)", ["Gas Pipeline"]),
         "Wind": ("Wind generation (monthly)", ["Wind"]),
         "Hydro": ("Hydro generation (monthly, input)", ["Water"])}


def read_log(variant):
    """Offer-rule log of r8_lcoe.py check (seed 1): offer_rules_log.csv as written, or .csv.gz as archived up to v0.3.5."""
    f = os.path.join(R8, "check_s1", variant, "offer_rules_log.csv")
    return pd.read_csv(f if os.path.exists(f) else f + ".gz", encoding="cp1252")


def summ(x):
    """median, p05, p95, MCSE of the median over the seeds (x indexed by seed)."""
    x = pd.Series(x).reindex(SEEDS).dropna().astype(float).values
    return np.median(x), np.quantile(x, 0.05), np.quantile(x, 0.95), float(boot_se(x, np.median))


def cell(x, d=2):
    m, lo, hi, se = summ(x)
    return f"{m:.{d}f} ({lo:.{d}f} to {hi:.{d}f}) [{se:.{d + 1}f}]"


def load(dirs):
    X = {}
    for k, d in dirs.items():
        X[k] = {f: pd.read_csv(os.path.join(d, f)) for f in
                ("seed_statistics.csv", "seed_years.csv", "seed_fuel_months.csv", "seed_price_duration.csv",
                 "seed_halfhour_years.csv", "tariff_wholesale_basis.csv")}
    return X


def stat(X, k, ind, metric):
    s = X[k]["seed_statistics.csv"]
    return s[s.indicator == ind].set_index("seed")[metric]


def main():
    base = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "ensemble_2026-11-28")
    global R8
    if len(sys.argv) > 2:
        R8 = os.path.abspath(sys.argv[2])  # v0.3.6: OUT_ROOT of r8_lcoe.py make (and check: check_s1/ logs)
    dirs = {"base": base, "L1": os.path.join(R8, "L1"), "L2": os.path.join(R8, "L2")}
    X = load(dirs)
    V = ["base", "L1", "L2"]
    L = ["# R8 results: the thesis offer rule (LCOE) on v0.3.5, L1 and L2 beside the base case (written by "
         "`r8_results.py`)", "",
         "Seeds 1-100, 1999-2019, paired seed by seed with `ensemble_2026-11-28` (base case). Each cell: median (5th to "
         "95th percentile over the seeds) [Monte Carlo SE of the median, bootstrap, B = 2,000]. Paired differences are "
         "variant minus base, seed by seed. L1: every market unit except the battery on the LCOE rule; L2: coal and gas "
         "only. Prices nominal $/MWh. Settings: `r8_lcoe_2026-12-02/README.md`.", ""]

    # 1. Price statistics of the article's tables
    L += ["## 1. Price statistics of the validation tables", "",
          "| Indicator | Statistic (unit) | Base | L1 | L2 | L1 - base, paired | L2 - base, paired |",
          "|---|---|---|---|---|---|---|"]
    rows = []
    for ind in ("Wholesale price (annual)", "Wholesale price (monthly)"):
        for met, u in (("NSE", "-"), ("Bias", "$/MWh"), ("RMSE", "$/MWh"), ("r", "-")):
            s = {k: stat(X, k, ind, met) for k in V}
            L.append(f"| {ind} | {met} ({u}) | {cell(s['base'])} | {cell(s['L1'])} | {cell(s['L2'])} | "
                     f"{cell(s['L1'] - s['base'])} | {cell(s['L2'] - s['base'])} |")
            for k in V:
                rows.append({"indicator": ind, "metric": met, "variant": k, **dict(zip(
                    ("median", "p05", "p95", "mcse"), summ(s[k])))})
    pd.DataFrame(rows).to_csv(os.path.join(R8, "r8_results_statistics.csv"), index=False, float_format="%.6g")

    # mean price by year
    rec = vs.load_price_comparator()
    rec_y = rec.groupby(rec.index.year).mean()
    L += ["", "### Mean spot price by year", "",
          "Calendar-year mean of the monthly prices (the annual indicator's basis; 2020 not shown).", "",
          "| Year | Record AEMO VIC1 ($/MWh) | Base ($/MWh) | L1 ($/MWh) | L2 ($/MWh) |", "|---|---|---|---|---|"]
    yr_rows = []
    for y in range(FIRST, LAST + 1):
        c = {}
        for k in V:
            t = X[k]["seed_years.csv"]
            c[k] = t[t.year == y].set_index("seed").price
            yr_rows.append({"year": y, "variant": k, **dict(zip(("median", "p05", "p95", "mcse"), summ(c[k])))})
        L.append(f"| {y} | {rec_y.loc[y]:.2f} | {cell(c['base'], 1)} | {cell(c['L1'], 1)} | {cell(c['L2'], 1)} |")
    pd.DataFrame(yr_rows).to_csv(os.path.join(R8, "r8_results_price_years.csv"), index=False, float_format="%.6g")

    # 2. price duration curve
    rd = pd.read_csv(os.path.join(base, "record_price_duration.csv"))
    rh = pd.read_csv(os.path.join(base, "record_halfhour_years.csv"))
    L += ["", "## 2. Price duration curve against AEMO, 1999-2019", "",
          "Price exceeded in the given share of half-hours ($/MWh); last row: share of half-hours above 300 $/MWh (%, "
          "mean of the years).", "",
          "| Exceedance (% of half-hours) | Record AEMO VIC1 ($/MWh) | Base ($/MWh) | L1 ($/MWh) | L2 ($/MWh) |",
          "|---|---|---|---|---|"]
    for e in EXC:
        r = rd[(rd.period == "1999-2019") & np.isclose(rd.exceedance_pct, e)].price.iloc[0]
        c = {}
        for k in V:
            p = X[k]["seed_price_duration.csv"]
            c[k] = p[(p.period == "1999-2019") & np.isclose(p.exceedance_pct, e)].set_index("seed").price
        L.append(f"| {e:g} | {r:.1f} | {cell(c['base'], 1)} | {cell(c['L1'], 1)} | {cell(c['L2'], 1)} |")
    sh = {}
    for k in V:
        h = X[k]["seed_halfhour_years.csv"]
        h = h[(h.year >= FIRST) & (h.year <= LAST)]
        sh[k] = h.groupby("seed").share_above_300.mean() * 100
    rsh = rh[(rh.year >= FIRST) & (rh.year <= LAST)].share_above_300.mean() * 100
    L.append(f"| above 300 $/MWh (% of half-hours) | {rsh:.2f} | {cell(sh['base'])} | {cell(sh['L1'])} | "
             f"{cell(sh['L2'])} |")

    # 3. price setters
    L += ["", "## 3. Share of half-hours in which each fuel sets the primary price, 1999-2019", "",
          "Mean over the years of each year's share (%), from the half-hourly log (`-Dgr4sp.priceSetterLog`) of "
          "`seed_price_duration.py`.", "",
          "| Price setter | Base (% of half-hours) | L1 (% of half-hours) | L2 (% of half-hours) |", "|---|---|---|---|"]
    cols = sorted({c for k in V for c in X[k]["seed_halfhour_years.csv"].columns if c.startswith("setter_")})
    for c in cols:
        v = {}
        for k in V:
            h = X[k]["seed_halfhour_years.csv"]
            h = h[(h.year >= FIRST) & (h.year <= LAST)]
            v[k] = (h.groupby("seed")[c].mean() * 100) if c in h.columns else pd.Series(0.0, index=SEEDS)
        L.append(f"| {c[7:]} | {cell(v['base'], 1)} | {cell(v['L1'], 1)} | {cell(v['L2'], 1)} |")

    # 4. capacity factor by fuel against the record
    log = read_log("base")
    log["year"] = log.month.str[:4].astype(int)
    log["hours"] = pd.to_datetime(log.month + "-01").dt.days_in_month * 24
    _, _, _, opennem, _ = vs.load_inputs(os.path.join(base, "run_s1")) if os.path.isdir(
        os.path.join(base, "run_s1")) else (None, None, None, pd.read_csv(
            os.path.join(vs.DATA, "2005_2020_OpenNemDataV1.csv"), index_col="Time (Month)", parse_dates=True), None)
    y0, y1 = 2006, 2019  # full calendar years the record covers (April 2005 to June 2020)
    L += ["", f"## 4. Capacity factor by fuel against the record, {y0}-{y1}", "",
          "Capacity factor = generation / (capacity x hours), with the same capacity for model and record: every unit "
          "of the fuel in the run (market and off-market), month by month, from the seed-1 offer-rule log (the units "
          "and their capacity are inputs, the same in every seed and variant). Generation: the validation's monthly "
          "series (model: System Production by fuel; record: OpenNEM, `validation_statistics.FUEL_MONTHLY`). Mean of "
          f"{y0}-{y1}.", "",
          "| Fuel | Capacity, mean (MW) | Record (fraction) | Base (fraction) | L1 (fraction) | L2 (fraction) | "
          "L1 - base, paired (fraction) | L2 - base, paired (fraction) |", "|---|---|---|---|---|---|---|---|"]
    cf_rows = []
    for fuel, (col, fl) in FUELS.items():
        g = log[log.fuel.isin(fl) & (log.year >= y0) & (log.year <= y1)]
        cap_mwh = (g["maxCapacity (MW)"] * g.hours).sum()
        mw = cap_mwh / (g.groupby("month").hours.first().sum())
        rec_cols = vs.FUEL_MONTHLY[col][1]
        o = opennem.loc[f"{y0}-01-01":f"{y1}-12-01", rec_cols].sum(axis=1).sum() * 1000.0
        cf = {}
        for k in V:
            f = X[k]["seed_fuel_months.csv"]
            f = f[(f.month >= f"{y0}-01-01") & (f.month <= f"{y1}-12-31")]
            cf[k] = f.groupby("seed")[col].sum() * 1000.0 / cap_mwh
        L.append(f"| {fuel} | {mw:,.0f} | {o / cap_mwh:.3f} | {cell(cf['base'], 3)} | {cell(cf['L1'], 3)} | "
                 f"{cell(cf['L2'], 3)} | {cell(cf['L1'] - cf['base'], 3)} | {cell(cf['L2'] - cf['base'], 3)} |")
        for k in V:
            cf_rows.append({"fuel": fuel, "variant": k, "record": o / cap_mwh,
                            **dict(zip(("median", "p05", "p95", "mcse"), summ(cf[k])))})
    pd.DataFrame(cf_rows).to_csv(os.path.join(R8, "r8_results_capacity_factor.csv"), index=False, float_format="%.6g")

    # 5. tariff's wholesale term 2017-2019
    L += ["", "## 5. The tariff's wholesale term, 2017-2019", "",
          "`Tariff_WA_AllMarkets` (the all-markets price the tariff averages over six months: primary price and the "
          "off-market LCOE-rule price weighted by demand), mean of the monthly values per year (`tariff_wholesale_basis.py`).",
          "", "| Year | Base ($/MWh) | L1 ($/MWh) | L2 ($/MWh) | L1 - base, paired ($/MWh) | L2 - base, paired ($/MWh) |",
          "|---|---|---|---|---|---|"]
    for y in (2017, 2018, 2019):
        t = {}
        for k in V:
            w = X[k]["tariff_wholesale_basis.csv"]
            t[k] = w[w.year == y].set_index("seed")["Tariff_WA_AllMarkets ($/MWh)"]
        L.append(f"| {y} | {cell(t['base'], 1)} | {cell(t['L1'], 1)} | {cell(t['L2'], 1)} | "
                 f"{cell(t['L1'] - t['base'], 1)} | {cell(t['L2'] - t['base'], 1)} |")

    # 6. offer feedback, seed 1
    L += ["", "## 6. Offer feedback (less dispatch, higher offer), seed 1, 1999-2019", "",
          "Under the LCOE rule the offer is BasePrice / historic capacity factor, where that factor is the unit's "
          "cumulative revenue over the revenue its offered capacity would earn at its own offer (Generator.java:287, "
          "303-326); above `maxCapacityFactor` the offer is held at BasePrice / maxCapacityFactor. From the offer-rule "
          "log, per market unit on the LCOE rule: the unit's monthly capacity factor (generated / (capacity x hours)) "
          "and its LCOE price at the end of the month. The feedback shows where the price rises above the lowest "
          "price of its generator type that month (the floor shared by units whose factor is above "
          "`maxCapacityFactor`), and where the price moves against dispatch: Spearman correlation between the change "
          "in the monthly capacity factor and the change in the LCOE price (negative = less dispatch, higher offer). "
          "The type's lowest price is a common floor for coal, gas and hydro (one BasePrice per type), not for wind and "
          "solar: their BasePrice also falls with the learning curve by start year (SimPolicies.java:172-187), so for "
          "them the months-above count shows that spread, and only the correlation speaks to the feedback.",
          "", "| Variant | Unit (fuel, technology) | Months on the LCOE rule (count) | Months above its type's lowest "
          "price (count) | LCOE price, median [min-max] ($/MWh) | Spearman, change in capacity factor vs change in "
          "price (-) |", "|---|---|---|---|---|---|"]
    fb_rows = []
    for k in ("L1", "L2"):
        g = read_log(k)
        g["year"] = g.month.str[:4].astype(int)
        g = g[(g.year >= FIRST) & (g.year <= LAST) & (g.market != "off") & (g["lcoe (half-hours)"] > 0)].copy()
        g["hours"] = pd.to_datetime(g.month + "-01").dt.days_in_month * 24
        g["cf"] = g["generated (MWh)"] / (g["maxCapacity (MW)"] * g.hours)
        g["floor"] = g.groupby(["month", "tech"])["lcoePrice ($/MWh)"].transform("min")
        g["above"] = g["lcoePrice ($/MWh)"] > g.floor * (1 + 1e-6)
        g["unit"] = g.name + " (" + g.fuel + ", " + g.tech + ")"
        for u, h in g.groupby("unit", sort=True):
            h = h.groupby("month").agg(cf=("cf", "mean"), price=("lcoePrice ($/MWh)", "mean"),
                                       above=("above", "any")).sort_index()
            dc, dp = h.cf.diff(), h.price.diff()
            ok = dc.notna() & dp.notna() & ((dc != 0) | (dp != 0))
            rho = dc[ok].rank().corr(dp[ok].rank()) if ok.sum() > 5 else np.nan
            fb_rows.append({"variant": k, "unit": u, "months": len(h), "months_above_floor": int(h.above.sum()),
                            "price_median": h.price.median(), "price_min": h.price.min(), "price_max": h.price.max(),
                            "spearman_dcf_dprice": rho})
    fb = pd.DataFrame(fb_rows)
    fb.to_csv(os.path.join(R8, "r8_results_offer_feedback.csv"), index=False, float_format="%.6g")
    for _, x in fb[fb.months_above_floor > 0].iterrows():
        L.append(f"| {x.variant} | {x.unit} | {x.months} | {x.months_above_floor} | {x.price_median:.1f} "
                 f"[{x.price_min:.1f}-{x.price_max:.1f}] | {x.spearman_dcf_dprice:+.2f} |")
    for k in ("L1", "L2"):
        f = fb[fb.variant == k]
        L.append("")
        L.append(f"{k}: {len(f)} market units on the LCOE rule; {int((f.months_above_floor == 0).sum())} never above "
                 f"their type's lowest price (not listed above).")

    # LCOE prices offered in 1999, 2009, 2019 (R10 point 4b, the prices the rule implies in the variants)
    L += ["", "## 7. LCOE-rule prices offered by market units in 1999, 2009 and 2019, seed 1 (R10 point 4b)", "",
          "Median [min-max] over the units' months of the year; units of the same technology share BasePrice and its "
          "CPI escalation (`Arena.applyInflation`), so the spread is the historic capacity factor. BasePrice by type "
          "and source: R10 answer (28 Nov), `r10_offmarket_2026-11-28/r10_offmarket.md`.", "",
          "| Variant | Fuel, technology | 1999 ($/MWh) | 2009 ($/MWh) | 2019 ($/MWh) |", "|---|---|---|---|---|"]
    for k in ("L1", "L2"):
        g = read_log(k)
        g["year"] = g.month.str[:4].astype(int)
        g = g[(g.market != "off") & (g["lcoe (half-hours)"] > 0)]
        for (fu, te), h in g.groupby(["fuel", "tech"]):
            cells = []
            for y in (1999, 2009, 2019):
                p = h[h.year == y]["lcoePrice ($/MWh)"]
                cells.append(f"{p.median():.1f} [{p.min():.1f}-{p.max():.1f}]" if len(p) else "no unit")
            L.append(f"| {k} | {fu}, {te} | " + " | ".join(cells) + " |")

    open(os.path.join(R8, "r8_results.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
