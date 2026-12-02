# R15: verification of the public regime in mapping mode, Victoria 1920-1998

REPO_REQUESTS R15 (Angela, 1 Dec 2026). Written 2 Dec 2026 on branch `docs/r15-mapping`.

**Terms.** *Verification*: the model's methods, applied to the recorded inputs, give quantities that make sense as
historical metrics (right units, plausible magnitudes, data mapped, aggregated and adjusted to present values as the
method says). *Validation*: what the model quantifies matches an independent record; GR4SP does it only for the private
regime (1999-2019). Nothing in this file is a validation: every check recomputes the method from the database tables and
settings files, independently of the Java code, and reports the largest difference from the model output. Values are
reported, not judged against outside sources.

## Runs

| Run | Classes | What differs | Folder |
|---|---|---|---|
| v0.3.4 | release v0.3.4 | as released | `v0.3.4/` |
| fixes | `repair/r15-mapping` bc910ed | tariffs dated before 14 Feb 1966 x 5/6 (pence to cents); each fuel's recorded generation counted once; recorded gas matched to units by `historicGasFuels: "gas"` | `r15_fixes/gas_any/` |
| fixes + AES | `repair/r15-mapping` dc9d8a0 | the same, with 1990-1998 monthly consumption from `consumption_aes_VIC.csv` (AES 2020 Table F, `scripts/data/consumption_aes_vic.py`) | `r15_fixes/gas_any_aes/` |
| **final** (release) | `repair/r15-mapping` 2afa817 | the same values; the 1990-1998 rows read from the table `consumption_aes_vic` (2dad357; outputs identical, `table_check.md`); mapping mode writes production by fuel in MWh and `System GHG Emissions` (R17 point 4) | `r15_fixes/release/` |

All runs: seed 1, 1920-01-01 to 2000-01-01; 1920-1998 are mapped (`startDateSpotMarket` 1999-01-01), 1999 is
simulation mode. Database gr4spdb = DB-2021-8-21. Unless said otherwise the numbers below are from the **final** run
(`r15_final.py` -> `final/checks.md`). The v0.3.4 checks that led to the fixes stay in `checks.md`, `emissions_check.md`,
`fixes.md` and `pre_post_aes.md`.

## Point 1: figure

`public_regime_fixed.pdf/.png` (`r15_figures.py`): three panels on a shared x axis, 1920-1998 (axis and title agree):
average tariff AVG with the MIN-MAX band of the year's tariffs (real 2019 c/kWh, log scale), total emissions
(Mt CO2-e), consumption (GWh). Marks: the two-part tariff from 1927 and the Great Depression (1930-1933). Before/after
figures: `pre_post_aes.png` (1920-1998, v0.3.4, fixes, final) and `pre_post_aes_1985_1998.png` (with the 1999 NEM
input, 44,659 GWh).

Suggested caption: "GR4SP mapping mode (public regime), Victoria, 1920-1998: average residential tariff (AVG of the
tariffs recorded each year, real 2019 c/kWh; band MIN-MAX), total emissions from recorded generation by fuel (Mt CO2-e)
and consumption (GWh; 1990-1998 rebuilt from AES 2020 Table F)."

**Article version (R18 point 3, 2 Dec 2026):** `public_regime_article.pdf/.png`, drawn by `r15_figures.py`
(`article_figure`) from the same run and data: no title, tariff legend "AVG of the year's tariffs", y labels "Tariff
(real 2019 c/kWh, log scale)", "Total emissions (Mt CO2-e)", "Consumption (GWh)", thousands separators on the
consumption and tariff axes; Depression band, 1927 line and MIN-MAX band kept. The emissions and consumption panels
hold one series each and have no legend. `public_regime_fixed` is kept for the record. **Total emissions include
network losses:** the panel plots consumption x k1 (`r15_mapping.load_run`: residential emissions / residential share;
point 3b below), where k1 carries the transmission and distribution loss factors. It is 1.064-1.092 times `System GHG
Emissions` (recorded generation x emission factors, before losses). A caption could read "total emissions of the
electricity consumed, including transmission and distribution losses (Mt CO2-e)".

