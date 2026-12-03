# R15: simulation mode with the fixes, paired with ensemble_2026-11-28 (written by `r15_sim_check.py`)

Base case, start 1998-01-01, seeds 1-100: classes repair/r15-mapping 2afa817 and its settings (the ensemble's plus `historicGasFuels: "gas"` and `historicConsumptionTable: consumption_aes_vic`) against `ensemble_2026-11-28/run_s<seed>` (28 Nov classes). Every numeric cell of the year summary, the monthly summary and the monthly prices compared; 1998 is mapping mode, 1999 on simulation mode.

## From January 1999

- Cells compared: 7,306,000 over 994 columns x 3 files x 100 seeds. Cells that differ: 0; largest absolute difference 0.

## 1998 (mapping mode)

Columns that differ in 1998 (all seeds):

| File | Column | Cells differing (count) | Seeds (count) | Largest difference (column's unit) |
|---|---|---|---|---|
| MonthlySummary | Consumption (KWh) per household | 1200 | 100 | 42.2983 |
| MonthlySummary | GHG Emissions (tCO2-e) per household | 1200 | 100 | 0.0644567 |
| MonthlySummary | Percentage Renewable Production | 1200 | 100 | 0.00230516 |
| MonthlySummary | System GHG Emissions (tCO2-e) | 1200 | 100 | 4.63019e+06 |
| MonthlySummary | System Production Coal | 1200 | 100 | 3.67168e+06 |
| MonthlySummary | System Production Gas | 1200 | 100 | 54300 |
| MonthlySummary | System Production Water | 1200 | 100 | 66803.1 |
| YearSummary | Consumption (KWh) per household | 100 | 100 | 0.213164 |
| YearSummary | GHG Emissions (tCO2-e) per household | 100 | 100 | 0.0800288 |
| YearSummary | Percentage Renewable Production | 100 | 100 | 0.00097297 |
| YearSummary | Residential Share of Consumption | 100 | 100 | 0.0133507 |
| YearSummary | System GHG Emissions (tCO2-e) | 100 | 100 | 5.14496e+07 |
| YearSummary | System Production Coal | 100 | 100 | 4.07719e+07 |
| YearSummary | System Production Gas | 100 | 100 | 619400 |
| YearSummary | System Production Water | 100 | 100 | 761418 |

1998 by month, seed 1:

| Month | Tariff ensemble (real 2019 c/kWh) | Tariff R15 (real 2019 c/kWh) | Residential consumption ensemble (MWh) | Residential consumption R15 (MWh) | Total production ensemble (GWh) | Total production R15 (GWh) | Emissions per household ensemble (t CO2-e) | Emissions per household R15 (t CO2-e) |
|---|---|---|---|---|---|---|---|---|
| 1998-01 | 26.6760 | 26.6760 | 870,112 | 939,394 | 3,330.9 | 3,789.9 | 0.7006 | 0.7650 |
| 1998-02 | 26.6760 | 26.6760 | 893,803 | 851,041 | 3,421.6 | 3,433.4 | 0.7186 | 0.6898 |
| 1998-03 | 26.6760 | 26.6760 | 876,249 | 917,066 | 3,354.4 | 3,699.8 | 0.7034 | 0.7441 |
| 1998-04 | 26.6760 | 26.6760 | 837,110 | 844,864 | 3,204.6 | 3,408.5 | 0.6710 | 0.6839 |
| 1998-05 | 26.6760 | 26.6760 | 870,651 | 865,097 | 3,333.0 | 3,490.1 | 0.6969 | 0.6989 |
| 1998-06 | 26.6760 | 26.6760 | 874,381 | 867,181 | 3,347.3 | 3,498.5 | 0.6988 | 0.6995 |
| 1998-07 | 26.6760 | 26.6760 | 916,278 | 875,496 | 3,507.7 | 3,532.1 | 0.7312 | 0.7045 |
| 1998-08 | 26.6760 | 26.6760 | 917,621 | 880,045 | 3,512.8 | 3,550.4 | 0.7313 | 0.7072 |
| 1998-09 | 26.6760 | 26.6760 | 860,594 | 827,405 | 3,294.5 | 3,338.1 | 0.6848 | 0.6640 |
| 1998-10 | 26.6760 | 26.6760 | 858,914 | 857,058 | 3,288.1 | 3,457.7 | 0.6825 | 0.6875 |
| 1998-11 | 26.6760 | 26.6760 | 822,928 | 835,584 | 3,150.3 | 3,371.1 | 0.6530 | 0.6696 |
| 1998-12 | 26.6760 | 26.6760 | 859,711 | 898,119 | 3,291.1 | 3,623.3 | 0.6811 | 0.7192 |

Year 1998: total production 40,036.4 GWh (ensemble, database) vs 42,192.8 GWh (R15, AES rebuild); emissions per household 8.3532 vs 8.4332 t CO2-e; System GHG Emissions 0 vs 51,449,644 t CO2-e; tariff 26.6760 vs 26.6760 c/kWh.

