# R8 seed-1 check: offer rules of L1 and L2, and paired seeds (R11 point 4)

Written by `experiments/validation/r8_lcoe.py analyse experiments\validation\r8_lcoe_2026-12-02 1`. Runs with `-Dgr4sp.offerRuleLog` (output only).

## Base run against the ensemble

| file | base identical to `experiments/validation/ensemble_2026-11-28/run_s1` (true/false) | cells compared from January 1999 (count) | cells differing from January 1999 (count) | rows before 1999 differing (count) |
|---|---|---|---|---|
| VICSimDataMonthlyPrices_seed_1.csv | True | 6,240 | 0 | 0 |
| VICSimDataMonthlySummary_seed_1.csv | False | 16,848 | 0 | 12 |
| VICSimDataYearSummary_seed_1.csv | False | 51,272 | 0 | 1 |

v0.3.5 changed mapping mode only (R15), so rows before 1999 may differ (`mapping_mode_2026-12-01/r15/sim_check.md`); simulation mode, from January 1999, must not.

## base: half-hours offered under each rule, market units, seed 1

| 1999-2019: fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|
| Battery | 819 | 0 | 0 | 0 | 0 | 0 |
| Brown Coal | 0 | 0 | 6120469 | 0 | 0 | 0 |
| Gas Pipeline | 0 | 0 | 4839209 | 0 | 0 | 0 |
| Solar | 0 | 51911 | 0 | 0 | 0 | 0 |
| Water | 0 | 0 | 0 | 3056236 | 0 | 10328 |
| Wind | 0 | 2096966 | 0 | 0 | 0 | 0 |

| 2020-2050 (VICfuture.yaml): fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|
| Battery | 598559 | 0 | 0 | 0 | 0 | 0 |
| Brown Coal | 0 | 0 | 4443304 | 0 | 0 | 0 |
| Gas Pipeline | 0 | 0 | 9385211 | 0 | 0 | 0 |
| Solar | 0 | 4566249 | 0 | 0 | 0 | 0 |
| Water | 0 | 0 | 0 | 128798 | 1093433 | 0 |
| Wind | 0 | 16302454 | 0 | 0 | 0 | 0 |

| before 1999 (spin-up): fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|

Unit-months 1999-2019 that offered (market units): 11497; on the intended rule in every offered half-hour: 11490; with some other rule: 7.

| unit (fuel): rule other than intended | months (count) | first | last | half-hours (count) |
|---|---|---|---|---|
| Dartmouth (Water): lcoe | 1 | 1999-01 | 1999-01 | 1473 |
| Eildon (Water): lcoe | 1 | 1999-01 | 1999-01 | 2949 |
| Hume Dam VIC (Water): lcoe | 1 | 1999-01 | 1999-01 | 1488 |
| McKay Creek Power Station (Water): lcoe | 1 | 1999-01 | 1999-01 | 1442 |
| West Kiewa (Water): lcoe | 1 | 1999-01 | 1999-01 | 2976 |


## L1: half-hours offered under each rule, market units, seed 1

| 1999-2019: fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|
| Battery | 819 | 0 | 0 | 0 | 0 | 0 |
| Brown Coal | 0 | 0 | 0 | 0 | 0 | 6120469 |
| Gas Pipeline | 0 | 0 | 0 | 0 | 0 | 4839209 |
| Solar | 0 | 0 | 0 | 0 | 0 | 51911 |
| Water | 0 | 0 | 0 | 0 | 0 | 2112104 |
| Wind | 0 | 0 | 0 | 0 | 0 | 2096966 |

| 2020-2050 (VICfuture.yaml): fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|
| Battery | 588762 | 0 | 0 | 0 | 0 | 0 |
| Brown Coal | 0 | 0 | 0 | 0 | 0 | 4443304 |
| Gas Pipeline | 0 | 0 | 0 | 0 | 0 | 9385211 |
| Solar | 0 | 0 | 0 | 0 | 0 | 4566249 |
| Water | 0 | 0 | 0 | 0 | 0 | 1131943 |
| Wind | 0 | 0 | 0 | 0 | 0 | 16302454 |

| before 1999 (spin-up): fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|

Unit-months 1999-2019 that offered (market units): 11497; on the intended rule in every offered half-hour: 11497; with some other rule: 0.


## L2: half-hours offered under each rule, market units, seed 1

| 1999-2019: fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|
| Battery | 819 | 0 | 0 | 0 | 0 | 0 |
| Brown Coal | 0 | 0 | 0 | 0 | 0 | 6120469 |
| Gas Pipeline | 0 | 0 | 0 | 0 | 0 | 4839209 |
| Solar | 0 | 51911 | 0 | 0 | 0 | 0 |
| Water | 0 | 0 | 0 | 3022716 | 0 | 10328 |
| Wind | 0 | 2096966 | 0 | 0 | 0 | 0 |

| 2020-2050 (VICfuture.yaml): fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|
| Battery | 598559 | 0 | 0 | 0 | 0 | 0 |
| Brown Coal | 0 | 0 | 0 | 0 | 0 | 4443304 |
| Gas Pipeline | 0 | 0 | 0 | 0 | 0 | 9385211 |
| Solar | 0 | 4566249 | 0 | 0 | 0 | 0 |
| Water | 0 | 0 | 0 | 128231 | 1093433 | 0 |
| Wind | 0 | 16302454 | 0 | 0 | 0 | 0 |

| before 1999 (spin-up): fuel | arbitrage (half-hours) | srmc (half-hours) | shortRunCost (half-hours) | waterValue (half-hours) | storageMarkup (half-hours) | lcoe (half-hours) |
|---|---|---|---|---|---|---|

Unit-months 1999-2019 that offered (market units): 11497; on the intended rule in every offered half-hour: 11490; with some other rule: 7.

| unit (fuel): rule other than intended | months (count) | first | last | half-hours (count) |
|---|---|---|---|---|
| Dartmouth (Water): lcoe | 1 | 1999-01 | 1999-01 | 1473 |
| Eildon (Water): lcoe | 1 | 1999-01 | 1999-01 | 2949 |
| Hume Dam VIC (Water): lcoe | 1 | 1999-01 | 1999-01 | 1488 |
| McKay Creek Power Station (Water): lcoe | 1 | 1999-01 | 1999-01 | 1442 |
| West Kiewa (Water): lcoe | 1 | 1999-01 | 1999-01 | 2976 |


## Paired seeds, seed 1: L1 and L2 against the base case

The outage draws (Generator.updateOutage, called for every active generator each half-hour, Arena.java:663-664) use the same stream in the same order if the set and order of active generators is the same each month (the log writes them in activeGens order). Offered half-hours per unit and month: coal and gas units offer whenever not fully out (Generator.offerCapacity > 0), so equal counts are a monthly proxy of equal outage histories; hydro, wind, solar and battery counts also move with water, wind, sun and the storage plan.

| variant | months compared (count) | months with the same units in the same order (count) | first month that differs | coal and gas unit-months, offered half-hours equal (count of total) | first coal or gas unit-month that differs |
|---|---|---|---|---|---|
| L1 | 624 | 624 | none | 17615 of 17615 | none |
| L2 | 624 | 624 | none | 17615 of 17615 | none |
