# R15 checks on the final run, 1920-1998 (written by `r15_final.py`)

Run: `r15_fixes/release`, branch `repair/r15-mapping` 2afa817 (pence to cents before 14 Feb 1966; each fuel counted once; `historicGasFuels: "gas"`; 1990-1998 consumption from the table `consumption_aes_vic`; mapping-mode production by fuel in MWh and `System GHG Emissions` written), seed 1. Inputs: `r15/inputs/` (gr4spdb, DB-2021-8-21; 1990-1998 replaced from `consumption_aes_VIC.csv`, the same rows as the table).

## Point 2: decade table

Each decade value is the mean of the yearly values of the years shown (the 1990s stop at 1998). Yearly values: consumption per household and emissions are sums of the 12 months; the tariff is the year's value (the same in every month); households are the January count. Total emissions = sum over months of (emissions per household x households / residential share); residential emissions = sum over months of (emissions per household x households).

| Decade | Years (count) | Consumption per household (kWh/yr) | Tariff AVG [MIN-MAX] (real 2019 c/kWh) | Total emissions (Mt CO2-e/yr) | Residential emissions (Mt CO2-e/yr) | Households (1 January, count) | Residential share (fraction, mean; range) |
|---|---|---|---|---|---|---|---|
| 1960s | 1960-1969 (10) | 3,128 | 30.6 [25.3-36.6] | 12.0 | 3.6 | 854,944 | 0.300; 0.300-0.300 |
| 1970s | 1970-1979 (10) | 5,117 | 22.3 [8.6-36.1] | 23.8 | 7.9 | 1,088,532 | 0.330; 0.300-0.352 |
| 1980s | 1980-1989 (10) | 6,103 | 30.2 [26.5-33.9] | 37.8 | 10.9 | 1,311,921 | 0.294; 0.238-0.344 |
| 1990s | 1990-1998 (9) | 6,045 | 30.5 [30.5-30.5] | 50.0 | 12.4 | 1,523,427 | 0.248; 0.241-0.255 |

- Total emissions computed instead as consumption x k1 (months summed): largest yearly difference to the table's method 1.66e-06 Mt CO2-e.
- Residential share: configuration key `domesticConsumptionPercentage: 0.3` (VIC.yaml, `consumers` block; comment: "Percentage of Total Consumption that corresponds to residential consumption"). Present in the first commit of the repository (6dbb43d, 6 Sep 2022) with no source in the comment, the git history or INPUTS.md: an assumption. It applies to 1920-1972. From 1973 (`residentialConsumptionFile: residential_electricity_VIC.csv`, AES 2020 Table F3 from FY1974, since ba91d80) the share is the recorded residential use over the model's total consumption, the same in every month of a year: 1972 0.300, 1973 0.347, 1980 0.344, 1990 0.253, 1997 0.253, 1998 0.248.

## Point 3(a): tariff mapping

