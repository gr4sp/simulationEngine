# R15 point 3(b): emissions by hand (written by `r15_emissions.py`)

- Intensity k_1 recomputed for every month 1920-1998 against the model's (emissions per household / consumption per household): largest difference 3.48e-07 t/MWh (relative 2.2e-07), 1937-05-01.
- Residential emissions, hand vs model, largest yearly difference 0.39 t.

## 1930

January terms (each month is computed the same way; the year is the sum of 12 months):

| Term | Value | Unit | Source |
|---|---|---|---|
| brown coal G | 49.90 | GWh | `generation_consumption_historic.browncoal_gwh` |
| hydro G | 6.90 | GWh | `hydro_gwh` |
| gas G | 0.00 | GWh | `gas_steam_gwh + gas_ocgt_gwh` |
| T (sum of fuels + exports) | 56.80 | GWh | same table |
| total consumption | 56.80 | GWh | `total_consumption_gwh` |
| C9 (active units in SPM 9) | 80.0 | MW | `generationassets` |
| C5 (active units in SPM 5) | 140.5 | MW | `generationassets` |
| C6 (active units in SPM 6) | 0.1 | MW | `generationassets` |
| EFbar_Brown Coal_spm5 | 1.2300 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| EFbar_Brown Coal_spm9 | 1.2300 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| EFbar_Water_spm5 | 0.0003 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| e9, e5, e6 | 1.0805, 1.0806, 0.0000 | t CO2-e/MWh | sum EFbar x G / T |
| p9, p5, p6 | 1.0000, 0.6373, 0.0004 | fraction | capacity shares |
| l7, l5, l6, l1 | 0.0256, 0.06, 0.0, 0.0 | fraction | `network_losses_VIC.csv` |
| k9, k7, k5, k1 | 1.0805, 1.1089, 1.9123, 1.9123 | t CO2-e/MWh | recursion |
| model k1 | 1.9123 | t CO2-e/MWh | output |

Year 1930: total consumption 641.1 GWh x k1 = total emissions 1.226 Mt; residential 0.368 Mt (model 0.368 Mt).

## 1960

January terms (each month is computed the same way; the year is the sum of 12 months):

| Term | Value | Unit | Source |
|---|---|---|---|
| brown coal G | 496.60 | GWh | `generation_consumption_historic.browncoal_gwh` |
| hydro G | 39.59 | GWh | `hydro_gwh` |
| gas G | 0.00 | GWh | `gas_steam_gwh + gas_ocgt_gwh` |
| T (sum of fuels + exports) | 536.19 | GWh | same table |
| total consumption | 536.19 | GWh | `total_consumption_gwh` |
| C9 (active units in SPM 9) | 1008.0 | MW | `generationassets` |
| C5 (active units in SPM 5) | 377.5 | MW | `generationassets` |
| C6 (active units in SPM 6) | 0.0 | MW | `generationassets` |
| EFbar_Brown Coal_spm5 | 1.2300 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| EFbar_Brown Coal_spm9 | 1.2300 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| EFbar_Water_spm5 | 0.0003 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| EFbar_Water_spm9 | 0.0003 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| e9, e5, e6 | 1.1392, 1.1392, 0.0000 | t CO2-e/MWh | sum EFbar x G / T |
| p9, p5, p6 | 1.0000, 0.2724, 0.0000 | fraction | capacity shares |
| l7, l5, l6, l1 | 0.0256, 0.06, 0.0, 0.0 | fraction | `network_losses_VIC.csv` |
| k9, k7, k5, k1 | 1.1392, 1.1691, 1.5739, 1.5739 | t CO2-e/MWh | recursion |
| model k1 | 1.5739 | t CO2-e/MWh | output |

Year 1960: total consumption 6,163.6 GWh x k1 = total emissions 9.701 Mt; residential 2.910 Mt (model 2.910 Mt).

## 1990

January terms (each month is computed the same way; the year is the sum of 12 months):

