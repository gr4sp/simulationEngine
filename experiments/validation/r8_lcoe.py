"""R8 (Angela, 28 Nov 2026; handoff 29 Nov): the thesis offer rule (LCOE) as settings-only variants of the v0.3.4 base case.

Generator.offerPriceMWh (Generator.java:332-347) takes the first branch that applies: arbitrage storage
(roundTripEfficiency > 0), srmcMWh >= 0, heatRateGJperMWh > 0 (short-run cost), storageOfferFactor >= 0 with a
reference price (water value or markup), and otherwise the LCOE rule (priceMWhLCOE, BasePrice / historic capacity
factor). Removing a key leaves its default, -1 (Settings.java:80, 83, 96), so the unit falls through to the LCOE rule.

  L1  every market unit that is not arbitrage storage on the LCOE rule: coal and gas heat rates, wind and solar
      srmcMWh, hydro storageOfferFactor removed. The battery keeps roundTripEfficiency 0.85 and storageOfferFactor 1.2
      (Angela, 29 Nov). Coal keeps mustRunShare 0.6.
  L2  coal and gas only (heat rates removed); wind and solar stay at srmcMWh 0, hydro at its water value.

The heat rates are in two places: the generator-type blocks of VIC.yaml and VICfuture.yaml, and the station rows of
generator_parameters_VIC.csv (Gr4spSim.applyGeneratorParameters, applied after the type settings). Both are removed.
VICfuture.yaml is read in every run (Gr4spSim.java:322-327) and its srmcMWh and storageOfferFactor are re-applied to
every generator in January of forecast.baseYear = 2019 (SimPolicies.java:68-92), so it is edited as VIC.yaml.

Usage (from the repository root; build first: ./gradlew compileJava):
  python experiments/validation/r8_lcoe.py make OUT_ROOT
      writes OUT_ROOT/L1/settings and OUT_ROOT/L2/settings (full copies of simulationSettings/ with the keys removed)
      and OUT_ROOT/removed_keys.csv (every line removed, file and line number in simulationSettings/)
  python experiments/validation/r8_lcoe.py check OUT_ROOT [SEED=1]
      three runs of seed SEED with -Dgr4sp.offerRuleLog: base (simulationSettings/), L1, L2, into OUT_ROOT/check_s<seed>/
  python experiments/validation/r8_lcoe.py analyse OUT_ROOT [SEED=1] [ENSEMBLE_DIR=experiments/validation/ensemble_2026-11-28]
      writes OUT_ROOT/check_s<seed>/r8_check.md: base output byte-identical to ENSEMBLE_DIR/run_s<seed>; offer rules of
      market units by fuel and period; units and months off the intended rule; set and order of active generators and
      offered half-hours per unit and month against the base case (R11 point 4, outage proxy)
"""
import concurrent.futures as cf, csv, filecmp, glob, gzip, os, shutil, subprocess, sys
import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RULES = ["arbitrage", "srmc", "shortRunCost", "waterValue", "storageMarkup", "lcoe"]
HH = [r + " (half-hours)" for r in RULES]
THERMAL = {"Brown Coal": ["heatRateGJperMWh"], "Gas Pipeline Turbine - OCGT": ["heatRateGJperMWh"],
           "Gas Pipeline Turbine - CCGT": ["heatRateGJperMWh"]}
REMOVE = {"L1": {**THERMAL, "Wind": ["srmcMWh"], "Water": ["storageOfferFactor"], "Solar": ["srmcMWh"]},
          "L2": THERMAL}
# Intended rule of market units by fuel, 1999-2019 (fuel as in the log). Hydro in L1: LCOE in every month.
INTENDED = {"base": {"Brown Coal": "shortRunCost", "Gas Pipeline": "shortRunCost", "Wind": "srmc", "Solar": "srmc",
                     "Water": "waterValue", "Battery": "arbitrage"},
            "L1": {"Brown Coal": "lcoe", "Gas Pipeline": "lcoe", "Wind": "lcoe", "Solar": "lcoe", "Water": "lcoe",
                   "Battery": "arbitrage"},
            "L2": {"Brown Coal": "lcoe", "Gas Pipeline": "lcoe", "Wind": "srmc", "Solar": "srmc", "Water": "waterValue",
                   "Battery": "arbitrage"}}


