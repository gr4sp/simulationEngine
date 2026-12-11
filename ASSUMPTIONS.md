# Settings and assumptions register (audit N24, 14 Nov 2026)

Two parts: where every setting's value comes from (audit B1), and one table of the model's assumptions (audit E). Data
inputs and their sources are in `INPUTS.md`; this file covers the values set by hand.

Words used here:
- **sourced**: the value comes from a named document or data set;
- **decision**: chosen on purpose and recorded (change log or README), with no external source needed;
- **constructed**: derived from sourced data by a stated rule (an interpolation, an extension);
- **assumed**: chosen with no source; it should be varied in the sensitivity runs;
- **unsourced**: no source or record found;
- **inactive**: read by the code but without effect in the base case (after the R3 repairs; parameter audit R3, kept
  in the local notes since v0.3.6).

## 1. The settings register

`scripts/settings_register.py` writes `settings_register.csv`: one row per leaf key of `simulationSettings/VIC.yaml`
and `VICfuture.yaml` (295 rows), with its value, line, the commit and date that last set it (git blame), the comment
that explains it, and a screen status: `cited` (the comment names a source), `explained` (it explains without a
source), `block` (the comment above the block applies) or `none`.

`VICfuture.yaml` holds only the keys the code reads from the after-base-year settings (`settingsAfterBaseYear`): the
forecast scenarios, market participation, offer rules of new generators, technological improvement and learning curve.
Every other key (generator capacity factors, emission factors, costs, input files) is read from `VIC.yaml` for the
whole run (`Settings.java`, comment at `availabilityFactor`). The two files differ in one value:
`forecast.technologicalImprovement`, 0 in `VIC.yaml` and 0.01 a year after the base year. Some code still writes
wind capacity factors into the after-base-year settings (`SimPolicies` 149-160); no generator reads them, so they have
no effect.

## 2. Settings reviewed by hand, by family

