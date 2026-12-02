# R16 price-event runs on v0.3.5 against v0.3.4 (written by `price_events_v035_check.py`)

Each event's settings rebuilt from the v0.3.5 `simulationSettings/` by `price_events_settings.py`, run on the v0.3.5 classes, seeds 1, 42, and compared with the v0.3.4 run of the same event and seed in this folder's runs. Every cell of the year summary, the monthly summary and the monthly prices from January 1999 (simulation mode); 1998 is mapping mode, which v0.3.5 changed on purpose (R15).

| Event | Seed | File | Cells compared from 1999 (count) | Cells differing (count) | Largest absolute difference (column's unit) |
|---|---|---|---|---|---|
| nocarbon | 1 | YearSummary | 51,220 | 0 | 0 |
| nocarbon | 1 | MonthlySummary | 16,224 | 0 | 0 |
| nocarbon | 1 | MonthlyPrices | 5,616 | 0 | 0 |
| nocarbon | 42 | YearSummary | 51,220 | 0 | 0 |
| nocarbon | 42 | MonthlySummary | 16,224 | 0 | 0 |
| nocarbon | 42 | MonthlyPrices | 5,616 | 0 | 0 |
| hazelwood | 1 | YearSummary | 51,220 | 0 | 0 |
| hazelwood | 1 | MonthlySummary | 16,224 | 0 | 0 |
| hazelwood | 1 | MonthlyPrices | 5,616 | 0 | 0 |
| hazelwood | 42 | YearSummary | 51,220 | 0 | 0 |
| hazelwood | 42 | MonthlySummary | 16,224 | 0 | 0 |
| hazelwood | 42 | MonthlyPrices | 5,616 | 0 | 0 |
| gas2015 | 1 | YearSummary | 51,220 | 0 | 0 |
| gas2015 | 1 | MonthlySummary | 16,224 | 0 | 0 |
| gas2015 | 1 | MonthlyPrices | 5,616 | 0 | 0 |
| gas2015 | 42 | YearSummary | 51,220 | 0 | 0 |
| gas2015 | 42 | MonthlySummary | 16,224 | 0 | 0 |
| gas2015 | 42 | MonthlyPrices | 5,616 | 0 | 0 |
| hazelwood_gas2015 | 1 | YearSummary | 51,220 | 0 | 0 |
| hazelwood_gas2015 | 1 | MonthlySummary | 16,224 | 0 | 0 |
| hazelwood_gas2015 | 1 | MonthlyPrices | 5,616 | 0 | 0 |
| hazelwood_gas2015 | 42 | YearSummary | 51,220 | 0 | 0 |
| hazelwood_gas2015 | 42 | MonthlySummary | 16,224 | 0 | 0 |
| hazelwood_gas2015 | 42 | MonthlyPrices | 5,616 | 0 | 0 |

Total: 584,480 cells, 0 differing.
