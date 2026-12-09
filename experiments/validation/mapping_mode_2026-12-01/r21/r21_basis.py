"""R21 points 1 and 6 (4 Dec 2026): what the pre-1999 consumption measures, and what domestic_consumers holds.

Point 1. Compares generation_consumption_historic (financial years FY1974-FY1989, the years both sources record)
with the Australian Energy Statistics 2020 Table F (simulationSettings/residential_electricity_VIC.csv):
  total_twh  all-sector electricity consumption, including Division D (power stations' own use and network losses)
  final_twh  total minus Division D: electricity delivered to final consumers
and with the model's own loss factor in mapping mode, 1 / ((1 - 0.0256) (1 - 0.060)) (transmission SPM 7 and
distribution SPM 5 in network_losses_VIC.csv, held at 2006 for 1920-2005).

Point 6. Yearly additions of domestic_consumers against the thesis appendix's census-dwelling interpolation
(appendix.tex l.2125: constant additions between censuses, 19,997 a year 1962-1965, ...), and the values before 1961.

Usage: python r21_basis.py   (reads gr4spdb with psql: PG_BIN, default PostgreSQL 18). Writes r21_basis.md here.
"""
import io
import os
import subprocess

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[os.pardir] * 4))
PG_BIN = os.environ.get("PG_BIN", "C:/Program Files/PostgreSQL/18/bin")
LOSS = 1 / ((1 - 0.0256) * (1 - 0.060))

# appendix.tex l.2125: households added each year between census dwelling counts (first year, last year, addition)
THESIS_ADDITIONS = [(1962, 1965, 19997), (1967, 1970, 25734), (1972, 1975, 22278), (1977, 1980, 23473),
                    (1982, 1985, 21563), (1987, 1990, 17724), (1992, 2006, 28934), (2007, 2010, 32368),
                    (2012, 2015, 42211)]


def q(sql):
    r = subprocess.run([os.path.join(PG_BIN, "psql"), "-U", "postgres", "-d", "gr4spdb", "-c",
                        f"COPY ({sql}) TO STDOUT WITH CSV HEADER"], capture_output=True, text=True, check=True)
    return pd.read_csv(io.StringIO(r.stdout))


def point1():
    g = q("SELECT date, total_consumption_gwh FROM generation_consumption_historic "
          "WHERE date >= '1973-07-01' AND date < '1989-07-01'")
    g["fy"] = pd.to_datetime(g.date).dt.year + (pd.to_datetime(g.date).dt.month >= 7)
    t = g.groupby("fy").total_consumption_gwh.sum()
    a = pd.read_csv(os.path.join(REPO, "simulationSettings", "residential_electricity_VIC.csv"),
                    comment="#").set_index("fy") * 1000
    d = pd.DataFrame({"table_gwh": t, "aes_total_gwh": a.total_twh, "aes_final_gwh": a.final_twh}).loc[1974:1989]
    d["table_over_aes_total"] = d.table_gwh / d.aes_total_gwh
    d["table_over_aes_final"] = d.table_gwh / d.aes_final_gwh
    d["aes_final_over_total"] = d.aes_final_gwh / d.aes_total_gwh
    return d


def point6():
    h = q("SELECT date, domesticconsumers FROM domestic_consumers ORDER BY date")
    h["year"] = pd.to_datetime(h.date).dt.year
    s = h.set_index("year").domesticconsumers
    rows = []
    for y0, y1, add in THESIS_ADDITIONS:
        diffs = s.diff().loc[y0:y1]
        rows.append((f"{y0}-{y1}", add, diffs.min(), diffs.max()))
    return s, pd.DataFrame(rows, columns=["years", "thesis_addition", "table_min_addition", "table_max_addition"])


def main():
    d = point1()
    s, adds = point6()
    m = d[["table_over_aes_total", "table_over_aes_final", "aes_final_over_total"]].agg(["mean", "min", "max"])
    L = ["# R21 points 1 and 6 (written by `r21_basis.py`)", "",
         "## Point 1: generation_consumption_historic against AES 2020 Table F, FY1974-FY1989", "",
         "| FY | Table total (GWh) | AES total, incl. own use and losses (GWh) | AES final use (GWh) | Table / AES total (ratio) | Table / AES final (ratio) | AES final / AES total (ratio) |",
         "|---|---|---|---|---|---|---|"]
    for fy, r in d.iterrows():
        L.append(f"| {fy} | {r.table_gwh:,.0f} | {r.aes_total_gwh:,.0f} | {r.aes_final_gwh:,.0f} | "
                 f"{r.table_over_aes_total:.3f} | {r.table_over_aes_final:.3f} | {r.aes_final_over_total:.3f} |")
    for k in m.index:
        L.append(f"| {k} | | | | {m.loc[k, 'table_over_aes_total']:.4f} | {m.loc[k, 'table_over_aes_final']:.4f} | "
                 f"{m.loc[k, 'aes_final_over_total']:.4f} |")
    L += ["", f"Model loss factor in mapping mode, 1 / ((1 - 0.0256)(1 - 0.060)) (ratio): {LOSS:.4f}", "",
          "## Point 6: domestic_consumers yearly additions against the thesis census-dwelling interpolation", "",
          "| Years | Thesis addition (households/yr) | Table smallest addition (households/yr) | Table largest addition (households/yr) |",
          "|---|---|---|---|"]
    for r in adds.itertuples():
        L.append(f"| {r.years} | {r.thesis_addition:,} | {r.table_min_addition:,.1f} | {r.table_max_addition:,.1f} |")
    L += ["", "Values at selected years (households): " + ", ".join(
        f"{y} {s.loc[y]:,.0f}" for y in (1918, 1921, 1939, 1947, 1954, 1960, 1961, 1966, 1991, 2006))]
    with open(os.path.join(HERE, "r21_basis.md"), "w", encoding="utf8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
