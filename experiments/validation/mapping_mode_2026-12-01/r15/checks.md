# R15 checks: mapping mode on v0.3.4, 1920-1998 (written by `r15_mapping.py`)

Run: `v0.3.4/csv/VIC`, seed 1 (R13 point 6). Inputs: `r15/inputs/` exported from gr4spdb (DB-2021-8-21).

## Point 2: decade table

Each decade value is the mean of the yearly values of the years shown (the 1990s stop at 1998, the last mapped year). Yearly values: consumption per household and emissions are sums of the 12 months; the tariff is the year's value (the same in every month); households are the January count (the yearly output keeps the first month). Total emissions = sum over months of (emissions per household x households / residential share); residential emissions = sum over months of (emissions per household x households).

| Decade | Years (count) | Consumption per household (kWh/yr) | Tariff AVG [MIN-MAX] (real 2019 c/kWh) | Total emissions (Mt CO2-e/yr) | Residential emissions (Mt CO2-e/yr) | Households (1 January, count) | Residential share (fraction, mean; range) |
|---|---|---|---|---|---|---|---|
| 1960s | 1960-1969 (10) | 3,128 | 34.6 [29.0-41.2] | 14.0 | 4.2 | 854,944 | 0.300; 0.300-0.300 |
| 1970s | 1970-1979 (10) | 5,117 | 22.3 [8.6-36.1] | 25.9 | 8.6 | 1,088,532 | 0.330; 0.300-0.352 |
| 1980s | 1980-1989 (10) | 6,103 | 30.2 [26.5-33.9] | 38.2 | 11.1 | 1,311,921 | 0.294; 0.238-0.344 |
| 1990s | 1990-1998 (9) | 6,044 | 30.5 [30.5-30.5] | 52.8 | 12.3 | 1,523,427 | 0.235; 0.216-0.265 |

## Point 3(a): tariff mapping

- Recomputed AVG (mean of `average_dckwh` x `cpi_conversion` of the row's date over the rows active on 1 January, [date, date + 1 year)) against the model's yearly tariff: largest difference 1.56e-05 c/kWh (relative 1.0e-07, float rounding), year 1922.
- Months with no active row (January and July checked, 1920-1998): none. So no year carries a value forward; the code would return 0, not the previous value (`Arena.getEndConsumerTariff`, `orElse(0)`).
- Active rows per year: 1 to 142; all `tariffshistoric` rows of 1901-1998 are dated 1 January.

- **CPI factor at the decimal changeover.** `cpi_conversion` 1965: 13.79, 1966: 13.35, 1967: 12.9 (ratios 1.033, 1.035). Year-to-year ratios outside 0.97-1.12: 1904 0.939, 1915 1.148, 1919 1.137, 1920 1.132, 1921 0.874, 1922 0.967, 1930 0.956, 1931 0.896, 1932 0.949, 1933 0.959, 1951 1.194, 1952 1.172, 1974 1.154, 1975 1.151, 1976 1.133, 1977 1.123. None is at 1966.
- **Test against the cited source (RBA calculators, worked examples printed on their pages).** Decimal: "$10 in 1970 cost $58.71 in 1990" (ratio 5.871); `cpi_conversion` 1970/1990 = 5.890. Pre-decimal: "£10 in 1955 cost $174.14 in 1990" (with £1 = $2 at the changeover, a price ratio of 8.707); `cpi_conversion` 1955/1990 = 8.720. So the factor before 1966 is the price ratio alone: it does not turn pence into cents (1 d = 5/6 c). Tariff rows dated up to 1 January 1966 (columns "d/unit") therefore come out 240/200 = 1.2 times their value in real 2019 c/kWh.
- AVG with those rows turned into cents first (value for a decision, not the model): 1920 212.3 (model 254.8), 1927 108.7 (model 130.4), 1930 150.4 (model 180.5), 1950 64.5 (model 77.4), 1960 30.1 (model 36.1), 1965 27.6 (model 33.1), 1966 26.7 (model 32.0) c/kWh.

## Point 3(c): aggregation

Largest absolute difference over 1920-1998:

| Check | Largest difference | Unit (as in the output header) |
|---|---|---|
| `cons_ph_year_minus_sum_months` | 9.09e-13 | KWh per household |
| `ghg_ph_year_minus_sum_months` | 1.78e-15 | tCO2-e per household |
| `coal_year_minus_sum_months` | 1.46e-11 | GWh (no unit in header) |
| `water_year_minus_sum_months` | 2.27e-13 | GWh (no unit in header) |
| `tariff_year_minus_mean_months` | 0 | c/KWh |
| `households_year_minus_january` | 0 | households |
| `households_year_minus_mean_months` | 1.83e+04 | households |
| `total_gwh_from_households_minus_written` | 0.000144 | GWh, per month |
| `system_ghg_written` | 0 | tCO2-e (value written) |

## Point 4: imports

- `imports_gwh` and `exports_gwh`, 1920-1998: sum 0.0 and 0.0 GWh; months with a value other than 0: 0 and 0.
- Gap between `total_consumption_gwh` and the sum of the fuel columns (+ imports - exports), by year, where not 0 (GWh): 1993 -18.2, 1994 -19.1, 1995 -19.9, 1998 -0.2.
