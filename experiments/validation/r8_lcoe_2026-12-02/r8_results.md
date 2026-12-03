# R8 results: the thesis offer rule (LCOE) on v0.3.5, L1 and L2 beside the base case (written by `r8_results.py`)

Seeds 1-100, 1999-2019, paired seed by seed with `ensemble_2026-11-28` (base case). Each cell: median (5th to 95th percentile over the seeds) [Monte Carlo SE of the median, bootstrap, B = 2,000]. Paired differences are variant minus base, seed by seed. L1: every market unit except the battery on the LCOE rule; L2: coal and gas only. Prices nominal $/MWh. Settings: `r8_lcoe_2026-12-02/README.md`.

## 1. Price statistics of the validation tables

| Indicator | Statistic (unit) | Base | L1 | L2 | L1 - base, paired | L2 - base, paired |
|---|---|---|---|---|---|---|
| Wholesale price (annual) | NSE (-) | 0.40 (0.26 to 0.54) [0.011] | 0.20 (-0.10 to 0.48) [0.028] | 0.05 (-0.28 to 0.30) [0.020] | -0.21 (-0.50 to 0.04) [0.030] | -0.35 (-0.59 to -0.21) [0.010] |
| Wholesale price (annual) | Bias ($/MWh) | -12.60 (-14.41 to -10.37) [0.204] | -6.10 (-9.63 to -3.19) [0.247] | -11.24 (-13.33 to -9.29) [0.152] | 6.21 (4.39 to 8.57) [0.141] | 1.23 (-0.28 to 2.55) [0.104] |
| Wholesale price (annual) | RMSE ($/MWh) | 17.74 (15.59 to 19.71) [0.158] | 20.42 (16.56 to 24.00) [0.360] | 22.33 (19.19 to 25.86) [0.236] | 2.86 (-0.61 to 6.29) [0.374] | 4.66 (2.83 to 6.79) [0.123] |
| Wholesale price (annual) | r (-) | 0.85 (0.78 to 0.90) [0.006] | 0.67 (0.53 to 0.79) [0.007] | 0.56 (0.31 to 0.69) [0.012] | -0.18 (-0.28 to -0.09) [0.008] | -0.29 (-0.46 to -0.19) [0.012] |
| Wholesale price (monthly) | NSE (-) | -0.27 (-0.94 to 0.07) [0.047] | -1.87 (-3.50 to -0.97) [0.114] | -0.84 (-1.67 to -0.39) [0.057] | -1.50 (-2.65 to -0.88) [0.065] | -0.56 (-1.03 to -0.32) [0.035] |
| Wholesale price (monthly) | Bias ($/MWh) | -12.32 (-14.00 to -10.42) [0.163] | -6.71 (-9.54 to -3.44) [0.191] | -11.07 (-13.00 to -9.13) [0.154] | 5.71 (3.94 to 7.86) [0.156] | 1.10 (-0.35 to 2.45) [0.090] |
| Wholesale price (monthly) | RMSE ($/MWh) | 33.17 (28.47 to 41.01) [0.611] | 49.91 (41.37 to 62.54) [1.000] | 39.94 (34.76 to 48.14) [0.613] | 16.21 (9.90 to 24.20) [0.475] | 6.82 (4.04 to 10.94) [0.354] |
| Wholesale price (monthly) | r (-) | 0.56 (0.47 to 0.67) [0.007] | 0.45 (0.38 to 0.53) [0.010] | 0.35 (0.24 to 0.47) [0.006] | -0.12 (-0.17 to -0.05) [0.005] | -0.22 (-0.28 to -0.17) [0.006] |

### Mean spot price by year

