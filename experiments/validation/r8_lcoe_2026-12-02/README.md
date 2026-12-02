# R8: the thesis offer rule (LCOE) as settings-only variants of the v0.3.5 base case (2 Dec 2026)

Request: `Sandbox/papers/REPO_REQUESTS.md` R8 (28 Nov 2026), R11 point 4 and R18 point 2 (2 Dec 2026: run R8 on
`release/v0.3.5` and include it in the release). Code: v0.3.5 (`release/v0.3.5`), no Java change; the optional outage
log of `experiment/r8-lcoe` (`9e1e5e0`, Java) is not included, so R17's paired check of the base case stands.
Database DB-2026-12-02. Paired with `experiments/validation/ensemble_2026-11-28/` (seeds 1-100): v0.3.4 runs, identical
to the v0.3.5 base case from January 1999 (`mapping_mode_2026-12-01/r15/sim_check.md`; seed 1 again in `check_s1/`).

The same check on v0.3.4 settings (30 Nov, folder `r8_lcoe_2026-11-30/`) is in the history only: commit `4f14c3c` on
`experiment/r8-lcoe`, `7270161` on this branch, removed from the release tree to keep the archive small. Here the settings are
rebuilt from the v0.3.5 `simulationSettings/` (which adds `historicConsumptionTable` and `historicGasFuels` to
`VIC.yaml`, R15): the same keys and values are removed; only their `VIC.yaml` line numbers moved (+11).

Written by `experiments/validation/r8_lcoe.py` (`make`, `check`, `analyse`; see its docstring).

## Contents
- `L1/settings/`, `L2/settings/`: full copies of `simulationSettings/` with the keys below removed, for
  `seed_ensemble.py L1|L2 ...` (which copies `OUT_DIR/settings` into each run).
- `removed_keys.csv`: every line removed, with its file and line number in `simulationSettings/` and its value.
- `check_s1/`: seed 1, base case, L1 and L2, each with `-Dgr4sp.offerRuleLog` (output only): the three CSVs,
  `offer_rules_log.csv.gz` (one row per month and active generator, 1998-2050, Windows-1252), and `r8_check.md`
  (the offer-rule counts and the paired-seed check). `base/` equals `ensemble_2026-11-28/run_s1` in every cell from January 1999; only the 1998 (mapping-mode) rows differ, as v0.3.5 intends.
  `L1/stdout.txt.gz` and `L2/stdout.txt.gz` (294 MB and 29 MB unpacked) are kept on disk but not committed: they hold
  only the warning below.

## Runs and results (R8 points 2-3, 2 Dec 2026)
- `L1/`, `L2/`: `seed_ensemble.py` (seeds 1-100 and 42) and `seed_price_duration.py` outputs, in the layout of
  `ensemble_2026-11-28/` (`seed_statistics.csv`, `seed_summary.md`, `seed_years.csv`, `seed_fuel_months.csv`,
  `seed_price_duration.csv`, `seed_halfhour_years.csv`, `price_basis.md`, ...), and `tariff_wholesale_basis.py`.
  Run folders (`run_s<seed>/`) and the copied classes are not committed.
- `r8_results.md` (`../r8_results.py`): price statistics of the validation tables, mean price by year, price duration
  curve, price setters, capacity factor by fuel, the tariff's wholesale term 2017-2019, offer feedback and the LCOE prices
  offered in 1999, 2009, 2019; each a median (5-95 %) over seeds 1-100 with the Monte Carlo SE of the median, and
  paired differences against the base case. CSVs `r8_results_*.csv`.
- `r8_params.md` (`../r8_params.py`): one-seed check of `priceChangePercentage*`, `learningCurve`, `annualInflation`.

