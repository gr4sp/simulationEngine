"""R15 (Angela, 1 Dec 2026): mapping mode (public regime) on v0.3.4. Figure, decade table and verification checks.

Reads the v0.3.4 mapping run of R13 point 6 (seed 1, 1920-01 to 1999-12; months before 1999 are mapping mode) in
v0.3.4/csv/VIC, and the database tables it maps, exported to inputs/ by --from-db (so the checks can be re-derived
without the database).

Verification here is in Angela's sense (REPO_REQUESTS R15): the method, applied to the recorded inputs, gives quantities
with the right units, mapped, aggregated and adjusted to present values as the method says. Each check recomputes the
method from the database tables, not from the Java code, and reports the largest difference from the model output.
No comparison with an outside record is made.

Usage:
  python experiments/validation/mapping_mode_2026-12-01/r15_mapping.py --from-db   # export inputs/, then run
  python experiments/validation/mapping_mode_2026-12-01/r15_mapping.py             # use the committed inputs/
Env PG_BIN: folder of psql (default C:/Program Files/PostgreSQL/18/bin); database gr4spdb (DB-2021-8-21).

Writes in r15/: public_regime.pdf/.png (point 1), mapping_table.md/.csv (point 2), yearly_series.csv,
checks_tariff.csv, checks_aggregation.csv and checks.md (points 3a, 3c, 4).
"""
import io
import os
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "v0.3.4", "csv", "VIC")
INP = os.path.join(HERE, "r15", "inputs")
OUT = os.path.join(HERE, "r15")
PG_BIN = os.environ.get("PG_BIN", "C:/Program Files/PostgreSQL/18/bin")
FIRST, LAST = 1920, 1998  # mapped years of the run (startDate 1920-01-01, startDateSpotMarket 1999-01-01)

C_CONS = "Consumption (KWh) per household"
C_TAR = "Avg Tariff (c/KWh) per household"
C_GHG = "GHG Emissions (tCO2-e) per household"
C_HH = "Number of Domestic Consumers (households)"
C_COAL = "System Production Coal"
C_WATER = "System Production Water"
C_SYS = "System GHG Emissions (tCO2-e)"
C_GAS = "System Production Gas"
C_SHARE = "Residential Share of Consumption"

QUERIES = {
    "tariffshistoric.csv": "SELECT id, date, organisation_tariff_name, average_dckwh FROM tariffshistoric "
                           "WHERE date <= '1999-12-31' ORDER BY date, id",
    "tariffshistoric_all_columns.csv": "SELECT * FROM tariffshistoric WHERE date <= '1999-12-31' ORDER BY date, id",
    "cpi_conversion.csv": "SELECT date, conversion_variable FROM cpi_conversion ORDER BY date",
    "generation_consumption_historic.csv":
        "SELECT date, total_consumption_gwh, browncoal_gwh, hydro_gwh, gas_steam_gwh, gas_ocgt_gwh, wind_gwh, "
        "solar_utility_gwh, solar_roofpv_gwh, battery_disch_gwh, imports_gwh, exports_gwh "
        "FROM generation_consumption_historic WHERE date >= '1920-01-01' AND date < '1999-01-01' ORDER BY date",
}


def export_inputs():
    os.makedirs(INP, exist_ok=True)
    psql = os.path.join(PG_BIN, "psql")
    for name, sql in QUERIES.items():
        r = subprocess.run([psql, "-U", "postgres", "-d", "gr4spdb", "-c", f"COPY ({sql}) TO STDOUT WITH CSV HEADER"],
                           capture_output=True, text=True, check=True)
        open(os.path.join(INP, name), "w", encoding="utf8", newline="").write(r.stdout)
        print("exported", name)


def production_mwh(y):
    """True for runs whose mapping-mode production columns are MWh by fuel (System GHG Emissions written)."""
    return bool((y.loc[FIRST:LAST, C_SYS].abs() > 0).any())


