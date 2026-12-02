# R19: the original model and v0.3.5 on the same bases (written by `r19_compare.py`)

Original = the pinned run behind the ERSS table (`simulationData/*_bau19982051.csv`; Angela, 3 Dec: option (a); its commit, settings and seed are not recorded, see `original_run.md`). Base = v0.3.5 base case (`ensemble_2026-11-28`), L1 and L2 = the thesis offer rule on v0.3.5 (`r8_lcoe_2026-12-02`), seeds 1-100 each. Ensemble cells: median (5th to 95th percentile) [Monte Carlo SE of the median]; best seed = the highest NSE of the 100 (what choosing one run by its fit would report). Bases: see the script's docstring. Units: price $/MWh, renewable share pp, tariff c/kWh, emissions Mt CO2-e, NRMSE % of the observed mean, NSE none.

## ERSS basis (the ERSS table periods and comparators)

### MAE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 2005-04 to 2020-06 | 24.89 | 23.31 (21.48 to 25.79) [0.161] | 21.02 (seed 45) | 33.51 (30.74 to 38.09) [0.397] | 31.54 (29.26 to 34.90) [0.168] |
| Wholesale price (annual) ($/MWh) | 2005-2020 | 14.08 | 16.29 (13.53 to 18.43) [0.229] | 12.53 (seed 85) | 18.42 (14.58 to 22.05) [0.283] | 21.33 (18.58 to 25.26) [0.265] |
| RE share (annual) (pp) | 2005-2020 | 2.77 | 0.89 (0.87 to 0.91) [0.002] | 0.88 (seed 75) | 2.82 (2.73 to 2.88) [0.008] | 0.92 (0.89 to 0.94) [0.002] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | 12.14 | 3.33 (3.09 to 3.50) [0.020] | 2.88 (seed 85) | 3.47 (3.10 to 4.05) [0.035] | 3.34 (3.01 to 3.63) [0.016] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 5.92 | 11.18 (10.87 to 11.60) [0.032] | 10.75 (seed 79) | 11.04 (10.51 to 11.91) [0.045] | 10.51 (10.16 to 11.14) [0.039] |
| GHGE (annual) (Mt) | 2005-2018 | 1.92 | 2.04 (1.98 to 2.10) [0.003] | 2.03 (seed 46) | 2.58 (2.44 to 2.69) [0.007] | 1.97 (1.92 to 2.03) [0.005] |
| GHGE (annual, full) (Mt) | 1998-2018 | 2.53 | 2.91 (2.87 to 2.96) [0.003] | 2.91 (seed 46) | 2.94 (2.85 to 3.02) [0.006] | 2.69 (2.65 to 2.73) [0.003] |

### RMSE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 2005-04 to 2020-06 | 35.22 | 40.26 (34.64 to 48.75) [0.524] | 32.33 (seed 45) | 56.63 (47.71 to 71.46) [1.026] | 48.68 (42.78 to 58.64) [0.495] |
| Wholesale price (annual) ($/MWh) | 2005-2020 | 18.33 | 20.81 (17.11 to 23.47) [0.243] | 15.74 (seed 85) | 23.57 (18.85 to 27.69) [0.221] | 28.12 (24.35 to 32.31) [0.336] |
| RE share (annual) (pp) | 2005-2020 | 3.19 | 2.12 (2.07 to 2.18) [0.005] | 2.06 (seed 75) | 3.41 (3.30 to 3.50) [0.009] | 2.18 (2.12 to 2.20) [0.004] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | 14.39 | 3.85 (3.66 to 3.96) [0.017] | 3.42 (seed 85) | 4.29 (4.04 to 4.82) [0.022] | 4.18 (3.90 to 4.36) [0.021] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 7.51 | 11.49 (11.23 to 11.89) [0.033] | 11.10 (seed 79) | 11.38 (10.82 to 12.28) [0.040] | 10.82 (10.49 to 11.42) [0.036] |
| GHGE (annual) (Mt) | 2005-2018 | 2.78 | 2.89 (2.83 to 2.97) [0.005] | 2.81 (seed 46) | 3.11 (3.01 to 3.20) [0.007] | 2.84 (2.78 to 2.92) [0.005] |
| GHGE (annual, full) (Mt) | 1998-2018 | 3.44 | 3.80 (3.77 to 3.85) [0.003] | 3.77 (seed 46) | 3.60 (3.54 to 3.65) [0.006] | 3.59 (3.55 to 3.63) [0.004] |