Calendar-year mean of the monthly prices (the annual indicator's basis; 2020 not shown).

| Year | Record AEMO VIC1 ($/MWh) | Base ($/MWh) | L1 ($/MWh) | L2 ($/MWh) |
|---|---|---|---|---|
| 1999 | 22.60 | 8.6 (8.1 to 10.2) [0.05] | 13.4 (11.9 to 15.8) [0.15] | 13.9 (11.8 to 17.2) [0.19] |
| 2000 | 38.23 | 10.9 (9.7 to 12.9) [0.19] | 17.5 (14.9 to 20.9) [0.34] | 19.1 (15.5 to 24.0) [0.35] |
| 2001 | 36.38 | 11.2 (10.2 to 12.9) [0.11] | 17.3 (14.8 to 21.5) [0.23] | 18.6 (15.6 to 23.6) [0.16] |
| 2002 | 33.08 | 11.8 (10.6 to 13.5) [0.10] | 18.3 (15.3 to 21.8) [0.19] | 19.1 (15.4 to 23.1) [0.20] |
| 2003 | 23.08 | 14.4 (12.6 to 16.4) [0.17] | 22.6 (19.3 to 28.3) [0.37] | 23.6 (20.4 to 30.2) [0.30] |
| 2004 | 30.08 | 17.2 (15.4 to 20.1) [0.14] | 26.4 (22.6 to 31.6) [0.35] | 27.7 (23.6 to 35.5) [0.84] |
| 2005 | 26.28 | 20.9 (18.8 to 23.5) [0.14] | 33.2 (29.3 to 39.1) [0.44] | 35.9 (30.6 to 42.3) [0.50] |
| 2006 | 34.26 | 27.4 (25.4 to 31.8) [0.26] | 35.3 (31.7 to 41.8) [0.27] | 38.7 (34.4 to 46.0) [0.54] |
| 2007 | 63.40 | 40.6 (37.4 to 47.0) [0.40] | 40.9 (36.3 to 50.4) [0.52] | 44.2 (39.4 to 54.2) [0.42] |
| 2008 | 40.19 | 31.9 (28.8 to 42.0) [0.35] | 37.2 (32.8 to 57.2) [0.65] | 39.4 (33.6 to 54.8) [0.77] |
| 2009 | 36.40 | 50.7 (36.5 to 65.6) [1.31] | 83.8 (65.9 to 111.8) [1.66] | 63.8 (43.9 to 84.7) [1.67] |
| 2010 | 34.73 | 20.3 (18.4 to 27.2) [0.18] | 38.9 (25.9 to 66.3) [1.97] | 30.1 (25.4 to 39.3) [0.30] |
| 2011 | 29.43 | 30.0 (24.8 to 42.0) [0.68] | 35.4 (28.0 to 55.3) [0.72] | 36.7 (28.9 to 48.9) [1.11] |
| 2012 | 44.35 | 39.0 (35.6 to 48.2) [0.38] | 26.2 (21.2 to 39.1) [0.77] | 27.8 (23.4 to 38.5) [0.78] |
| 2013 | 52.85 | 45.6 (44.8 to 46.7) [0.08] | 18.2 (16.9 to 30.2) [0.26] | 18.2 (17.2 to 21.1) [0.14] |
| 2014 | 41.66 | 38.2 (33.3 to 59.9) [1.35] | 35.7 (25.2 to 65.1) [0.89] | 39.7 (30.0 to 64.4) [1.22] |
| 2015 | 33.83 | 23.0 (20.5 to 33.0) [0.25] | 30.1 (25.5 to 47.6) [0.36] | 27.5 (23.7 to 40.0) [0.47] |
| 2016 | 47.43 | 17.4 (15.2 to 21.6) [0.16] | 21.8 (19.1 to 29.0) [0.28] | 20.1 (18.4 to 23.9) [0.21] |
| 2017 | 92.20 | 76.6 (66.0 to 105.0) [0.98] | 67.2 (51.6 to 95.8) [1.13] | 61.1 (49.0 to 86.4) [1.58] |
| 2018 | 90.51 | 78.6 (69.8 to 98.0) [0.97] | 87.6 (71.5 to 114.8) [1.25] | 53.0 (40.5 to 73.6) [1.06] |
| 2019 | 109.20 | 72.5 (61.9 to 95.4) [1.59] | 77.3 (63.8 to 101.4) [1.84] | 48.9 (39.0 to 70.2) [0.77] |

## 2. Price duration curve against AEMO, 1999-2019

Price exceeded in the given share of half-hours ($/MWh); last row: share of half-hours above 300 $/MWh (%, mean of the years).

| Exceedance (% of half-hours) | Record AEMO VIC1 ($/MWh) | Base ($/MWh) | L1 ($/MWh) | L2 ($/MWh) |
|---|---|---|---|---|
| 0.1 | 1083.9 | 270.4 (197.1 to 407.3) [7.19] | 224.8 (221.2 to 10000.0) [0.00] | 377.3 (287.4 to 562.7) [11.63] |
| 1 | 181.0 | 117.1 (114.9 to 128.5) [0.48] | 167.8 (162.0 to 202.1) [1.12] | 171.6 (162.2 to 184.6) [0.62] |
| 5 | 106.3 | 101.5 (100.1 to 102.9) [0.00] | 113.5 (99.4 to 130.9) [1.50] | 92.8 (77.7 to 106.0) [0.96] |
| 10 | 85.0 | 63.5 (59.9 to 67.8) [0.37] | 56.1 (46.8 to 64.3) [0.69] | 51.9 (45.4 to 58.7) [0.49] |
| 25 | 49.6 | 41.6 (41.4 to 42.7) [0.00] | 32.8 (29.9 to 33.6) [0.40] | 35.9 (34.3 to 36.8) [0.15] |
| 50 | 30.9 | 13.3 (13.0 to 13.5) [0.05] | 15.4 (15.2 to 15.4) [0.00] | 16.1 (16.1 to 16.1) [0.00] |
| 75 | 20.9 | 10.1 (10.0 to 10.2) [0.01] | 12.3 (12.1 to 12.3) [0.02] | 12.4 (12.4 to 12.4) [0.00] |
| 90 | 15.2 | 8.4 (8.4 to 8.4) [0.00] | 11.2 (11.2 to 11.2) [0.00] | 11.2 (11.2 to 11.2) [0.00] |
| 99 | 8.4 | 7.1 (7.1 to 7.2) [0.00] | 10.3 (10.3 to 10.3) [0.00] | 10.3 (10.3 to 10.3) [0.00] |
| above 300 $/MWh (% of half-hours) | 0.22 | 0.08 (0.06 to 0.14) [0.003] | 0.09 (0.06 to 0.12) [0.002] | 0.13 (0.10 to 0.19) [0.005] |

## 3. Share of half-hours in which each fuel sets the primary price, 1999-2019

Mean over the years of each year's share (%), from the half-hourly log (`-Dgr4sp.priceSetterLog`) of `seed_price_duration.py`.

| Price setter | Base (% of half-hours) | L1 (% of half-hours) | L2 (% of half-hours) |
|---|---|---|---|
| Brown Coal | 49.3 (48.6 to 49.9) [0.07] | 48.6 (47.7 to 49.3) [0.06] | 56.0 (55.0 to 56.8) [0.07] |
| Gas Pipeline | 16.7 (16.0 to 17.4) [0.05] | 22.9 (22.1 to 23.9) [0.06] | 17.3 (16.6 to 18.2) [0.05] |
| Imports | 0.4 (0.4 to 0.5) [0.01] | 1.3 (1.1 to 1.4) [0.01] | 0.5 (0.4 to 0.6) [0.01] |
| Solar | 0.0 (0.0 to 0.0) [0.00] | 0.1 (0.1 to 0.1) [0.00] | 0.0 (0.0 to 0.0) [0.00] |
| Unserved | 0.0 (0.0 to 0.0) [0.00] | 0.1 (0.1 to 0.1) [0.00] | 0.0 (0.0 to 0.1) [0.00] |
| Water | 33.6 (33.2 to 34.2) [0.04] | 23.8 (23.4 to 24.4) [0.03] | 26.1 (25.6 to 26.6) [0.04] |
| Wind | 0.0 (0.0 to 0.0) [0.00] | 3.3 (3.1 to 3.5) [0.01] | 0.0 (0.0 to 0.0) [0.00] |

## 4. Capacity factor by fuel against the record, 2006-2019

Capacity factor = generation / (capacity x hours), with the same capacity for model and record: every unit of the fuel in the run (market and off-market), month by month, from the seed-1 offer-rule log (the units and their capacity are inputs, the same in every seed and variant). Generation: the validation's monthly series (model: System Production by fuel; record: OpenNEM, `validation_statistics.FUEL_MONTHLY`). Mean of 2006-2019.

| Fuel | Capacity, mean (MW) | Record (fraction) | Base (fraction) | L1 (fraction) | L2 (fraction) | L1 - base, paired (fraction) | L2 - base, paired (fraction) |
|---|---|---|---|---|---|---|---|
| Coal | 6,141 | 0.860 | 0.874 (0.872 to 0.876) [0.0001] | 0.895 (0.893 to 0.898) [0.0002] | 0.874 (0.871 to 0.876) [0.0002] | 0.021 (0.020 to 0.022) [0.0001] | -0.000 (-0.001 to -0.000) [0.0000] |
| Gas | 2,216 | 0.094 | 0.099 (0.093 to 0.106) [0.0005] | 0.110 (0.105 to 0.116) [0.0004] | 0.100 (0.094 to 0.107) [0.0005] | 0.011 (0.009 to 0.013) [0.0001] | 0.001 (0.000 to 0.002) [0.0001] |
| Wind | 809 | 0.295 | 0.300 (0.300 to 0.300) [0.0000] | 0.119 (0.115 to 0.123) [0.0003] | 0.300 (0.300 to 0.300) [0.0000] | -0.181 (-0.185 to -0.177) [0.0003] | 0.000 (0.000 to 0.000) [0.0000] |
| Hydro | 2,020 | 0.144 | 0.142 (0.141 to 0.143) [0.0001] | 0.135 (0.134 to 0.137) [0.0001] | 0.141 (0.141 to 0.142) [0.0001] | -0.007 (-0.008 to -0.005) [0.0002] | -0.001 (-0.001 to -0.000) [0.0000] |

## 5. The tariff's wholesale term, 2017-2019

`Tariff_WA_AllMarkets` (the all-markets price the tariff averages over six months: primary price and the off-market LCOE-rule price weighted by demand), mean of the monthly values per year (`tariff_wholesale_basis.py`).

| Year | Base ($/MWh) | L1 ($/MWh) | L2 ($/MWh) | L1 - base, paired ($/MWh) | L2 - base, paired ($/MWh) |
|---|---|---|---|---|---|
| 2017 | 75.7 (65.3 to 103.8) [0.97] | 66.5 (51.1 to 94.7) [1.11] | 60.4 (48.6 to 85.4) [1.56] | -9.5 (-17.1 to -0.8) [0.65] | -15.0 (-21.0 to -8.9) [0.39] |
| 2018 | 77.6 (68.9 to 96.7) [0.96] | 86.5 (70.6 to 113.2) [1.23] | 52.5 (40.2 to 72.7) [1.04] | 8.0 (-4.1 to 25.5) [1.11] | -25.6 (-35.8 to -16.1) [0.68] |
| 2019 | 71.5 (61.1 to 94.0) [1.56] | 76.2 (63.0 to 99.9) [1.81] | 48.4 (38.7 to 69.3) [0.76] | 3.7 (-3.6 to 17.0) [0.59] | -23.3 (-31.6 to -15.1) [0.58] |

## 6. Offer feedback (less dispatch, higher offer), seed 1, 1999-2019

Under the LCOE rule the offer is BasePrice / historic capacity factor, where that factor is the unit's cumulative revenue over the revenue its offered capacity would earn at its own offer (Generator.java:287, 303-326); above `maxCapacityFactor` the offer is held at BasePrice / maxCapacityFactor. From the offer-rule log, per market unit on the LCOE rule: the unit's monthly capacity factor (generated / (capacity x hours)) and its LCOE price at the end of the month. The feedback shows where the price rises above the lowest price of its generator type that month (the floor shared by units whose factor is above `maxCapacityFactor`), and where the price moves against dispatch: Spearman correlation between the change in the monthly capacity factor and the change in the LCOE price (negative = less dispatch, higher offer). The type's lowest price is a common floor for coal, gas and hydro (one BasePrice per type), not for wind and solar: their BasePrice also falls with the learning curve by start year (SimPolicies.java:172-187), so for them the months-above count shows that spread, and only the correlation speaks to the feedback.

| Variant | Unit (fuel, technology) | Months on the LCOE rule (count) | Months above its type's lowest price (count) | LCOE price, median [min-max] ($/MWh) | Spearman, change in capacity factor vs change in price (-) |
|---|---|---|---|---|---|
| L1 | Ararat Wind Farm (Wind, Wind Turbine - Onshore) | 40 | 26 | 24.5 [24.0-25.7] | +0.04 |
| L1 | Bairnsdale (Gas Pipeline, Turbine - OCGT) | 228 | 93 | 42.0 [29.1-125.8] | -0.18 |
| L1 | Bald Hills Wind Farm (Wind, Wind Turbine - Onshore) | 58 | 40 | 26.2 [24.5-27.1] | -0.05 |
| L1 | Bannerton Solar Park (Solar, Solar PV - Single axis tracking) | 14 | 7 | 17.5 [17.2-17.5] | +0.31 |
| L1 | Challicum Hills (Wind, Wind Turbine - Onshore) | 204 | 156 | 47.1 [37.5-54.6] | +0.09 |
| L1 | Dartmouth (Water, Hydro - Dam) | 222 | 1 | 14.7 [11.4-17.6] | +0.10 |
| L1 | Eildon (Water, Hydro - Dam) | 252 | 18 | 14.3 [10.9-20.1] | -0.07 |
| L1 | Gannawarra Solar Farm (Solar, Solar PV - Single axis tracking) | 21 | 7 | 17.5 [17.2-17.5] | +0.30 |
| L1 | Hume Dam VIC (Water, Hydro - Dam) | 252 | 3 | 14.3 [10.5-17.6] | +0.03 |
| L1 | Jeeralang A (Gas Pipeline, Turbine - OCGT) | 252 | 209 | 144.9 [43.4-179.0] | -0.20 |
| L1 | Jeeralang B (Gas Pipeline, Turbine - OCGT) | 252 | 92 | 43.4 [35.8-156.9] | -0.21 |
| L1 | Karadoc Solar Farm (Solar, Solar PV - Single axis tracking) | 14 | 7 | 17.5 [17.2-17.5] | +0.31 |
| L1 | Kiata Wind Farm (Wind, Wind Turbine - Onshore) | 26 | 18 | 23.2 [22.8-23.6] | -0.25 |
| L1 | Macarthur Wind Farm (Wind, Wind Turbine - Onshore) | 83 | 65 | 29.1 [27.9-30.6] | -0.16 |
| L1 | McKay Creek Power Station (Water, Hydro - Gravity) | 130 | 3 | 12.3 [10.5-14.5] | +0.08 |
| L1 | Mortlake (Gas Pipeline, Turbine - OCGT) | 96 | 96 | 209.2 [46.8-221.2] | -0.14 |
| L1 | Mt Gellibrand Wind Farm (Wind, Wind Turbine - Onshore) | 17 | 2 | 22.4 [22.1-22.4] | -0.42 |
| L1 | Mt Mercer Wind Farm (Wind, Wind Turbine - Onshore) | 65 | 58 | 27.2 [25.8-28.5] | +0.00 |
| L1 | Newport (Gas Pipeline, Turbine - OCGT) | 252 | 237 | 113.5 [92.2-162.0] | -0.24 |
| L1 | Oaklands Hill Wind Farm (Wind, Wind Turbine - Onshore) | 94 | 87 | 31.0 [26.8-32.7] | -0.06 |
| L1 | Portland Wind Farm (Wind, Wind Turbine - Onshore) | 106 | 90 | 31.0 [27.8-32.2] | -0.03 |
| L1 | Salt Creek Wind Farm (Wind, Wind Turbine - Onshore) | 18 | 1 | 22.4 [22.1-22.4] | -0.20 |
| L1 | Somerton (Gas Pipeline, Turbine - OCGT) | 216 | 216 | 64.0 [53.7-162.0] | -0.28 |
| L1 | Valley Power (Gas Pipeline, Turbine - OCGT) | 213 | 213 | 45.6 [39.3-157.8] | -0.27 |
| L1 | Waubra (Wind, Wind Turbine - Onshore) | 129 | 106 | 35.2 [28.9-38.1] | -0.08 |
| L1 | West Kiewa (Water, Hydro - Dam) | 252 | 16 | 14.3 [10.9-18.1] | -0.04 |
| L1 | Yambuk (Wind, Wind Turbine - Onshore) | 156 | 129 | 35.5 [30.1-41.6] | -0.13 |
| L2 | Bairnsdale (Gas Pipeline, Turbine - OCGT) | 228 | 228 | 69.5 [47.6-145.7] | -0.33 |
| L2 | Eildon (Water, Hydro - Dam) | 1 | 1 | 20.1 [20.1-20.1] | +nan |
| L2 | Jeeralang A (Gas Pipeline, Turbine - OCGT) | 252 | 213 | 166.7 [43.7-217.0] | -0.17 |
| L2 | Jeeralang B (Gas Pipeline, Turbine - OCGT) | 252 | 83 | 42.6 [34.3-217.0] | -0.22 |
| L2 | McKay Creek Power Station (Water, Hydro - Gravity) | 1 | 1 | 14.5 [14.5-14.5] | +nan |
| L2 | Mortlake (Gas Pipeline, Turbine - OCGT) | 96 | 96 | 211.6 [56.9-224.8] | +0.02 |
| L2 | Newport (Gas Pipeline, Turbine - OCGT) | 252 | 237 | 146.9 [92.6-190.3] | -0.29 |
| L2 | Somerton (Gas Pipeline, Turbine - OCGT) | 216 | 216 | 78.1 [59.0-162.0] | -0.34 |
| L2 | Valley Power (Gas Pipeline, Turbine - OCGT) | 213 | 213 | 45.8 [38.3-157.8] | -0.31 |
| L2 | West Kiewa (Water, Hydro - Dam) | 1 | 1 | 18.1 [18.1-18.1] | +nan |

L1: 48 market units on the LCOE rule; 21 never above their type's lowest price (not listed above).

L2: 25 market units on the LCOE rule; 15 never above their type's lowest price (not listed above).

## 7. LCOE-rule prices offered by market units in 1999, 2009 and 2019, seed 1 (R10 point 4b)

Median [min-max] over the units' months of the year; units of the same technology share BasePrice and its CPI escalation (`Arena.applyInflation`), so the spread is the historic capacity factor. BasePrice by type and source: R10 answer (28 Nov), `r10_offmarket_2026-11-28/r10_offmarket.md`.

| Variant | Fuel, technology | 1999 ($/MWh) | 2009 ($/MWh) | 2019 ($/MWh) |
|---|---|---|---|---|
| L1 | Brown Coal, Turbine - Steam Sub Critical | 10.3 [10.3-10.3] | 14.0 [14.0-14.0] | 17.3 [17.3-17.3] |
| L1 | Gas Pipeline, Turbine - OCGT | 133.6 [67.1-133.6] | 36.9 [36.5-125.3] | 45.0 [45.0-224.8] |
| L1 | Solar, Solar PV - Fixed | no unit | no unit | 17.5 [17.5-17.5] |
| L1 | Solar, Solar PV - Single axis tracking | no unit | no unit | 17.5 [16.6-17.5] |
| L1 | Water, Hydro - Dam | 13.1 [10.5-23.8] | 14.3 [14.3-14.3] | 17.6 [17.6-17.6] |
| L1 | Water, Hydro - Gravity | 10.5 [10.5-14.5] | 14.3 [14.3-14.3] | 17.6 [17.6-17.6] |
| L1 | Wind, Wind Turbine - Onshore | no unit | 30.9 [28.9-44.3] | 29.0 [20.6-54.6] |
| L2 | Brown Coal, Turbine - Steam Sub Critical | 10.3 [10.3-10.3] | 14.0 [14.0-14.0] | 17.3 [17.3-17.3] |
| L2 | Gas Pipeline, Turbine - OCGT | 133.6 [67.1-133.6] | 36.7 [36.5-182.4] | 45.0 [45.0-224.8] |
| L2 | Water, Hydro - Dam | 16.4 [16.4-23.8] | no unit | no unit |
| L2 | Water, Hydro - Gravity | 13.7 [12.8-14.5] | no unit | no unit |
