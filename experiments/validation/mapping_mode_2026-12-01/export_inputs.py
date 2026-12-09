"""Export the database tables the mapping-mode checks recompute from into r15/inputs/ (not committed).

The same exports as r15_mapping.py --from-db, r15_emissions.py --from-db and r17_domestic_consumers.py --from-db,
without the analyses of those records (which need the runs of the versions they were made on).

Usage: python experiments/validation/mapping_mode_2026-12-01/export_inputs.py
  needs psql: PG_BIN (default C:/Program Files/PostgreSQL/18/bin), database gr4spdb, user postgres
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r15_emissions as em  # noqa: E402
import r15_mapping as rm  # noqa: E402
import r17_domestic_consumers as r17  # noqa: E402


def main():
    rm.export_inputs()
    em.export()
    os.makedirs(r17.INP, exist_ok=True)
    for f, sql in r17.Q.items():
        r = subprocess.run([os.path.join(r17.PG_BIN, "psql"), "-U", "postgres", "-d", "gr4spdb", "-c",
                            f"COPY ({sql}) TO STDOUT WITH CSV HEADER"], capture_output=True, text=True, check=True)
        open(os.path.join(r17.INP, f), "w", encoding="utf8", newline="").write(r.stdout)
        print("exported", f)


if __name__ == "__main__":
    main()
