# R15: before and after the AES rebuild of 1990-1998 (written by `r15_figures.py`)

Runs: `v0.3.4` (before the R15 fixes); `fixes` = repair/r15-mapping bc910ed with historicGasFuels "gas" and the database consumption; `fixes + AES` = the release run `r15_fixes/release` (2afa817), the same with 1990-1998 consumption rebuilt from AES 2020 Table F (table `consumption_aes_vic`, `scripts/data/consumption_aes_vic.py`) and production written in MWh (float rounding of the MWh columns gives differences of order 1e-3 GWh). Seed 1. Figures: `public_regime_fixed.png` (the R15 figure from `fixes + AES`), `pre_post_aes.png` (1920-1998), `pre_post_aes_1985_1998.png`.

## Checks

- `fixes + AES` vs `fixes`, 1920-1989, largest difference: `consumption_gwh` 0.000486; `tariff_real2019_ckwh` 0; `total_emissions_mt` 0; `residential_emissions_mt` 0; `consumption_kwh_per_household` 0; `emissions_t_per_household` 0; `residential_share` 0; `intensity_t_per_mwh` 2.31e-08.
- Tariff band of the figure: AVG recomputed with pence turned into cents before 14 Feb 1966 vs the model, largest difference 3.10e-05 c/kWh.
- 1999 input consumption (NEM record, spot market): 44,659 GWh.

## Decade means

| Decade | Consumption fixes (GWh/yr) | Consumption fixes + AES (GWh/yr) | Total emissions v0.3.4 (Mt CO2-e/yr) | Total emissions fixes (Mt CO2-e/yr) | Total emissions fixes + AES (Mt CO2-e/yr) | Residential fixes (Mt CO2-e/yr) | Residential fixes + AES (Mt CO2-e/yr) | Tariff v0.3.4 (real 2019 c/kWh) | Tariff fixes (real 2019 c/kWh) |
|---|---|---|---|---|---|---|---|---|---|
| 1920s | 435 | 435 | 0.84 | 0.57 | 0.57 | 0.17 | 0.17 | 259.4 | 216.2 |
| 1930s | 909 | 909 | 1.75 | 1.05 | 1.05 | 0.31 | 0.31 | 163.0 | 135.9 |
| 1940s | 1,798 | 1,798 | 3.33 | 2.17 | 2.17 | 0.65 | 0.65 | 98.2 | 81.8 |
| 1950s | 4,058 | 4,058 | 6.72 | 4.99 | 4.99 | 1.50 | 1.50 | 55.1 | 45.9 |
| 1960s | 9,117 | 9,117 | 13.97 | 11.96 | 11.96 | 3.59 | 3.59 | 34.6 | 30.6 |
| 1970s | 17,076 | 17,076 | 25.87 | 23.77 | 23.77 | 7.90 | 7.90 | 22.3 | 22.3 |
| 1980s | 27,838 | 27,838 | 38.22 | 37.77 | 37.77 | 10.94 | 10.94 | 30.2 | 30.2 |
| 1990s | 39,830 | 37,482 | 52.79 | 53.22 | 50.01 | 12.41 | 12.39 | 30.5 | 30.5 |

## 1988-1998 by year

| Year | Consumption fixes (GWh) | Consumption fixes + AES (GWh) | Total emissions fixes (Mt CO2-e) | Total emissions fixes + AES (Mt CO2-e) | Emissions per household fixes (t CO2-e) | Emissions per household fixes + AES (t CO2-e) | Residential share fixes (fraction) | Residential share fixes + AES (fraction) |
|---|---|---|---|---|---|---|---|---|
| 1988 | 33,324 | 33,324 | 44.99 | 44.99 | 8.173 | 8.173 | 0.2526 | 0.2526 |
| 1989 | 36,140 | 36,140 | 48.64 | 48.64 | 8.232 | 8.232 | 0.2383 | 0.2383 |
| 1990 | 33,256 | 34,833 | 44.77 | 46.95 | 8.315 | 8.326 | 0.2648 | 0.2528 |
| 1991 | 35,145 | 35,901 | 47.32 | 48.36 | 8.209 | 8.216 | 0.2513 | 0.2460 |
| 1992 | 37,028 | 36,438 | 49.87 | 49.05 | 8.089 | 8.087 | 0.2397 | 0.2436 |
| 1993 | 38,901 | 36,600 | 51.84 | 48.70 | 7.789 | 7.779 | 0.2264 | 0.2406 |
| 1994 | 40,764 | 36,845 | 54.42 | 49.07 | 7.728 | 7.711 | 0.2181 | 0.2413 |
| 1995 | 42,614 | 37,265 | 56.89 | 49.58 | 7.917 | 7.893 | 0.2177 | 0.2490 |
| 1996 | 44,450 | 37,682 | 59.09 | 49.85 | 8.020 | 7.981 | 0.2162 | 0.2551 |
| 1997 | 46,272 | 39,579 | 61.52 | 52.38 | 8.218 | 8.180 | 0.2167 | 0.2534 |
| 1998 | 40,036 | 42,193 | 53.23 | 56.17 | 8.421 | 8.433 | 0.2612 | 0.2479 |
