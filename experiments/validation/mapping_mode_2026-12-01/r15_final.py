"""R15 points 2-4 on the final run (2 Dec 2026): decade table and verification checks, fixes + AES.

Final run: r15_fixes/release (branch repair/r15-mapping 2afa817: tariffs before 14 Feb 1966 x 5/6; each fuel's
recorded generation counted once; recorded gas matched by historicGasFuels "gas"; 1990-1998 consumption from the table
consumption_aes_vic, AES 2020 Table F; mapping-mode production by fuel in MWh and System GHG Emissions written). Classes
and settings: untracked copies r15_fixes/cls_release and r15_fixes/settings_release of 2afa817. Seed 1, 1920-01-01 to
2000-01-01; mapped years 1920-1998. (Before 2 Dec evening the same checks ran on r15_fixes/gas_any_aes, dc9d8a0: the
same values; r15_table_check.md and the output-format change only.)

Verification in Angela's sense (REPO_REQUESTS R15): each check recomputes the method from the database tables and the
settings files, not from the Java code, and reports the largest difference from the model output. No outside record.

Inputs (r15/inputs/): the database exports of r15_mapping.py --from-db and r15_emissions.py --from-db (DB-2021-8-21),
and consumption_aes_VIC.csv (copied from the run's settings, = simulationSettings/consumption_aes_VIC.csv of dc9d8a0),
which replaces total, brown coal, hydro and gas of 1990-1998 as LoadData.historicConsumptionOverride does.

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_final.py [--run RUN_DIR]
  --run RUN_DIR  (v0.3.6) check a run of mapping_mode_run.py instead of r15_fixes/release; export the inputs first
                 (export_inputs.py)
Writes r15/final/: yearly_series.csv, mapping_table.csv, checks_tariff.csv, checks_aggregation.csv,
emissions_check.csv (monthly), emissions_by_year.csv, worked_years.csv, checks.md.
"""
import os
import shutil
import sys
import warnings

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r15_emissions as em  # noqa: E402  units(), losses()
import r15_fixes as fx  # noqa: E402  hand_k1(), FUELS, GAS_COLS
import r15_mapping as rm  # noqa: E402  load_run(), yearly(), decade_table(), check_aggregation()

warnings.filterwarnings("ignore", "This pattern is interpreted as a regular expression")
if "--run" in sys.argv:
    # v0.3.6: a run of mapping_mode_run.py; the settings the checks read are the run's copy
    RUN = os.path.abspath(sys.argv[sys.argv.index("--run") + 1])
    em.SET = os.path.join(RUN, "simulationSettings")
else:
    RUN = fx.run("release", "gas", cls="cls_release", settings="settings_release")
INP = os.path.join(HERE, "r15", "inputs")
OUT = os.path.join(HERE, "r15", "final")
FIRST, LAST = rm.FIRST, rm.LAST
GAS = "gas"
DECIMAL_DAY = pd.Timestamp("1966-02-14")
AES = os.path.join(INP, "consumption_aes_VIC.csv")


def inputs():
    if not os.path.exists(AES):
        shutil.copy(os.path.join(RUN, "simulationSettings", "consumption_aes_VIC.csv"), AES)
    h = pd.read_csv(os.path.join(INP, "generation_consumption_historic.csv"), parse_dates=["date"])
    h = h[(h.date.dt.year >= FIRST) & (h.date.dt.year <= LAST)].set_index("date")
    o = pd.read_csv(AES, comment="#", parse_dates=["date"]).set_index("date")
    h["source"] = "database"
    for col in ("total_consumption_gwh", "browncoal_gwh", "hydro_gwh", "gas_ocgt_gwh", "gas_steam_gwh"):
        h.loc[o.index, col] = o[col]
    h.loc[o.index, "source"] = "consumption_aes_VIC.csv"
    return h, o


