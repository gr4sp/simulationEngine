"""R15 point 3(b): mapping-mode emissions recomputed by hand from the database tables and the settings files.

Method, as the thesis states it (ch. 3, Eq. 3.3-3.5; appendix A.2 "Test Cases", printed pp. 290-293) and as v0.3.4 codes it
(Spm.computeIndicators, Generation.computeGenEmissionIntensity, LoadData.createSpm):

  E = c x k_1                                     household emissions (t) = household consumption (MWh) x intensity
  k_s = 1/(1 - l_s) x [ p_s x e_s + sum over SPMs n inside s of k_n ]
  e_s = sum_f EFbar_{f,s} x G_f / T               (0 when no fuel of the month has a unit of that fuel in s)
  EFbar_{f,s} = sum_i C_i EF_i / sum_i C_i        over the units of fuel f active in s (capacity weights, before the market)
  p_s = C(s) / C(s and every SPM inside it)       capacity of the units in s over the capacity of s and below
  G_f, T = recorded monthly GWh of fuel f and their sum (+ exports), generation_consumption_historic

SPM chain (spm table, Gr4spSim l.607, LoadData.createSpm l.2372-2424): households sit in SPM 1, which holds 6 (400 V),
which holds 5 (distribution), which holds 7 (transmission), which holds 9 (large units). Units by nameplate: SPM 9
>= 30 MW, SPM 5 0.1-30 MW, SPM 6 < 0.1 MW. Losses: network_losses_VIC.csv by SPM and date (SPM 9 has no row and no
network asset: 0). Fuel columns are matched to units by the exact fuel name (brown coal -> "Brown Coal", hydro ->
"Water", gas -> "Gas", wind -> "Wind", solar -> "Solar", battery -> "Battery"); imports at (0.78 + 0.84)/2 t/MWh only if
the month has emissions (imports are 0 in 1920-1998).

Units come from generationassets (VIC), with generator_corrections.csv applied and end = closure_date or else
expected_closure_date; emission factors from VIC.yaml (type value by fuel, start-year band) overridden by the station
values of generator_parameters_VIC.csv (emissionFactorTonnesMWh, name prefix; "$" = exact name).

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_emissions.py [--from-db]
Writes r15/emissions_check.csv (monthly), r15/emissions_by_year.csv, r15/emissions_check.md.
"""
import csv
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "r15")
INP = os.path.join(OUT, "inputs")
SET = os.path.join(HERE, "v0.3.4", "simulationSettings")  # the run's copy (untracked)
if not os.path.isdir(SET):
    # a fresh clone: the repository's settings. generator_corrections.csv, generator_parameters_VIC.csv,
    # network_losses_VIC.csv and the generators block of VIC.yaml are the same as the run's (checked 2 Dec 2026)
    SET = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir, "simulationSettings"))
RUN = os.path.join(HERE, "v0.3.4", "csv", "VIC")
PG_BIN = os.environ.get("PG_BIN", "C:/Program Files/PostgreSQL/18/bin")
FIRST, LAST = 1920, 1998
FUELS = {"browncoal_gwh": "Brown Coal", "hydro_gwh": "Water", "gas_steam_gwh": "Gas", "gas_ocgt_gwh": "Gas",
         "wind_gwh": "Wind", "solar_utility_gwh": "Solar", "solar_roofpv_gwh": "Solar", "battery_disch_gwh": "Battery"}
GEN_SQL = ("SELECT asset_id, site_name, fuel_type, technology_type, nameplate_capacity_mw, dispatch_type, "
           "full_commercial_use_date, closure_date, expected_closure_date, unit_status FROM generationassets "
           "WHERE region = 'VIC' AND full_commercial_use_date <= '2000-01-01' "
           "AND (closure_date > '1920-01-01' OR expected_closure_date > '1920-01-01') ORDER BY asset_id")


def export():
    r = subprocess.run([os.path.join(PG_BIN, "psql"), "-U", "postgres", "-d", "gr4spdb", "-c",
                        f"COPY ({GEN_SQL}) TO STDOUT WITH CSV HEADER"], capture_output=True, text=True, check=True)
    open(os.path.join(INP, "generationassets.csv"), "w", encoding="utf8", newline="").write(r.stdout)