## Point 2: decade table (final run)

| Decade | Years (count) | Consumption per household (kWh/yr) | Tariff AVG [MIN-MAX] (real 2019 c/kWh) | Total emissions (Mt CO2-e/yr) | Residential emissions (Mt CO2-e/yr) | Households (1 January, count) | Residential share (fraction, mean; range) |
|---|---|---|---|---|---|---|---|
| 1960s | 1960-1969 (10) | 3,128 | 30.6 [25.3-36.6] | 12.0 | 3.6 | 854,944 | 0.300; 0.300-0.300 |
| 1970s | 1970-1979 (10) | 5,117 | 22.3 [8.6-36.1] | 23.8 | 7.9 | 1,088,532 | 0.330; 0.300-0.352 |
| 1980s | 1980-1989 (10) | 6,103 | 30.2 [26.5-33.9] | 37.8 | 10.9 | 1,311,921 | 0.294; 0.238-0.344 |
| 1990s | 1990-1998 (9) | 6,045 | 30.5 [30.5-30.5] | 50.0 | 12.4 | 1,523,427 | 0.248; 0.241-0.255 |

- **How each value is formed.** Every decade value is the mean of the yearly values of the years shown (the 1990s stop
  at 1998). Consumption per household and emissions per year are sums of 12 months; the tariff is the year's value
  (the same in every month); households are the 1 January count (the yearly output keeps the first month).
  Total emissions = sum over months of (emissions per household x households / residential share); residential
  emissions = sum over months of (emissions per household x households). Computing the total instead as consumption x
  k1 gives the same to 1.7e-6 Mt CO2-e.
- **Residential share.** Configuration key `domesticConsumptionPercentage: 0.3` (`simulationSettings/VIC.yaml`,
  `consumers` block). It is in the repository's first commit (6dbb43d, 6 Sep 2022) and no source is recorded in the
  comment, the git history or `INPUTS.md`: an assumption. It applies to 1920-1972. From 1973 the share is the recorded
  residential use (`residentialConsumptionFile: residential_electricity_VIC.csv`, AES 2020 Table F3, FY1974 on) over the
  model's total consumption: 1972 0.300, 1973 0.347, 1980 0.344, 1990 0.253, 1998 0.248. So the ERSS "30 %" holds to
  1972 only.
- **Before the fixes** (v0.3.4, `checks.md`): tariff 1960s 34.6 [29.0-41.2]; total emissions 14.0, 25.9, 38.2, 52.8;
  residential 4.2, 8.6, 11.1, 12.3 Mt CO2-e/yr. Consumption per household and households are unchanged by the fixes;
  the AES rebuild moves 1990-1998 consumption per household by at most 1.5 kWh/yr (the monthly split follows the new
  total).

## Point 3: verification

### (a) Tariff mapping

Method (`LoadData.selectTariffs`, `Arena.getEndConsumerTariff`, setting `endConsumerTariff: AVG`): every
`tariffshistoric` row is a contract active [date, date + 1 year) at `average_dckwh` x `cpi_conversion`(row date), x 5/6
for rows dated before 14 Feb 1966 (fixes); the tariff of a month is the mean of the active contracts.

