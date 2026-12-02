"""R16 (Angela, 1 Dec 2026): settings of the four price-event runs on v0.3.4, made from the base-case settings.

The v0.3.3 event runs (price_events_2026-11-23/settings_changes.md) changed these lines by hand; this script makes the
same changes so the v0.3.4 settings can be rebuilt:
  nocarbon           VIC.yaml: carbonPriceFile commented out (no carbon price; recorded 1 July 2012 to 30 June 2014)
  hazelwood          generator_parameters_VIC.csv: row Hazelwood,endYear,2019 added (closure 31 Dec 2019, not 31 Mar 2017)
  gas2015            fuel_price_gas_VIC.csv: every year from 2016 set to 4.150 $/GJ nominal (the 2015 value)
  hazelwood_gas2015  both of the last two

Usage: python price_events_settings.py SRC_SETTINGS EVENTS_DIR
  SRC_SETTINGS  the base case's settings folder (for v0.3.4: experiments/validation/ensemble_2026-11-28/settings)
  writes EVENTS_DIR/<event>/settings (then: python seed_ensemble.py EVENTS_DIR/<event> 20 6) and
  EVENTS_DIR/settings_changes.md (every changed line, before and after)
"""
import os, shutil, sys

EVENTS = {"nocarbon": ["carbon"], "hazelwood": ["hazelwood"], "gas2015": ["gas"],
          "hazelwood_gas2015": ["hazelwood", "gas"]}
GAS_2015 = "4.150"


def read(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)


def eol(s):
    return "\r\n" if "\r\n" in s else "\n"


def change(settings, what, log, ev):
    if what == "carbon":
        p = os.path.join(settings, "VIC.yaml")
        s = read(p)
        old = "carbonPriceFile: carbon_price_AU.csv"
        assert s.count(old) == 1 and ("\n" + old) in s, "carbonPriceFile line not found once"
        new = "#" + old + "  # R16 nocarbon: no carbon price"
        write(p, s.replace("\n" + old, "\n" + new))
        log.append((ev, "VIC.yaml", old, new))
    elif what == "hazelwood":
        p = os.path.join(settings, "generator_parameters_VIC.csv")
        s = read(p)
        assert "Hazelwood,endYear" not in s
        new = "Hazelwood,endYear,2019,R16 event run: Hazelwood kept open to 31 Dec 2019 (recorded closure 31 Mar 2017)"
        write(p, s.rstrip("\r\n") + eol(s) + new + eol(s))
        log.append((ev, "generator_parameters_VIC.csv", "(no row)", new))
    elif what == "gas":
        p = os.path.join(settings, "fuel_price_gas_VIC.csv")
        s = read(p)
        e = eol(s)
        lines = s.split(e)
        for i, line in enumerate(lines):
            f = line.split(",", 2)
            if len(f) == 3 and f[0].isdigit() and int(f[0]) >= 2016:
                new = f"{f[0]},{GAS_2015},R16 event run: held at the 2015 value"
                log.append((ev, "fuel_price_gas_VIC.csv", line, new))
                lines[i] = new
        write(p, e.join(lines))


def main():
    src, out = sys.argv[1], sys.argv[2]
    log = []
    for ev, whats in EVENTS.items():
        d = os.path.join(out, ev, "settings")
        if os.path.exists(d):
            shutil.rmtree(d)
        shutil.copytree(src, d)
        for w in whats:
            change(d, w, log, ev)
    rows = ["# Settings of the event runs on v0.3.4\n",
            f"Made by `experiments/validation/price_events_settings.py` from `{src.replace(os.sep, '/')}`. Every other "
            "settings line is the base case's.\n",
            "| Run | File | Line before | Line after |", "|---|---|---|---|"]
    rows += [f"| `{ev}` | `{f}` | `{a}` | `{b}` |" for ev, f, a, b in log]
    write(os.path.join(out, "settings_changes.md"), "\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