### MBE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 2005-04 to 2020-06 | -7.43 | -13.48 (-15.93 to -10.75) [0.238] | -13.82 (seed 45) | -8.57 (-12.70 to -3.71) [0.187] | -15.22 (-18.23 to -12.59) [0.185] |
| Wholesale price (annual) ($/MWh) | 2005-2020 | -6.83 | -13.96 (-16.63 to -11.09) [0.264] | -8.72 (seed 85) | -8.07 (-12.56 to -3.72) [0.262] | -15.00 (-18.32 to -12.56) [0.252] |
| RE share (annual) (pp) | 2005-2020 | 2.35 | 0.38 (0.36 to 0.41) [0.002] | 0.35 (seed 75) | -2.76 (-2.82 to -2.67) [0.007] | 0.36 (0.33 to 0.38) [0.001] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | -12.14 | -3.32 (-3.49 to -2.96) [0.022] | -2.88 (seed 85) | -3.00 (-3.34 to -2.39) [0.043] | -3.08 (-3.36 to -2.61) [0.026] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 2.14 | 11.18 (10.87 to 11.60) [0.032] | 10.75 (seed 79) | 11.04 (10.51 to 11.91) [0.045] | 10.51 (10.16 to 11.14) [0.039] |
| GHGE (annual) (Mt) | 2005-2018 | -0.17 | -0.55 (-0.63 to -0.49) [0.004] | -0.52 (seed 46) | 1.41 (1.24 to 1.52) [0.013] | -0.06 (-0.23 to 0.03) [0.011] |
| GHGE (annual, full) (Mt) | 1998-2018 | -1.36 | -1.92 (-1.98 to -1.88) [0.004] | -1.91 (seed 46) | -0.27 (-0.40 to -0.20) [0.011] | -1.42 (-1.53 to -1.34) [0.010] |

### NRMSE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 2005-04 to 2020-06 | 63.0 | 72.0 (61.9 to 87.2) [0.94] | 57.8 (seed 45) | 101.3 (85.3 to 127.8) [1.83] | 87.0 (76.5 to 104.8) [0.89] |
| Wholesale price (annual) ($/MWh) | 2005-2020 | 32.7 | 37.2 (30.6 to 41.9) [0.43] | 28.1 (seed 85) | 42.1 (33.7 to 49.5) [0.39] | 50.2 (43.5 to 57.7) [0.60] |
| RE share (annual) (pp) | 2005-2020 | 29.6 | 19.7 (19.2 to 20.2) [0.04] | 19.1 (seed 75) | 31.6 (30.7 to 32.5) [0.08] | 20.2 (19.7 to 20.4) [0.04] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | 44.7 | 11.9 (11.4 to 12.3) [0.05] | 10.6 (seed 85) | 13.3 (12.5 to 15.0) [0.07] | 13.0 (12.1 to 13.5) [0.07] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 35.3 | 54.0 (52.8 to 55.9) [0.15] | 52.2 (seed 79) | 53.5 (50.9 to 57.7) [0.19] | 50.9 (49.3 to 53.7) [0.17] |
| GHGE (annual) (Mt) | 2005-2018 | 4.5 | 4.7 (4.6 to 4.9) [0.01] | 4.6 (seed 46) | 5.1 (4.9 to 5.2) [0.01] | 4.6 (4.6 to 4.8) [0.01] |
| GHGE (annual, full) (Mt) | 1998-2018 | 5.6 | 6.2 (6.1 to 6.3) [0.00] | 6.1 (seed 46) | 5.9 (5.8 to 6.0) [0.01] | 5.8 (5.8 to 5.9) [0.01] |