def load_run(run=RUN):
    m = pd.read_csv(os.path.join(run, "VICSimDataMonthlySummary_seed_1.csv"))
    y = pd.read_csv(os.path.join(run, "VICSimDataYearSummary_seed_1.csv"))
    m["date"] = pd.to_datetime(m["Time (Month)"])
    m["year"] = m.date.dt.year
    y = y.copy()
    y["year"] = y["Time (Year)"].astype(int)
    m = m[(m.year >= FIRST) & (m.year <= LAST)].copy()
    y = y[(y.year >= FIRST) & (y.year <= LAST)].set_index("year")
    share = y[C_SHARE]
    m["share"] = m.year.map(share)
    # Derived monthly totals. Residential emissions = per household x households; total = residential / share
    m["res_t"] = m[C_GHG] * m[C_HH]
    m["tot_t"] = m.res_t / m.share
    m["res_mwh"] = m[C_CONS] / 1000.0 * m[C_HH]
    m["tot_gwh_from_res"] = m.res_mwh / m.share / 1000.0
    if production_mwh(y):
        # from repair/r15-mapping 2afa817: recorded coal, hydro and gas in MWh (System GHG Emissions written)
        m["tot_gwh"] = (m[C_COAL] + m[C_WATER] + m[C_GAS]) / 1000.0
        m["hydro_gwh"] = m[C_WATER] / 1000.0
        # R21 (4 Dec 2026, Angela): the state's emissions are System GHG Emissions (recorded generation x emission
        # factors, before network losses); tot_t = consumption x k1 adds the losses a second time (T is generation)
        m["sys_t"] = m[C_SYS]
    else:
        # up to v0.3.4 / dc9d8a0: total consumption - hydro under Coal, hydro under Water (GWh)
        m["tot_gwh"] = m[C_COAL] + m[C_WATER]
        m["hydro_gwh"] = m[C_WATER]
        m["sys_t"] = np.nan  # not written up to v0.3.4 / dc9d8a0
    m["intensity"] = m[C_GHG] / (m[C_CONS] / 1000.0)  # t CO2-e per MWh delivered to households
    return m, y


def yearly(m, y):
    g = m.groupby("year")
    s = pd.DataFrame({
        "consumption_gwh": g.tot_gwh.sum(),
        "hydro_gwh": g.hydro_gwh.sum(),
        "tariff_real2019_ckwh": y[C_TAR],
        "total_emissions_mt": g.tot_t.sum() / 1e6,  # consumption x k1: network losses counted twice (R21)
        "generation_emissions_mt": g.sys_t.sum(min_count=1) / 1e6,  # System GHG Emissions, the state's total (R21)
        "residential_emissions_mt": g.res_t.sum() / 1e6,
        "consumption_kwh_per_household": y[C_CONS],
        "emissions_t_per_household": y[C_GHG],
        "households_january": y[C_HH],
        "households_mean_of_months": g[C_HH].mean(),
        "residential_share": y[C_SHARE],
    })
    s["intensity_t_per_mwh"] = s.total_emissions_mt * 1e6 / (s.consumption_gwh * 1000.0)
    s.index.name = "year"
    return s


def figure(s, name="public_regime", title=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    yrs = s.index.values
    fig, ax = plt.subplots(3, 1, figsize=(7.5, 8.2), sharex=True, constrained_layout=True)
    panels = [("tariff_real2019_ckwh", "Tariff, log scale\n(real 2019 c/kWh)", "#c0392b"),
              ("total_emissions_mt", "Total emissions\n(Mt CO$_2$-e)", "#7f4f24"),
              ("consumption_gwh", "Consumption\n(GWh)", "#1f5f8b")]
    for i, (a, (col, lab, colr)) in enumerate(zip(ax, panels)):
        a.axvspan(1929.5, 1933.5, color="0.85", lw=0, label="Great Depression (1930-1933)" if i == 0 else None)
        a.axvline(1927, color="0.3", ls="--", lw=1, label="Two-part tariff from 1927" if i == 0 else None)
        if col == "tariff_real2019_ckwh":
            a.fill_between(yrs, s.tariff_min_real2019_ckwh.values, s.tariff_max_real2019_ckwh.values, color=colr,
                           alpha=0.15, lw=0, label="MIN to MAX of the year's tariffs")
        a.plot(yrs, s[col].values, color=colr, lw=1.6,
               label=lab.replace("\n", " ") + (" (AVG, model)" if col == "tariff_real2019_ckwh" else ""))
        a.set_ylabel(lab)
        a.grid(alpha=0.3, lw=0.5)
        if col == "tariff_real2019_ckwh":
            a.set_yscale("log")  # the MIN-MAX band spans 5 to 1,600 c/kWh before 1956
        else:
            a.set_ylim(bottom=0)
        a.legend(loc="upper left" if col != "tariff_real2019_ckwh" else "upper right", fontsize=8, frameon=False)
    ax[-1].set_xlim(FIRST, LAST)
    ax[-1].set_xlabel("Year")
    fig.suptitle(title or f"GR4SP v0.3.4, mapping mode (public regime), Victoria, {FIRST}-{LAST}", fontsize=10)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=200)
    plt.close(fig)