def edit_yaml(src, dst, remove, removed, fname):
    """Drop the listed keys inside the listed blocks of the 'generators' section (two-space block names)."""
    out, block = [], None
    for i, line in enumerate(open(src, encoding="utf-8").read().split("\n"), 1):
        s = line.strip()
        if line.startswith("  ") and not line.startswith("   ") and s.endswith(":"):
            block = s[:-1]
        elif line and not line.startswith(" ") and not line.startswith("#"):
            block = None
        key = s.split(":")[0] if ":" in s and not s.startswith("#") else None
        if block in remove and key in remove[block]:
            removed.append({"file": fname, "line": i, "block or station": block, "key": key,
                            "value": s.split(":", 1)[1].split("#")[0].strip()})
            continue
        out.append(line)
    open(dst, "w", encoding="utf-8", newline="").write("\n".join(out))


def make(root):
    rows = []
    for v, remove in REMOVE.items():
        st = os.path.join(root, v, "settings")
        if os.path.exists(st):
            sys.exit(f"{st} exists: remove it first")
        shutil.copytree(os.path.join(REPO, "simulationSettings"), st)
        removed = []
        for f in ("VIC.yaml", "VICfuture.yaml"):
            edit_yaml(os.path.join(REPO, "simulationSettings", f), os.path.join(st, f), remove, removed, f)
        f = "generator_parameters_VIC.csv"
        lines = open(os.path.join(REPO, "simulationSettings", f), encoding="utf-8", newline="").read().splitlines(True)
        keep = []
        for i, line in enumerate(lines, 1):
            p = line.split(",")
            if len(p) > 2 and p[1].strip() == "heatRateGJperMWh":
                removed.append({"file": f, "line": i, "block or station": p[0], "key": p[1], "value": p[2]})
                continue
            keep.append(line)
        open(os.path.join(st, f), "w", encoding="utf-8", newline="").write("".join(keep))
        rows += [{"variant": v, **r} for r in removed]
    pd.DataFrame(rows).to_csv(os.path.join(root, "removed_keys.csv"), index=False)
    print(pd.DataFrame(rows).to_string())


def run_one(root, variant, seed):
    d = os.path.join(root, f"check_s{seed}", variant)
    if glob.glob(os.path.join(d, "VICSimDataYearSummary_seed_*.csv")):
        return f"{variant}: done before"
    work = os.path.join(root, f"check_s{seed}", "_work", variant)
    shutil.rmtree(work, ignore_errors=True)
    src = os.path.join(REPO, "simulationSettings") if variant == "base" else os.path.join(root, variant, "settings")
    shutil.copytree(src, os.path.join(work, "simulationSettings"))
    for sub in ("csv", "plots", "logs"):
        os.makedirs(os.path.join(work, sub), exist_ok=True)
    cp = os.pathsep.join([os.path.join(REPO, "build", "classes", "java", "main"), os.path.join(REPO, "build", "resources", "main"),
                          os.path.join(REPO, "build", "runtime-libs", "*")])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "stdout.txt"), "w") as log:
        r = subprocess.run(["java", "-Xmx3g", f"-Dgr4sp.offerRuleLog={os.path.join(d, 'offer_rules_log.csv')}", "-cp", cp,
                            "core.Gr4spSim", "-seed", str(seed)], cwd=work, stdout=log, stderr=subprocess.STDOUT)
    for f in glob.glob(os.path.join(work, "csv", "VIC", "*.csv")):
        shutil.copy(f, d)
    shutil.rmtree(work, ignore_errors=True)
    return f"{variant}: exit {r.returncode}"


