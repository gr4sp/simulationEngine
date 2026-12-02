# R15: AES consumption from the database table vs the settings file (written by `r15_table_check.py`)

Run `r15_fixes/gas_any_table` (repair/r15-mapping 2dad357; settings: `historicConsumptionTable: consumption_aes_vic`) against `r15_fixes/gas_any_aes` (dc9d8a0, `historicConsumptionFile: consumption_aes_VIC.csv`). Seed 1, 1920-01-01 to 2000-01-01.

| Output file | Rows x columns (count) | Numeric columns (count) | Largest absolute difference (unit of each column) |
|---|---|---|---|
| `VICSimDataYearSummary_seed_1.csv` | 80 x 165 | 165 | 0 |
| `VICSimDataMonthlySummary_seed_1.csv` | 960 x 27 | 26 | 0 |
| `VICSimDataMonthlyPrices_seed_1.csv` | 960 x 10 | 9 | 0 |