| Family | Keys (base case value) | Active in the base case | Source | Status |
|---|---|---|---|---|
| Run control | `folderOutput`, `reportGeneration`, `logLevel`, `simulationDates.*` (1998-2051, spot market from 1999) | yes | 1999: first AEMO half-hourly demand | decision |
| Half-hourly output (R9, 28 Nov 2026) | `halfHourOutput` (unset: false), `halfHourOutputFrom` / `To` | no (output only) | the market clears every 30 minutes and these values were computed and discarded; the file writes them. The inputs stay monthly: fuel and carbon prices, hydro budgets, import blocks, availability and outage rates, rooftop additions. Only the price duration curves test half-hourly results against the record | decision; checks in `experiments/validation/half_hour_output_2026-11-28/` |
| Input files | `carbonPriceFile`, `generatorCorrections`, `generatorParametersFile`, `cpiFile`, `interconnectorFile`, `shortfallPriceFile`, `tariffComponentsFile`, `capacityPathFile`, `netExportsShapeFile`, `solarInstallationsFile` | yes | `INPUTS.md`, one row each | sourced |
| Repair switches | `shapeDemandUplift`, `outagesPerUnit`, `solarShapeInDemand`, `forecastFromCalibratedDemand`, `rooftopForecastFromModelYield` (all true) | yes | change log C26-C29, C31, N21, C58, N23 | decision |
| Cost basis | `costPriceYear` 2020 | yes | AEMO 2020 IASR costs are in real 2020 dollars | sourced |
| Coal and gas offers | `heatRateGJperMWh`, `variableOMMWh`, `fuelPriceGJ`/`fuelPriceFile`, `forcedOutageRate`, `outageHours`, `availabilityFactor` by type | yes (stations without a row in `generator_parameters_VIC.csv` use the type value) | AEMO 2020 IASR; ACIL Tasman 2009 for stations closed before 2020 (file header of `VIC.yaml`, `generator_parameters_VIC.csv`) | sourced. The CCGT type defaults (heat rate 7.5, O&M 4, availability 0.9) have no effect in Victoria: no CCGT runs in the market (the database's only Victorian CCGT is Qenos, 21 MW, embedded; the capacity path adds OCGT) |
| Coal must-run | `mustRunShare` 0.6, `mustRunPriceMWh` 0 | yes | none; 0.4 and 0.8 tested (C20, N07) | **assumed** |
| Hydro | `monthlyEnergyFromRecord`, `storageOfferFactor` 1.0, `peakOnly`, `dailyEnergyLimit` | yes | monthly energy recorded (`generation_consumption_historic`); the water value (last month's mean price) is a decision of R3 | sourced energy, **assumed** water value |
| Wind | `srmcMWh` 0; `maxCapacityFactor` 0.30 | yes | offer at 0: R3; availability 0.30 for market wind; off-market wind runs flat at a CF of 0.30 (audit C3) | decision; flat shape **unsourced** |
| Solar efficiency | `fman` 0.97, `fdirt` 0.95, `ftemp` 0.9, `npv_inv` 0.97, `ninv` 0.9, `ninv_sb` 0.99 (product 0.717) | yes | the yield formula of the Clean Energy Council design guidelines (Issue 6.0, 2012, s. 8.1); dirt 0.95 is the guideline's example, the temperature factor assumes a 20 C day, a 25 C cell rise and -0.5 %/C (comment), the rest are typical values | sourced formula, assumed values |
| Rooftop array | `rooftopArrayTilt` 16, `rooftopArrayAzimuth` 0 | yes | Killinger, Lingfors and Saint-Drenan (2018), Australian mean tilt, equator-facing | sourced (see A2) |
| Battery | `roundTripEfficiency` 0.85; `storageOfferFactor` 1.2 | yes (Ballarat from 2018; the capacity path) | measured 85.0 % at the connection point over Gannawarra's first two years (Tesla Powerpack, 25 MW / 50 MWh; ARENA final knowledge sharing report, 2021, Fig. 3); Ballarat's contracted 87.17 % (year 1) and 86.80 % (year 2) (Fluence lithium-ion, 30 MW / 30 MWh; ARENA final report, 2021, Table 1); AEMO 2020 IASR 81 % for utility batteries (lower bound for sensitivity); offer factor R3 | sourced, decision |
| Off-market capacity factors | station `capacityFactor` in `generator_parameters_VIC.csv`: 25 units; type values (`Default` 0.9 and others) only for units without one | yes since F1 (units outside the market run at their capacity factor) | each unit's mean output in the NGER designated generation facility data 2013-14 to 2018-19 over its capacity; units without history take their Victorian class (landfill gas 0.648, small gas engines 0.193); embedded units (Longford, Qenos, hospital backup diesel) 0: a judgement from their owners and sites, applying the rule of AEMO's demand forecasts for other non-scheduled generation (Electricity Demand Forecasting Methodology Information Paper 2020, s. 4.1.2), whose list of removed units is not published. The `Landfill` and `Dry wood` blocks never applied: the database names are `Landfill Gas` and `Dry Wood`, so those units took `Default` | sourced (N25) |
| Emission factors | station `emissionFactorTonnesMWh` for 13 stations (brown coal 1.086-1.425, gas 0.533-0.786 t/MWh); type `minEF` for other units | yes (GHG outputs) | NGER scope 1 / production, 2013-14 to 2018-19 (the Acil Allen 2016 report in `docs/` is the review behind AEMO's factors; its station values are charts, the IASR 2020 Emissions sheet tabulates AEMO's values: for brown coal they agree with NGER within 0.01 t/MWh; for the gas peakers NGER differs by up to 0.2 t/MWh, as their intensity depends on starts); Morwell: its heat rate x 95 kg/GJ (Acil Allen 2016) | sourced (N25); held constant before 2013-14 |
| LCOE rule | `basePriceMWh`, `marketPriceCap` 8000, `minCapacityFactor` by type; `policy.annualInflation` 0.033; `forecast.learningCurve` 0.05 | **inactive** in the spot market (every type has its own offer rule); used for off-market prices only | thesis values (CO2CRC 2019, CSIRO 2018 for wind; Lazard for storage) | inactive |
| Market participation | `arena.*`: scheduled and semi-scheduled in the primary market whatever the row's size (`minCapMarketGen` 0, R10 fix 2, 28 Nov 2026; was 30 MW per register row); non-scheduled in none | yes | NER v142 2.2.2(a)/(b1) and 2.2.7(a)/(e): the 30 MW threshold applies at the connection point through registration, and AEMO may approve smaller units as scheduled or semi-scheduled, so the registered dispatch type already applies it; non-scheduled: 2.2.3(b), (f). Measured in `experiments/validation/r10_fix_test_2026-11-28/` (branch `test/r10-fixes`) | sourced |
| Household use | `residentialConsumptionFile` (base case); `population.domesticConsumptionPercentage` 0.3 only when unset | yes (household consumption and GHG per household, not the market) | AES 2020 Table F3 residential electricity FY1999-FY2019, then AEMO's residential grid demand forecast (ISP/ESOO 2019); share of the total 0.19-0.24 in 1999-2019 | sourced (solar step 2) |
| Forecast scenarios | `forecast.scenario.*` Central; `rooftopPV` both | after 2020 | AEMO 2020 ISP | sourced |
| Forecast timing | `baseYear` 2019, `startDemandForecast` 2020-08-01 | yes | last full year; last month of AEMO data | decision |
| Forecast rules | `includePublicallyAnnouncedGen` false, `generationRolloutPeriod` 1, `generatorRetirement` 0, `commissioningDelay` 0 | after 2020 | C53 (delay; median 1.3 years late recorded, sensitivity) | decision |
| Price indices | `forecast.annualCpi` 0.0233 | after 2020 | median CPI change 1990-2019 (comment cites the series) | sourced |
| Technological improvement | 0 in `VIC.yaml`; 0.01 a year in `VICfuture.yaml` | after 2020 | none for 0.01 | **assumed** (in the thesis designs) |
| New rooftop systems | `forecast.solarInstallCapacity` 6.3 kW | after 2020 (installation counts only) | the mean system size of January 2019 in the installation register | constructed |
| Imports | `forecast.importPriceFactor` 0.29 | **inactive** (shortfall prices are set) | thesis | inactive |
| Tariff share | `tariffs.wholesaleContribution.*`; `tariffContributionLag` 0 | **inactive** since the additive tariff (12 Nov) | R3 step 3 | inactive |
| Nameplate scaling | `nameplateCapacityChange` 1.0 | yes (neutral) | sensitivity knob | decision |

Nothing open from this review: the residential share comes from the record since solar step 2, and the x 1.25 on the rooftop forecast was dropped (N29). The emission factors, off-market capacity factors and battery efficiency were sourced on 14 Nov (N25).

## 3. Assumptions register

Varied: whether the sensitivity designs vary the assumption. "Thesis" means the thesis's Morris and Sobol designs,
whose parameter list predates the repairs (parameter audit R3); "tested" means a one-at-a-time test is recorded;
"no" means it has not been varied yet (the new parameter list, N18, should take these up).

| # | Area | Assumption | Value | Basis | Varied | Where |
|---|---|---|---|---|---|---|
| A1 | Rooftop PV | AEMO's 2019 rooftop forecast (ESOO/ISP inputs, October 2019) used as published, read as financial years | uplift 1.0 (thesis 1.25) | decision (N29, 14 Nov): AEMO's FY2020 value is within 2 % of the recorded FY2020 output; the thesis uplift reflected installations seen after 2020 | no | `rooftopForecastUplift`, `forecastFinancialYears` |
| A2 | Rooftop PV | Arrays face north at 16 degrees; diffuse irradiance by Erbs, transposition by Hay-Davies, ground reflectance 0.2 | +8.6 % irradiation (2007-2019) | Killinger et al. (2018) mean tilt; standard models. A fleet with a quarter facing east and a quarter west would get +3.1 % at 20 degrees | no | `RooftopIrradiance`, `VIC.yaml` |
| A3 | Rooftop PV | One irradiance station (Melbourne Airport) for all of Victoria | | decision; with it, rooftop output is within -6.2 to +6.2 % of the record each year (2011-2019) | no | `solar_ghi` |
| A4 | Rooftop PV | Systems last 30 years and are then replaced (forward period) | 30 years | thesis value | no | `SimPolicies`, `LoadData.createSolarInstallationForecastFromYield` |
| A5 | Solar | Missing irradiance half-hours take the mean of the same half-hour on the three days either side | | constructed (N23) | no | `LoadData.fillSolarExposureGaps` |
| A6 | Solar, demand | Every forward year repeats the base year's irradiance (2019) | | thesis | no | `LoadData.createHalfHourSolarExposureForecast` |
| A7 | Generation | Fuel split of the record before 2005 | | constructed (audit F3) | no | `generation_consumption_historic` |
| A8 | Gas price | 1999-2003 read from the AER chart | | secondary (C16) | no | `fuel_price_gas_VIC.csv` |
| A9 | Coal | Must-run share and its price | 0.6 at 0 $/MWh | assumed | tested (0.4, 0.8) | `VIC.yaml` |
| A10 | Hydro | Water value: last month's mean spot price | factor 1.0 | assumed | tested (5 Nov) | `VIC.yaml` |
| A11 | Gas | CCGT type defaults: availability 0.9, heat rate 7.5 GJ/MWh, O&M 4 $/MWh | | no effect in Victoria (no market CCGT, 1999-2050) | no | `VIC.yaml` |
| A12 | Small units | Off-market capacity factors: station values, else the Victorian class, embedded units 0 | 0-0.958 | sourced: NGER 2013-14 to 2018-19, AEMO 2020 method (N25) | no | `generator_parameters_VIC.csv` |
| A13 | Wind | Off-market wind runs flat at a capacity factor of 0.30 | | unsourced shape | no | `VIC.yaml` |
| A14 | Emissions | Station emission intensities held constant over each station's life (NGER covers 2013-14 to 2018-19) | brown coal 1.086-1.425 t/MWh | sourced values, assumed constancy | no | `generator_parameters_VIC.csv` |
| A15 | Interconnectors | Limits before 2015 and the Murraylink start date; SA gas at the Victorian price | | assumed (`INPUTS.md`) | no | `interconnectors_VIC.csv` |
| A16 | Tariff | Network, environmental and retail components held in real terms after the last AEMC forecast year (2022/23) | | decision | no | `tariff_components_VIC.csv` |
| A17 | Tariff | 2007 retail component interpolated between 2006 and 2008 | | constructed (C50) | no | `tariff_components_VIC.csv` |
| A18 | Capacity | ISP 2020 Central path to FY2042, then held; closures from the database | | sourced, decision | thesis (rollout, retirement) | `capacity_path_VIC.csv` |
| A19 | Forward period | Projects arrive on time | delay 0 | decision; recorded median 1.3 years late | tested (C53) | `forecast.commissioningDelay` |
| A20 | Forward period | Technological improvement after the base year | 0.01 a year | assumed | thesis | `VICfuture.yaml` |
| A21 | Forward period | CPI after the base year | 2.33 % a year | sourced | thesis | `forecast.annualCpi` |
| A22 | Households | Residential grid use from AES (to FY2019) and AEMO's forecast (after); each month follows the shape of the month's total | 0.17-0.24 of the total | sourced series, assumed monthly shape | no | `residentialConsumptionFile` |
| A23 | EVA | Share of homes on gas: ABS surveys, linear between surveys, held at the ends; 2009 income gradient applied every year | 71.5 % (1999) to 64.3 % (2014) | sourced, constructed | tested (`--fuel-mix`) | R4 step 6 |
| A24 | EVA | A dwelling's age is independent of its occupants' type, fuel and income | | assumed | no | R4 step 8 |
| A25 | EVA | Stock shares by construction period from completions, without demolitions or vacant dwellings (newer stock an upper bound) | | constructed | no | R4 step 8 |
| A26 | EVA | Gas heater efficiency behind the star ratings | 0.8 | assumed | tested (0.7, 0.9) | R4 step 8 |
| A27 | EVA | A lone person uses 0.7 of a couple's energy; group households use an other family's | | thesis | no | notebook cell 66 |
| A28 | EVA | IMAP's 57 m2 low flats are pre-1992 dwellings | | decision | no | R4 step 8 |
| A29 | EVA | Incomes spread evenly within a census bracket; payers of housing costs in six equal groups per cell | | assumed | no | R4 steps 4, 5b |
| A30 | EVA | 1996 and 2001 housing costs: the 2006 census moved by the ratio of the type's medians | | constructed | no | R4 step 5b |
| A31 | EVA | Gas tariff before 2006 falls back 3 % a year; all EVA money in real 2019 dollars (R23: gas 2006-2017 from the 2017 Gas Price Trends Review in 2019 dollars, 2018 on Core Energy real January 2018 / 0.40 wholesale share x 1.02; incomes and housing costs deflated with `cpi_conversion`) | | constructed | no | notebook (`gas_tariff` column; cells 37, 41, 46, 59) |
| A32 | Solar adoption | Tenure before 2006 held at the 2006 shares | | assumed | no | solar step 1 notes (local) |
| A33 | Solar adoption | Exports before November 2009 credited at the retail rate | | assumed | no | solar step 1 notes (local) |
| A34 | Solar adoption | Economics values marked `secondary` (10) or `assumed` (4): 2015-16 minimum feed-in tariffs, Solar Credits dates, Solar Homes cap and income limit, zone 4 rating, certificate price before 2011 | | secondary, assumed | planned | `rooftop_pv_economics_VIC.csv` |
| A35 | Solar adoption | Self-consumed share by household type: min(load, PV) each half-hour; ESC 2019 Victorian load profile of the type's mean size made gross (PV homes' net import removed, 45 % of the sample), same daily shape all year, x 1.2 for homes that adopt PV, divided by the averaging bias (A45); fuel left out (3 points) | new systems: 0.35-0.55 (2012), 0.16-0.29 (2019) | constructed (ACIL Allen 2019 Figures 4.2 and 4.8, Table 3.5); checked against HECS 2012 (0.59 vs 0.67) and AER RIN (0.34-0.40 vs 0.37-0.43 with A43); no seasonal split (the NSLP-shaped sensitivity gives winter/summer 1.21 vs AER 2020 Table 17 1.31-1.38) | planned (factor 1.0-1.42; weather shape from NSLP 2002-2010 or MRIM with ERA5 temperature, about +-0.01; bias by month instead of day) | `rooftop_self_consumption_VIC.csv` |
| A39 | Solar adoption | Cohort shares: households with unstated income and dwelling OTHER (0.5-0.8 %) spread like the rest; fuel independent of tenure within a census cell; open top income bracket ends at twice its lower bound; gross income stands in for the taxable income of the means tests | | assumed | no | `build_cohorts.py` |
| A40 | Solar adoption | Payback: simple, first-year saving at last month's household tariff and the feed-in tariff of the installation date; system price as quoted (excl. GST from 2008) | | assumed (constant factors absorbed by PB0 in step 4) | planned | `RooftopAdoption` |
| A41 | Solar adoption | Before June 2009 a household gets both the federal rebate and the certificates (RECs) | | assumed | no | `RooftopAdoption` |
| A42 | Solar adoption | Hazard parameters (a, b, k, PB0, renter, flat and quintile-1 factors) | 0.0005, 0.03, 0.8, 8, 0.1, 0.1, 0.5 | initial guesses, to calibrate in step 4 | step 4 | `VIC.yaml` |
| A43 | Solar adoption | Non-household share of the register, kept as recorded in endogenous mode: systems of 14 kW and more (a lower bound for businesses), national size bands applied to Victoria | kW: 1.8-3.3 % (2010-12), 15-24 % (2014-19) | sourced (APVI size bands), assumed rule | planned | `rooftop_nonresidential_share_VIC.csv` |
| A44 | Households | A household is an occupied private dwelling on census night (dwellings whose residents were all away count as unoccupied); 1 January values linear between census nights; Victoria in Future's growth after 2021, rebased | 2.11 M (2016) | sourced (census), decision (N30) | no | `householdsFile` |
| A45 | Solar adoption | Averaging bias: a profile averaged over many homes overstates the self-consumed share against single homes' measured loads, by a factor depending on x = annual PV / annual load (1.05 below 0.1, 1.25-1.28 at 0.2-0.6, 1.15 at 1.5-3); measured on Sydney and Newcastle homes (2013), applied to Victoria | ratio_day of `sgsc_averaging_bias_by_x.csv` | constructed (Smart Grid Smart City customer trial, 1,217 homes) | planned (ratio by month and day type, 1-3 % larger; none) | `experiments/solarAdoption/data/sgsc_averaging_bias_by_x.csv` |
| A46 | Solar adoption | Household system size: the month's mean of the installation register without the non-household systems of 14 kW and more, mean x (1 - kW share) / (1 - installation share) (A43 shares); one size for all cohorts and places, so connection and export limits enter only through the observed mean (ROADMAP 23) | 2019: 6.32 kW (whole register 7.46) | constructed (CER register, APVI size bands) | no | `RooftopAdoption.step`, `self_consumption.py` |

| A36 | Small units | Units embedded in an industrial or hospital load supply that load only: Longford (Esso gas plant), Qenos (Altona), the hospital backup diesel | output 0 | judgement, not a value from a source: AEMO's general rule (2020 s. 4.1.2, removes units captured by net metering) applied to these units from their owners and sites; no NGER output | no | `generator_parameters_VIC.csv` |
| A37 | Battery | One round-trip efficiency for every battery, existing and generic | 0.85 | measured (Gannawarra 85.0 %); IASR 81 % as the lower bound | no | `VIC.yaml` |
| A38 | Demand | Off-market units of fuel types outside the recorded total (landfill gas, biogas, gas engines, diesel) supply demand the record leaves out; non-scheduled wind and hydro are in the record | | decision (N28): OpenElectricity counts registered non-scheduled units; its biogas and gas-engine techs were not fetched | no | `demandRecordFuels` |
| A39 | Demand | In months where the record holds no wind (to November 2008; the model has wind rows from 2001), the model's wind output is demand the record leaves out: the expected output of every wind row, market and off-market (capacity x the month's capacity factor), is added to the monthly target. Months with recorded wind (from December 2008) are taken as recorded | | decision (R10 fix 1, Angela, 28 Nov 2026): `generation_consumption_historic.wind_gwh` is 0 to November 2008; measured in `experiments/validation/r10_fix_test_2026-11-28/` | no | `windOutsideRecord` (default false = v0.3.3) |
| A40 | Market participation | A scheduled or semi-scheduled register row is centrally dispatched whatever its capacity; the 30 MW threshold is taken as applied by the registered dispatch type. Moves Hume Dam VIC (29 MW, S) and Waubra's 22.5 MW row into the primary market | | sourced (R10 fix 2): NER v142 2.2.2(a)/(b1), 2.2.7(a)/(e); non-scheduled units stay off-market (2.2.3(b), (f)) | no | `arena.scheduled/semiScheduled.minCapMarketGen` 0 |
| A47 | Tariffs (mapping mode) | 1994-1998 residential tariff = the SECV schedule of 13 July 1993, the last published before the restructuring of the sector (Electricity Industry Act 1993; distribution businesses separated in 1994 and sold in 1995), held as the default tariff until the spot market starts (1999). The supply charge ($/quarter) is stored but not in `average_dckwh` | 9.37 c/kWh nominal (16.0-17.3 real 2019) | decision (R23, Angela, 9 Dec 2026); 1991-1993 sourced (SECV annual reports); no 1994-1998 franchise schedule found yet | no | `tariffshistoric` rows 1879-1883 |
| A48 | Emissions | Landfill gas units (fuel types `Landfill Gas` and `Landfill Methane / Landfill Gas`, 17 rows, 51.5 MW, from 1993) emit 0.062 t CO2-e/MWh (before R23: Default's 0.023, the `Landfill` key matched no fuel type) | 0.062 | sourced: AEMO CDEII factor for landfill biogas methane, source "NGA 2018", in AEMO's MMS table GENUNITS Oct 2018 to at least July 2020 (`experiments/simulationData/co2eii_genunits_landfill_2016_2021.csv`); NGER Victorian landfill 0.052-0.057 | no | `VIC.yaml` keys `Landfill Gas`, `Landfill Methane / Landfill Gas` |
