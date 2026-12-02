# R15 fixes: mapping mode 1920-1998 before and after (written by `r15_fixes.py`)

Classes: branch `repair/r15-mapping` commit bc910ed (1. tariffs before 14 Feb 1966 x 5/6, pence to cents; 2. each fuel's recorded generation counted once; 3. recorded gas matched to units by the fuel-name pattern `historicGasFuels`). Seed 1, 1920-01-01 to 2000-01-01. Cases: `gas_any` = "gas" (Gas, Gas Pipeline, Landfill Methane / Landfill Gas); `gas_natural` = "^Gas( Pipeline)?$". v0.3.4 = the run in `v0.3.4/`.

## Checks

- Tariff, fixed / v0.3.4: 1920-1966 0.833333 to 0.833333 (5/6 = 0.833333); 1967-1998 1.000000 to 1.000000.
- Consumption per household and households, largest difference to v0.3.4: `Consumption (KWh) per household` 0; `Number of Domestic Consumers (households)` 0.
- `gas_any`: intensity k_1 recomputed by hand with the fixed rule in every month 1920-1998: largest difference to the model 2.67e-07 t CO2-e/MWh (relative 2.0e-07).
- `gas_natural`: intensity k_1 recomputed by hand with the fixed rule in every month 1920-1998: largest difference to the model 2.67e-07 t CO2-e/MWh (relative 2.0e-07).
- `gas_any` vs `gas_natural`: total emissions differ in 6 years (1993-1998, largest 0.0029 Mt CO2-e).

## Decade means

Total emissions = total consumption x k_1 (monthly, summed). Residential = emissions per household x households (monthly, summed). Decade means of yearly values.

| Decade | Tariff v0.3.4 (real 2019 c/kWh) | Tariff fixed (real 2019 c/kWh) | Total v0.3.4 (Mt CO2-e/yr) | Total gas_any (Mt CO2-e/yr) | Total gas_natural (Mt CO2-e/yr) | Residential v0.3.4 (Mt CO2-e/yr) | Residential gas_any (Mt CO2-e/yr) | Intensity v0.3.4 (t CO2-e/MWh) | Intensity gas_any (t CO2-e/MWh) |
|---|---|---|---|---|---|---|---|---|---|
| 1920s | 259.4 | 216.2 | 0.84 | 0.57 | 0.57 | 0.25 | 0.17 | 1.808 | 1.306 |
| 1930s | 163.0 | 135.9 | 1.75 | 1.05 | 1.05 | 0.53 | 0.31 | 1.921 | 1.149 |
| 1940s | 98.2 | 81.8 | 3.33 | 2.17 | 2.17 | 1.00 | 0.65 | 1.860 | 1.209 |
| 1950s | 55.1 | 45.9 | 6.72 | 4.99 | 4.99 | 2.01 | 1.50 | 1.672 | 1.231 |
| 1960s | 34.6 | 30.6 | 13.97 | 11.96 | 11.96 | 4.19 | 3.59 | 1.534 | 1.299 |
| 1970s | 22.3 | 22.3 | 25.87 | 23.77 | 23.77 | 8.60 | 7.90 | 1.514 | 1.390 |
| 1980s | 30.2 | 30.2 | 38.22 | 37.77 | 37.77 | 11.08 | 10.94 | 1.376 | 1.358 |
| 1990s | 30.5 | 30.5 | 52.79 | 53.22 | 53.22 | 12.31 | 12.41 | 1.326 | 1.337 |

## Selected years

| Year | Tariff v0.3.4 (real 2019 c/kWh) | Tariff fixed (real 2019 c/kWh) | Total v0.3.4 (Mt CO2-e) | Total gas_any (Mt CO2-e) | Total gas_natural (Mt CO2-e) | Gas generation (GWh) | Emissions per household v0.3.4 (t CO2-e) | Emissions per household gas_any (t CO2-e) |
|---|---|---|---|---|---|---|---|---|
| 1920 | 254.8 | 212.3 | 0.19 | 0.19 | 0.19 | 0 | 1.048 | 1.048 |
| 1930 | 180.5 | 150.4 | 1.23 | 0.75 | 0.75 | 0 | 1.455 | 0.884 |
| 1940 | 115.9 | 96.5 | 2.67 | 1.70 | 1.70 | 0 | 2.005 | 1.275 |
| 1950 | 77.4 | 64.5 | 4.50 | 3.09 | 3.09 | 0 | 2.530 | 1.734 |
| 1960 | 36.1 | 30.1 | 9.70 | 7.59 | 7.59 | 0 | 3.777 | 2.954 |
| 1966 | 32.0 | 26.7 | 15.72 | 13.79 | 13.79 | 0 | 5.283 | 4.632 |
| 1967 | 36.6 | 36.6 | 16.76 | 14.86 | 14.86 | 0 | 5.473 | 4.853 |
| 1970 | 31.0 | 31.0 | 19.50 | 17.80 | 17.80 | 0 | 5.871 | 5.361 |
| 1979 | 17.8 | 17.8 | 31.84 | 29.85 | 29.85 | 478 | 9.106 | 8.537 |
| 1980 | 24.4 | 24.4 | 31.51 | 30.15 | 30.15 | 1,047 | 8.843 | 8.463 |
| 1985 | 31.2 | 31.2 | 38.22 | 37.67 | 37.67 | 833 | 8.441 | 8.319 |
| 1990 | 27.3 | 27.3 | 44.41 | 44.77 | 44.77 | 514 | 8.248 | 8.315 |
| 1993 | 32.5 | 32.5 | 51.42 | 51.84 | 51.84 | 602 | 7.727 | 7.789 |
| 1995 | 34.5 | 34.5 | 56.43 | 56.89 | 56.89 | 659 | 7.854 | 7.917 |
| 1998 | 26.7 | 26.7 | 52.80 | 53.23 | 53.23 | 619 | 8.353 | 8.421 |