### NSE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 2005-04 to 2020-06 | 0.15 | -0.10 (-0.62 to 0.18) [0.029] | 0.29 (seed 45) | -1.19 (-2.48 to -0.55) [0.079] | -0.62 (-1.34 to -0.25) [0.033] |
| Wholesale price (annual) ($/MWh) | 2005-2020 | 0.50 | 0.35 (0.18 to 0.56) [0.015] | 0.63 (seed 85) | 0.17 (-0.15 to 0.47) [0.016] | -0.18 (-0.56 to 0.11) [0.028] |
| RE share (annual) (pp) | 2005-2020 | 0.74 | 0.88 (0.88 to 0.89) [0.000] | 0.89 (seed 75) | 0.70 (0.68 to 0.72) [0.002] | 0.88 (0.88 to 0.88) [0.000] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | -5.80 | 0.51 (0.48 to 0.56) [0.004] | 0.62 (seed 85) | 0.39 (0.24 to 0.46) [0.006] | 0.43 (0.37 to 0.50) [0.006] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | -21.90 | -52.60 (-56.48 to -50.25) [0.307] | -49.07 (seed 79) | -51.65 (-60.23 to -46.60) [0.368] | -46.56 (-52.03 to -43.68) [0.319] |
| GHGE (annual) (Mt) | 2005-2018 | 0.71 | 0.69 (0.67 to 0.70) [0.001] | 0.70 (seed 46) | 0.64 (0.62 to 0.66) [0.002] | 0.70 (0.68 to 0.71) [0.001] |
| GHGE (annual, full) (Mt) | 1998-2018 | 0.37 | 0.23 (0.21 to 0.24) [0.001] | 0.24 (seed 46) | 0.31 (0.29 to 0.33) [0.002] | 0.31 (0.30 to 0.33) [0.001] |

## Today's basis (the MethodsX validation table)

### MAE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 1999-01 to 2020-06 | 20.10 | 20.44 (19.09 to 22.49) [0.104] | 18.72 (seed 45) | 27.51 (25.19 to 30.73) [0.267] | 25.31 (23.92 to 27.72) [0.135] |
| Wholesale price (annual) ($/MWh) | 1999-2020 | 12.63 | 14.82 (12.89 to 16.36) [0.163] | 13.04 (seed 36) | 15.73 (13.04 to 18.62) [0.161] | 16.93 (15.11 to 19.76) [0.219] |
| RE share (annual) (pp) | 2005 (Apr-Dec) to 2020 (Jan-Jun) | 2.92 | 0.62 (0.59 to 0.63) [0.001] | 0.58 (seed 86) | 2.84 (2.74 to 2.93) [0.008] | 0.63 (0.61 to 0.65) [0.002] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | 12.14 | 3.33 (3.09 to 3.50) [0.020] | 2.88 (seed 85) | 3.47 (3.10 to 4.05) [0.035] | 3.34 (3.01 to 3.63) [0.016] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 5.92 | 11.18 (10.87 to 11.60) [0.032] | 10.75 (seed 79) | 11.04 (10.51 to 11.91) [0.045] | 10.51 (10.16 to 11.14) [0.039] |
| GHGE (annual) (Mt) | 2005-2018 | 1.92 | 2.04 (1.98 to 2.10) [0.003] | 2.03 (seed 46) | 2.58 (2.44 to 2.69) [0.007] | 1.97 (1.92 to 2.03) [0.005] |
| GHGE (annual, full) (Mt) | 1999-2018 | 2.22 | 2.67 (2.63 to 2.72) [0.003] | 2.67 (seed 46) | 2.70 (2.61 to 2.78) [0.006] | 2.43 (2.39 to 2.48) [0.003] |
| GHGE (annual, July-June) (Mt) | July-June 2005-2018 | 1.45 | 1.10 (1.04 to 1.17) [0.004] | 1.04 (seed 73) | 2.09 (1.96 to 2.19) [0.009] | 1.20 (1.12 to 1.26) [0.005] |
| GHGE (annual, July-June, full) (Mt) | July-June 2000-2018 | 1.66 | 1.86 (1.82 to 1.91) [0.004] | 1.81 (seed 73) | 2.28 (2.19 to 2.34) [0.009] | 1.76 (1.71 to 1.81) [0.003] |