| Check | Result (final run) |
|---|---|
| AVG recomputed from `tariffshistoric` and `cpi_conversion` vs the model, every year 1920-1998 | largest difference 3.1e-5 c/kWh (relative 1.2e-7) |
| Pre-decimal vs decimal | `cpi_conversion` is a price ratio only: against the RBA calculators' printed examples, 1970/1990 5.890 vs 5.871 and 1955/1990 8.720 vs 8.707 (at GBP 1 = $2); it does not turn pence into cents. v0.3.4 therefore gave rows dated up to 1966 at 1.2 times their value; the fixed model applies 5/6 to them (1920-1966), 1 from 1967. No search found a 5/6 step in the three database dumps, the CPI table, the Java code or the thesis output (`fixes.md`) |
| Years with no tariff (carry the previous year) | none: every January and July 1920-1998 has 1-142 active rows. The code would return 0, not the previous value (`orElse(0)`) |
| Only the variable part from 1927 | `average_dckwh` (a database column) is the mean of the row's per-unit columns in all 1,368 rows of 1901-1926 and in 442 of the 486 rows of 1927-1998 (169 of these hold a fixed charge that is left out). **In 44 rows (SECV water and space heating and the GD/GR + Y&J tariffs, 1982-1990) the mean also takes the column `I_J_/"GD"/"GR"_Minimum_charge__($/per_quarter)_1982`, a $ per quarter charge.** AVG as mapped vs per-unit columns only (real 2019 c/kWh): 1982 34.27 vs 23.53, 1985 31.21 vs 24.68, 1990 27.28 vs 24.21 (all years in `final/checks.md`). Decision for Angela; the model is not changed |

### (b) Emissions

Method (thesis ch. 3 Eq. 3.3-3.5 and appendix "Test Cases"; `Spm.computeIndicators`,
`Generation.computeGenEmissionIntensity`), fixed rule: for each fuel f, SPM s keeps
sum over f's units in s of C_i EF_i / sum over all of f's active units of C_i, times G_f; e_s = that sum over fuels / T;
k1 = e9 f9 + e5 f5 + e6 f6 with f9 = 1/[(1-l9)(1-l7)(1-l5)(1-l6)(1-l1)], f5 = 1/[(1-l5)(1-l6)(1-l1)],
f6 = 1/[(1-l6)(1-l1)]; household emissions = household consumption x k1; total = total consumption x k1.

- k1 recomputed by hand in every month 1920-1998: largest difference 2.7e-7 t CO2-e/MWh (relative 2.0e-7).
- The SPM-level emissions add up to the state's generation emissions (sum over fuels of system EF x G) in every month:
  largest difference 1.9e-9 t CO2-e. Total emissions (consumption x k1) exceed them by the loss factors: ratio
  1.064-1.092 by year.
- Worked years (January terms, every term with its unit, in `final/checks.md` and `final/worked_years.csv`):

| Year | Consumption (GWh) | Brown coal G, Jan (GWh) | Coal capacity, system (MW) | Coal EF, system (t CO2-e/MWh) | e9, e5 Jan (t CO2-e/MWh) | k1 hand = model, Jan (t CO2-e/MWh) | Total emissions (Mt CO2-e) | Generation emissions (Mt CO2-e) |
|---|---|---|---|---|---|---|---|---|
| 1930 | 641.1 | 49.90 | 190.7 | 1.2300 | 0.4533, 0.6273 | 1.162222 | 0.745 | 0.693 |
| 1960 | 6,163.6 | 496.60 | 712.7 | 1.2300 | 0.6841, 0.4551 | 1.231039 | 7.588 | 7.022 |
| 1990 | 34,833.5 | 3,044.51 | 5,470.0 | 1.2669 | 1.2370, 0.0000 | 1.350526 | 46.954 | 43.007 |

- Losses: transmission (SPM 7) 0.0256 and distribution (SPM 5) 0.060 in every mapped year (the earliest AER RIN values,
  2006, held before); SPM 9, 6 and 1: 0.
- Implied intensity, total emissions / consumption, every mapped year: 1.101 (1931) to 1.418 (1978) t CO2-e/MWh
  (`final/emissions_by_year.csv`). Before the fixes (v0.3.4): 1.309 to 2.091, from coal counted in both SPM 9 and SPM 5
  and recorded gas (16,647 GWh in 1979-1998) matched to no unit.
- Emission factors of the units active in 1920-1998 (by fuel, value, source, units, MW): table in `final/checks.md`.
  Brown coal 1.086-1.425 t CO2-e/MWh (VIC.yaml type value 1.23 for 57 small or early units, 1,083 MW; station values for
  Anglesea, Loy Yang A and B, Yallourn W, Hazelwood, Morwell); gas units 0.023-0.762; hydro 0.0003.

