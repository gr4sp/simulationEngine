"""R17 point 7: do the values of domestic_consumers match the thesis's description of how they were built?

Thesis (appendix.tex l.1511-1515, l.2111-2143, as quoted in REPO_REQUESTS R17 point 7): consumers from "Applications and
Proceedings" reports (1903-1911) and SECV annual reports (from 1921), by hand to 1984, forecast to 1993; residential
users published only from 1939; from 1994 SECV users 0 and the total forecast to 2005; dwellings from ABS censuses
(1911-1991, 2006-2016) with constant yearly additions between censuses; 38 % of population from 2016.

This script only describes the table's shape (where the yearly addition changes, i.e. where a straight-line segment
starts) and the ratio to the population tables from 2019; it looks nothing up.

Usage: python experiments/validation/mapping_mode_2026-12-01/r17_domestic_consumers.py [--from-db]
Writes r15/inputs/domestic_consumers.csv, r15/inputs/population_medium_forecast_victoria.csv (with --from-db) and
r15/domestic_consumers_check.md.
"""
import os
import subprocess
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, "r15", "inputs")
PG_BIN = os.environ.get("PG_BIN", "C:/Program Files/PostgreSQL/18/bin")
Q = {"domestic_consumers.csv": "SELECT date, domesticconsumers FROM domestic_consumers ORDER BY date",
     "population_medium_forecast_victoria.csv": "SELECT year, persons FROM population_medium_forecast_victoria ORDER BY year"}
CENSUS = [1911, 1921, 1933, 1947, 1954, 1961, 1966, 1971, 1976, 1981, 1986, 1991, 1996, 2001, 2006, 2011, 2016, 2021]


def main():
    if "--from-db" in sys.argv:
        for f, sql in Q.items():
            r = subprocess.run([os.path.join(PG_BIN, "psql"), "-U", "postgres", "-d", "gr4spdb", "-c",
                                f"COPY ({sql}) TO STDOUT WITH CSV HEADER"], capture_output=True, text=True, check=True)
            open(os.path.join(INP, f), "w", encoding="utf8", newline="").write(r.stdout)
    d = pd.read_csv(os.path.join(INP, "domestic_consumers.csv"), parse_dates=["date"])
    months = sorted(d.date.dt.month.unique())
    d = d.set_index(d.date.dt.year).domesticconsumers
    inc = d.diff()
    starts = [y - 1 for y in inc.index[2:] if abs(inc[y] - inc[y - 1]) > 0.5]  # a new straight segment starts at y-1
    pop = pd.read_csv(os.path.join(INP, "population_medium_forecast_victoria.csv")).set_index("year").persons
    first_regular = next(y for y in starts if y >= 1940 and all(s in CENSUS for s in starts if y <= s <= 2016))
    seg = [s for s in starts if first_regular <= s <= 2016]
    L = ["# R17 point 7: the shape of `domestic_consumers` (written by `r17_domestic_consumers.py`)", "",
         f"Rows: {len(d)}, {d.index.min()}-{d.index.max()}, one per year (month(s) {months}). Values, not sources: the "
         "table is described, nothing is looked up.", "",
         f"- Years where the yearly addition changes (a new straight-line segment starts): {len(starts)}. Every year from "
         f"{d.index.min() + 1} to {first_regular - 1}" if all(y in starts for y in range(d.index.min() + 1, first_regular))
         else f"- Segment starts: {starts}", ]
    L[-1] += (f"; then only in {', '.join(map(str, seg))}" + (", and " + ", ".join(str(s) for s in starts if s > 2016)
                                                               if any(s > 2016 for s in starts) else "") + ".")
    L += [f"- {first_regular}-2016: straight lines between {', '.join(map(str, seg))}, all census years; no break at "
          f"1996 or 2001 (one line 1991-2006). This is the thesis's \"constant yearly additions between censuses\" "
          "with the censuses it names (to 1991, then 2006-2016).",
          f"- Before {first_regular}: a different addition every year, as for values recorded year by year.",
          "- So the table follows the census rule from " + str(first_regular) + ", while the thesis has consumers "
          "recorded by hand to 1984 and forecast to 1993. Which series the table holds in 1961-1993 (consumers or "
          "dwellings) cannot be told from the values.",
          "- Values at census years (count): " + ", ".join(f"{y} {d[y]:,.0f}" for y in seg if y in d.index) + ".",
          "- From 2019, table / population (medium forecast, persons): "
          + ", ".join(f"{y} {d[y] / pop[y]:.4f}" for y in range(2019, d.index.max() + 1) if y in pop.index)
          + " (the thesis: 38 % from 2016). 2017-2018 additions: "
          + ", ".join(f"{y} {inc[y]:,.0f}" for y in (2017, 2018)) + "; 2016-2019 is not one line.", ""]
    open(os.path.join(HERE, "r15", "domestic_consumers_check.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