### RMSE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 1999-01 to 2020-06 | 28.37 | 33.17 (28.47 to 41.01) [0.611] | 27.40 (seed 45) | 49.91 (41.37 to 62.54) [1.000] | 39.94 (34.76 to 48.14) [0.613] |
| Wholesale price (annual) ($/MWh) | 1999-2020 | 15.44 | 17.74 (15.59 to 19.71) [0.158] | 14.90 (seed 36) | 20.42 (16.56 to 24.00) [0.360] | 22.33 (19.19 to 25.86) [0.236] |
| RE share (annual) (pp) | 2005 (Apr-Dec) to 2020 (Jan-Jun) | 3.28 | 1.09 (1.04 to 1.11) [0.002] | 1.01 (seed 86) | 3.45 (3.33 to 3.55) [0.009] | 1.10 (1.07 to 1.11) [0.001] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | 14.39 | 3.85 (3.66 to 3.96) [0.017] | 3.42 (seed 85) | 4.29 (4.04 to 4.82) [0.022] | 4.18 (3.90 to 4.36) [0.021] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 7.51 | 11.49 (11.23 to 11.89) [0.033] | 11.10 (seed 79) | 11.38 (10.82 to 12.28) [0.040] | 10.82 (10.49 to 11.42) [0.036] |
| GHGE (annual) (Mt) | 2005-2018 | 2.78 | 2.89 (2.83 to 2.97) [0.005] | 2.81 (seed 46) | 3.11 (3.01 to 3.20) [0.007] | 2.84 (2.78 to 2.92) [0.005] |
| GHGE (annual, full) (Mt) | 1999-2018 | 2.93 | 3.49 (3.45 to 3.55) [0.003] | 3.45 (seed 46) | 3.26 (3.19 to 3.32) [0.006] | 3.24 (3.20 to 3.29) [0.004] |
| GHGE (annual, July-June) (Mt) | July-June 2005-2018 | 1.93 | 1.41 (1.35 to 1.49) [0.004] | 1.31 (seed 73) | 2.54 (2.43 to 2.64) [0.008] | 1.53 (1.45 to 1.59) [0.005] |
| GHGE (annual, July-June, full) (Mt) | July-June 2000-2018 | 2.07 | 2.43 (2.40 to 2.48) [0.003] | 2.38 (seed 73) | 2.67 (2.58 to 2.73) [0.005] | 2.22 (2.18 to 2.27) [0.003] |

### MBE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 1999-01 to 2020-06 | -3.67 | -12.32 (-14.00 to -10.42) [0.163] | -12.52 (seed 45) | -6.71 (-9.54 to -3.44) [0.191] | -11.07 (-13.00 to -9.13) [0.154] |
| Wholesale price (annual) ($/MWh) | 1999-2020 | -3.48 | -12.60 (-14.41 to -10.37) [0.204] | -11.99 (seed 36) | -6.10 (-9.63 to -3.19) [0.247] | -11.24 (-13.33 to -9.29) [0.152] |
| RE share (annual) (pp) | 2005 (Apr-Dec) to 2020 (Jan-Jun) | 2.50 | 0.10 (0.08 to 0.12) [0.001] | 0.09 (seed 86) | -2.78 (-2.87 to -2.68) [0.009] | 0.07 (0.05 to 0.09) [0.002] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | -12.14 | -3.32 (-3.49 to -2.96) [0.022] | -2.88 (seed 85) | -3.00 (-3.34 to -2.39) [0.043] | -3.08 (-3.36 to -2.61) [0.026] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 2.14 | 11.18 (10.87 to 11.60) [0.032] | 10.75 (seed 79) | 11.04 (10.51 to 11.91) [0.045] | 10.51 (10.16 to 11.14) [0.039] |
| GHGE (annual) (Mt) | 2005-2018 | -0.17 | -0.55 (-0.63 to -0.49) [0.004] | -0.52 (seed 46) | 1.41 (1.24 to 1.52) [0.013] | -0.06 (-0.23 to 0.03) [0.011] |
| GHGE (annual, full) (Mt) | 1999-2018 | -0.99 | -1.63 (-1.69 to -1.58) [0.004] | -1.62 (seed 46) | 0.10 (-0.04 to 0.18) [0.012] | -1.10 (-1.22 to -1.02) [0.010] |
| GHGE (annual, July-June) (Mt) | July-June 2005-2018 | 1.06 | 0.07 (0.00 to 0.13) [0.006] | 0.10 (seed 73) | 1.97 (1.82 to 2.08) [0.011] | 0.57 (0.41 to 0.67) [0.009] |
| GHGE (annual, July-June, full) (Mt) | July-June 2000-2018 | 0.19 | -1.00 (-1.05 to -0.95) [0.004] | -0.97 (seed 73) | 0.72 (0.60 to 0.81) [0.009] | -0.47 (-0.58 to -0.38) [0.010] |

