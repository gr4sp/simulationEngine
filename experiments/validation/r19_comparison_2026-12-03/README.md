# R19: like-for-like comparison of the original model and v0.3.5 (3 Dec 2026)

Request: `REPO_REQUESTS.md` R19 (Angela, 2 Dec 2026). Report only: no model change. Branch `docs/r19-comparison`
off `release/v0.3.5`. Whether these outputs go into the release is Angela's call.

## Files
- `original_run.md` (`../r19_original_run.py`): point 1. The pinned run behind the ERSS table
  (`experiments/simulationData/VICSimData{Year,Monthly}Summary_bau19982051.csv`) reproduces every ERSS statistic with
  `validation_statistics.py` of tag `v0.1-article`. Its commit, settings and seed are not recorded. A rerun of the tag
  (`v01_rerun_s1/`, seed 1) matches it over 1998-2019 within 0.08 $/MWh (annual price) and differs after 2019.
  Angela chose (3 Dec) to treat the pinned outputs as the original (option a).
- `r19_compare.md`, `r19_stats.csv` (`../r19_compare.py`): points 2-4 and the table of point 5. The original, the v0.3.5
  base case (`ensemble_2026-11-28`), L1 and L2 (`r8_lcoe_2026-12-02`), each on the ERSS basis (the tag's validation code:
  periods, comparators, calendar years) and on today's basis (the MethodsX table), with MAE, RMSE, MBE, NRMSE, NSE;
  ensembles as median (5-95 %) [Monte Carlo SE] over seeds 1-100 and the best seed; then the three causes (offer rule,
  inputs, selection of one run).
- `r19_inputs.md`, `r19_inputs_yaml.csv` (`../r19_inputs.py`): point 5's list of inputs that differ (settings files,
  YAML keys, database tables), the original described by tag `v0.1-article`.

## Rerun
```
python experiments/validation/r19_original_run.py
python experiments/validation/r19_compare.py <ensemble_2026-11-28 runs> <r8 L1 runs> <r8 L2 runs>
python experiments/validation/r19_inputs.py
```
The ensemble run folders (`run_s<seed>/`) are not committed; `seed_ensemble.py` rebuilds them.
