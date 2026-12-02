"""Victorian monthly consumption 1990-1998 rebuilt from the Australian Energy Statistics (R15, 2 Dec 2026).

Why: in generation_consumption_historic (DB-2021-8-21), January 1990 to December 1997 is a linear Excel forecast (about
+1,850 GWh a year) and 1998 is lower than both 1997 and 1999 (40,036 GWh); how 1998 was built is not recorded. The
recorded monthly generation ends in December 1989 and the NEM half-hours start in January 1999.

Source: Australian Energy Statistics 2020, Table F (Victoria), all-sector electricity consumption by financial year,
as kept in simulationSettings/residential_electricity_VIC.csv (column total_twh; scripts/data/residential_electricity_vic.py).

Method:
  1. Level. AES counts consumption, the table counts generation. Their ratio over the recorded financial years
     FY1974-FY1989 (table total / AES total, mean of the 16 years) scales the AES totals: target(FY) = ratio x AES(FY).
  2. Months. Each calendar month takes its mean share of the financial-year total over the recorded FY1980-FY1989.
     January-June 1990 take FY1990's target minus the recorded July-December 1989, shared the same way, so FY1990
     sums to its target. July-December 1998 take their share of FY1999's target.
  3. Fuels. Hydro and gas (gas_ocgt_gwh, gas_steam_gwh) keep the table's values; brown coal = total - hydro - gas.

Usage: python scripts/data/consumption_aes_vic.py [TABLE_CSV] [--to-db]
TABLE_CSV is an export of generation_consumption_historic (date, total_consumption_gwh, browncoal_gwh, hydro_gwh,
gas_steam_gwh, gas_ocgt_gwh, ...); without it the table is read from gr4spdb with psql (PG_BIN, default PostgreSQL 18).
Writes simulationSettings/consumption_aes_VIC.csv (setting historicConsumptionFile) and
scripts/data/consumption_aes_vic.sql (the table consumption_aes_vic, its comment and rows, to load into a database
holding DB-2021-8-21). With --to-db the SQL is also run on gr4spdb (setting historicConsumptionTable).
"""
import io
import os
import subprocess
import sys

import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir))
SET = os.path.join(REPO, "simulationSettings")
PG_BIN = os.environ.get("PG_BIN", "C:/Program Files/PostgreSQL/18/bin")
RATIO_FY = (1974, 1989)
SHAPE_FY = (1980, 1989)
FIRST, LAST = "1990-01-01", "1998-12-01"


def table(path=None):
    if path:
        return pd.read_csv(path, parse_dates=["date"])
    sql = ("SELECT date, total_consumption_gwh, browncoal_gwh, hydro_gwh, gas_steam_gwh, gas_ocgt_gwh "
           "FROM generation_consumption_historic WHERE date < '2000-01-01' ORDER BY date")
    r = subprocess.run([os.path.join(PG_BIN, "psql"), "-U", "postgres", "-d", "gr4spdb", "-c",
                        f"COPY ({sql}) TO STDOUT WITH CSV HEADER"], capture_output=True, text=True, check=True)
    return pd.read_csv(io.StringIO(r.stdout), parse_dates=["date"])


TABLE = "consumption_aes_vic"
COLS = ["date", "total_consumption_gwh", "browncoal_gwh", "hydro_gwh", "gas_ocgt_gwh", "gas_steam_gwh"]