## How a unit's offer rule is chosen
`Generator.offerPriceMWh` (Generator.java:332-347) takes the first branch that applies: arbitrage storage
(`roundTripEfficiency` > 0); `srmcMWh` >= 0; `heatRateGJperMWh` > 0 (short-run cost); `storageOfferFactor` >= 0 with a
reference price (water value, or markup without a monthly budget); otherwise the LCOE rule, `priceMWhLCOE` =
BasePrice / historic capacity factor (Generator.java:303-326). A removed key takes its default, -1
(Settings.java:80, 83, 96), so the unit falls through to the LCOE rule. No Java change is needed for L1 or L2.

## Keys removed, unit by unit
The heat rates are set in two places: the generator-type blocks of `VIC.yaml` and `VICfuture.yaml`, and the station
rows of `generator_parameters_VIC.csv` (`Gr4spSim.applyGeneratorParameters`, applied after the type settings).
Removing only the YAML keys would leave every coal and gas station with a CSV row on short-run cost, so both are removed.

`VICfuture.yaml` is read in every run (Gr4spSim.java:322-327). The validation runs go to 2050 (`endDate: 2051-01-01`)
and are compared over 1999-2019. `SimPolicies` re-applies `srmcMWh` and `storageOfferFactor` from `VICfuture.yaml` to
every generator in January of `forecast.baseYear` = 2019 (SimPolicies.java:68-92). If `VICfuture.yaml` were left as it
is, 2019, a validation year, would return to the base rules, so it is edited like `VIC.yaml`.