### NRMSE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 1999-01 to 2020-06 | 61.6 | 72.1 (61.8 to 89.1) [1.33] | 59.5 (seed 45) | 108.4 (89.9 to 135.8) [2.17] | 86.7 (75.5 to 104.6) [1.33] |
| Wholesale price (annual) ($/MWh) | 1999-2020 | 33.3 | 38.3 (33.6 to 42.5) [0.34] | 32.1 (seed 36) | 44.1 (35.7 to 51.8) [0.78] | 48.2 (41.4 to 55.8) [0.51] |
| RE share (annual) (pp) | 2005 (Apr-Dec) to 2020 (Jan-Jun) | 30.5 | 10.1 (9.7 to 10.3) [0.02] | 9.4 (seed 86) | 32.0 (30.9 to 32.9) [0.08] | 10.2 (10.0 to 10.3) [0.01] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | 44.7 | 11.9 (11.4 to 12.3) [0.05] | 10.6 (seed 85) | 13.3 (12.5 to 15.0) [0.07] | 13.0 (12.1 to 13.5) [0.07] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | 35.3 | 54.0 (52.8 to 55.9) [0.15] | 52.2 (seed 79) | 53.5 (50.9 to 57.7) [0.19] | 50.9 (49.3 to 53.7) [0.17] |
| GHGE (annual) (Mt) | 2005-2018 | 4.5 | 4.7 (4.6 to 4.9) [0.01] | 4.6 (seed 46) | 5.1 (4.9 to 5.2) [0.01] | 4.6 (4.6 to 4.8) [0.01] |
| GHGE (annual, full) (Mt) | 1999-2018 | 4.8 | 5.7 (5.6 to 5.8) [0.01] | 5.6 (seed 46) | 5.3 (5.2 to 5.4) [0.01] | 5.3 (5.2 to 5.4) [0.01] |
| GHGE (annual, July-June) (Mt) | July-June 2005-2018 | 3.2 | 2.3 (2.2 to 2.4) [0.01] | 2.1 (seed 73) | 4.2 (4.0 to 4.3) [0.01] | 2.5 (2.4 to 2.6) [0.01] |
| GHGE (annual, July-June, full) (Mt) | July-June 2000-2018 | 3.4 | 4.0 (3.9 to 4.0) [0.01] | 3.9 (seed 73) | 4.4 (4.2 to 4.4) [0.01] | 3.6 (3.5 to 3.7) [0.01] |

### NSE

| Indicator (unit) | Period | Original, one run | Base, median (5-95 %) [MCSE] | Base, best seed | L1, median (5-95 %) [MCSE] | L2, median (5-95 %) [MCSE] |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 1999-01 to 2020-06 | 0.07 | -0.27 (-0.94 to 0.07) [0.047] | 0.14 (seed 45) | -1.87 (-3.50 to -0.97) [0.114] | -0.84 (-1.67 to -0.39) [0.057] |
| Wholesale price (annual) ($/MWh) | 1999-2020 | 0.54 | 0.40 (0.26 to 0.54) [0.011] | 0.58 (seed 36) | 0.20 (-0.10 to 0.48) [0.028] | 0.05 (-0.28 to 0.30) [0.020] |
| RE share (annual) (pp) | 2005 (Apr-Dec) to 2020 (Jan-Jun) | 0.72 | 0.97 (0.97 to 0.97) [0.000] | 0.97 (seed 86) | 0.69 (0.68 to 0.71) [0.002] | 0.97 (0.97 to 0.97) [0.000] |
| Tariffs vs Oakley Greenwood (c/kWh) | 2001-2002, 2007-2017 | -5.80 | 0.51 (0.48 to 0.56) [0.004] | 0.62 (seed 85) | 0.39 (0.24 to 0.46) [0.006] | 0.43 (0.37 to 0.50) [0.006] |
| Tariffs vs St Vincent de Paul (c/kWh) | 2010-2019 | -21.90 | -52.60 (-56.48 to -50.25) [0.307] | -49.07 (seed 79) | -51.65 (-60.23 to -46.60) [0.368] | -46.56 (-52.03 to -43.68) [0.319] |
| GHGE (annual) (Mt) | 2005-2018 | 0.71 | 0.69 (0.67 to 0.70) [0.001] | 0.70 (seed 46) | 0.64 (0.62 to 0.66) [0.002] | 0.70 (0.68 to 0.71) [0.001] |
| GHGE (annual, full) (Mt) | 1999-2018 | 0.56 | 0.37 (0.35 to 0.39) [0.001] | 0.39 (seed 46) | 0.45 (0.44 to 0.48) [0.002] | 0.46 (0.44 to 0.47) [0.001] |
| GHGE (annual, July-June) (Mt) | July-June 2005-2018 | 0.86 | 0.93 (0.92 to 0.93) [0.000] | 0.94 (seed 73) | 0.76 (0.74 to 0.78) [0.002] | 0.91 (0.90 to 0.92) [0.001] |
| GHGE (annual, July-June, full) (Mt) | July-June 2000-2018 | 0.79 | 0.71 (0.70 to 0.72) [0.001] | 0.72 (seed 73) | 0.65 (0.64 to 0.67) [0.001] | 0.76 (0.75 to 0.77) [0.001] |