def units():
    g = pd.read_csv(os.path.join(INP, "generationassets.csv"),
                    parse_dates=["full_commercial_use_date", "closure_date", "expected_closure_date"])
    g = g[~g.unit_status.isin(["Publically Announced"])].copy()
    corr = [r for r in csv.reader(open(os.path.join(SET, "generator_corrections.csv"), encoding="utf8"))
            if r and not r[0].startswith("#") and r[0] != "asset_id"]
    g["start"], g["end"] = g.full_commercial_use_date, g.closure_date.fillna(g.expected_closure_date)
    for aid, action, value, *_ in corr:
        m = g.asset_id == int(aid)
        if action == "exclude":
            g = g[~m]
        elif action == "start":
            g.loc[m, "start"] = pd.Timestamp(value)
        elif action == "close":
            g.loc[m, "end"] = pd.Timestamp(value)
    cfg = yaml.safe_load(open(os.path.join(SET, "VIC.yaml"), encoding="utf8"))
    gens = cfg["generators"]

    def type_ef(fuel, tech, start_year):
        s = gens.get(fuel)
        if s is None:
            s = next((v for k, v in gens.items() if fuel in k and str(tech) in k), gens["Default"])
        bands = [b for b in s["emissionFactors"] if b["startYear"] <= start_year] or s["emissionFactors"][:1]
        return bands[-1]["minEF"]

    g["ef"] = [type_ef(f, t, s.year) for f, t, s in zip(g.fuel_type, g.technology_type, g.start)]
    g["ef_source"] = "VIC.yaml type " + g.fuel_type
    pars = [r for r in csv.reader(open(os.path.join(SET, "generator_parameters_VIC.csv"), encoding="utf8"))
            if r and not r[0].startswith("#") and len(r) > 2 and r[1] == "emissionFactorTonnesMWh"]
    for name, _, val, *src in pars:  # later rows win, as Gr4spSim.applyGeneratorParameters
        m = (g.site_name == name[:-1]) if name.endswith("$") else g.site_name.astype(str).str.startswith(name)
        g.loc[m, "ef"] = float(val)
        g.loc[m, "ef_source"] = "generator_parameters_VIC.csv " + name
    g["spm"] = np.where(g.nameplate_capacity_mw >= 30, 9, np.where(g.nameplate_capacity_mw >= 0.1, 5, 6))
    return g


def losses():
    rows = [r for r in csv.reader(open(os.path.join(SET, "network_losses_VIC.csv"), encoding="utf8"))
            if r and r[0] != "spm_id"]
    d = {}
    for spm, _, frm, loss, *_ in rows:
        d.setdefault(int(spm), []).append((pd.Timestamp(frm), float(loss)))
    def at(spm, day):
        v = sorted(d.get(spm, []))
        if not v:
            return 0.0
        prior = [l for f, l in v if f <= day]
        return prior[-1] if prior else v[0][1]
    return at


