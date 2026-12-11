# Validation scripts

Scripts that run the model over many seeds and compare its outputs with the historical record. Since v0.3.6 the
repository ships the scripts only: run outputs, tables, figures and result notes are not committed (`.gitignore`).
Each script writes into the folder named in its docstring or given on its command line. `REPRODUCE.md` at the
repository root lists, for each output the methods article reports, the commands that regenerate it and their order.

Run every script from the repository root after `./gradlew build` (or `compileJava copyRuntimeLibs`), with the
database the setup scripts load (`setup.ps1` / `setup.sh`). The usage of each script is in its docstring.

## Runners

| Script | What it does |
|---|---|
| `seed_ensemble.py OUT_DIR [N=100] [PARALLEL=10]` | Copies `build/classes/java/main` to `OUT_DIR/cls` and `simulationSettings/` to `OUT_DIR/settings` (unless already there), runs seeds 1..N and 42, writes the validation statistics over seeds. Seeds already run are skipped. A settings folder put in `OUT_DIR/settings` first is used instead (sensitivities) |
| `mapping_mode_2026-12-01/mapping_mode_run.py OUT_DIR [SEED=1]` | One mapping-mode run, 1920-01-01 to 2000-01-01, current build and settings |
| `price_events_settings.py SRC_SETTINGS EVENTS_DIR` | Settings of the four price-event runs (no carbon price; Hazelwood open; gas at its 2015 price; both) |
| `r8_lcoe.py make OUT_ROOT` | Settings of the thesis offer rule (LCOE), variants L1 and L2 |

## Statistics, figures and checks on an ensemble

`emissions_year_basis.py`, `tariff_wholesale_basis.py`, `seed_band_figures.py`, `seed_price_duration.py`,
`emissions_index.py`, `ensemble_text_numbers.py`, `r11_mc_error.py`, `price_events.py`, `price_events_mcse.py`,
`r8_results.py`, `r19_original_run.py`, `r19_compare.py`, `r19_inputs.py`, `ensemble_compare.py`,
`validation_statistics.py` (the pre-repair pinned run, tag `v0.1-article`).

## Mapping mode (public regime, 1920-1998)

`mapping_mode_2026-12-01/`: `r15_mapping.py --from-db` exports the database tables the checks recompute from;
`r15_final.py --run RUN_DIR` writes the decade table and the verification checks of one run; `r15_figures.py
--article RUN_DIR OUT_DIR` draws the article figure. The other scripts in that folder are records of repair R15.

## Records of repairs

Each answered one question about the version named in its docstring; rerun it from that version's tag:
`half_hour_output.py`, `mapping_mode_check.py`, `offer_rules.py`, `r10_offmarket.py`, `price_events_v035_check.py`,
`r8_lcoe.py check|analyse`, `r8_params.py`, `r23_tariffs_landfill.py`, `r23_ensemble_shift.py`, and in
`mapping_mode_2026-12-01/`: `r15_emissions.py`, `r15_thesis_compare.py`, `r15_fixes.py`, `r15_aes_consumption.py`,
`r15_fix_sizes.py`, `r15_sim_check.py`, `r15_table_check.py`, `r17_domestic_consumers.py`.

## Observed data the comparisons use

In `experiments/simulationData/`: AEMO VIC1 monthly volume-weighted price (`aemo_VIC1_monthly_vwp_199812_202006.csv`),
recorded tariffs (`2001to2019_historicTariffs.csv`), Open Electricity generation (`2005_2020_OpenNemDataV1.csv`),
state inventory emissions (`19902018_historic_emissions_Vic.csv`), NGA factors (`nga_factors_2021_table46_vic.csv`),
AEMO CDEII (`co2eii_*.csv`). `INPUTS.md` gives the source of each.