| unit (generator type or station) | file | key removed (setting) | value removed (unit of the key) | L1 (removed: yes/no) | L2 (removed: yes/no) |
|---|---|---|---|---|---|
| Brown Coal | VIC.yaml l.386, VICfuture.yaml l.139 | heatRateGJperMWh | 13.0 GJ/MWh | yes | yes |
| Gas Pipeline Turbine - OCGT | VIC.yaml l.414, VICfuture.yaml l.149 | heatRateGJperMWh | 12.0 GJ/MWh | yes | yes |
| Gas Pipeline Turbine - CCGT | VIC.yaml l.438, VICfuture.yaml l.160 | heatRateGJperMWh | 7.5 GJ/MWh | yes | yes |
| Wind | VIC.yaml l.464, VICfuture.yaml l.171 | srmcMWh | 0 $/MWh | yes | no |
| Water (hydro water value) | VIC.yaml l.484, VICfuture.yaml l.178 | storageOfferFactor | 1.0 (multiple of last month's mean price) | yes | no |
| Solar | VIC.yaml l.512, VICfuture.yaml l.190 | srmcMWh | 0 $/MWh | yes | no |
| Loy Yang A | generator_parameters_VIC.csv l.7 | heatRateGJperMWh | 12.162 GJ/MWh | yes | yes |
| Loy Yang B | l.10 | heatRateGJperMWh | 12.544 GJ/MWh | yes | yes |
| Yallourn | l.13 | heatRateGJperMWh | 13.900 GJ/MWh | yes | yes |
| Hazelwood | l.16 | heatRateGJperMWh | 16.36 GJ/MWh | yes | yes |
| Angelsea | l.19 | heatRateGJperMWh | 13.24 GJ/MWh | yes | yes |
| Morwell Power Station | l.22 | heatRateGJperMWh | 15.00 GJ/MWh | yes | yes |
| Somerton | l.25 | heatRateGJperMWh | 14.876 GJ/MWh | yes | yes |
| Bairnsdale | l.26 | heatRateGJperMWh | 10.496 GJ/MWh | yes | yes |
| Jeeralang A | l.27 | heatRateGJperMWh | 15.254 GJ/MWh | yes | yes |
| Jeeralang B | l.28 | heatRateGJperMWh | 15.254 GJ/MWh | yes | yes |
| Laverton North | l.29 | heatRateGJperMWh | 11.502 GJ/MWh | yes | yes |
| Mortlake | l.30 | heatRateGJperMWh | 11.146 GJ/MWh | yes | yes |
| Valley Power | l.31 | heatRateGJperMWh | 14.876 GJ/MWh | yes | yes |
| Newport | l.32 | heatRateGJperMWh | 10.286 GJ/MWh | yes | yes |

Kept on purpose, in both variants:
- **Battery**: `roundTripEfficiency: 0.85` (VIC.yaml l.546) and `storageOfferFactor: 1.2` (l.552; VICfuture.yaml
  l.195, l.198). Decided by Angela on 29 Nov: the battery stays on arbitrage. Without the factor it would fall back to
  the LCOE rule, which offered up to about 2,350 $/MWh and set most of the 2019 price in the 30 Oct tests.
- **Coal must-run**: `mustRunShare: 0.6` and `mustRunPriceMWh: 0` (VIC.yaml l.382-383). 60 % of coal's available
  capacity is still offered at 0 $/MWh. Only the other 40 % is offered by the LCOE rule.
- `fuelPriceGJ`, `fuelPriceFile` and `variableOMMWh` (YAML and CSV) stay but have no effect. They are read only in
  the short-run cost branch (Generator.java:336) and in `setFuelAndCarbon`, which runs only when the heat rate is
  above 0 (Arena.java:602).
- Emission factors are separate keys (`emissionFactors`, the CSV `emissionFactorTonnesMWh` rows) and are unchanged.
- Imports (`interconnectors_VIC.csv`) are not market units of `VIC.yaml`. They keep the neighbour's short-run cost or
  water value.

## Seed-1 check (`check_s1/r8_check.md`)
Every offer-rule count and paired-seed result below is the same as on v0.3.4 (`r8_lcoe_2026-11-30/check_s1/r8_check.md` in commit `4f14c3c`;
the two files differ only in the base-run section).

Market units, 1999-2019, half-hours offered under each rule:
- **L1**: coal 6,120,469 (all LCOE), gas 4,839,209 (all LCOE), wind 2,096,966 (all LCOE), solar 51,911 (all LCOE), hydro
  2,112,104 (all LCOE), battery 819 (arbitrage). All 11,497 unit-months that offered are on the intended rule.
  2020-2050 is the same: every unit is on LCOE except the battery (arbitrage).
- **L2**: coal and gas on LCOE (same counts as above); wind and solar on srmc; hydro on water value (3,022,716), except
  10,328 LCOE half-hours in 1999-01 (Dartmouth, Eildon, Hume Dam VIC, McKay Creek, West Kiewa). That month has no
  reference price yet, so the base case does the same (base: 3,056,236 water value + 10,328 LCOE). 11,490 of 11,497
  unit-months are on the intended rule; the other 7 are that first month.

Paired seeds (R11 point 4), seed 1, L1 and L2 against the base case:
- In all 624 months (1998-2050) the active generators are the same units in the same order. `Generator.updateOutage`
  is called for each of them every half-hour (Arena.java:663-664). Outages and MASON's schedule shuffle are the only
  draws on the run's generator.
- For coal and gas, the offered half-hours are equal in all 17,615 unit-months. Coal and gas offer whenever not fully
  out, so this is a monthly proxy for equal outage histories. Rows differ only for hydro and the battery (L1: 1,828
  hydro and 2,626 battery unit-months; L2: 1,477 hydro), where offering depends on the water left and the storage plan.
- The strict check (units out, half-hour by half-hour) needs an outage log that no current output holds.

## Warning printed by the LCOE units
`Generator.updateHistoricCapacityFactor` prints "Capacity Factor greater than 1: <value>" with no newline
(Generator.java:293-294) whenever an LCOE-rule unit has a historic capacity factor above 1. That factor is revenue over
potential revenue at the unit's own offer (l.287), so it goes above 1 when the clearing price is above the unit's offer.
Seed 1 printed it 7,556,279 times in L1 and 744,753 times in L2 (values 1.00001 to 3.18 in L2, median 1.24).
When the factor is above `maxCapacityFactor`, the offer is BasePrice / maxCapacityFactor (Generator.java:317).