- AVG recomputed (mean over the rows active on 1 January, [date, date + 1 year), of `average_dckwh` x `cpi_conversion` of the row's date x 5/6 for rows dated before 14 Feb 1966) against the model: largest difference 3.10e-05 c/kWh (relative 1.2e-07).
- Pence to cents: factor 5/6 on the rows of 1920-1966, 1 from 1967.
- Months with no active row (January and July, 1920-1998): none; so no year carries a value forward.
- Active rows per year: 1-142.

### Variable part from 1927 (`average_dckwh` against the tariff columns)

Fixed-charge columns: `Charge_per_room_per_month`, `I_J_/"GD"/"GR"_Minimum_charge__($/per_quarter)_1982`, `Standing_charge_($/year)`; every other tariff column is a per-unit charge (d/unit or c/kWh). `average_dckwh` is a database column (no Java computes it).

- Rows dated 1901-1926: 1368; `average_dckwh` = mean of the row's per-unit columns in 1368.
- Rows dated 1927-1998: 486; mean of the per-unit columns in 442 (of them 169 rows hold a fixed charge that is left out). In the other 44 rows the mean also takes the fixed charge `I_J_/"GD"/"GR"_Minimum_charge__($/per_quarter)_1982` (a $ per quarter value; all 44 match with it): SECV Domestic GD plus Water and Space Heating Y&J (1984-1985, 8 rows); SECV Multiple Domestic GR plus Water and Space Heating Y&J (1984-1985, 8 rows); SECV Residential GD&GR plus Water and Space Heating Y&J (1986-1990, 20 rows); SECV Water heating and space heating (1982-1983, 8 rows).
- Years whose AVG holds such rows: 1982, 1983, 1984, 1985, 1986, 1987, 1988, 1989, 1990. AVG as the model maps it, and with the per-unit columns only (value for a decision, not the model), real 2019 c/kWh: 1982 34.27 vs 23.53, 1983 33.49 vs 22.86, 1984 33.34 vs 26.36, 1985 31.21 vs 24.68, 1986 32.31 vs 28.68, 1987 31.27 vs 27.76, 1988 29.97 vs 26.61, 1989 29.33 vs 26.03, 1990 27.28 vs 24.21. AVG as the model maps it against the model's tariff: largest difference 3.10e-05 c/kWh. Files: `checks_tariff_columns.csv`, `checks_tariff_variable_part.csv`.

## Point 3(b): emissions by hand

Fixed rule: e_s = sum over fuels of [sum over the fuel's units in SPM s of C x EF / sum over all its active units of C] x G_f / T; k1 = e9 f9 + e5 f5 + e6 f6 with f9 = 1/[(1-l9)(1-l7)(1-l5)(1-l6)(1-l1)], f5 = 1/[(1-l5)(1-l6)(1-l1)], f6 = 1/[(1-l6)(1-l1)]. Units from `generationassets` with `generator_corrections.csv`; EF from VIC.yaml by fuel and start year, overridden by `generator_parameters_VIC.csv`; losses from `network_losses_VIC.csv` (SPM 9 none: 0).

- k1 by hand against the model's (emissions per household / consumption per household) in every month 1920-1998: largest difference 2.67e-07 t CO2-e/MWh (relative 2.0e-07), 1986-02-01.
- SPM emissions add up to the state's generation emissions (sum over fuels of system EFbar x G) in every month: largest difference 1.86e-09 t CO2-e.
- Total emissions (consumption x k1) / generation emissions, by year: 1.0638 to 1.0918 (the loss factors).
- Implied intensity (total emissions / consumption), every mapped year: 1.101 (1931) to 1.418 (1978) t CO2-e/MWh. Table: `emissions_by_year.csv`.

### 1930

January 1930 (each month is computed the same way; the year sums 12 months). Inputs: database.

| Fuel | G (GWh) | C system (MW) | EFbar system (t CO2-e/MWh) | C in SPM 9 / 5 / 6 (MW) | sum C x EF in SPM s / C system, s = 9 / 5 / 6 (t CO2-e/MWh) |
|---|---|---|---|---|---|
| Brown Coal | 49.90 | 190.7 | 1.2300 | 80.0 / 110.7 / 0.0 | 0.5160 / 0.7140 / 0.0000 |
| Water | 6.90 | 26.4 | 0.0003 | 0.0 / 26.4 / 0.0 | 0.0000 / 0.0003 / 0.0000 |

| Term | Value | Unit |
|---|---|---|
| T (sum of fuels + exports) | 56.80 | GWh |
| e9, e5, e6 | 0.4533, 0.6273, 0.0000 | t CO2-e/MWh |
| SPM emissions summed (e9 + e5 + e6) x T | 61,373 | t CO2-e |
| Generation emissions, sum over fuels of EFbar system x G | 61,373 | t CO2-e |
| l9, l7, l5, l6, l1 | 0.0, 0.0256, 0.06, 0.0, 0.0 | fraction |
| loss factors f9, f5, f6 | 1.0918, 1.0638, 1.0000 | ratio |
| k1 by hand | 1.162222 | t CO2-e/MWh |
| k1 model | 1.162222 | t CO2-e/MWh |

Year 1930: consumption 641.1 GWh; total emissions (consumption x k1, months summed) 0.745 Mt CO2-e (model, residential / share: 0.745); generation emissions 0.693 Mt CO2-e; ratio 1.0756.

### 1960

January 1960 (each month is computed the same way; the year sums 12 months). Inputs: database.

| Fuel | G (GWh) | C system (MW) | EFbar system (t CO2-e/MWh) | C in SPM 9 / 5 / 6 (MW) | sum C x EF in SPM s / C system, s = 9 / 5 / 6 (t CO2-e/MWh) |
|---|---|---|---|---|---|
| Brown Coal | 496.60 | 712.7 | 1.2300 | 428.0 / 284.7 / 0.0 | 0.7387 / 0.4913 / 0.0000 |
| Water | 39.59 | 650.9 | 0.0003 | 580.0 / 70.9 / 0.0 | 0.0003 / 0.0000 / 0.0000 |

| Term | Value | Unit |
|---|---|---|
| T (sum of fuels + exports) | 536.19 | GWh |
| e9, e5, e6 | 0.6841, 0.4551, 0.0000 | t CO2-e/MWh |
| SPM emissions summed (e9 + e5 + e6) x T | 610,833 | t CO2-e |
| Generation emissions, sum over fuels of EFbar system x G | 610,833 | t CO2-e |
| l9, l7, l5, l6, l1 | 0.0, 0.0256, 0.06, 0.0, 0.0 | fraction |
| loss factors f9, f5, f6 | 1.0918, 1.0638, 1.0000 | ratio |
| k1 by hand | 1.231039 | t CO2-e/MWh |
| k1 model | 1.231039 | t CO2-e/MWh |

Year 1960: consumption 6,163.6 GWh; total emissions (consumption x k1, months summed) 7.588 Mt CO2-e (model, residential / share: 7.588); generation emissions 7.022 Mt CO2-e; ratio 1.0806.

### 1990

January 1990 (each month is computed the same way; the year sums 12 months). Inputs: consumption_aes_VIC.csv.

| Fuel | G (GWh) | C system (MW) | EFbar system (t CO2-e/MWh) | C in SPM 9 / 5 / 6 (MW) | sum C x EF in SPM s / C system, s = 9 / 5 / 6 (t CO2-e/MWh) |
|---|---|---|---|---|---|
| Brown Coal | 3,044.51 | 5,470.0 | 1.2669 | 5,470.0 / 0.0 / 0.0 | 1.2669 / 0.0000 / 0.0000 |
| Water | 52.93 | 650.9 | 0.0003 | 580.0 / 70.9 / 0.0 | 0.0003 / 0.0000 / 0.0000 |
| gas, pattern "gas" | 43.01 | 1,006.4 | 0.6389 | 1,006.4 / 0.0 / 0.0 | 0.6389 / 0.0000 / 0.0000 |

| Term | Value | Unit |
|---|---|---|
| T (sum of fuels + exports) | 3,140.45 | GWh |
| e9, e5, e6 | 1.2370, 0.0000, 0.0000 | t CO2-e/MWh |
| SPM emissions summed (e9 + e5 + e6) x T | 3,884,723 | t CO2-e |
| Generation emissions, sum over fuels of EFbar system x G | 3,884,723 | t CO2-e |
| l9, l7, l5, l6, l1 | 0.0, 0.0256, 0.06, 0.0, 0.0 | fraction |
| loss factors f9, f5, f6 | 1.0918, 1.0638, 1.0000 | ratio |
| k1 by hand | 1.350526 | t CO2-e/MWh |
| k1 model | 1.350526 | t CO2-e/MWh |

Year 1990: consumption 34,833.5 GWh; total emissions (consumption x k1, months summed) 46.954 Mt CO2-e (model, residential / share: 46.954); generation emissions 43.007 Mt CO2-e; ratio 1.0918.

### Implied intensity, selected years

| Year | Intensity (t CO2-e/MWh) | Total emissions (Mt CO2-e) | Consumption (GWh) | Brown coal (GWh) | Hydro (GWh) | Gas (GWh) |
|---|---|---|---|---|---|---|
| 1920 | 1.309 | 0.19 | 142 | 142 | 0 | 0 |
| 1925 | 1.327 | 0.69 | 519 | 519 | 0 | 0 |
| 1930 | 1.162 | 0.75 | 641 | 563 | 78 | 0 |
| 1935 | 1.118 | 1.13 | 1,012 | 857 | 155 | 0 |
| 1940 | 1.186 | 1.70 | 1,432 | 1,282 | 149 | 0 |
| 1945 | 1.233 | 2.10 | 1,706 | 1,586 | 120 | 0 |
| 1950 | 1.236 | 3.09 | 2,497 | 2,321 | 176 | 0 |
| 1955 | 1.263 | 5.39 | 4,269 | 4,049 | 219 | 0 |
| 1960 | 1.231 | 7.59 | 6,164 | 5,709 | 455 | 0 |
| 1965 | 1.295 | 12.57 | 9,707 | 8,893 | 814 | 0 |
| 1970 | 1.381 | 17.80 | 12,891 | 12,288 | 603 | 0 |
| 1975 | 1.371 | 24.23 | 17,674 | 16,683 | 991 | 0 |
| 1980 | 1.381 | 30.15 | 21,840 | 20,209 | 584 | 1,047 |
| 1985 | 1.378 | 37.67 | 27,336 | 25,978 | 525 | 833 |
| 1990 | 1.348 | 46.95 | 34,833 | 33,686 | 633 | 514 |
| 1995 | 1.331 | 49.58 | 37,265 | 35,967 | 639 | 659 |
| 1998 | 1.331 | 56.17 | 42,193 | 40,811 | 762 | 619 |

### Emission factors of the units active in 1920-1998

| Fuel | EF (t CO2-e/MWh) | Source | Units (count) | Capacity (MW) |
|---|---|---|---|---|
| Brown Coal | 1.086 | generator_parameters_VIC.csv Angelsea$ | 1 | 150.0 |
| Brown Coal | 1.134 | generator_parameters_VIC.csv Loy Yang B | 2 | 1,000.0 |
| Brown Coal | 1.159 | generator_parameters_VIC.csv Loy Yang A Power Station | 4 | 2,210.0 |
| Brown Coal | 1.23 | VIC.yaml type Brown Coal | 57 | 1,083.4 |
| Brown Coal | 1.306 | generator_parameters_VIC.csv Yallourn W$ | 4 | 1,450.0 |
| Brown Coal | 1.399 | generator_parameters_VIC.csv Hazelwood | 7 | 1,600.0 |
| Brown Coal | 1.425 | generator_parameters_VIC.csv Morwell Power Station | 2 | 330.0 |
| Diesel | 0.957 | VIC.yaml type Diesel | 12 | 19.1 |
| Dry Wood | 0.023 | VIC.yaml type Dry Wood | 5 | 2.9 |
| Gas | 0.023 | VIC.yaml type Gas | 2 | 1.6 |
| Gas Pipeline | 0.533 | generator_parameters_VIC.csv Newport$ | 1 | 500.0 |
| Gas Pipeline | 0.56 | VIC.yaml type Gas Pipeline | 1 | 46.4 |
| Gas Pipeline | 0.762 | generator_parameters_VIC.csv Jeeralang | 2 | 460.0 |
| Landfill Methane / Landfill Gas | 0.023 | VIC.yaml type Landfill Methane / Landfill Gas | 1 | 6.2 |
| Oil | 0.023 | VIC.yaml type Oil | 14 | 2.8 |
| Water | 0.0003 | VIC.yaml type Water | 20 | 817.4 |

## Point 3(c): aggregation

Largest absolute difference over 1920-1998:

| Check | Largest difference | Unit (as in the output header) |
|---|---|---|
| `cons_ph_year_minus_sum_months` | 9.09e-13 | KWh per household |
| `ghg_ph_year_minus_sum_months` | 1.78e-15 | tCO2-e per household |
| `coal_year_minus_sum_months` | 0 | MWh (no unit in header) |
| `water_year_minus_sum_months` | 0 | MWh (no unit in header) |
| `tariff_year_minus_mean_months` | 0 | c/KWh |
| `households_year_minus_january` | 0 | households |
| `households_year_minus_mean_months` | 1.83e+04 | households |
| `total_gwh_from_households_minus_written` | 0.000312 | GWh, per month |
| consumption written (System Production Coal + Water + Gas) minus the inputs mapped | 0.000219 | GWh, per month |

### Output columns of mapping mode (R17 point 4)

| Check, every month 1920-1998 | Largest absolute difference | Unit |
|---|---|---|
| System Production Coal (MWh) - recorded brown coal x 1000 | 0.122 | MWh |
| System Production Water (MWh) - recorded hydro x 1000 | 0.00378 | MWh |
| System Production Gas (MWh) - recorded gas x 1000 | 0.00733 | MWh |
| System GHG Emissions (t CO2-e) - generation emissions by hand | 0.648 | t CO2-e |

`System GHG Emissions` written vs generation emissions by hand: relative 2.1e-07. Yearly values (Mt CO2-e): 1920 0.17, 1930 0.69, 1960 7.02, 1990 43.01, 1998 51.45.

## Point 4: imports

- `imports_gwh` and `exports_gwh` of the inputs mapped, 1920-1998: sum 0.0 and 0.0 GWh; months not 0: 0 and 0. So no import term enters k1 (the import intensities 0.78 NSW and 0.84 SA t/MWh touch no value of the figure or the table); share of emissions from imports: 0 in every year.
- Gap between total consumption and the fuel columns (+ imports - exports), by year, where not 0 (GWh): none.