def month_terms(day, row, g, loss_at):
    act = g[(g.start <= day) & (g.end > day)]
    T = sum(row[c] for c in FUELS) + row["exports_gwh"]
    cap = {s: act[act.spm == s].nameplate_capacity_mw.sum() for s in (9, 5, 6)}
    t = {"T_gwh": T}
    e = {}
    for s in (9, 5, 6):
        a = act[act.spm == s]
        cde = 0.0
        for col, fuel in FUELS.items():
            if row[col] > 0:
                u = a[a.fuel_type.str.lower() == fuel.lower()]
                if len(u):
                    efbar = (u.nameplate_capacity_mw * u.ef).sum() / u.nameplate_capacity_mw.sum()
                    cde += efbar * row[col] * 1000
                    t[f"EFbar_{fuel}_spm{s}"] = efbar
        if cde > 0 and row["imports_gwh"] > 0:
            cde += (0.78 + 0.84) / 2 * row["imports_gwh"] * 1000
        e[s] = cde / (T * 1000) if T > 0 else 0.0
    p9 = 1.0 if cap[9] > 0 else 0.0
    p5 = cap[5] / (cap[5] + cap[9]) if cap[5] + cap[9] > 0 else 0.0
    p6 = cap[6] / (cap[6] + cap[5] + cap[9]) if sum(cap.values()) > 0 else 0.0
    l = {s: loss_at(s, day) for s in (1, 6, 5, 7, 9)}
    k9 = e[9] * p9 / (1 - l[9])
    k7 = k9 / (1 - l[7])
    k5 = (e[5] * p5 + k7) / (1 - l[5])
    k6 = (e[6] * p6 + k5) / (1 - l[6])
    k1 = k6 / (1 - l[1])
    t.update({f"C{s}_mw": cap[s] for s in (9, 5, 6)})
    t.update({"p9": p9, "p5": p5, "p6": p6, "e9": e[9], "e5": e[5], "e6": e[6],
              "l7": l[7], "l5": l[5], "l6": l[6], "l1": l[1], "k9": k9, "k7": k7, "k5": k5, "k1": k1})
    return t


