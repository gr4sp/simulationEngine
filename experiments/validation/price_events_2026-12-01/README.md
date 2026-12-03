# R16 price events (v0.3.4 runs) in the v0.3.5 release

Request: `REPO_REQUESTS.md` R16 (Angela, 1 Dec 2026); merged into `release/v0.3.5` for R18 point 1 (2 Dec 2026).

## Contents
- `price_events.md` / `.csv`: each price event removed at a time (no carbon price, Hazelwood open to 2019, gas held at
  the 2015 price from 2016, the last two together), base case minus the run without the event, seed by seed; median and
  5-95 % over seeds 1-20 and 42. Written by `../price_events.py`.
- `price_events_mcse.md` / `.csv`: Monte Carlo standard error of each median (R11 method).
- `settings_changes.md`: every settings line the event runs change (`../price_events_settings.py`).
- `v035_check.md`: the check below (`../price_events_v035_check.py`).

The run folders (`<event>/run_s<seed>/`) are not committed.

## Why v0.3.4 runs hold for v0.3.5
The runs were made on v0.3.4 (`experiment/r16-price-events`, `b93049f`). v0.3.5 changed mapping mode only, which runs
up to December 1998 (R15: `Generation`, `Spm`, `LoadData`, `SaveData`; settings `historicGasFuels`,
`historicConsumptionTable`). Simulation mode, from January 1999, is unchanged: the base case's year summary, monthly
summary and monthly prices are identical in all 7,306,000 cells from January 1999 over 100 seeds
(`../mapping_mode_2026-12-01/r15/sim_check.md`). Every event changes only inputs read in simulation mode (carbon price
from 2012, Hazelwood's closure in 2017, gas prices from 2016).

Checked directly as well (`v035_check.md`): each event's settings rebuilt from the v0.3.5 `simulationSettings/` and run on
the v0.3.5 classes for seeds 1 and 42 match the v0.3.4 runs in all 584,480 cells from January 1999 (0 differ). A full
rerun (84 runs, about 4-5 min each, about 40 min at 10 in parallel) would give the same numbers, so it was not made.