def check(root, seed):
    with cf.ThreadPoolExecutor(3) as ex:
        for msg in ex.map(lambda v: run_one(root, v, seed), ["base", "L1", "L2"]):
            print(msg)


def md(t, fmt="{}"):
    cols = [t.index.name or ""] + [str(c) for c in t.columns]
    L = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for i, r in t.iterrows():
        L.append("| " + " | ".join([str(i)] + [fmt.format(v) if isinstance(v, float) else str(v) for v in r]) + " |")
    return "\n".join(L)


def load(d):
    f = os.path.join(d, "offer_rules_log.csv")
    f = f if os.path.exists(f) else f + ".gz"
    x = pd.read_csv(f, encoding="cp1252")  # FileWriter writes the platform encoding
    x["year"] = x.month.str[:4].astype(int)
    x["offered"] = x[HH].sum(axis=1)
    return x


def ensemble_name(ensemble):
    """The ensemble's folder under experiments/validation (its run folders may sit in another checkout)."""
    return "experiments/validation/" + os.path.basename(os.path.normpath(ensemble))


def cells_from_1999(f, g):
    """Cells compared and differing from January 1999 (first column = year or month), and rows before 1999 differing."""
    a, b = pd.read_csv(f), pd.read_csv(g)
    assert list(a.columns) == list(b.columns) and len(a) == len(b), (f, g)
    k = a.columns[0]
    yr = a[k].astype(int) if "Year" in k else pd.to_datetime(a[k]).dt.year
    late = (yr >= 1999).values
    diff = (~((a == b) | (a.isna() & b.isna()))).to_numpy()  # empty cells (NaN) on both sides count as equal
    return int(late.sum()) * a.shape[1], int(diff[late].sum()), int(diff[~late].any(axis=1).sum())