### (c) Aggregation

| Check (final run, 1920-1998) | Largest difference | Unit (as in the output header) |
|---|---|---|
| yearly consumption per household minus the sum of 12 months | 9.1e-13 | KWh per household |
| yearly emissions per household minus the sum of 12 months | 1.8e-15 | tCO2-e per household |
| yearly `System Production Coal` / `Water` minus the sum of months | 0 / 0 | MWh (no unit in header) |
| yearly tariff minus the mean of months | 0 | c/KWh |
| yearly households minus the January count | 0 | households |
| consumption per household x households / share minus the consumption written, per month | 1.3e-4 | GWh |
| consumption written (Coal + Water + Gas) minus the inputs mapped, per month | 2.2e-4 (float rounding) | GWh |
| `System Production Coal`, `Water`, `Gas` minus recorded brown coal, hydro, gas x 1000, per month | 0.12, 0.004, 0.007 | MWh |
| `System GHG Emissions` minus the generation emissions by hand, per month | 0.65 (relative 2.1e-7) | tCO2-e |

So consumption per household = residential share x consumption / households.

**Output defects found here, fixed in 2afa817 (R17 point 4).** Up to dc9d8a0, mapping mode wrote `System Production
Coal` as total consumption minus hydro and `Water` as hydro, both in GWh, while simulation mode writes MWh under the
same headers; recorded gas sat inside "Coal"; and `System GHG Emissions` was 0. From 2afa817 mapping mode writes the
recorded brown coal, hydro and gas in MWh under `Coal`, `Water` and `Gas` (one unit throughout; headers unchanged, so
existing readers keep working), and `System GHG Emissions` = each fuel's recorded generation x the capacity-weighted
emission factor of all its active units, before network losses: the definition simulation mode uses (generation x
emission factor, summed over units). Yearly values (Mt CO2-e): 1920 0.17, 1930 0.69, 1960 7.02, 1990 43.01, 1998 51.45.
Total emissions in the figure and table stay consumption x k1 (with losses): 1.064-1.092 times the written value.
Regression baseline: only 1998 `System Production Coal`, `Water`, `Gas` and `System GHG Emissions` change.

### (d) Against the thesis series

10.5281/zenodo.6534191 (v1.0) and 8320754 (v2.0) hold no yearly series before 1998. Version 3.0, 22172036, holds the
business-as-usual run `VICSimDataYear_seed_1621753227017-BAU-1902-2051.csv` (May 2021), the closest published series to
the thesis figures (`r15_thesis_compare.py` -> `thesis_compare.md`). Against v0.3.4, 1920-1998: consumption, tariffs and
households are identical in every year; consumption per household differs in 1973-1998 (ratio 0.721-1.175) and
emissions per household in every year (0.746-1.353). Repository changes since 2021 that touch those two columns:
residential use from AES Table F3 from FY1974 (ba91d80, 14 Nov 2026), station emission factors from NGER (N25,
14 Nov 2026), network losses per SPM (v0.3.3, 24 Nov 2026). Their separate sizes were not measured. The 1997-1998
drop of the figure (46,272 to 40,036 GWh) is in the 2021 series too: it is the input table's 1990-1997 forecast meeting
an unrecorded 1998 value, not the market switch; the final run replaces 1990-1998 from AES (C103).

## Point 4: imports

`imports_gwh` and `exports_gwh` are 0 in every month of 1920-1998 (inputs as mapped by the final run), so no import
term enters k1; the share of emissions from imports is 0 in every year, and the import intensities (0.78 NSW,
0.84 SA t CO2-e/MWh) touch no value in the figure or the table. Total consumption equals the sum of the fuel columns in
every year of the final run's inputs (the database table has a gap of -18 to -20 GWh in 1993-1995 and -0.2 GWh in 1998,
replaced by the rebuild).

