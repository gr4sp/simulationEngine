# R23: SECV tariffs 1991-1998 and landfill emission factor (9 Dec 2026)

Written by `experiments/validation/r23_tariffs_landfill.py` from the runs in this folder (seed 1).

## Mapping mode, landfill keys only (map_before -> map_lf)

Year summary: 14 of 13120 numeric cells differ; years with a difference: 1993-1999 (7 years).

| Year | Tariff (c/kWh, real 2019) before | Tariff (c/kWh, real 2019) after | Wholesale ($/MWh) before | Wholesale ($/MWh) after | GHG (Mt CO2-e) before | GHG (Mt CO2-e) after |
|---|---|---|---|---|---|---|
| 1993 | 32.51 | 32.51 | 0.00 | 0.00 | 44.605 | 44.605 |
| 1994 | 33.49 | 33.49 | 0.00 | 0.00 | 44.941 | 44.941 |
| 1995 | 34.51 | 34.51 | 0.00 | 0.00 | 45.414 | 45.414 |
| 1996 | 28.89 | 28.89 | 0.00 | 0.00 | 45.659 | 45.659 |
| 1997 | 28.21 | 28.21 | 0.00 | 0.00 | 47.972 | 47.972 |
| 1998 | 26.68 | 26.68 | 0.00 | 0.00 | 51.450 | 51.450 |
| 1999 | 23.35 | 23.35 | 8.67 | 8.67 | 54.197 | 54.197 |

Month summary: 158 of 24960 numeric cells differ.

## Mapping mode, tariffs only (map_lf -> map_all)

Year summary: 8 of 13120 numeric cells differ; years with a difference: 1991-1998 (8 years).

| Year | Tariff (c/kWh, real 2019) before | Tariff (c/kWh, real 2019) after | Wholesale ($/MWh) before | Wholesale ($/MWh) after | GHG (Mt CO2-e) before | GHG (Mt CO2-e) after |
|---|---|---|---|---|---|---|
| 1991 | 31.23 | 17.61 | 0.00 | 0.00 | 44.296 | 44.296 |
| 1992 | 32.06 | 17.86 | 0.00 | 0.00 | 44.926 | 44.926 |
| 1993 | 32.51 | 17.71 | 0.00 | 0.00 | 44.605 | 44.605 |
| 1994 | 33.49 | 17.33 | 0.00 | 0.00 | 44.941 | 44.941 |
| 1995 | 34.51 | 16.58 | 0.00 | 0.00 | 45.414 | 45.414 |
| 1996 | 28.89 | 16.21 | 0.00 | 0.00 | 45.659 | 45.659 |
| 1997 | 28.21 | 16.12 | 0.00 | 0.00 | 47.972 | 47.972 |
| 1998 | 26.68 | 16.02 | 0.00 | 0.00 | 51.450 | 51.450 |

Month summary: 96 of 24960 numeric cells differ.

## Release settings, both changes (base_before -> base_all)

Year summary: 105 of 52205 numeric cells differ; years with a difference: 1998-2049 (52 years).

| Year | Tariff (c/kWh, real 2019) before | Tariff (c/kWh, real 2019) after | Wholesale ($/MWh) before | Wholesale ($/MWh) after | GHG (Mt CO2-e) before | GHG (Mt CO2-e) after |
|---|---|---|---|---|---|---|
| 1998 | 26.68 | 16.02 | 0.00 | 0.00 | 51.450 | 51.450 |
| 1999 | 23.35 | 23.35 | 8.69 | 8.69 | 54.207 | 54.208 |
| 2000 | 21.67 | 21.67 | 11.15 | 11.15 | 57.494 | 57.495 |
| 2005 | 23.04 | 23.04 | 21.32 | 21.32 | 62.445 | 62.452 |
| 2010 | 28.02 | 28.02 | 21.06 | 21.06 | 64.598 | 64.608 |
| 2019 | 31.54 | 31.54 | 61.92 | 61.92 | 44.739 | 44.749 |
| 2030 | 24.27 | 24.27 | 24.57 | 24.57 | 28.394 | 28.400 |
| 2040 | 45.51 | 45.51 | 390.57 | 390.57 | 30.080 | 30.084 |

Month summary: 1260 of 16536 numeric cells differ.

## Tariff rows entered (tariffshistoric, scripts/data/tariffshistoric_secv_1991_1998.sql)

| Year | Source | GD/GR first 1020 kWh/qtr (c/kWh) | GD/GR balance (c/kWh) | Y6/J6 (c/kWh) | Supply charge ($/quarter, not averaged) | average_dckwh (c/kWh, nominal) | cpi_conversion (-) | Real 2019 (c/kWh) |
|---|---|---|---|---|---|---|---|---|
| 1990 | SECV GD&GR + Y&J (thesis row, kept) |  |  |  |  | 13.64 | 2.00 | 27.28 |
| 1991 | SECV 1990-91 App. 15 | 11.72 | 12.30 | 3.21 | 14.22 | 9.08 | 1.94 | 17.61 |
| 1992 | SECV 1991-92 App. 14 | 12.01 | 12.61 | 3.29 | 14.58 | 9.30 | 1.92 | 17.86 |
| 1993 | SECV 1992-93 App. 14 | 11.87 | 12.50 | 3.74 | 33.93 | 9.37 | 1.89 | 17.71 |
| 1994 | 1993 schedule held | 11.87 | 12.50 | 3.74 | 33.93 | 9.37 | 1.85 | 17.33 |
| 1995 | 1993 schedule held | 11.87 | 12.50 | 3.74 | 33.93 | 9.37 | 1.77 | 16.58 |
| 1996 | 1993 schedule held | 11.87 | 12.50 | 3.74 | 33.93 | 9.37 | 1.73 | 16.21 |
| 1997 | 1993 schedule held | 11.87 | 12.50 | 3.74 | 33.93 | 9.37 | 1.72 | 16.12 |
| 1998 | 1993 schedule held | 11.87 | 12.50 | 3.74 | 33.93 | 9.37 | 1.71 | 16.02 |

1990's average_dckwh also averages its $21.30/quarter minimum charge and a first block of 24.35 c/kWh (R15, kept as mapped), so part of the 1990-1991 step is the change of columns, not of prices.

