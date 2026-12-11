"""R21 points 3 and 5 (4 Dec 2026): mapping-mode emissions under each reading, by decade 1920s-1990s.

Inputs: the release run's yearly outputs as kept by r15_final.py (../r15/final/yearly_series.csv and
emissions_by_year.csv; v0.3.5, seed 1), and AES 2020 Table F (simulationSettings/residential_electricity_VIC.csv).
No model run.

Quantities (per year, then decade means of the yearly values, as in the R15 decade table):
  T            consumption input = recorded generation entering the network (R21 point 1), GWh
  A  total     T x k1, as plotted now (model_total_t), Mt CO2-e: network losses added to generation
  B  total     System GHG Emissions = recorded generation by fuel x emission factors (generation_t), Mt CO2-e
  C  total     AES final (delivered) use x k1, 1973-1998 only (calendar year = mean of FY y and FY y+1, as the model's
               calendarFromFinancial), Mt CO2-e: a cross-check on B from the delivered side
  residential  residential share x T x k1 (unchanged under A and B; from 1973 = AES residential x k1, delivered)
  per household and consumption per household as written by the model
  k1           residential emissions / residential consumption = delivered intensity, t CO2-e/MWh
  B intensity  generation_t / T = intensity of generation sent out, t CO2-e/MWh
  pre-1973 option (ii): read the 0.30 share as a share of energy entering the network, so household use and
               emissions per household / 1.0918 (transmission and distribution losses, network_losses_VIC.csv)

Usage: python r21_options.py   Writes r21_options.md and r21_options_by_year.csv here.
"""
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = os.path.join(HERE, os.pardir, "r15", "final")
REPO = os.path.abspath(os.path.join(HERE, *[os.pardir] * 4))
LOSS = 1 / ((1 - 0.0256) * (1 - 0.060))


def load():
    y = pd.read_csv(os.path.join(FINAL, "yearly_series.csv")).set_index("year")
    e = pd.read_csv(os.path.join(FINAL, "emissions_by_year.csv")).set_index("year")
    aes = pd.read_csv(os.path.join(REPO, "simulationSettings", "residential_electricity_VIC.csv"),
                      comment="#").set_index("fy")
    d = pd.DataFrame(index=y.index)
    d["T_gwh"] = y.consumption_gwh
    d["A_total_mt"] = e.model_total_t / 1e6
    d["B_total_mt"] = e.generation_t / 1e6
    d["A_over_B"] = d.A_total_mt / d.B_total_mt
    d["residential_mt"] = y.residential_emissions_mt
    d["residential_share"] = y.residential_share
    d["k1_t_per_mwh"] = y.residential_emissions_mt / (y.residential_share * y.consumption_gwh) * 1000
    d["B_intensity_t_per_mwh"] = d.B_total_mt / d.T_gwh * 1000
    d["households_january"] = y.households_january
    d["kwh_per_household"] = y.consumption_kwh_per_household
    d["t_per_household"] = y.emissions_t_per_household
    pre = d.index < 1973
    d["kwh_per_household_ii"] = d.kwh_per_household.where(~pre, d.kwh_per_household / LOSS)
    d["t_per_household_ii"] = d.t_per_household.where(~pre, d.t_per_household / LOSS)
    def calendar(fy, yr):  # LoadData.calendarFromFinancial
        a, b = fy.get(yr), fy.get(yr + 1)
        if a is None:
            return float("nan") if b is None else b
        return a if b is None else (a + b) / 2

    d["aes_final_gwh"] = pd.Series({yr: calendar(aes.final_twh.to_dict(), yr) for yr in d.index}) * 1000
    d["C_total_mt"] = d.aes_final_gwh * 1000 * d.k1_t_per_mwh / 1e6  # GWh -> MWh, t -> Mt
    d["C_over_B"] = d.C_total_mt / d.B_total_mt
    return d


