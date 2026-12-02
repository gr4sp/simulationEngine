# R19 point 1: the run behind the ERSS validation table (written by `r19_original_run.py`)

## 1. The ERSS table from the pinned run, with `validation_statistics.py` of tag `v0.1-article`

| Indicator | Period | n (count) | MAE (unit) | RMSE (unit) | MBE (unit) | NRMSE (%) | NSE (-) | Same as ERSS table (rounded as printed) |
|---|---|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 2005-04 to 2020-06 | 183 | 24.89 | 35.22 | -7.43 | 63.0 | 0.15 | yes |
| Wholesale price (annual) ($/MWh) | 2005-2020 | 16 | 14.08 | 18.33 | -6.83 | 32.7 | 0.50 | yes |
| RE share (annual) (pp) | 2005-2020 | 16 | 2.77 | 3.19 | +2.35 | 29.6 | 0.74 | yes |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | 13 | 12.14 | 14.39 | -12.14 | 44.7 | -5.80 | yes |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 10 | 5.92 | 7.51 | +2.14 | 35.3 | -21.90 | yes |
| GHGE (annual) (Mt) | 2005-2018 | 14 | 1.92 | 2.78 | -0.17 | 4.5 | 0.71 | yes |
| GHGE (annual, full) (Mt) | 1998-2018 | 21 | 2.53 | 3.44 | -1.36 | 5.6 | 0.37 | yes |

Every statistic as printed in the ERSS table: yes.

## 2. Can the pinned run be rebuilt?

Rerun of tag `v0.1-article` with its own `simulationSettings/` (seed 1, 1998-2051, DB-2021-8-21), outputs in `r19_comparison_2026-12-03/v01_rerun_s1/`. Cells compared on the common columns and years (numeric; difference > 1e-9 or present on one side only).

| Pair | Years (count) | Columns (count) | Cells differing (count) | Largest difference, annual primary price ($/MWh) | Largest difference, tariff (c/kWh) | Largest difference, renewable share (fraction) |
|---|---|---|---|---|---|---|
| pinned vs v0.1-article rerun | 53 | 914 | 3,041 | 234.04 | 57.96 | 0.3698 |
| pinned vs BAU.csv | 53 | 914 | 20,701 | 234.04 | 57.96 | 0.3115 |
| pinned vs seed_1621753227017 (1902-2051) | 53 | 401 | 2,930 | 234.04 | 57.96 | 0.3698 |
| v0.1-article rerun vs seed_1621753227017 | 53 | 408 | 3,120 | 0.12 | 0.04 | 0.0004 |

Largest difference by period, pinned vs v0.1-article rerun:

| Column (unit) | 1998-2019 | 2020-2050 |
|---|---|---|
| Primary Wholesale ($/MWh) | 0.0802 | 234 |
| Avg Tariff (c/kWh) | 0.01604 | 57.96 |
| Percentage Renewable Production (fraction) | 7.278e-05 | 0.3698 |
| GHG Emissions (t CO2-e) | 0.0005342 | 1.934 |
| Number of Domestic Consumers (count) | 0 | 0 |

ERSS statistics of the v0.1-article rerun (same code as section 1):

| Indicator | MAE (unit) | RMSE (unit) | MBE (unit) | NRMSE (%) | NSE (-) | ERSS table NSE (-) |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 24.89 | 35.22 | -7.42 | 63.0 | 0.15 | 0.15 |
| Wholesale price (annual) ($/MWh) | 14.07 | 18.32 | -6.82 | 32.7 | 0.50 | 0.50 |
| RE share (annual) (pp) | 2.77 | 3.19 | +2.35 | 29.6 | 0.74 | 0.74 |
| Tariffs vs Oakley Greenwood (c/kWh) | 12.14 | 14.39 | -12.14 | 44.7 | -5.80 | -5.80 |
| Tariffs vs St Vincent de Paul (c/kWh) | 5.92 | 7.51 | +2.14 | 35.3 | -21.89 | -21.90 |
| GHGE (annual) (Mt) | 1.92 | 2.78 | -0.17 | 4.5 | 0.71 | 0.71 |
| GHGE (annual, full) (Mt) | 2.53 | 3.44 | -1.36 | 5.6 | 0.37 | 0.37 |

## What is missing

- The pinned files were committed on 13 Aug 2026 (`5e76b63`) as a stand-in: the notebook behind the published figures read `VICSimData{Year,Monthly}Summary_160221-BAU-1998-2051.csv`, which was never committed and is not on this machine. The commit message says the stand-in reproduces the published statistics to within 0.03.
- No record gives the pinned run's model commit, settings or seed, and the tagged code with its own settings does not rebuild it exactly. Over 1998-2019 the rerun is close (tables above); the large differences are in 2020-2050 (the forecast; cause not identified: settings, code or database). R19 asks to stop if the run cannot be rebuilt exactly: the outputs are known and reproduce the table, their exact provenance is not.