def analyse(root, seed, ensemble):
    c = os.path.join(root, f"check_s{seed}")
    L = [f"# R8 seed-{seed} check: offer rules of L1 and L2, and paired seeds (R11 point 4)\n",
         f"Written by `experiments/validation/r8_lcoe.py analyse {os.path.relpath(root, REPO)} {seed}`. Runs with "
         "`-Dgr4sp.offerRuleLog` (output only).\n", "## Base run against the ensemble\n",
         f"| file | base identical to `{ensemble_name(ensemble)}/run_s{seed}` (true/false) | cells compared from "
         "January 1999 (count) | cells differing from January 1999 (count) | rows before 1999 differing (count) |",
         "|---|---|---|---|---|"]
    ref = os.path.join(ensemble, f"run_s{seed}", "csv", "VIC")
    for f in sorted(glob.glob(os.path.join(ref, "*.csv"))):
        g = os.path.join(c, "base", os.path.basename(f))
        same = os.path.exists(g) and filecmp.cmp(f, g, shallow=False)
        n, nd, early = cells_from_1999(f, g)
        L.append(f"| {os.path.basename(f)} | {same} | {n:,} | {nd} | {early} |")
    L.append("\nv0.3.5 changed mapping mode only (R15), so rows before 1999 may differ "
             "(`mapping_mode_2026-12-01/r15/sim_check.md`); simulation mode, from January 1999, must not.")
    X = {v: load(os.path.join(c, v)) for v in ("base", "L1", "L2")}
    periods = [("1999-2019", 1999, 2019), ("2020-2050 (VICfuture.yaml)", 2020, 9999), ("before 1999 (spin-up)", 0, 1998)]
    for v, x in X.items():
        L.append(f"\n## {v}: half-hours offered under each rule, market units, seed {seed}\n")
        for name, lo, hi in periods:
            a = x[(x.year >= lo) & (x.year <= hi) & (x.market != "off")]
            t = a.groupby("fuel")[HH].sum()
            t.columns = [r + " (half-hours)" for r in RULES]
            t.index.name = f"{name}: fuel"
            L.append(md(t, "{:.0f}") + "\n")
        # units and months, 1999-2019, that offered under any rule other than the intended one
        a = x[(x.year >= 1999) & (x.year <= 2019) & (x.market != "off") & (x.offered > 0)].copy()
        a["intended"] = a.fuel.map(INTENDED[v])
        a["other (half-hours)"] = a.apply(lambda r: r.offered - r[r.intended + " (half-hours)"]
                                          if isinstance(r.intended, str) else r.offered, axis=1)
        o = a[a["other (half-hours)"] > 0]
        L.append(f"Unit-months 1999-2019 that offered (market units): {len(a)}; on the intended rule in every offered "
                 f"half-hour: {len(a) - len(o)}; with some other rule: {len(o)}.\n")
        if len(o):
            r = o.melt(id_vars=["name", "fuel", "month"], value_vars=HH, var_name="rule", value_name="hh")
            r = r[(r.hh > 0) & (r.rule != r.fuel.map(INTENDED[v]).fillna("") + " (half-hours)")]
            u = r.groupby(["name", "fuel", "rule"]).agg(**{"months (count)": ("month", "nunique"), "first": ("month", "min"),
                                                         "last": ("month", "max"), "half-hours (count)": ("hh", "sum")})
            u.index = [f"{n} ({f}): {k.replace(' (half-hours)', '')}" for n, f, k in u.index]
            u.index.name = "unit (fuel): rule other than intended"
            L.append(md(u) + "\n")
    # R11 point 4: set and order of active generators per month, and offered half-hours per unit-month
    L.append(f"\n## Paired seeds, seed {seed}: L1 and L2 against the base case\n")
    L.append("The outage draws (Generator.updateOutage, called for every active generator each half-hour, Arena.java:663-664) "
             "use the same stream in the same order if the set and order of active generators is the same each month "
             "(the log writes them in activeGens order). Offered half-hours per unit and month: coal and gas units offer "
             "whenever not fully out (Generator.offerCapacity > 0), so equal counts are a monthly proxy of equal outage "
             "histories; hydro, wind, solar and battery counts also move with water, wind, sun and the storage plan.\n")
    L.append("| variant | months compared (count) | months with the same units in the same order (count) | first month that differs | coal and gas unit-months, offered half-hours equal (count of total) | first coal or gas unit-month that differs |")
    L.append("|---|---|---|---|---|---|")
    b = X["base"]
    for v in ("L1", "L2"):
        x = X[v]
        mb, mv = b.groupby("month", sort=True).name.apply(list), x.groupby("month", sort=True).name.apply(list)
        months = sorted(set(mb.index) | set(mv.index))
        same = [m for m in months if m in mb.index and m in mv.index and mb[m] == mv[m]]
        diff = [m for m in months if m not in same]
        # several generators share a station name (one row each), so rows are matched by their position in the month
        th = lambda z: z.assign(pos=z.groupby("month").cumcount())[
            z.fuel.isin(["Brown Coal", "Gas Pipeline"]) & (z.market != "off")][["month", "pos", "name", "offered"]]
        j = th(b).merge(th(x), on=["month", "pos", "name"], how="outer", suffixes=("_b", "_v"))
        neq = j[j.offered_b != j.offered_v].sort_values("month")
        first = f"{neq.iloc[0].month} {neq.iloc[0]['name']} ({neq.iloc[0].offered_b:.0f} vs {neq.iloc[0].offered_v:.0f})" if len(neq) else "none"
        L.append(f"| {v} | {len(months)} | {len(same)} | {diff[0] if diff else 'none'} | {len(j) - len(neq)} of {len(j)} | {first} |")
    open(os.path.join(c, "r8_check.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    mode, root = sys.argv[1], os.path.abspath(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    if mode == "make":
        make(root)
    elif mode == "check":
        check(root, seed)
    else:
        analyse(root, seed, os.path.abspath(sys.argv[4]) if len(sys.argv) > 4
                else os.path.join(REPO, "experiments", "validation", "ensemble_2026-11-28"))
