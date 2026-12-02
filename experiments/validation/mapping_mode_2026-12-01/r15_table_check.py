"""R15 (2 Dec 2026): the 1990-1998 AES consumption read from the database table instead of the settings file.

Run gas_any_table: classes of repair/r15-mapping 2dad357 (setting historicConsumptionTable; untracked copy
r15_fixes/cls_table) and its simulationSettings (VIC.yaml historicConsumptionTable: consumption_aes_vic; untracked copy
r15_fixes/settings_table), on gr4spdb with the table loaded (scripts/data/consumption_aes_vic.py --to-db). Compared with
gas_any_aes (dc9d8a0, historicConsumptionFile: consumption_aes_VIC.csv). Seed 1, 1920-01-01 to 2000-01-01.

Usage: python experiments/validation/mapping_mode_2026-12-01/r15_table_check.py
Writes r15/table_check.md.
"""
import glob
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r15_fixes as fx  # noqa: E402


def main():
    d_table = fx.run("gas_any_table", "gas", cls="cls_table", settings="settings_table")
    d_file = os.path.join(fx.FIX, "gas_any_aes")
    yaml = open(os.path.join(d_table, "simulationSettings", "VIC.yaml"), encoding="utf8").read()
    keys = [l for l in yaml.splitlines() if l.startswith("historicConsumption")]
    L = ["# R15: AES consumption from the database table vs the settings file (written by `r15_table_check.py`)", "",
         f"Run `r15_fixes/gas_any_table` (repair/r15-mapping 2dad357; settings: {', '.join(f'`{k}`' for k in keys)}) "
         "against `r15_fixes/gas_any_aes` (dc9d8a0, `historicConsumptionFile: consumption_aes_VIC.csv`). Seed 1, "
         "1920-01-01 to 2000-01-01.", "",
         "| Output file | Rows x columns (count) | Numeric columns (count) | Largest absolute difference (unit of each column) |",
         "|---|---|---|---|"]
    for k in ("YearSummary", "MonthlySummary", "MonthlyPrices"):
        a = pd.read_csv(glob.glob(os.path.join(d_file, "csv", "VIC", f"VICSimData{k}_seed_1.csv"))[0])
        b = pd.read_csv(glob.glob(os.path.join(d_table, "csv", "VIC", f"VICSimData{k}_seed_1.csv"))[0])
        assert a.shape == b.shape and list(a.columns) == list(b.columns)
        num = a.select_dtypes("number").columns
        diff = float((a[num] - b[num]).abs().max().max())
        L.append(f"| `VICSimData{k}_seed_1.csv` | {a.shape[0]} x {a.shape[1]} | {len(num)} | {diff:g} |")
    open(os.path.join(HERE, "r15", "table_check.md"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
