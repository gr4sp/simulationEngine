"""R15 figures before and after the AES rebuild of 1990-1998 (2 Dec 2026).

Runs compared (seed 1, 1920-01-01 to 2000-01-01; mapping mode to December 1998):
  v0.3.4        the v0.3.4 run (v0.3.4/), before the R15 fixes
  fixes         repair/r15-mapping bc910ed, historicGasFuels "gas", database consumption (r15_fixes/gas_any)
  fixes + AES   repair/r15-mapping dc9d8a0, the same plus historicConsumptionFile consumption_aes_VIC.csv: 1990-1998
                rebuilt from AES 2020 Table F (scripts/data/consumption_aes_vic.py) (r15_fixes/gas_any_aes)

Classes and settings of dc9d8a0 are the untracked copies r15_fixes/cls_aes and r15_fixes/settings_aes. Since
2 Dec evening "fixes + AES" is the release run r15_fixes/release (2afa817, copies cls_release and settings_release):
the same values, the table consumption_aes_vic instead of the file, production in MWh.
Tariff MIN-MAX band: the rows active on 1 January (as r15_mapping.check_tariff), with rows dated before 14 February 1966
turned from pence into cents (x 5/6), as the fixed model does.

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_figures.py
       python experiments/validation/mapping_mode_2026-12-01/r15_figures.py --article RUN_DIR OUT_DIR
         (v0.3.6) the article figure only, from a run of mapping_mode_run.py (export_inputs.py first)
Writes r15/public_regime_fixed.pdf/.png (the R15 figure from the fixes + AES run), r15/public_regime_article.pdf/.png
(its article version, R18 point 3: no title, one-line y labels), r15/pre_post_aes.pdf/.png,
r15/pre_post_aes_1985_1998.pdf/.png, r15/pre_post_aes.csv and r15/pre_post_aes.md.
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r15_fixes as fx  # noqa: E402
import r15_mapping as rm  # noqa: E402

OUT = os.path.join(HERE, "r15")
INP = os.path.join(OUT, "inputs")
FIRST, LAST = rm.FIRST, rm.LAST
DECIMAL_DAY = pd.Timestamp("1966-02-14")
# reference categorical palette (dataviz references/palette.md, light), slots 1-2 in fixed order; v0.3.4 in grey
STYLE = {"v0.3.4": dict(color="#8a8a8a", ls="--", lw=1.2, label="v0.3.4 (before the R15 fixes)"),
         "fixes": dict(color="#2a78d6", ls="-", lw=1.6, label="R15 fixes, database consumption"),
         "fixes + AES": dict(color="#eb6834", ls="-", lw=1.6, label="R15 fixes, 1990-1998 from AES")}


def tariff_band():
    t = pd.read_csv(os.path.join(INP, "tariffshistoric.csv"), parse_dates=["date"])
    cpi = pd.read_csv(os.path.join(INP, "cpi_conversion.csv"), parse_dates=["date"]).set_index("date").conversion_variable
    t = t[t.date >= "1901-01-01"].copy()
    t["real"] = t.average_dckwh * t.date.map(cpi) * np.where(t.date < DECIMAL_DAY, 5 / 6, 1.0)
    rows = []
    for yr in range(FIRST, LAST + 1):
        day = pd.Timestamp(yr, 1, 1)
        act = t[(t.date <= day) & (t.date + pd.DateOffset(years=1) > day)]
        rows.append({"year": yr, "min": act.real.min(), "max": act.real.max(), "avg": act.real.mean()})
    return pd.DataFrame(rows).set_index("year")


def series():
    dirs = {"v0.3.4": os.path.join(HERE, "v0.3.4"),
            "fixes": fx.run("gas_any", "gas"),
            # the release run (2afa817: the same values as gas_any_aes, dc9d8a0; production in MWh, r15_mapping.load_run)
            "fixes + AES": fx.run("release", "gas", cls="cls_release", settings="settings_release")}
    S = {}
    for k, d in dirs.items():
        m, y = rm.load_run(os.path.join(d, "csv", "VIC"))
        S[k] = rm.yearly(m, y)
    return S


def plot_lines(ax, S, col, x0, x1):
    for k, s in S.items():
        s = s.loc[x0:x1]
        ax.plot(s.index.values, s[col].values, **STYLE[k])


def article_figure(s, name="public_regime_article"):
    """R18 point 3 (Angela, 2 Dec 2026): the article version of public_regime_fixed (same data and layout). No title
    (the caption is in the article); the tariff line labelled "AVG of the year's tariffs"; one-line y labels with
    units; thousands separators on consumption. Depression band, 1927 line and MIN-MAX band kept. The emissions and
    consumption panels hold one series each, so they have no legend (the y label names it).
    Total emissions = System GHG Emissions, recorded generation x emission factors before network losses (R21, Angela,
    4 Dec 2026). Up to 4 Dec the panel showed consumption x k1, 1.064-1.092 times higher: the consumption input is
    generation entering the network, so k1 added the losses a second time (r21/r21_options.md)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    yrs = s.index.values
    thousands = FuncFormatter(lambda v, _: f"{v:,.0f}")
    fig, ax = plt.subplots(3, 1, figsize=(7.5, 8.2), sharex=True, constrained_layout=True)
    panels = [("tariff_real2019_ckwh", "Tariff (real 2019 c/kWh, log scale)", "#c0392b"),
              ("generation_emissions_mt", "Total emissions (Mt CO$_2$-e)", "#7f4f24"),
              ("consumption_gwh", "Consumption (GWh)", "#1f5f8b")]
    for i, (a, (col, lab, colr)) in enumerate(zip(ax, panels)):
        a.axvspan(1929.5, 1933.5, color="0.85", lw=0, label="Great Depression (1930-1933)" if i == 0 else None)
        a.axvline(1927, color="0.3", ls="--", lw=1, label="Two-part tariff from 1927" if i == 0 else None)
        if i == 0:
            a.fill_between(yrs, s.tariff_min_real2019_ckwh.values, s.tariff_max_real2019_ckwh.values, color=colr,
                           alpha=0.15, lw=0, label="MIN to MAX of the year's tariffs")
            a.plot(yrs, s[col].values, color=colr, lw=1.6, label="AVG of the year's tariffs")
            a.set_yscale("log")  # the MIN-MAX band spans 5 to 1,600 c/kWh before 1956
            a.yaxis.set_major_formatter(thousands)  # 10, 100, 1,000 instead of powers of ten
            a.legend(loc="upper right", fontsize=8, frameon=False)
        else:
            a.plot(yrs, s[col].values, color=colr, lw=1.6)
            a.set_ylim(bottom=0)
        if col == "consumption_gwh":
            a.yaxis.set_major_formatter(thousands)
        a.set_ylabel(lab, fontsize=9)
        a.grid(alpha=0.3, lw=0.5)
    ax[-1].set_xlim(FIRST, LAST)
    ax[-1].set_xlabel("Year")
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=200)
    plt.close(fig)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    S = series()
    band = tariff_band()
    post = S["fixes + AES"].copy()
    post["tariff_min_real2019_ckwh"] = band["min"]
    post["tariff_max_real2019_ckwh"] = band["max"]
    tar_diff = (post.tariff_real2019_ckwh - band["avg"]).abs().max()

    # Figure 1: the R15 public-regime figure from the final run
    rm.OUT, out0 = OUT, rm.OUT
    rm.figure(post, name="public_regime_fixed",
              title=f"GR4SP, mapping mode (public regime), Victoria, {FIRST}-{LAST}: R15 fixes, 1990-1998 consumption "
                    "from AES")
    # Figure 1, article version (R18 point 3): the same data, no title
    article_figure(post)

    # generation_consumption_historic, 1999 (exported with psql: date, total_consumption_gwh, 1999-01-01 to 1999-12-01)
    nem1999 = pd.read_csv(os.path.join(INP, "generation_consumption_1999.csv")).total_consumption_gwh.sum()

    # Figure 2: before and after, 1920-1998
    panels = [("tariff_real2019_ckwh", "Tariff AVG, log scale\n(real 2019 c/kWh)"),
              ("total_emissions_mt", "Total emissions\n(Mt CO$_2$-e)"),
              ("consumption_gwh", "Consumption\n(GWh)"),
              ("intensity_t_per_mwh", "Emission intensity\n(t CO$_2$-e/MWh)")]
    fig, ax = plt.subplots(len(panels), 1, figsize=(7.5, 9.6), sharex=True, constrained_layout=True)
    for a, (col, lab) in zip(ax, panels):
        plot_lines(a, S, col, FIRST, LAST)
        a.set_ylabel(lab)
        a.grid(alpha=0.3, lw=0.5)
        if col.startswith("tariff"):
            a.set_yscale("log")
        else:
            a.set_ylim(bottom=0)
    ax[0].legend(loc="upper right", fontsize=8, frameon=False)
    ax[-1].set_xlim(FIRST, LAST)
    ax[-1].set_xlabel("Year")
    fig.suptitle(f"GR4SP mapping mode, Victoria, {FIRST}-{LAST}: before and after the R15 fixes and the AES rebuild",
                 fontsize=10)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"pre_post_aes.{ext}"), dpi=200)
    plt.close(fig)

    # Figure 3: 1985-1998, where the AES rebuild acts, with the 1999 NEM record for the seam
    z0 = 1985
    panels3 = [("consumption_gwh", "Consumption\n(GWh)"),
               ("total_emissions_mt", "Total emissions\n(Mt CO$_2$-e)"),
               ("emissions_t_per_household", "Emissions per household\n(t CO$_2$-e)"),
               ("residential_share", "Residential share\n(fraction)")]
    fig, ax = plt.subplots(len(panels3), 1, figsize=(7.5, 9.0), sharex=True, constrained_layout=True)
    for a, (col, lab) in zip(ax, panels3):
        plot_lines(a, S, col, z0, LAST)
        a.set_ylabel(lab)
        a.grid(alpha=0.3, lw=0.5)
        a.axvline(1989.5, color="0.3", ls=":", lw=1)
        if col == "consumption_gwh":
            a.plot([1999], [nem1999], "o", color="#1a1a1a", ms=6, label="1999 input (NEM record, spot market)")
            a.text(1989.6, a.get_ylim()[0] + 0.03 * (a.get_ylim()[1] - a.get_ylim()[0]),
                   "recorded generation to 1989 | 1990-1998 forecast (database) or AES", fontsize=7, color="0.3")
            a.legend(loc="upper left", fontsize=8, frameon=False)
    ax[-1].set_xlim(z0, 1999.5)
    ax[-1].set_xlabel("Year")
    fig.suptitle(f"GR4SP mapping mode, Victoria, {z0}-{LAST}: 1990-1998 consumption from the database and from AES",
                 fontsize=10)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"pre_post_aes_1985_1998.{ext}"), dpi=200)
    plt.close(fig)
    rm.OUT = out0

    # Table
    cols = ["consumption_gwh", "tariff_real2019_ckwh", "total_emissions_mt", "residential_emissions_mt",
            "consumption_kwh_per_household", "emissions_t_per_household", "residential_share", "intensity_t_per_mwh"]
    c = pd.concat({k: s[cols] for k, s in S.items()}, axis=1)
    c.columns = [f"{b}|{a}" for a, b in c.columns]
    c.to_csv(os.path.join(OUT, "pre_post_aes.csv"), float_format="%.6g")
    same = {k: float((S["fixes + AES"].loc[FIRST:1989, k] - S["fixes"].loc[FIRST:1989, k]).abs().max()) for k in cols}

    def dec(k, col, d0):
        return S[k].loc[d0:min(d0 + 9, LAST), col].mean()

    L = ["# R15: before and after the AES rebuild of 1990-1998 (written by `r15_figures.py`)", "",
         "Runs: `v0.3.4` (before the R15 fixes); `fixes` = repair/r15-mapping bc910ed with historicGasFuels \"gas\" and "
         "the database consumption; `fixes + AES` = the release run `r15_fixes/release` (2afa817), the same with "
         "1990-1998 consumption rebuilt from AES 2020 Table F (table `consumption_aes_vic`, "
         "`scripts/data/consumption_aes_vic.py`) and production written in MWh (float rounding of the MWh columns gives "
         "differences of order 1e-3 GWh). Seed 1. Figures: `public_regime_fixed.png` (the R15 figure from "
         "`fixes + AES`), `pre_post_aes.png` (1920-1998), `pre_post_aes_1985_1998.png`.", "",
         "## Checks", "",
         f"- `fixes + AES` vs `fixes`, 1920-1989, largest difference: "
         + "; ".join(f"`{k}` {v:.3g}" for k, v in same.items()) + ".",
         f"- Tariff band of the figure: AVG recomputed with pence turned into cents before 14 Feb 1966 vs the model, "
         f"largest difference {tar_diff:.2e} c/kWh.",
         f"- 1999 input consumption (NEM record, spot market): {nem1999:,.0f} GWh.", "",
         "## Decade means", "",
         "| Decade | Consumption fixes (GWh/yr) | Consumption fixes + AES (GWh/yr) | Total emissions v0.3.4 (Mt CO2-e/yr) | "
         "Total emissions fixes (Mt CO2-e/yr) | Total emissions fixes + AES (Mt CO2-e/yr) | Residential fixes "
         "(Mt CO2-e/yr) | Residential fixes + AES (Mt CO2-e/yr) | Tariff v0.3.4 (real 2019 c/kWh) | Tariff fixes "
         "(real 2019 c/kWh) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for d0 in range(1920, LAST + 1, 10):
        L.append(f"| {d0}s | {dec('fixes', 'consumption_gwh', d0):,.0f} | {dec('fixes + AES', 'consumption_gwh', d0):,.0f}"
                 f" | {dec('v0.3.4', 'total_emissions_mt', d0):.2f} | {dec('fixes', 'total_emissions_mt', d0):.2f} | "
                 f"{dec('fixes + AES', 'total_emissions_mt', d0):.2f} | {dec('fixes', 'residential_emissions_mt', d0):.2f}"
                 f" | {dec('fixes + AES', 'residential_emissions_mt', d0):.2f} | "
                 f"{dec('v0.3.4', 'tariff_real2019_ckwh', d0):.1f} | {dec('fixes', 'tariff_real2019_ckwh', d0):.1f} |")
    L += ["", "## 1988-1998 by year", "",
          "| Year | Consumption fixes (GWh) | Consumption fixes + AES (GWh) | Total emissions fixes (Mt CO2-e) | "
          "Total emissions fixes + AES (Mt CO2-e) | Emissions per household fixes (t CO2-e) | Emissions per household "
          "fixes + AES (t CO2-e) | Residential share fixes (fraction) | Residential share fixes + AES (fraction) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for yr in range(1988, LAST + 1):
        a, b = S["fixes"].loc[yr], S["fixes + AES"].loc[yr]
        L.append(f"| {yr} | {a.consumption_gwh:,.0f} | {b.consumption_gwh:,.0f} | {a.total_emissions_mt:.2f} | "
                 f"{b.total_emissions_mt:.2f} | {a.emissions_t_per_household:.3f} | {b.emissions_t_per_household:.3f} | "
                 f"{a.residential_share:.4f} | {b.residential_share:.4f} |")
    open(os.path.join(OUT, "pre_post_aes.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


def article_only(run_dir, out_dir):
    """v0.3.6: the article figure (article_figure) from one run of mapping_mode_run.py, with the tariff MIN-MAX band of
    the exported tariff rows (export_inputs.py first). Writes OUT_DIR/public_regime_article.pdf/.png."""
    global OUT
    m, y = rm.load_run(os.path.join(run_dir, "csv", "VIC"))
    s = rm.yearly(m, y)
    band = tariff_band()
    s["tariff_min_real2019_ckwh"] = band["min"]
    s["tariff_max_real2019_ckwh"] = band["max"]
    print(f"tariff AVG recomputed vs the run, largest difference: "
          f"{(s.tariff_real2019_ckwh - band['avg']).abs().max():.2e} c/kWh")
    os.makedirs(out_dir, exist_ok=True)
    OUT = out_dir
    article_figure(s)


if __name__ == "__main__":
    if "--article" in sys.argv:
        i = sys.argv.index("--article")
        article_only(os.path.abspath(sys.argv[i + 1]), os.path.abspath(sys.argv[i + 2]))
    else:
        main()