## One table (point 5): NSE (-)

Rows: indicators; the ERSS basis on the ERSS periods, today's on the MethodsX periods (the July-June emissions rows exist on today's basis only). Ensembles: median over seeds 1-100.

| Indicator (unit) | Original, ERSS basis | Original, today's basis | v0.3.5, ERSS basis | v0.3.5, today's basis | L1, ERSS basis | L1, today's basis | L2, ERSS basis | L2, today's basis |
|---|---|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | 0.15 | 0.07 | -0.10 | -0.27 | -1.19 | -1.87 | -0.62 | -0.84 |
| Wholesale price (annual) ($/MWh) | 0.50 | 0.54 | 0.35 | 0.40 | 0.17 | 0.20 | -0.18 | 0.05 |
| RE share (annual) (pp) | 0.74 | 0.72 | 0.88 | 0.97 | 0.70 | 0.69 | 0.88 | 0.97 |
| Tariffs vs Oakley Greenwood (c/kWh) | -5.80 | -5.80 | 0.51 | 0.51 | 0.39 | 0.39 | 0.43 | 0.43 |
| Tariffs vs St Vincent de Paul (c/kWh) | -21.90 | -21.90 | -52.60 | -52.60 | -51.65 | -51.65 | -46.56 | -46.56 |
| GHGE (annual) (Mt) | 0.71 | 0.71 | 0.69 | 0.69 | 0.64 | 0.64 | 0.70 | 0.70 |
| GHGE (annual, full) (Mt) | 0.37 | 0.56 | 0.23 | 0.37 | 0.31 | 0.45 | 0.31 | 0.46 |
| GHGE (annual, July-June) (Mt) | - | 0.86 | - | 0.93 | - | 0.76 | - | 0.91 |
| GHGE (annual, July-June, full) (Mt) | - | 0.79 | - | 0.71 | - | 0.65 | - | 0.76 |

## One table (point 5): MBE (indicator's unit)

Rows: indicators; the ERSS basis on the ERSS periods, today's on the MethodsX periods (the July-June emissions rows exist on today's basis only). Ensembles: median over seeds 1-100.

| Indicator (unit) | Original, ERSS basis | Original, today's basis | v0.3.5, ERSS basis | v0.3.5, today's basis | L1, ERSS basis | L1, today's basis | L2, ERSS basis | L2, today's basis |
|---|---|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | -7.43 | -3.67 | -13.48 | -12.32 | -8.57 | -6.71 | -15.22 | -11.07 |
| Wholesale price (annual) ($/MWh) | -6.83 | -3.48 | -13.96 | -12.60 | -8.07 | -6.10 | -15.00 | -11.24 |
| RE share (annual) (pp) | 2.35 | 2.50 | 0.38 | 0.10 | -2.76 | -2.78 | 0.36 | 0.07 |
| Tariffs vs Oakley Greenwood (c/kWh) | -12.14 | -12.14 | -3.32 | -3.32 | -3.00 | -3.00 | -3.08 | -3.08 |
| Tariffs vs St Vincent de Paul (c/kWh) | 2.14 | 2.14 | 11.18 | 11.18 | 11.04 | 11.04 | 10.51 | 10.51 |
| GHGE (annual) (Mt) | -0.17 | -0.17 | -0.55 | -0.55 | 1.41 | 1.41 | -0.06 | -0.06 |
| GHGE (annual, full) (Mt) | -1.36 | -0.99 | -1.92 | -1.63 | -0.27 | 0.10 | -1.42 | -1.10 |
| GHGE (annual, July-June) (Mt) | - | 1.06 | - | 0.07 | - | 1.97 | - | 0.57 |
| GHGE (annual, July-June, full) (Mt) | - | 0.19 | - | -1.00 | - | 0.72 | - | -0.47 |