## Point 5: provenance of each series

Source = what the repository records (`INPUTS.md`, settings comments, scripts, the database's own comments). Not looked
up elsewhere. "Unknown" = not recorded in the repository.

| Series (figure / table column) | Database table, column or file | Source recorded |
|---|---|---|
| Consumption (GWh), 1920-1989 | `generation_consumption_historic.total_consumption_gwh` | "Merge of OpenNEM generation, VIC demand data and SECV records" (`INPUTS.md`). The thesis appendix A.4 adds: SECV annual reports 1918-1989 recorded by hand, split into months with the OpenNEM seasonality of 2006-2019. Which SECV report gives which year: unknown |
| Consumption (GWh), 1990-1998 | table `consumption_aes_vic` (setting `historicConsumptionTable`, 2dad357; in DB-2026-12-02, or `scripts/data/consumption_aes_vic.sql` on DB-2021-8-21); the same rows as `simulationSettings/consumption_aes_VIC.csv` (setting `historicConsumptionFile`; outputs identical, `table_check.md`) | DISER Australian Energy Statistics 2020, Table F (Victoria, total consumption by financial year), x 0.928 and the FY1980-FY1989 monthly shape of the table above (`scripts/data/consumption_aes_vic.py`, dc9d8a0). The replaced database rows: "lower bound of an Excel forecast" (thesis appendix A.4); 1998 unknown |
| Generation by fuel (brown coal, hydro, gas; GWh) | `generation_consumption_historic.browncoal_gwh`, `hydro_gwh`, `gas_steam_gwh`, `gas_ocgt_gwh`; 1990-1998 coal = total - hydro - gas | Same table as above; thesis appendix A.4: SECV generation per power plant ("Contribution from each power plant and fuel type"). Monthly fuel split before 1999: constructed (`INPUTS.md`, audit F3 covers 1999-2004; earlier years unknown) |
| Units, capacity, dates, fuel | `generationassets` (+ `generator_corrections.csv`) | AEMO Generation Information; corrections from OpenElectricity station records (`INPUTS.md`). For units closed before AEMO's records: unknown |
| Emission factors | `generator_parameters_VIC.csv` (`emissionFactorTonnesMWh`) and `VIC.yaml` `generators.<fuel>.emissionFactors` | Stations: CER NGER designated generation facility data 2013-14 to 2018-19 (scope 1 / production; Morwell: ACIL 2009 heat rate x Acil Allen 2016 factor). Type values (brown coal 1.23, gas pipeline 0.56, diesel 0.957, hydro 0.0003, others 0.023): a VIC.yaml comment cites a weighted average of CER NGER electricity sector data, without saying which types; per value unknown |
| Network losses | `network_losses_VIC.csv` (setting `networkLossesFile`) | AER economic benchmarking RIN: AusNet Services (ET) TQS03 and the five DNSPs' DQS03, earliest year (2006) held for 1920-2005 (`scripts/data/network_losses_vic.py`) |
| Tariff (real 2019 c/kWh), AVG and MIN-MAX | `tariffshistoric.average_dckwh` (and the tariff columns it averages) | "SECV applications, proceedings and annual reports (various)" (`INPUTS.md`). Which document gives which row: unknown |
| Price factor to 2019 | `cpi_conversion.conversion_variable` | Table comment: historical CPI, pre-decimal to 1965 and decimal from 1966, "corrected at 2019 prices"; RBA Aug 2019 forecasts for future years. Thesis: RBA pre-decimal and decimal calculators. The underlying CPI series: unknown |
| Pence to cents (x 5/6 before 14 Feb 1966) | `LoadData.PENCE_TO_CENTS` (bc910ed) | Definition of the currency change: 1 d = 1/240 GBP, GBP 1 = $2, so 1 d = 5/6 c |
| Households (count) | `domestic_consumers` (to 2006 in this run) | Table comment "latest version 16/03/2020"; original source unknown (`INPUTS.md`: "to document") |
| Residential share (fraction) | `VIC.yaml` `domesticConsumptionPercentage` 0.3 (1920-1972); `residential_electricity_VIC.csv` (1973-1998) | 0.3: unknown (assumption, see point 2). From FY1974: DISER Australian Energy Statistics 2020, Table F3 (`scripts/data/residential_electricity_vic.py`) |
| Consumption per household (kWh/yr) | derived: share x consumption / households | from the rows above |
| Emissions per household, residential and total emissions (t, Mt CO2-e) | derived: consumption x k1 (point 3b) | from the rows above |

## Point 6

Answered under R14 point 1 (`release/database_2021-08-21/UPLOAD.md` section 1; Angela chose option ii, e38eb59).

## Follow-ups (R17, 2 Dec 2026)

- **Simulation mode unchanged** (`r15_sim_check.py` -> `sim_check.md`): the base case (start 1998) with the release
  classes (2afa817), seeds 1-100, paired with `ensemble_2026-11-28`: 0 of 7,306,000 numeric cells differ from January
  1999 (year summary, monthly summary, monthly prices). In 1998 (mapping mode) the consumption (AES rebuild: 42,193
  instead of 40,036 GWh), the emissions that follow from it (per household 8.4332 instead of 8.3532 t CO2-e), the
  residential share and the new output columns change; the 1998 tariff is identical (26.6760 c/kWh every month).
- **Size of each fix** (`r15_fix_sizes.py` -> `fix_sizes.md`): one fix added at a time. Pence to cents changes only
  the tariff (1920s -43.2 to 1960s -4.0 c/kWh); coal counted once only emissions (1920s -0.27 to 1970s -2.14, 1990s 0
  Mt CO2-e/yr); gas matched only emissions (1970s +0.04, 1980s +0.74, 1990s +0.43); AES only the 1990s (consumption
  -2,348 GWh/yr, emissions -3.20 Mt CO2-e/yr). The steps add up exactly.
- **Emissions method after the fix** (`Generation.CDEFuelType`): each fuel's recorded generation is shared among all
  its active units in the system by nameplate capacity and valued at each unit's emission factor; each SPM keeps its
  own units' shares, so a fuel is counted once, and the sum over SPMs is the fuel's generation x the capacity-weighted
  mean factor of all its units. The v0.3.4 per-SPM weight (the SPM's capacity over the capacity of it and the SPMs
  below) is no longer used.
- **Sources** (`INPUTS.md`, 24512c9; `domestic_consumers_check.md`): thesis sources recorded for `cpi_conversion`,
  `domestic_consumers`, `tariffshistoric` and the pre-1999 rows of `generation_consumption_historic`.
  `domestic_consumers` changes its yearly addition every year to 1961 and is a straight line between census years
  from 1961 (1961-1991, 1991-2006, 2006-2011-2016); 0.374-0.379 of the medium population forecast in 2019-2021.

## Decisions

1. **Minimum charge in `average_dckwh`, 1982-1990** (point 3a): **kept as mapped** (Angela, 2 Dec 2026). The mapped
   AVG of 1982-1990 includes a $/quarter minimum charge in 44 rows; with the per-unit columns only it would be
   3.1-10.7 c/kWh lower. Recorded in `INPUTS.md` (`tariffshistoric`).
2. **Release** of `repair/r15-mapping` with this folder (R17 point 5): prepared, pushed only on Angela's go.

## Files

Scripts (this folder): `r15_mapping.py` (v0.3.4 figure, table, checks; `--from-db` exports `r15/inputs/`),
`r15_emissions.py` (v0.3.4 emissions by hand), `r15_thesis_compare.py` (3d), `r15_fixes.py` (fixes, two gas cases),
`r15_aes_consumption.py` (AES against the input), `r15_figures.py` (final figure, before/after), `r15_final.py`
(points 2-4 on the final run). Outputs: `r15/` (v0.3.4 and comparisons), `r15/final/` (final run).
