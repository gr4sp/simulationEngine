"""R16 (Angela, 1 Dec 2026): the price-event tables with their Monte Carlo SE, the article's three statements, and the
change from the v0.3.3 runs.

Reads EVENTS_DIR/price_events.csv (written by price_events.py BASE_DIR EVENTS_DIR) and, for the comparison,
OLD_EVENTS_DIR/price_events.csv (v0.3.3, price_events_2026-11-23). Monthly prices from the run folders.
Effect = base minus the run without the event, seed by seed; median (5 % to 95 %) over the seeds.
Digits rule (Angela, 30 Nov 2026): MCSE of the median (bootstrap over the seeds, B = 2,000, numpy
default_rng(20261128) per number) below one unit of the last printed digit; the percentiles take the same digit.
Interaction = joint effect minus the sum of the two single effects, seed by seed.

Usage: python price_events_mcse.py BASE_DIR EVENTS_DIR [OLD_EVENTS_DIR]
  OLD_EVENTS_DIR omitted (v0.3.6): the comparison columns repeat EVENTS_DIR (change 0)
  writes EVENTS_DIR/price_events_mcse.md and price_events_mcse.csv
"""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validation_statistics as vs  # noqa: E402
from ensemble_text_numbers import boot_se, decimals  # noqa: E402
from price_events import EVENTS  # noqa: E402

EFFECTS = {"price": ("Price effect", "$/MWh"), "ghge_mt": ("Emissions effect", "Mt CO2-e"),
           "coal_twh": ("Coal effect", "TWh"), "gas_twh": ("Gas effect", "TWh")}
CAP = 2  # never more decimals than this


def summary(x):
    x = np.asarray(pd.Series(x).dropna(), float)
    med, lo, hi = np.median(x), np.quantile(x, .05), np.quantile(x, .95)
    se = boot_se(x, np.median)
    d = min(decimals(se), CAP) if se > 0 else CAP  # negative d: tens, hundreds
    fmt = (lambda v: f"{round(v, d) + 0.0:+.{max(d, 0)}f}")
    return {"median": med, "p05": lo, "p95": hi, "mcse": se, "decimals": d,
            "printed": f"{fmt(med)} ({fmt(lo)} to {fmt(hi)})", "seeds": len(x)}


def monthly_price(run):
    _, month, *_ = vs.load_inputs(run)
    return month["Primary Wholesale ($/MWh)"]