def sql_script(out, ratio):
    comment = (f"Victorian monthly consumption 1990-1998 rebuilt from Australian Energy Statistics 2020 Table F (R15, "
               f"2 Dec 2026; scripts/data/consumption_aes_vic.py). total = {ratio:.6f} (generation_consumption_historic "
               f"/ AES total, mean FY{RATIO_FY[0]}-FY{RATIO_FY[1]}) x AES total (FY), shared by month with the mean "
               f"shares of FY{SHAPE_FY[0]}-FY{SHAPE_FY[1]}; hydro and gas as in generation_consumption_historic; brown "
               "coal = total - hydro - gas. GWh. Replaces those months of generation_consumption_historic in the model "
               "(setting historicConsumptionTable).")
    L = ["-- " + comment, "BEGIN;", f"DROP TABLE IF EXISTS {TABLE};",
         f"CREATE TABLE {TABLE} (date date PRIMARY KEY, total_consumption_gwh double precision NOT NULL, "
         "browncoal_gwh double precision NOT NULL, hydro_gwh double precision NOT NULL, "
         "gas_ocgt_gwh double precision NOT NULL, gas_steam_gwh double precision NOT NULL);",
         f"COMMENT ON TABLE {TABLE} IS '{comment}';", f"INSERT INTO {TABLE} ({', '.join(COLS)}) VALUES"]
    vals = [f"('{r.date:%Y-%m-%d}', {r.total_consumption_gwh:.4f}, {r.browncoal_gwh:.4f}, {r.hydro_gwh:.4f}, "
            f"{r.gas_ocgt_gwh:.4f}, {r.gas_steam_gwh:.4f})" for r in out.itertuples()]
    L.append(",\n".join(vals) + ";")
    L.append("COMMIT;")
    return "\n".join(L) + "\n"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    g = table(args[0] if args else None)
    g["fy"] = g.date.dt.year + (g.date.dt.month >= 7)
    aes = pd.read_csv(os.path.join(SET, "residential_electricity_VIC.csv"), comment="#").set_index("fy").total_twh * 1000
    fy = g.groupby("fy").total_consumption_gwh.sum()
    ratio = (fy.loc[RATIO_FY[0]:RATIO_FY[1]] / aes.loc[RATIO_FY[0]:RATIO_FY[1]]).mean()

    rec = g[(g.fy >= SHAPE_FY[0]) & (g.fy <= SHAPE_FY[1])].copy()
    rec["share"] = rec.total_consumption_gwh / rec.groupby("fy").total_consumption_gwh.transform("sum")
    share = rec.groupby(rec.date.dt.month).share.mean()
    share = share / share.sum()

    out = g[(g.date >= FIRST) & (g.date <= LAST)].copy()
    tot = []
    jd89 = g[(g.date >= "1989-07-01") & (g.date < "1990-01-01")].total_consumption_gwh.sum()
    h1 = share.loc[[1, 2, 3, 4, 5, 6]].sum()
    for _, r in out.iterrows():
        target = ratio * aes.loc[r.fy]
        if r.fy == 1990:  # January-June 1990: FY1990 target minus the recorded second half of 1989
            tot.append((target - jd89) * share.loc[r.date.month] / h1)
        else:
            tot.append(target * share.loc[r.date.month])
    out["total_consumption_gwh"] = tot
    out["browncoal_gwh"] = out.total_consumption_gwh - out.hydro_gwh - out.gas_ocgt_gwh - out.gas_steam_gwh
    assert (out.browncoal_gwh > 0).all()
    path = os.path.join(SET, "consumption_aes_VIC.csv")
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write("# Victorian monthly consumption 1990-1998 rebuilt from AES 2020 Table F (scripts/data/consumption_aes_vic.py)\n"
                f"# total = {ratio:.6f} (table / AES total, mean FY{RATIO_FY[0]}-FY{RATIO_FY[1]}) x AES total (FY), shared "
                f"by month with the mean shares of FY{SHAPE_FY[0]}-FY{SHAPE_FY[1]}; hydro and gas as in "
                "generation_consumption_historic; brown coal = total - hydro - gas. GWh\n")
        out[["date", "total_consumption_gwh", "browncoal_gwh", "hydro_gwh", "gas_ocgt_gwh", "gas_steam_gwh"]].assign(
            date=out.date.dt.strftime("%Y-%m-%d")).to_csv(f, index=False, float_format="%.4f", lineterminator="\n")
    out = out.assign(**{c: out[c].round(4) for c in COLS[1:]})  # the rows as written to the CSV
    sql = os.path.join(REPO, "scripts", "data", "consumption_aes_vic.sql")
    with open(sql, "w", encoding="utf8", newline="\n") as f:
        f.write(sql_script(out, ratio))
    if "--to-db" in sys.argv:
        subprocess.run([os.path.join(PG_BIN, "psql"), "-U", "postgres", "-d", "gr4spdb", "-v", "ON_ERROR_STOP=1",
                        "-q", "-f", sql], check=True)
        print(f"loaded {len(out)} rows into gr4spdb.{TABLE}")
    y = out.groupby(out.date.dt.year).total_consumption_gwh.sum()
    print(f"ratio {ratio:.4f}; calendar-year totals (GWh): " + ", ".join(f"{k} {v:,.0f}" for k, v in y.items()))


if __name__ == "__main__":
    main()