## Three causes of the difference (point 4)

Total = the original minus the v0.3.5 base's median. Offer rule = L1 minus the v0.3.5 base, paired seed by seed (same inputs; the thesis rule against short-run cost). Inputs = the original minus L1's median (same rule; the original's inputs against v0.3.5's, and one run against a median). Selection = the base's best seed (highest NSE) minus its median (what choosing one run by its fit adds). NSE has no unit; MBE is in the indicator's unit.

| Indicator | Basis | Statistic | Total: original - base median | Offer rule: L1 - base, paired median [MCSE] | Inputs: original - L1 median | Selection: base best seed - base median |
|---|---|---|---|---|---|---|
| Wholesale price (monthly) ($/MWh) | ERSS | NSE | +0.26 | -1.02 [0.044] | +1.34 | +0.39 |
| Wholesale price (monthly) ($/MWh) | ERSS | MBE | +6.05 | +5.23 [0.231] | +1.14 | -0.34 |
| Wholesale price (monthly) ($/MWh) | today | NSE | +0.34 | -1.50 [0.065] | +1.94 | +0.40 |
| Wholesale price (monthly) ($/MWh) | today | MBE | +8.65 | +5.71 [0.156] | +3.04 | -0.21 |
| Wholesale price (annual) ($/MWh) | ERSS | NSE | +0.15 | -0.19 [0.022] | +0.33 | +0.28 |
| Wholesale price (annual) ($/MWh) | ERSS | MBE | +7.13 | +6.14 [0.255] | +1.24 | +5.24 |
| Wholesale price (annual) ($/MWh) | today | NSE | +0.15 | -0.21 [0.030] | +0.34 | +0.18 |
| Wholesale price (annual) ($/MWh) | today | MBE | +9.12 | +6.21 [0.141] | +2.62 | +0.61 |
| RE share (annual) (pp) | ERSS | NSE | -0.15 | -0.18 [0.001] | +0.04 | +0.01 |
| RE share (annual) (pp) | ERSS | MBE | +1.96 | -3.14 [0.006] | +5.11 | -0.03 |
| RE share (annual) (pp) | today | NSE | -0.25 | -0.28 [0.001] | +0.03 | +0.00 |
| RE share (annual) (pp) | today | MBE | +2.40 | -2.88 [0.008] | +5.28 | -0.01 |
| Tariffs vs Oakley Greenwood (c/kWh) | ERSS | NSE | -6.32 | -0.12 [0.006] | -6.20 | +0.10 |
| Tariffs vs Oakley Greenwood (c/kWh) | ERSS | MBE | -8.82 | +0.36 [0.029] | -9.14 | +0.44 |
| Tariffs vs Oakley Greenwood (c/kWh) | today | NSE | -6.32 | -0.12 [0.006] | -6.20 | +0.10 |
| Tariffs vs Oakley Greenwood (c/kWh) | today | MBE | -8.82 | +0.36 [0.029] | -9.14 | +0.44 |
| GHGE (annual) (Mt) | ERSS | NSE | +0.02 | -0.05 [0.002] | +0.07 | +0.02 |
| GHGE (annual) (Mt) | ERSS | MBE | +0.38 | +1.97 [0.010] | -1.58 | +0.03 |
| GHGE (annual) (Mt) | today | NSE | +0.02 | -0.05 [0.002] | +0.07 | +0.02 |
| GHGE (annual) (Mt) | today | MBE | +0.38 | +1.97 [0.010] | -1.58 | +0.03 |