def main():
    if "--from-db" in sys.argv:
        export()
    g = units()
    loss_at = losses()
    h = pd.read_csv(os.path.join(INP, "generation_consumption_historic.csv"), parse_dates=["date"])
    m = pd.read_csv(os.path.join(RUN, "VICSimDataMonthlySummary_seed_1.csv"))
    m["date"] = pd.to_datetime(m["Time (Month)"])
    y = pd.read_csv(os.path.join(RUN, "VICSimDataYearSummary_seed_1.csv"))
    share = dict(zip(y["Time (Year)"].astype(int), y["Residential Share of Consumption"]))
    m = m.set_index("date")
    rows = []
    for _, r in h.iterrows():
        day = r.date
        if not (FIRST <= day.year <= LAST):
            continue
        t = month_terms(day, r, g, loss_at)
        mo = m.loc[day]
        cons_mwh_hh = mo["Consumption (KWh) per household"] / 1000.0
        t.update({"date": day.date(), "year": day.year,
                  "model_k1": mo["GHG Emissions (tCO2-e) per household"] / cons_mwh_hh,
                  "browncoal_gwh": r.browncoal_gwh, "hydro_gwh": r.hydro_gwh,
                  "gas_gwh": r.gas_steam_gwh + r.gas_ocgt_gwh, "total_consumption_gwh": r.total_consumption_gwh,
                  "households": mo["Number of Domestic Consumers (households)"],
                  "share": share[day.year]})
        t["hand_res_t"] = cons_mwh_hh * t["households"] * t["k1"]
        t["model_res_t"] = mo["GHG Emissions (tCO2-e) per household"] * t["households"]
        t["hand_total_t"] = t["total_consumption_gwh"] * 1000 * t["k1"]
        # what the gas column would add if the "Gas Pipeline" units matched it (value only; not the model)
        act = g[(g.start <= day) & (g.end > day) & (g.fuel_type == "Gas Pipeline")]
        t["gas_pipeline_mw"] = act.nameplate_capacity_mw.sum()
        t["gas_pipeline_efbar"] = ((act.nameplate_capacity_mw * act.ef).sum() / act.nameplate_capacity_mw.sum()
                                   if len(act) else np.nan)
        # Values for the article's decision only, NOT the model: each fuel's recorded generation counted once, with the
        # capacity-weighted EF over all its active units in any SPM, through distribution and transmission losses
        allact = g[(g.start <= day) & (g.end > day)]
        cde_once = 0.0
        for col, fuel in FUELS.items():
            u = allact[allact.fuel_type.str.lower() == fuel.lower()]
            if r[col] > 0 and len(u):
                cde_once += (u.nameplate_capacity_mw * u.ef).sum() / u.nameplate_capacity_mw.sum() * r[col] * 1000
        lossf = 1 / ((1 - t["l5"]) * (1 - t["l7"]))
        t["once_total_t"] = cde_once / (t["T_gwh"] * 1000) * lossf * r.total_consumption_gwh * 1000
        gp = 0.0 if np.isnan(t["gas_pipeline_efbar"]) else t["gas_pipeline_efbar"]
        t["gas_pipeline_t"] = gp * (r.gas_steam_gwh + r.gas_ocgt_gwh) * 1000 / t["T_gwh"] * lossf * r.total_consumption_gwh
        rows.append(t)
    d = pd.DataFrame(rows)
    d["diff_k1"] = d.k1 - d.model_k1
    d.to_csv(os.path.join(OUT, "emissions_check.csv"), index=False, float_format="%.6g")

    yb = d.groupby("year").agg(total_consumption_gwh=("total_consumption_gwh", "sum"),
                               browncoal_gwh=("browncoal_gwh", "sum"), hydro_gwh=("hydro_gwh", "sum"),
                               gas_gwh=("gas_gwh", "sum"), hand_total_t=("hand_total_t", "sum"),
                               hand_res_t=("hand_res_t", "sum"), model_res_t=("model_res_t", "sum"),
                               gas_pipeline_mw=("gas_pipeline_mw", "max"), once_total_t=("once_total_t", "sum"),
                               gas_pipeline_t=("gas_pipeline_t", "sum"))
    yb["once_mt"] = yb.once_total_t / 1e6
    yb["gas_pipeline_mt"] = yb.gas_pipeline_t / 1e6
    yb["model_over_once"] = yb.hand_total_t / yb.once_total_t
    yb["total_mt"] = yb.hand_total_t / 1e6
    yb["intensity_t_per_mwh"] = yb.hand_total_t / (yb.total_consumption_gwh * 1000)
    yb.to_csv(os.path.join(OUT, "emissions_by_year.csv"), float_format="%.6g")

    L = ["# R15 point 3(b): emissions by hand (written by `r15_emissions.py`)", "",
         f"- Intensity k_1 recomputed for every month 1920-1998 against the model's (emissions per household / "
         f"consumption per household): largest difference {d.diff_k1.abs().max():.2e} t/MWh "
         f"(relative {(d.diff_k1 / d.model_k1).abs().max():.1e}), {d.loc[d.diff_k1.abs().idxmax(), 'date']}.",
         f"- Residential emissions, hand vs model, largest yearly difference "
         f"{(yb.hand_res_t - yb.model_res_t).abs().max():.3g} t.", ""]
    for yr in (1930, 1960, 1990):
        r = d[d.year == yr]
        j = r.iloc[0]
        L += [f"## {yr}", "",
              "January terms (each month is computed the same way; the year is the sum of 12 months):", "",
              "| Term | Value | Unit | Source |", "|---|---|---|---|",
              f"| brown coal G | {j.browncoal_gwh:.2f} | GWh | `generation_consumption_historic.browncoal_gwh` |",
              f"| hydro G | {j.hydro_gwh:.2f} | GWh | `hydro_gwh` |",
              f"| gas G | {j.gas_gwh:.2f} | GWh | `gas_steam_gwh + gas_ocgt_gwh` |",
              f"| T (sum of fuels + exports) | {j.T_gwh:.2f} | GWh | same table |",
              f"| total consumption | {j.total_consumption_gwh:.2f} | GWh | `total_consumption_gwh` |"]
        for s in (9, 5, 6):
            L.append(f"| C{s} (active units in SPM {s}) | {j[f'C{s}_mw']:.1f} | MW | `generationassets` |")
        for k in sorted(c for c in r.columns if c.startswith("EFbar_")):
            if not np.isnan(j[k]):
                L.append(f"| {k} | {j[k]:.4f} | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |")
        L += [f"| e9, e5, e6 | {j.e9:.4f}, {j.e5:.4f}, {j.e6:.4f} | t CO2-e/MWh | sum EFbar x G / T |",
              f"| p9, p5, p6 | {j.p9:.4f}, {j.p5:.4f}, {j.p6:.4f} | fraction | capacity shares |",
              f"| l7, l5, l6, l1 | {j.l7}, {j.l5}, {j.l6}, {j.l1} | fraction | `network_losses_VIC.csv` |",
              f"| k9, k7, k5, k1 | {j.k9:.4f}, {j.k7:.4f}, {j.k5:.4f}, {j.k1:.4f} | t CO2-e/MWh | recursion |",
              f"| model k1 | {j.model_k1:.4f} | t CO2-e/MWh | output |", "",
              f"Year {yr}: total consumption {r.total_consumption_gwh.sum():,.1f} GWh x k1 = total emissions "
              f"{r.hand_total_t.sum() / 1e6:.3f} Mt; residential {r.hand_res_t.sum() / 1e6:.3f} Mt (model "
              f"{r.model_res_t.sum() / 1e6:.3f} Mt).", ""]
    ii = yb.intensity_t_per_mwh
    L += ["## Implied intensity, every mapped year", "",
          f"Total emissions / total consumption: {ii.min():.3f} ({int(ii.idxmin())}) to {ii.max():.3f} "
          f"({int(ii.idxmax())}) t CO2-e/MWh. Table: `emissions_by_year.csv`.", "",
          "| Year | Intensity (t CO2-e/MWh) | Total emissions (Mt CO2-e) | Brown coal (GWh) | Hydro (GWh) | Gas (GWh) |",
          "|---|---|---|---|---|---|"]
    for yr in list(range(FIRST, LAST + 1, 5)) + [LAST]:
        r = yb.loc[yr]
        L.append(f"| {yr} | {r.intensity_t_per_mwh:.3f} | {r.total_mt:.2f} | {r.browncoal_gwh:,.0f} | "
                 f"{r.hydro_gwh:,.0f} | {r.gas_gwh:,.0f} |")
    efu = g[(g.start.dt.year <= LAST) & (g.end.dt.year >= FIRST)].groupby(["fuel_type", "ef", "ef_source"]).agg(
        units=("asset_id", "count"), mw=("nameplate_capacity_mw", "sum")).reset_index()
    L += ["", "## Emission factors of the units active in 1920-1998", "",
          "| Fuel | EF (t CO2-e/MWh) | Source | Units (count) | Capacity (MW) |", "|---|---|---|---|---|"]
    for _, r in efu.iterrows():
        L.append(f"| {r.fuel_type} | {r.ef} | {r.ef_source} | {r.units} | {r.mw:,.1f} |")
    gas = yb[yb.gas_gwh > 0]
    L += ["", "## Gas generation and the fuel-name match", "",
          f"Recorded gas generation is above 0 in {gas.index.min()}-{gas.index.max()} "
          f"({gas.gas_gwh.sum():,.0f} GWh in all). `CDEFuelType` matches it to units whose fuel is exactly \"Gas\"; the "
          "gas units active then are \"Gas Pipeline\" (Longford, Jeeralang A and B, Newport), so the gas column adds "
          "no emissions in those years. Gas GWh by year: "
          + ", ".join(f"{yr} {v:,.0f}" for yr, v in gas.gas_gwh.items()) + "."]
    L += ["", "## Size of the two structural effects (values for a decision, not the model)", "",
          "`once`: each fuel's recorded generation counted once (capacity-weighted EF over all its active units, through "
          "distribution and transmission losses). `gas`: what the recorded gas generation would add with the EF of the "
          "active \"Gas Pipeline\" units. Decade means of yearly values.", "",
          "| Decade | Model total (Mt CO2-e/yr) | Counted once (Mt CO2-e/yr) | Model / once (ratio) | Gas term (Mt CO2-e/yr) |",
          "|---|---|---|---|---|"]
    for d0 in (1920, 1930, 1940, 1950, 1960, 1970, 1980, 1990):
        r = yb.loc[d0:min(d0 + 9, LAST)]
        L.append(f"| {d0}s | {r.total_mt.mean():.2f} | {r.once_mt.mean():.2f} | {r.model_over_once.mean():.2f} | "
                 f"{r.gas_pipeline_mt.mean():.2f} |")
    open(os.path.join(OUT, "emissions_check.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