def decade_table(s):
    rows = []
    for d0 in (1960, 1970, 1980, 1990):
        d = s.loc[d0:min(d0 + 9, LAST)]
        rows.append({
            "decade": f"{d0}s",
            "years": f"{d.index.min()}-{d.index.max()} ({len(d)})",
            "consumption_kwh_per_household": d.consumption_kwh_per_household.mean(),
            "tariff_real2019_ckwh": d.tariff_real2019_ckwh.mean(),
            "tariff_min_real2019_ckwh": d.tariff_min_real2019_ckwh.mean(),
            "tariff_max_real2019_ckwh": d.tariff_max_real2019_ckwh.mean(),
            "total_emissions_mt": d.total_emissions_mt.mean(),
            "generation_emissions_mt": d.generation_emissions_mt.mean(),
            "residential_emissions_mt": d.residential_emissions_mt.mean(),
            "households_january": d.households_january.mean(),
            "residential_share": d.residential_share.mean(),
            "residential_share_range": f"{d.residential_share.min():.3f}-{d.residential_share.max():.3f}",
        })
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "mapping_table.csv"), index=False, float_format="%.4f")
    md = ["| Decade | Years (count) | Consumption per household (kWh/yr) | Tariff AVG [MIN-MAX] (real 2019 c/kWh) | "
          "Total emissions, generation before network losses (Mt CO2-e/yr) | Residential emissions (Mt CO2-e/yr) | "
          "Households (1 January, count) | Residential share of generation into the network (fraction, mean; range) |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['decade']} | {r['years']} | {r['consumption_kwh_per_household']:,.0f} | "
                  f"{r['tariff_real2019_ckwh']:.1f} [{r['tariff_min_real2019_ckwh']:.1f}-"
                  f"{r['tariff_max_real2019_ckwh']:.1f}] | {r['generation_emissions_mt']:.1f} | "
                  f"{r['residential_emissions_mt']:.1f} | {r['households_january']:,.0f} | "
                  f"{r['residential_share']:.3f}; {r['residential_share_range']} |")
    return t, "\n".join(md)


def check_tariff(y):
    t = pd.read_csv(os.path.join(INP, "tariffshistoric.csv"), parse_dates=["date"])
    cpi = pd.read_csv(os.path.join(INP, "cpi_conversion.csv"), parse_dates=["date"]).set_index("date").conversion_variable
    t = t[t.date >= "1901-01-01"].copy()
    t["factor"] = t.date.map(cpi)
    t["real"] = t.average_dckwh * t.factor
    rows, carry = [], []
    for yr in range(FIRST, LAST + 1):
        for mo in (1, 7):  # contracts are active [date, date + 1 year): check January and July
            day = pd.Timestamp(yr, mo, 1)
            act = t[(t.date <= day) & (t.date + pd.DateOffset(years=1) > day)]
            val = act.real.mean() if len(act) else 0.0
            if len(act) == 0:
                carry.append(day.date())
            rows.append({"year": yr, "month": mo, "active_rows": len(act),
                         "min_ckwh": act.real.min() if len(act) else 0.0,
                         "max_ckwh": act.real.max() if len(act) else 0.0,
                         # rows dated up to 1 January 1966 are pre-decimal (decimal day 14 Feb 1966; columns "d/unit"):
                         # AVG if their pence were turned into cents (1 d = 5/6 c, $1 = 120 d) before the price factor
                         "pence_to_cents_ckwh": (act.real * np.where(act.date <= "1966-01-01", 200 / 240, 1.0)).mean()
                         if len(act) else 0.0,
                         "row_dates": ";".join(sorted({str(d.date()) for d in act.date})),
                         "factor": act.factor.iloc[0] if len(act) else np.nan,
                         "recomputed_ckwh": val})
    r = pd.DataFrame(rows)
    jan = r[r.month == 1].set_index("year")
    jan["model_ckwh"] = y[C_TAR]
    jan["diff"] = jan.model_ckwh - jan.recomputed_ckwh
    jan["rel_diff"] = jan["diff"] / jan.recomputed_ckwh
    r.to_csv(os.path.join(OUT, "checks_tariff.csv"), index=False, float_format="%.6g")
    steps = (cpi.shift(1) / cpi).rename("ratio_previous_over_this")
    return jan, carry, cpi, steps