def main():
    base_dir, ev_dir = sys.argv[1:3]
    old_dir = sys.argv[3] if len(sys.argv) > 3 else ev_dir  # v0.3.6: without it the "v0.3.3" columns repeat the new
    new = pd.read_csv(os.path.join(ev_dir, "price_events.csv"))
    old = pd.read_csv(os.path.join(old_dir, "price_events.csv"))
    rows = []
    for ev, (label, yrs) in EVENTS.items():
        for y in yrs:
            for k in EFFECTS:
                s = summary(new[(new.event == ev) & (new.year == y)][f"effect_{k}"])
                o = old[(old.event == ev) & (old.year == y)][f"effect_{k}"]
                rows.append({"table": ev, "year": y, "effect": k, **s, "v0.3.3 median": np.median(o),
                             "change of median v0.3.3 to v0.3.4": s["median"] - np.median(o)})
    # Interaction, seed by seed
    def interaction(df, k):
        p = df.pivot_table(index=["year", "seed"], columns="event", values=f"effect_{k}")
        return p.hazelwood_gas2015 - p.hazelwood - p.gas2015

    for k in EFFECTS:
        i_new, i_old = interaction(new, k), interaction(old, k)
        for y in range(2016, 2020):
            s = summary(i_new.loc[y])
            o = i_old.loc[y].median()
            rows.append({"table": "interaction", "year": y, "effect": k, **s, "v0.3.3 median": o,
                         "change of median v0.3.3 to v0.3.4": s["median"] - o})
    t = pd.DataFrame(rows)

    # Carbon price month by month (July 2012 to June 2014), seed by seed
    seeds = sorted(new[new.event == "nocarbon"].seed.unique())
    eff = pd.DataFrame({s: monthly_price(os.path.join(base_dir, f"run_s{s}"))
                        - monthly_price(os.path.join(ev_dir, "nocarbon", f"run_s{s}")) for s in seeds})
    eff = eff[(eff.index >= "2012-07-01") & (eff.index < "2014-07-01")]
    cm = pd.DataFrame([{"month": i.strftime("%Y-%m"), **summary(eff.loc[i].values)} for i in eff.index])

    # The 2017 step: annual price 2017 minus 2016 in each run, seed by seed
    steps = []
    base = new[new.event == "hazelwood"].pivot(index="seed", columns="year", values="base_price")
    steps.append(("base (closure and gas rise in the inputs)", base[2017] - base[2016]))
    for ev, lab in (("hazelwood", "Hazelwood open (gas rise only)"), ("gas2015", "gas held (closure only)"),
                    ("hazelwood_gas2015", "both removed")):
        e = new[new.event == ev].pivot(index="seed", columns="year", values="event_removed_price")
        steps.append((lab, e[2017] - e[2016]))
    st = pd.DataFrame([{"run": lab, **summary(x)} for lab, x in steps])

    t.to_csv(os.path.join(ev_dir, "price_events_mcse.csv"), index=False)
    L = ["# Price events on v0.3.4, with Monte Carlo SE (R16)\n",
         "Script `experiments/validation/price_events_mcse.py`. Effect = base minus the run without the event, seed by "
         f"seed ({len(seeds)} seeds: 1-20 and 42; base = ensemble_2026-11-28). Median (5 % to 95 %), rounded so that "
         "the MCSE of the median (bootstrap B = 2,000, numpy default_rng(20261128)) is below one unit of the last "
         "digit. Prices nominal $/MWh, calendar-year mean of monthly prices.\n"]
    for ev in list(EVENTS) + ["interaction"]:
        label = EVENTS[ev][0] if ev in EVENTS else "Interaction: joint effect minus the sum of the single effects"
        L += [f"## {label}\n", "| Year | " + " | ".join(f"{a} ({u})" for a, u in EFFECTS.values())
              + " | MCSE of the price median ($/MWh) | v0.3.3 price median ($/MWh) | Change v0.3.3 to v0.3.4 ($/MWh) |",
              "|---|" + "---|" * (len(EFFECTS) + 3)]
        for y in sorted(t[t.table == ev].year.unique()):
            r = t[(t.table == ev) & (t.year == y)].set_index("effect")
            L.append(f"| {y} | " + " | ".join(r.loc[k, "printed"] for k in EFFECTS)
                     + f" | {r.loc['price', 'mcse']:.2f} | {r.loc['price', 'v0.3.3 median']:+.1f}"
                     f" | {r.loc['price', 'change of median v0.3.3 to v0.3.4']:+.1f} |")
        L.append("")
    L += ["## Carbon price, month by month (July 2012 to June 2014)\n",
          f"Monthly price effect ($/MWh): smallest monthly median {cm['median'].min():.1f} ({cm.loc[cm['median'].idxmin(), 'month']}), "
          f"largest {cm['median'].max():.1f} ({cm.loc[cm['median'].idxmax(), 'month']}); lowest 5th percentile "
          f"{cm['p05'].min():.1f}, highest 95th percentile {cm['p95'].max():.1f}; largest MCSE {cm['mcse'].max():.2f}.\n",
          "| Month | Price effect ($/MWh) |", "|---|---|"]
    L += [f"| {r.month} | {r.printed} |" for r in cm.itertuples()]
    L += ["", "## The 2017 step: annual price 2017 minus 2016, seed by seed\n",
          "| Run | Step 2016 to 2017 ($/MWh) |", "|---|---|"]
    L += [f"| {r.run} | {r.printed} |" for r in st.itertuples()]
    L.append("")
    open(os.path.join(ev_dir, "price_events_mcse.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