def tariffs(y):
    t = pd.read_csv(os.path.join(INP, "tariffshistoric.csv"), parse_dates=["date"])
    cpi = pd.read_csv(os.path.join(INP, "cpi_conversion.csv"), parse_dates=["date"]).set_index("date").conversion_variable
    t = t[t.date >= "1901-01-01"].copy()
    t["factor"] = t.date.map(cpi)
    t["pence_to_cents"] = np.where(t.date < DECIMAL_DAY, 5 / 6, 1.0)
    t["real"] = t.average_dckwh * t.factor * t.pence_to_cents
    rows, empty = [], []
    for yr in range(FIRST, LAST + 1):
        for mo in (1, 7):
            day = pd.Timestamp(yr, mo, 1)
            a = t[(t.date <= day) & (t.date + pd.DateOffset(years=1) > day)]
            if a.empty:
                empty.append(day.date())
            rows.append({"year": yr, "month": mo, "active_rows": len(a), "row_dates": ";".join(sorted({str(d.date()) for d in a.date})),
                         "cpi_factor": a.factor.iloc[0] if len(a) else np.nan,
                         "pence_to_cents": a.pence_to_cents.iloc[0] if len(a) else np.nan,
                         "min_ckwh": a.real.min() if len(a) else 0.0, "max_ckwh": a.real.max() if len(a) else 0.0,
                         "recomputed_avg_ckwh": a.real.mean() if len(a) else 0.0})
    r = pd.DataFrame(rows)
    jan = r[r.month == 1].set_index("year").copy()
    jan["model_ckwh"] = y[rm.C_TAR]
    jan["diff_ckwh"] = jan.model_ckwh - jan.recomputed_avg_ckwh
    r.to_csv(os.path.join(OUT, "checks_tariff.csv"), index=False, float_format="%.6g")
    return jan, empty


FIXED_CHARGES = ("Charge_per_room", "Minimum_charge", "Standing_charge")


def variable_part(jan):
    """average_dckwh against the mean of the row's per-unit columns (fixed charges left out), and the AVG without
    fixed charges, using the same rows, factors and pence rule as the model."""
    t = pd.read_csv(os.path.join(INP, "tariffshistoric_all_columns.csv"), parse_dates=["date"], encoding="utf-8-sig")
    cpi = pd.read_csv(os.path.join(INP, "cpi_conversion.csv"), parse_dates=["date"]).set_index("date").conversion_variable
    meta = ["id", "casestudy_area", "casestudy_area_code", "date", "organisation_tariff_name", "average_dckwh"]
    fixed = [c for c in t.columns if any(k in c for k in FIXED_CHARGES)]
    var = [c for c in t.columns if c not in meta + fixed]
    X = t[var].apply(pd.to_numeric, errors="coerce")
    F = t[fixed].apply(pd.to_numeric, errors="coerce")
    t["mean_per_unit"] = X.mean(axis=1)
    t["mean_with_fixed"] = pd.concat([X, F], axis=1).mean(axis=1)
    t["has_fixed"] = F.notna().any(axis=1)
    t["matches_per_unit"] = (t.average_dckwh - t.mean_per_unit).abs() <= 1e-6 * t.average_dckwh.abs().clip(lower=1)
    t["matches_with_fixed"] = (t.average_dckwh - t.mean_with_fixed).abs() <= 1e-6 * t.average_dckwh.abs().clip(lower=1)
    t = t[t.date >= "1901-01-01"].copy()
    t["k"] = t.date.map(cpi) * np.where(t.date < DECIMAL_DAY, 5 / 6, 1.0)
    rows = []
    for yr in range(FIRST, LAST + 1):
        day = pd.Timestamp(yr, 1, 1)
        a = t[(t.date <= day) & (t.date + pd.DateOffset(years=1) > day)]
        rows.append({"year": yr, "avg_model_rule_ckwh": (a.average_dckwh * a.k).mean(),
                     "avg_per_unit_only_ckwh": (a.mean_per_unit * a.k).mean(),
                     "rows_with_fixed_in_average": int((~a.matches_per_unit).sum())})
    v = pd.DataFrame(rows).set_index("year")
    v["model_ckwh"] = jan.model_ckwh
    t.drop(columns=["k"]).to_csv(os.path.join(OUT, "checks_tariff_columns.csv"), index=False, float_format="%.6g")
    v.to_csv(os.path.join(OUT, "checks_tariff_variable_part.csv"), float_format="%.6g")
    return t, fixed, v