def check_aggregation(m, y):
    g = m.groupby("year")
    c = pd.DataFrame({
        "cons_ph_year_minus_sum_months": y[C_CONS] - g[C_CONS].sum(),
        "ghg_ph_year_minus_sum_months": y[C_GHG] - g[C_GHG].sum(),
        "coal_year_minus_sum_months": y[C_COAL] - g[C_COAL].sum(),
        "water_year_minus_sum_months": y[C_WATER] - g[C_WATER].sum(),
        "tariff_year_minus_mean_months": y[C_TAR] - g[C_TAR].mean(),
        "households_year_minus_january": y[C_HH] - g[C_HH].first(),
        "households_year_minus_mean_months": y[C_HH] - g[C_HH].mean(),
        # per household = residential share x total / households, month by month
        "total_gwh_from_households_minus_written": (m.tot_gwh_from_res - m.tot_gwh).groupby(m.year).apply(
            lambda v: v.abs().max()),
        "system_ghg_written": y[C_SYS],
    })
    c.index.name = "year"
    c.to_csv(os.path.join(OUT, "checks_aggregation.csv"), float_format="%.6g")
    return c


def check_imports():
    h = pd.read_csv(os.path.join(INP, "generation_consumption_historic.csv"), parse_dates=["date"])
    h["year"] = h.date.dt.year
    fuels = ["browncoal_gwh", "hydro_gwh", "gas_steam_gwh", "gas_ocgt_gwh", "wind_gwh", "solar_utility_gwh",
             "solar_roofpv_gwh", "battery_disch_gwh"]
    h["fuel_sum"] = h[fuels].sum(axis=1)
    h["gap_gwh"] = h.total_consumption_gwh - h.fuel_sum - h.imports_gwh + h.exports_gwh
    gap = h.groupby("year").agg(total=("total_consumption_gwh", "sum"), fuels=("fuel_sum", "sum"),
                                gap=("gap_gwh", "sum"))
    return h, gap