| Term | Value | Unit | Source |
|---|---|---|---|
| brown coal G | 2684.53 | GWh | `generation_consumption_historic.browncoal_gwh` |
| hydro G | 52.93 | GWh | `hydro_gwh` |
| gas G | 43.01 | GWh | `gas_steam_gwh + gas_ocgt_gwh` |
| T (sum of fuels + exports) | 2780.47 | GWh | same table |
| total consumption | 2780.47 | GWh | `total_consumption_gwh` |
| C9 (active units in SPM 9) | 7056.4 | MW | `generationassets` |
| C5 (active units in SPM 5) | 70.9 | MW | `generationassets` |
| C6 (active units in SPM 6) | 0.0 | MW | `generationassets` |
| EFbar_Brown Coal_spm9 | 1.2669 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| EFbar_Water_spm5 | 0.0003 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| EFbar_Water_spm9 | 0.0003 | t CO2-e/MWh | VIC.yaml / generator_parameters_VIC.csv |
| e9, e5, e6 | 1.2232, 0.0000, 0.0000 | t CO2-e/MWh | sum EFbar x G / T |
| p9, p5, p6 | 1.0000, 0.0100, 0.0000 | fraction | capacity shares |
| l7, l5, l6, l1 | 0.0256, 0.06, 0.0, 0.0 | fraction | `network_losses_VIC.csv` |
| k9, k7, k5, k1 | 1.2232, 1.2554, 1.3355, 1.3355 | t CO2-e/MWh | recursion |
| model k1 | 1.3355 | t CO2-e/MWh | output |

Year 1990: total consumption 33,255.6 GWh x k1 = total emissions 44.413 Mt; residential 11.760 Mt (model 11.760 Mt).

## Implied intensity, every mapped year

Total emissions / total consumption: 1.309 (1920) to 2.091 (1924) t CO2-e/MWh. Table: `emissions_by_year.csv`.

| Year | Intensity (t CO2-e/MWh) | Total emissions (Mt CO2-e) | Brown coal (GWh) | Hydro (GWh) | Gas (GWh) |
|---|---|---|---|---|---|
| 1920 | 1.309 | 0.19 | 142 | 0 | 0 |
| 1925 | 1.982 | 1.03 | 519 | 0 | 0 |
| 1930 | 1.912 | 1.23 | 563 | 78 | 0 |
| 1935 | 1.913 | 1.94 | 857 | 155 | 0 |
| 1940 | 1.866 | 2.67 | 1,282 | 149 | 0 |
| 1945 | 1.920 | 3.28 | 1,586 | 120 | 0 |
| 1950 | 1.803 | 4.50 | 2,321 | 176 | 0 |
| 1955 | 1.647 | 7.03 | 4,049 | 219 | 0 |
| 1960 | 1.574 | 9.70 | 5,709 | 455 | 0 |
| 1965 | 1.501 | 14.57 | 8,893 | 814 | 0 |
| 1970 | 1.513 | 19.50 | 12,288 | 603 | 0 |
| 1975 | 1.494 | 26.41 | 16,683 | 991 | 0 |
| 1980 | 1.443 | 31.51 | 20,209 | 584 | 1,047 |
| 1985 | 1.398 | 38.22 | 25,978 | 525 | 833 |
| 1990 | 1.336 | 44.41 | 32,108 | 633 | 514 |
| 1995 | 1.324 | 56.43 | 41,336 | 639 | 659 |
| 1998 | 1.319 | 52.80 | 38,655 | 762 | 619 |

## Emission factors of the units active in 1920-1998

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

## Gas generation and the fuel-name match

Recorded gas generation is above 0 in 1979-1998 (16,647 GWh in all). `CDEFuelType` matches it to units whose fuel is exactly "Gas"; the gas units active then are "Gas Pipeline" (Longford, Jeeralang A and B, Newport), so the gas column adds no emissions in those years. Gas GWh by year: 1979 478, 1980 1,047, 1981 2,196, 1982 2,277, 1983 1,310, 1984 1,377, 1985 833, 1986 598, 1987 168, 1988 259, 1989 559, 1990 514, 1991 544, 1992 573, 1993 602, 1994 631, 1995 659, 1996 688, 1997 716, 1998 619.

## Size of the two structural effects (values for a decision, not the model)

`once`: each fuel's recorded generation counted once (capacity-weighted EF over all its active units, through distribution and transmission losses). `gas`: what the recorded gas generation would add with the EF of the active "Gas Pipeline" units. Decade means of yearly values.

| Decade | Model total (Mt CO2-e/yr) | Counted once (Mt CO2-e/yr) | Model / once (ratio) | Gas term (Mt CO2-e/yr) |
|---|---|---|---|---|
| 1920s | 0.84 | 0.58 | 1.36 | 0.00 |
| 1930s | 1.75 | 1.07 | 1.65 | 0.00 |
| 1940s | 3.33 | 2.20 | 1.52 | 0.00 |
| 1950s | 6.72 | 5.03 | 1.35 | 0.00 |
| 1960s | 13.97 | 12.02 | 1.18 | 0.00 |
| 1970s | 25.87 | 23.77 | 1.09 | 0.04 |
| 1980s | 38.22 | 37.06 | 1.03 | 0.74 |
| 1990s | 52.79 | 52.79 | 1.00 | 0.43 |