def fixed_terms(day, row, g, loss_at):
    """Every term of k_1 under the fixed rule for one month, by fuel and SPM (units: GWh, MW, t CO2-e/MWh)."""
    act = g[(g.start <= day) & (g.end > day)]
    T = sum(row[c] for c in em.FUELS) + row["exports_gwh"]
    groups = [(fuel, row[col], act[act.fuel_type.str.lower() == fuel.lower()]) for col, fuel in fx.FUELS.items()]
    groups.append((f'gas, pattern "{GAS}"', sum(row[c] for c in fx.GAS_COLS),
                   act[act.fuel_type.str.contains(GAS, case=False, regex=True)]))
    terms, e, gen_t = [], {9: 0.0, 5: 0.0, 6: 0.0}, 0.0
    for fuel, G, u in groups:
        if G <= 0:
            continue
        Csys = u.nameplate_capacity_mw.sum()
        efsys = (u.nameplate_capacity_mw * u.ef).sum() / Csys if Csys > 0 else 0.0
        gen_t += efsys * G * 1000
        t = {"fuel": fuel, "G_gwh": G, "C_system_mw": Csys, "EFbar_system_t_per_mwh": efsys}
        for s in (9, 5, 6):
            us = u[u.spm == s]
            w = (us.nameplate_capacity_mw * us.ef).sum() / Csys if Csys > 0 else 0.0
            t[f"C_spm{s}_mw"] = us.nameplate_capacity_mw.sum()
            t[f"sumCEF_spm{s}_over_Csystem"] = w
            e[s] += w * G * 1000
        terms.append(t)
    spm_t = sum(e.values())
    e = {s: v / (T * 1000) if T > 0 else 0.0 for s, v in e.items()}
    l = {s: loss_at(s, day) for s in (1, 6, 5, 7, 9)}
    f6 = 1 / (1 - l[1]) / (1 - l[6])
    f5 = f6 / (1 - l[5])
    f9 = f5 / (1 - l[7]) / (1 - l[9])
    k1 = e[9] * f9 + e[5] * f5 + e[6] * f6
    k = {"T_gwh": T, "e9": e[9], "e5": e[5], "e6": e[6], "l9": l[9], "l7": l[7], "l5": l[5], "l6": l[6], "l1": l[1],
         "f9": f9, "f5": f5, "f6": f6, "k1": k1, "spm_sum_t": spm_t, "generation_t": gen_t}
    return terms, k