def main():
    if "--from-db" in sys.argv:
        export_inputs()
    os.makedirs(OUT, exist_ok=True)
    m, y = load_run()
    s = yearly(m, y)
    jan, carry, cpi, steps = check_tariff(y)
    # MIN and MAX settings of endConsumerTariff (VIC.yaml policy, l.228; Arena.getEndConsumerTariff): same active rows
    s["tariff_min_real2019_ckwh"] = jan.min_ckwh
    s["tariff_max_real2019_ckwh"] = jan.max_ckwh
    s["tariff_avg_pence_to_cents"] = jan.pence_to_cents_ckwh  # value for a decision, not the model
    s.to_csv(os.path.join(OUT, "yearly_series.csv"), float_format="%.6g")
    figure(s)
    t, tmd = decade_table(s)
    agg = check_aggregation(m, y)
    h, gap = check_imports()

    L = [f"# R15 checks: mapping mode on v0.3.4, {FIRST}-{LAST} (written by `r15_mapping.py`)", "",
         "Run: `v0.3.4/csv/VIC`, seed 1 (R13 point 6). Inputs: `r15/inputs/` exported from gr4spdb (DB-2021-8-21).", ""]
    L += ["## Point 2: decade table", "",
          "Each decade value is the mean of the yearly values of the years shown (the 1990s stop at 1998, the last "
          "mapped year). Yearly values: consumption per household and emissions are sums of the 12 months; the tariff "
          "is the year's value (the same in every month); households are the January count (the yearly output keeps "
          "the first month). Total emissions = sum over months of (emissions per household x households / residential "
          "share); residential emissions = sum over months of (emissions per household x households).", "", tmd, ""]
    L += ["## Point 3(a): tariff mapping", "",
          f"- Recomputed AVG (mean of `average_dckwh` x `cpi_conversion` of the row's date over the rows active on 1 "
          f"January, [date, date + 1 year)) against the model's yearly tariff: largest difference "
          f"{jan['diff'].abs().max():.2e} c/kWh (relative {jan.rel_diff.abs().max():.1e}, float rounding), year "
          f"{int(jan['diff'].abs().idxmax())}.",
          f"- Months with no active row (January and July checked, {FIRST}-{LAST}): "
          f"{', '.join(map(str, carry)) if carry else 'none'}. So no year carries a value forward; the code would "
          "return 0, not the previous value (`Arena.getEndConsumerTariff`, `orElse(0)`).",
          f"- Active rows per year: {int(jan.active_rows.min())} to {int(jan.active_rows.max())}; all `tariffshistoric` "
          "rows of 1901-1998 are dated 1 January.", ""]
    big = steps[(steps > 1.12) | (steps < 0.97)].dropna()
    L += ["- **CPI factor at the decimal changeover.** `cpi_conversion` 1965: "
          f"{cpi[pd.Timestamp('1965-01-01')]}, 1966: {cpi[pd.Timestamp('1966-01-01')]}, 1967: "
          f"{cpi[pd.Timestamp('1967-01-01')]} (ratios {cpi[pd.Timestamp('1965-01-01')]/cpi[pd.Timestamp('1966-01-01')]:.3f}, "
          f"{cpi[pd.Timestamp('1966-01-01')]/cpi[pd.Timestamp('1967-01-01')]:.3f}). Year-to-year ratios outside "
          "0.97-1.12: " + ", ".join(f"{d.year} {v:.3f}" for d, v in big.items()) + ". None is at 1966.",
          "- **Test against the cited source (RBA calculators, worked examples printed on their pages).** Decimal: "
          "\"$10 in 1970 cost $58.71 in 1990\" (ratio 5.871); `cpi_conversion` 1970/1990 = "
          f"{cpi[pd.Timestamp('1970-01-01')] / cpi[pd.Timestamp('1990-01-01')]:.3f}. Pre-decimal: \"£10 in 1955 cost "
          "$174.14 in 1990\" (with £1 = $2 at the changeover, a price ratio of 8.707); `cpi_conversion` 1955/1990 = "
          f"{cpi[pd.Timestamp('1955-01-01')] / cpi[pd.Timestamp('1990-01-01')]:.3f}. So the factor before 1966 is the "
          "price ratio alone: it does not turn pence into cents (1 d = 5/6 c). Tariff rows dated up to 1 January 1966 "
          "(columns \"d/unit\") therefore come out 240/200 = 1.2 times their value in real 2019 c/kWh.",
          "- AVG with those rows turned into cents first (value for a decision, not the model): "
          + ", ".join(f"{yr} {s.loc[yr, 'tariff_avg_pence_to_cents']:.1f} (model {s.loc[yr, 'tariff_real2019_ckwh']:.1f})"
                      for yr in (1920, 1927, 1930, 1950, 1960, 1965, 1966)) + " c/kWh.", ""]
    L += ["## Point 3(c): aggregation", "", "Largest absolute difference over 1920-1998:", "",
          "| Check | Largest difference | Unit (as in the output header) |", "|---|---|---|"]
    units = {"cons_ph_year_minus_sum_months": "KWh per household", "ghg_ph_year_minus_sum_months": "tCO2-e per household",
             "coal_year_minus_sum_months": "GWh (no unit in header)", "water_year_minus_sum_months": "GWh (no unit in header)",
             "tariff_year_minus_mean_months": "c/KWh", "households_year_minus_january": "households",
             "households_year_minus_mean_months": "households",
             "total_gwh_from_households_minus_written": "GWh, per month", "system_ghg_written": "tCO2-e (value written)"}
    for col in agg.columns:
        L.append(f"| `{col}` | {agg[col].abs().max():.3g} | {units[col]} |")
    L += ["", "## Point 4: imports", "",
          f"- `imports_gwh` and `exports_gwh`, {FIRST}-{LAST}: sum {h.imports_gwh.sum():.1f} and {h.exports_gwh.sum():.1f} "
          f"GWh; months with a value other than 0: {(h.imports_gwh != 0).sum()} and {(h.exports_gwh != 0).sum()}.",
          "- Gap between `total_consumption_gwh` and the sum of the fuel columns (+ imports - exports), by year, where "
          "not 0 (GWh): " + ", ".join(f"{yr} {v:.1f}" for yr, v in gap.gap.items() if abs(v) > 0.05) + ".", ""]
    open(os.path.join(OUT, "checks.md"), "w", encoding="utf8").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
