"""R17 point 2: the size of each R15 fix, by decade, 1920s-1990s (2 Dec 2026).

Runs (seed 1, 1920-01-01 to 2000-01-01), one fix added at a time:
  v0.3.4        before the fixes (v0.3.4/)
  gas_exact     + pence to cents before 14 Feb 1966 and each fuel counted once (bc910ed; historicGasFuels "^Gas$", the
                v0.3.4 gas match, so recorded gas still finds no unit)          r15_fixes/gas_exact
  gas_any       + recorded gas matched to every fuel name containing "gas"     r15_fixes/gas_any
  gas_any_aes   + 1990-1998 consumption from AES 2020 Table F (dc9d8a0)        r15_fixes/gas_any_aes
The pence fix and the coal fix are in one class build. The pence fix changes only the tariff; the emissions and
consumption calculation reads no tariff (k1 recomputed by hand without tariffs matches the model, r15/final/checks.md), so
the gas_exact - v0.3.4 change in emissions is the coal fix and the change in tariff is the pence fix.

Total emissions = sum over months of (emissions per household x households / residential share); consumption = total
consumption (GWh); tariff = AVG (real 2019 c/kWh). Decade values are means of yearly values (1990s: 1990-1998).

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_fix_sizes.py
Writes r15/fix_sizes.csv and r15/fix_sizes.md.
"""
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r15_fixes as fx  # noqa: E402
import r15_mapping as rm  # noqa: E402

RUNS = {"v0.3.4": os.path.join(HERE, "v0.3.4"),
        "gas_exact": fx.run("gas_exact", "^Gas$"),
        "gas_any": fx.run("gas_any", "gas"),
        "gas_any_aes": fx.run("gas_any_aes", "gas", cls="cls_aes", settings="settings_aes")}
STEPS = [("pence to cents", "v0.3.4", "gas_exact", {"tariff"}),
         ("coal counted once", "v0.3.4", "gas_exact", {"emissions", "residential", "consumption"}),
         ("gas matched", "gas_exact", "gas_any", None),
         ("AES 1990-1998", "gas_any", "gas_any_aes", None)]
METRICS = {"emissions": ("total_emissions_mt", "Total emissions", "Mt CO2-e/yr", 2),
           # R21 (4 Dec 2026): household (delivered) consumption x k1, the quantity the repairs act on and the article
           # keeps; total emissions above are consumption x k1, which counts network losses twice (r21/r21_options.md)
           "residential": ("residential_emissions_mt", "Residential emissions", "Mt CO2-e/yr", 2),
           "tariff": ("tariff_real2019_ckwh", "Tariff AVG", "real 2019 c/kWh", 1),
           "consumption": ("consumption_gwh", "Consumption", "GWh/yr", 0)}


def main():
    S = {k: rm.yearly(*rm.load_run(os.path.join(d, "csv", "VIC"))) for k, d in RUNS.items()}
    dec = {k: s.groupby((s.index // 10) * 10).mean() for k, s in S.items()}
    rows = []
    for d0 in dec["v0.3.4"].index:
        r = {"decade": f"{d0}s"}
        for m, (col, *_rest) in METRICS.items():
            r[f"{m}_v0.3.4"] = dec["v0.3.4"].loc[d0, col]
            for name, a, b, only in STEPS:
                v = dec[b].loc[d0, col] - dec[a].loc[d0, col]
                r[f"{m}_{name}"] = v if (only is None or m in only) else 0.0
            r[f"{m}_final"] = dec["gas_any_aes"].loc[d0, col]
        rows.append(r)
    t = pd.DataFrame(rows).set_index("decade")
    t.to_csv(os.path.join(HERE, "r15", "fix_sizes.csv"), float_format="%.6g")

    # checks: the steps add up; the tariff changes only with the pence fix; consumption only with AES
    L = ["# R17 point 2: the size of each R15 fix, by decade (written by `r15_fix_sizes.py`)", "",
         "Seed 1, mapping mode 1920-1998. One fix added at a time: v0.3.4; + pence to cents and coal counted once "
         "(`gas_exact`, gas matched as in v0.3.4); + gas matched (`gas_any`); + AES 1990-1998 (`gas_any_aes`, the final "
         "run). Change = decade mean after the step minus before. The pence fix changes only the tariff and the coal fix "
         "only emissions: the emissions and consumption calculation reads no tariff. Decade values are means of the "
         "years (1990s: 1990-1998).", "", "## Checks", ""]
    for m, (col, *_r) in METRICS.items():
        tot = t[f"{m}_final"] - t[f"{m}_v0.3.4"]
        steps = sum(t[f"{m}_{n}"] for n, *_ in STEPS)
        L.append(f"- {m}: steps add up to final - v0.3.4, largest difference {(tot - steps).abs().max():.2e}.")
    tar_other = max((S[b].tariff_real2019_ckwh - S[a].tariff_real2019_ckwh).abs().max()
                    for _, a, b, _o in STEPS[2:])
    cons_other = max((S[b].consumption_gwh - S[a].consumption_gwh).abs().max() for _, a, b, _o in STEPS[:3])
    L += [f"- Tariff change from the gas and AES steps, any year: largest {tar_other:.2e} c/kWh.",
          f"- Consumption change from the pence, coal and gas steps, any year: largest {cons_other:.2e} GWh.",
          f"- Tariff, gas_exact / v0.3.4: 1920-1966 {(S['gas_exact'].tariff_real2019_ckwh / S['v0.3.4'].tariff_real2019_ckwh).loc[:1966].min():.6f}"
          f" to {(S['gas_exact'].tariff_real2019_ckwh / S['v0.3.4'].tariff_real2019_ckwh).loc[:1966].max():.6f}; 1967-1998 "
          f"{(S['gas_exact'].tariff_real2019_ckwh - S['v0.3.4'].tariff_real2019_ckwh).loc[1967:].abs().max():.2e} c/kWh.", ""]
    for m, (col, label, unit, nd) in METRICS.items():
        L += [f"## {label} ({unit})", "",
              f"| Decade | v0.3.4 ({unit}) | Pence to cents ({unit}) | Coal counted once ({unit}) | Gas matched ({unit}) | "
              f"AES 1990-1998 ({unit}) | Final ({unit}) |", "|---|---|---|---|---|---|---|"]
        for d, r in t.iterrows():
            f = lambda v: f"{v:+,.{nd}f}" if abs(v) >= 0.5 * 10 ** -nd else "0"
            L.append(f"| {d} | {r[f'{m}_v0.3.4']:,.{nd}f} | " + " | ".join(f(r[f'{m}_{n}']) for n, *_ in STEPS)
                     + f" | {r[f'{m}_final']:,.{nd}f} |")
        L.append("")
    open(os.path.join(HERE, "r15", "fix_sizes.md"), "w", encoding="utf8").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