def main():
    os.makedirs(OUT, exist_ok=True)
    rm.OUT = OUT  # decade_table() and check_aggregation() write here
    h, o = inputs()
    m, y = rm.load_run(os.path.join(RUN, "csv", "VIC"))
    s = rm.yearly(m, y)
    jan, empty = tariffs(y)
    s["tariff_min_real2019_ckwh"] = jan.min_ckwh
    s["tariff_max_real2019_ckwh"] = jan.max_ckwh

    # emissions by hand, every month
    g = em.units()
    loss_at = em.losses()
    mm = m.set_index("date")
    rows = []
    for day, r in h.iterrows():
        _, k = fixed_terms(day, r, g, loss_at)
        model_k1 = mm.loc[day, "intensity"]
        rows.append({"date": day.date(), "year": day.year, "source": r.source, "total_consumption_gwh": r.total_consumption_gwh,
                     "model_total_gwh": mm.loc[day, "tot_gwh"], **k, "model_k1": model_k1,
                     "hand_total_t": r.total_consumption_gwh * 1000 * k["k1"],
                     "model_total_t_from_share": mm.loc[day, "tot_t"]})
    d = pd.DataFrame(rows)
    d["diff_k1"] = d.k1 - d.model_k1
    d["spm_minus_generation_t"] = d.spm_sum_t - d.generation_t
    d.to_csv(os.path.join(OUT, "emissions_check.csv"), index=False, float_format="%.6g")
    by = d.groupby("year").agg(consumption_gwh=("total_consumption_gwh", "sum"), hand_total_t=("hand_total_t", "sum"),
                               model_total_t=("model_total_t_from_share", "sum"), generation_t=("generation_t", "sum"))
    by["intensity_t_per_mwh"] = by.hand_total_t / (by.consumption_gwh * 1000)
    by["loss_uplift"] = by.hand_total_t / by.generation_t
    for col, fuel in (("browncoal_gwh", "brown_coal_gwh"), ("hydro_gwh", "hydro_gwh")):
        by[fuel] = h.groupby(h.index.year)[col].sum()
    by["gas_gwh"] = h.groupby(h.index.year)[list(fx.GAS_COLS)].sum().sum(axis=1)
    by.to_csv(os.path.join(OUT, "emissions_by_year.csv"), float_format="%.6g")
    s["total_emissions_k1_mt"] = by.hand_total_t / 1e6
    s.to_csv(os.path.join(OUT, "yearly_series.csv"), float_format="%.6g")

    # worked years (January terms), 1930, 1960, 1990
    W, wrows = [], []
    for yr in (1930, 1960, 1990):
        day = pd.Timestamp(yr, 1, 1)
        terms, k = fixed_terms(day, h.loc[day], g, loss_at)
        for t in terms:
            wrows.append({"year": yr, **t})
        W += [f"### {yr}", "", f"January {yr} (each month is computed the same way; the year sums 12 months). "
              f"Inputs: {h.loc[day, 'source']}.", "",
              "| Fuel | G (GWh) | C system (MW) | EFbar system (t CO2-e/MWh) | C in SPM 9 / 5 / 6 (MW) | "
              "sum C x EF in SPM s / C system, s = 9 / 5 / 6 (t CO2-e/MWh) |", "|---|---|---|---|---|---|"]
        for t in terms:
            W.append(f"| {t['fuel']} | {t['G_gwh']:,.2f} | {t['C_system_mw']:,.1f} | {t['EFbar_system_t_per_mwh']:.4f} | "
                     f"{t['C_spm9_mw']:,.1f} / {t['C_spm5_mw']:,.1f} / {t['C_spm6_mw']:,.1f} | "
                     f"{t['sumCEF_spm9_over_Csystem']:.4f} / {t['sumCEF_spm5_over_Csystem']:.4f} / "
                     f"{t['sumCEF_spm6_over_Csystem']:.4f} |")
        mk = mm.loc[day, "intensity"]
        yb = by.loc[yr]
        W += ["", "| Term | Value | Unit |", "|---|---|---|",
              f"| T (sum of fuels + exports) | {k['T_gwh']:,.2f} | GWh |",
              f"| e9, e5, e6 | {k['e9']:.4f}, {k['e5']:.4f}, {k['e6']:.4f} | t CO2-e/MWh |",
              f"| SPM emissions summed (e9 + e5 + e6) x T | {k['spm_sum_t']:,.0f} | t CO2-e |",
              f"| Generation emissions, sum over fuels of EFbar system x G | {k['generation_t']:,.0f} | t CO2-e |",
              f"| l9, l7, l5, l6, l1 | {k['l9']}, {k['l7']}, {k['l5']}, {k['l6']}, {k['l1']} | fraction |",
              f"| loss factors f9, f5, f6 | {k['f9']:.4f}, {k['f5']:.4f}, {k['f6']:.4f} | ratio |",
              f"| k1 by hand | {k['k1']:.6f} | t CO2-e/MWh |", f"| k1 model | {mk:.6f} | t CO2-e/MWh |", "",
              f"Year {yr}: consumption {yb.consumption_gwh:,.1f} GWh; total emissions (consumption x k1, months summed) "
              f"{yb.hand_total_t / 1e6:.3f} Mt CO2-e (model, residential / share: {yb.model_total_t / 1e6:.3f}); "
              f"generation emissions {yb.generation_t / 1e6:.3f} Mt CO2-e; ratio {yb.loss_uplift:.4f}.", ""]
    pd.DataFrame(wrows).to_csv(os.path.join(OUT, "worked_years.csv"), index=False, float_format="%.6g")

    t, tmd = rm.decade_table(s)
    agg = rm.check_aggregation(m, y)
    # consumption written by the model against the inputs it maps
    cons_diff = (d.model_total_gwh - d.total_consumption_gwh).abs()
    # R17 point 4 (2afa817): production by fuel (MWh) and System GHG Emissions written in mapping mode
    mi = m.set_index("date")
    out_rows = {
        "System Production Coal (MWh) - recorded brown coal x 1000": (mi[rm.C_COAL] - h.browncoal_gwh * 1000).abs(),
        "System Production Water (MWh) - recorded hydro x 1000": (mi[rm.C_WATER] - h.hydro_gwh * 1000).abs(),
        "System Production Gas (MWh) - recorded gas x 1000": (mi[rm.C_GAS] - h[list(fx.GAS_COLS)].sum(axis=1) * 1000).abs(),
        "System GHG Emissions (t CO2-e) - generation emissions by hand": (
            mi[rm.C_SYS] - d.set_index(pd.to_datetime(d.date)).generation_t).abs(),
    }
    sys_rel = ((mi[rm.C_SYS] - d.set_index(pd.to_datetime(d.date)).generation_t).abs() / mi[rm.C_SYS]).max()
    sys_year = y[rm.C_SYS] / 1e6

    # imports and the fuel gap on the inputs the run maps
    fuels = list(em.FUELS)
    gap = (h.total_consumption_gwh - h[fuels].sum(axis=1) - h.imports_gwh + h.exports_gwh).groupby(h.index.year).sum()

    # emission factors of the units active in 1920-1998
    act = g[(g.start < pd.Timestamp(LAST + 1, 1, 1)) & (g.end > pd.Timestamp(FIRST, 1, 1))]
    ef = act.groupby(["fuel_type", "ef", "ef_source"]).agg(units=("asset_id", "count"),
                                                           mw=("nameplate_capacity_mw", "sum")).reset_index()

    L = [f"# R15 checks on the final run, {FIRST}-{LAST} (written by `r15_final.py`)", "",
         "Run: `r15_fixes/release`, branch `repair/r15-mapping` 2afa817 (pence to cents before 14 Feb 1966; each "
         "fuel counted once; `historicGasFuels: \"gas\"`; 1990-1998 consumption from the table `consumption_aes_vic`; "
         "mapping-mode production by fuel in MWh and `System GHG Emissions` written), seed 1. Inputs: `r15/inputs/` "
         "(gr4spdb, DB-2021-8-21; 1990-1998 replaced from `consumption_aes_VIC.csv`, the same rows as the table).", "",
         "## Point 2: decade table", "",
         "Each decade value is the mean of the yearly values of the years shown (the 1990s stop at 1998). Yearly values: "
         "consumption per household and emissions are sums of the 12 months; the tariff is the year's value (the same in "
         "every month); households are the January count. Total emissions = `System GHG Emissions` summed over the "
         "months: recorded generation by fuel x emission factors, before network losses (R21, Angela, 4 Dec 2026; up to "
         "then consumption x k1, which counts the losses twice as the consumption input is generation entering the "
         "network); residential emissions = sum over months of (emissions per household x households), i.e. household "
         "(delivered) consumption x k1. The residential share is residential consumption / generation into the network.",
         "", tmd, "",
         f"- Consumption x k1 (months summed) against emissions per household x households / share: largest yearly "
         f"difference {(s.total_emissions_k1_mt - s.total_emissions_mt).abs().max():.2e} Mt CO2-e. Consumption x k1 / "
         f"`System GHG Emissions`: {(s.total_emissions_mt / s.generation_emissions_mt).min():.3f} to "
         f"{(s.total_emissions_mt / s.generation_emissions_mt).max():.3f} (the losses counted twice; not used).",
         "- Residential share: configuration key `domesticConsumptionPercentage: 0.3` (VIC.yaml, `consumers` block; "
         "comment: \"Percentage of Total Consumption that corresponds to residential consumption\"). Present in the first "
         "commit of the repository (6dbb43d, 6 Sep 2022) with no source in the comment, the git history or INPUTS.md: an "
         "assumption. It applies to 1920-1972. From 1973 (`residentialConsumptionFile: residential_electricity_VIC.csv`, "
         "AES 2020 Table F3 from FY1974, since ba91d80) the share is the recorded residential use over the model's total "
         "consumption, the same in every month of a year: "
         + ", ".join(f"{yr} {s.loc[yr, 'residential_share']:.3f}" for yr in (1972, 1973, 1980, 1990, 1997, 1998))
         + ".", ""]
    L += ["## Point 3(a): tariff mapping", "",
          f"- AVG recomputed (mean over the rows active on 1 January, [date, date + 1 year), of `average_dckwh` x "
          f"`cpi_conversion` of the row's date x 5/6 for rows dated before 14 Feb 1966) against the model: largest "
          f"difference {jan.diff_ckwh.abs().max():.2e} c/kWh (relative {(jan.diff_ckwh / jan.recomputed_avg_ckwh).abs().max():.1e}).",
          f"- Pence to cents: factor 5/6 on the rows of {int(jan[jan.pence_to_cents < 1].index.min())}-"
          f"{int(jan[jan.pence_to_cents < 1].index.max())}, 1 from {int(jan[jan.pence_to_cents == 1].index.min())}.",
          f"- Months with no active row (January and July, {FIRST}-{LAST}): {', '.join(map(str, empty)) or 'none'}; "
          "so no year carries a value forward.",
          f"- Active rows per year: {int(jan.active_rows.min())}-{int(jan.active_rows.max())}.", ""]
    tc, fixed, vp = variable_part(jan)
    early, late = tc[tc.date.dt.year < 1927], tc[(tc.date.dt.year >= 1927) & (tc.date.dt.year <= LAST)]
    odd = late[~late.matches_per_unit]
    hit = vp[vp.rows_with_fixed_in_average > 0]
    L += ["### Variable part from 1927 (`average_dckwh` against the tariff columns)", "",
          f"Fixed-charge columns: {', '.join(f'`{c}`' for c in fixed)}; every other tariff column is a per-unit "
          "charge (d/unit or c/kWh). `average_dckwh` is a database column (no Java computes it).", "",
          f"- Rows dated 1901-1926: {len(early)}; `average_dckwh` = mean of the row's per-unit columns in "
          f"{int(early.matches_per_unit.sum())}.",
          f"- Rows dated 1927-{LAST}: {len(late)}; mean of the per-unit columns in {int(late.matches_per_unit.sum())} "
          f"(of them {int((late.matches_per_unit & late.has_fixed).sum())} rows hold a fixed charge that is left out). "
          f"In the other {len(odd)} rows the mean also takes the fixed charge `{fixed[1]}` "
          f"(a $ per quarter value; all {int(odd.matches_with_fixed.sum())} match with it): "
          + "; ".join(f"{n} ({int(gr.date.dt.year.min())}-{int(gr.date.dt.year.max())}, {len(gr)} rows)"
                      for n, gr in odd.groupby("organisation_tariff_name")) + ".",
          f"- Years whose AVG holds such rows: {', '.join(str(i) for i in hit.index)}. AVG as the model maps it, and "
          "with the per-unit columns only (value for a decision, not the model), real 2019 c/kWh: "
          + ", ".join(f"{yr} {r.avg_model_rule_ckwh:.2f} vs {r.avg_per_unit_only_ckwh:.2f}" for yr, r in hit.iterrows())
          + f". AVG as the model maps it against the model's tariff: largest difference "
          f"{(vp.avg_model_rule_ckwh - vp.model_ckwh).abs().max():.2e} c/kWh. Files: `checks_tariff_columns.csv`, "
          "`checks_tariff_variable_part.csv`.", ""]
    L += ["## Point 3(b): emissions by hand", "",
          "Fixed rule: e_s = sum over fuels of [sum over the fuel's units in SPM s of C x EF / sum over all its active "
          "units of C] x G_f / T; k1 = e9 f9 + e5 f5 + e6 f6 with f9 = 1/[(1-l9)(1-l7)(1-l5)(1-l6)(1-l1)], f5 = "
          "1/[(1-l5)(1-l6)(1-l1)], f6 = 1/[(1-l6)(1-l1)]. Units from `generationassets` with `generator_corrections.csv`; "
          "EF from VIC.yaml by fuel and start year, overridden by `generator_parameters_VIC.csv`; losses from "
          "`network_losses_VIC.csv` (SPM 9 none: 0).", "",
          f"- k1 by hand against the model's (emissions per household / consumption per household) in every month "
          f"{FIRST}-{LAST}: largest difference {d.diff_k1.abs().max():.2e} t CO2-e/MWh (relative "
          f"{(d.diff_k1 / d.model_k1).abs().max():.1e}), {d.loc[d.diff_k1.abs().idxmax(), 'date']}.",
          f"- SPM emissions add up to the state's generation emissions (sum over fuels of system EFbar x G) in every "
          f"month: largest difference {d.spm_minus_generation_t.abs().max():.2e} t CO2-e.",
          f"- Total emissions (consumption x k1) / generation emissions, by year: {by.loss_uplift.min():.4f} to "
          f"{by.loss_uplift.max():.4f} (the loss factors).",
          f"- Implied intensity (total emissions / consumption), every mapped year: {by.intensity_t_per_mwh.min():.3f} "
          f"({int(by.intensity_t_per_mwh.idxmin())}) to {by.intensity_t_per_mwh.max():.3f} "
          f"({int(by.intensity_t_per_mwh.idxmax())}) t CO2-e/MWh. Table: `emissions_by_year.csv`.", ""] + W
    L += ["### Implied intensity, selected years", "",
          "| Year | Intensity (t CO2-e/MWh) | Total emissions (Mt CO2-e) | Consumption (GWh) | Brown coal (GWh) | "
          "Hydro (GWh) | Gas (GWh) |", "|---|---|---|---|---|---|---|"]
    for yr in (1920, 1925, 1930, 1935, 1940, 1945, 1950, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990, 1995, 1998):
        b = by.loc[yr]
        L.append(f"| {yr} | {b.intensity_t_per_mwh:.3f} | {b.hand_total_t / 1e6:.2f} | {b.consumption_gwh:,.0f} | "
                 f"{b.brown_coal_gwh:,.0f} | {b.hydro_gwh:,.0f} | {b.gas_gwh:,.0f} |")
    L += ["", "### Emission factors of the units active in 1920-1998", "",
          "| Fuel | EF (t CO2-e/MWh) | Source | Units (count) | Capacity (MW) |", "|---|---|---|---|---|"]
    for _, r in ef.iterrows():
        L.append(f"| {r.fuel_type} | {r.ef:g} | {r.ef_source} | {r.units} | {r.mw:,.1f} |")
    units = {"cons_ph_year_minus_sum_months": "KWh per household", "ghg_ph_year_minus_sum_months": "tCO2-e per household",
             "coal_year_minus_sum_months": "MWh (no unit in header)", "water_year_minus_sum_months": "MWh (no unit in header)",
             "tariff_year_minus_mean_months": "c/KWh", "households_year_minus_january": "households",
             "households_year_minus_mean_months": "households",
             "total_gwh_from_households_minus_written": "GWh, per month",
             "system_ghg_written": "tCO2-e (yearly value written; not a difference)"}
    L += ["", "## Point 3(c): aggregation", "", f"Largest absolute difference over {FIRST}-{LAST}:", "",
          "| Check | Largest difference | Unit (as in the output header) |", "|---|---|---|"]
    for col in agg.columns:
        if col == "system_ghg_written":
            continue
        L.append(f"| `{col}` | {agg[col].abs().max():.3g} | {units[col]} |")
    L.append(f"| consumption written (System Production Coal + Water + Gas) minus the inputs mapped | {cons_diff.max():.3g} | "
             "GWh, per month |")
    L += ["", "### Output columns of mapping mode (R17 point 4)", "",
          "| Check, every month 1920-1998 | Largest absolute difference | Unit |", "|---|---|---|"]
    for k, v in out_rows.items():
        L.append(f"| {k} | {v.max():.3g} | {k.split('(')[1].split(')')[0]} |")
    L += ["", f"`System GHG Emissions` written vs generation emissions by hand: relative {sys_rel:.1e}. Yearly values "
          "(Mt CO2-e): " + ", ".join(f"{yr} {sys_year.loc[yr]:.2f}" for yr in (1920, 1930, 1960, 1990, 1998)) + "."]
    L += ["", "## Point 4: imports", "",
          f"- `imports_gwh` and `exports_gwh` of the inputs mapped, {FIRST}-{LAST}: sum {h.imports_gwh.sum():.1f} and "
          f"{h.exports_gwh.sum():.1f} GWh; months not 0: {(h.imports_gwh != 0).sum()} and {(h.exports_gwh != 0).sum()}. "
          "So no import term enters k1 (the import intensities 0.78 NSW and 0.84 SA t/MWh touch no value of the figure "
          "or the table); share of emissions from imports: 0 in every year.",
          "- Gap between total consumption and the fuel columns (+ imports - exports), by year, where not 0 (GWh): "
          + (", ".join(f"{yr} {v:.1f}" for yr, v in gap.items() if abs(v) > 0.05) or "none") + ".", ""]
    open(os.path.join(OUT, "checks.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