def decades(d):
    d = d.copy()
    d["decade"] = (d.index // 10) * 10
    g = d.groupby("decade")
    out = g.mean(numeric_only=True)
    out["years"] = g.apply(lambda x: f"{x.index.min()}-{x.index.max()} ({len(x)})")
    return out


def main():
    d = load()
    d.round(6).to_csv(os.path.join(HERE, "r21_options_by_year.csv"))
    t = decades(d)
    L = ["# R21 points 3 and 5: mapping-mode emissions by reading (written by `r21_options.py`)", "",
         "Release run (v0.3.5, seed 1; `../r15/final/`). Decade values are means of the yearly values; the 1990s stop at "
         "1998. A = as plotted now (consumption T x k1); B = `System GHG Emissions` (recorded generation x emission "
         "factors, before losses); C = AES final (delivered) use x k1, 1973-1998 only.", "",
         "## Totals and intensities", "",
         "| Decade | Years (count) | T, generation into network (GWh/yr) | Total A, T x k1 (Mt CO2-e/yr) | Total B, System GHG Emissions (Mt CO2-e/yr) | A / B (ratio) | Total C, delivered x k1 (Mt CO2-e/yr) | C / B (ratio) | k1, per MWh delivered (t CO2-e/MWh) | B / T, per MWh sent out (t CO2-e/MWh) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for dec, r in t.iterrows():
        c = "" if pd.isna(r.C_total_mt) else f"{r.C_total_mt:.2f}"
        cb = "" if pd.isna(r.C_over_B) else f"{r.C_over_B:.3f}"
        L.append(f"| {dec}s | {r.years} | {r.T_gwh:,.0f} | {r.A_total_mt:.2f} | {r.B_total_mt:.2f} | {r.A_over_B:.3f} | "
                 f"{c} | {cb} | {r.k1_t_per_mwh:.3f} | {r.B_intensity_t_per_mwh:.3f} |")
    L += ["", "C covers 1973-1979 in the 1970s (AES starts FY1974).", "",
          "## Residential and per household", "",
          "| Decade | Residential emissions (Mt CO2-e/yr) | Residential share of T (fraction) | Households, 1 January (count) | Consumption per household, as is (kWh/yr) | Emissions per household, as is (t CO2-e/yr) | Consumption per household, pre-1973 option ii (kWh/yr) | Emissions per household, pre-1973 option ii (t CO2-e/yr) |",
          "|---|---|---|---|---|---|---|---|"]
    for dec, r in t.iterrows():
        L.append(f"| {dec}s | {r.residential_mt:.2f} | {r.residential_share:.3f} | {r.households_january:,.0f} | "
                 f"{r.kwh_per_household:,.0f} | {r.t_per_household:.2f} | {r.kwh_per_household_ii:,.0f} | "
                 f"{r.t_per_household_ii:.2f} |")
    L += ["", f"Option ii divides 1920-1972 by the loss factor {LOSS:.4f}; 1973 on is unchanged (AES residential, "
          "delivered). The 1970s row mixes 1970-1972 (changed) and 1973-1979 (unchanged).", "",
          "## Range over years", "",
          f"- A / B: {d.A_over_B.min():.3f} ({d.A_over_B.idxmin()}) to {d.A_over_B.max():.3f} ({d.A_over_B.idxmax()})",
          f"- C / B, 1973-1998: {d.C_over_B.min():.3f} ({d.C_over_B.idxmin()}) to {d.C_over_B.max():.3f} "
          f"({d.C_over_B.idxmax()})",
          f"- k1: {d.k1_t_per_mwh.min():.3f} to {d.k1_t_per_mwh.max():.3f}; B / T: {d.B_intensity_t_per_mwh.min():.3f} "
          f"to {d.B_intensity_t_per_mwh.max():.3f} t CO2-e/MWh",
          f"- Residential share step 1972 -> 1973: {d.residential_share.loc[1972]:.3f} -> "
          f"{d.residential_share.loc[1973]:.3f}; consumption per household {d.kwh_per_household.loc[1972]:,.0f} -> "
          f"{d.kwh_per_household.loc[1973]:,.0f} kWh"]
    with open(os.path.join(HERE, "r21_options.md"), "w", encoding="utf8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
