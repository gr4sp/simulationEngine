# GR4SP

**Generic Recursive Simulation of Socio-technical Systems for Service Provision**

GR4SP is an agent-based simulation model of the Victorian electricity system in Australia. The core engine is written in Java (using the [MASON](https://cs.gmu.edu/~eclab/projects/mason/) framework) and models how generators, consumers, networks, and policy interact over time. A Python layer built on [EMA Workbench](https://emaworkbench.readthedocs.io/) enables sensitivity analysis and large-scale scenario experiments. Jupyter notebooks in `experiments/notebookGr4sp/` support result analysis and visualisation. While the data is Victorian electricity-specific, GR4SP's structure can guide similar simulations in other contexts.

---

## Prerequisites

| Tool | Version | Purpose |
|---|---|---|
| [Java JDK 17+](https://adoptium.net) | 17 or later (tested on 17 and 25) | Run the simulation |
| [PostgreSQL](https://www.postgresql.org/download/) | 14 or later | Electricity system database |
| [VS Code](https://code.visualstudio.com/) + [Extension Pack for Java](https://marketplace.visualstudio.com/items?itemName=vscjava.vscode-java-pack) | Any recent | Edit and build |
| [Miniforge](https://github.com/conda-forge/miniforge) | Python 3.10+ | Experiments, notebooks, and the data-update scripts only |

---

## Quick Start

### Step 1 — Clone

```bash
git clone https://github.com/gr4sp/simulationEngine.git
cd simulationEngine
```

The full history is about 1.3 GB and takes around ten minutes to clone. To reproduce a release you only need that
release: `git clone --depth 1 --branch v0.3.5 https://github.com/gr4sp/simulationEngine.git`.

> **Windows: enable long paths first.** A few data files in `experiments/assesmentData/` have descriptive names up to 139 characters. Combined with a deep clone location, these can exceed the legacy 260-character Windows path limit and the clone fails with `error: unable to create file ...: Filename too long`. Enable long-path support once (Administrator PowerShell):
>
> ```powershell
> git config --system core.longpaths true
> ```
>
> Without Administrator rights, use `git config --global core.longpaths true`, or simply clone into a short path such as `C:\gr4sp`.

### Step 2 — Run the setup script

The setup script checks Java, builds the project, creates output directories, and loads the database.

**Windows** (VS Code terminal):
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup.ps1
```

**Linux / macOS**:
```bash
chmod +x setup.sh && ./setup.sh
```

Both scripts will prompt for your PostgreSQL password and handle everything automatically.

> **One-time PostgreSQL configuration**
>
> GR4SP connects to the database without a password (JDBC). You need to configure PostgreSQL to trust local connections. Run the following **as Administrator** (Windows) or with `sudo` (Linux/Mac), then restart PostgreSQL.
>
> **Windows** (run each line separately in an Administrator PowerShell):
> ```powershell
> (Get-Content "C:\Program Files\PostgreSQL\18\data\pg_hba.conf") -replace '(host\s+all\s+all\s+127\.0\.0\.1/32\s+)scram-sha-256','${1}trust' -replace '(host\s+all\s+all\s+::1/128\s+)scram-sha-256','${1}trust' | Set-Content "C:\Program Files\PostgreSQL\18\data\pg_hba.conf"
> ```
> ```powershell
> Restart-Service postgresql-x64-18
> ```
>
> **Linux / macOS** — edit `/etc/postgresql/XX/main/pg_hba.conf` (where XX is your PostgreSQL version) and set the `host` lines for `127.0.0.1/32` and `::1/128` to `trust`, then run:
> ```bash
> sudo service postgresql restart
> ```

> **PostgreSQL must listen on port 5432**
>
> GR4SP and the setup scripts connect to `localhost:5432`. If another PostgreSQL server held that port when you installed, the Windows installer offers 5433 instead, and GR4SP then reaches the wrong server or none. Check which program owns the port (PowerShell):
> ```powershell
> Get-NetTCPConnection -LocalPort 5432 -State Listen | ForEach-Object { (Get-Process -Id $_.OwningProcess).Path }
> ```
> It should be `postgres.exe` under `C:\Program Files\PostgreSQL\18\`. If it is not, stop whatever holds 5432, set `port = 5432` in `C:\Program Files\PostgreSQL\18\data\postgresql.conf`, and run `Restart-Service postgresql-x64-18` in an Administrator PowerShell. Then run the setup script.

### Step 3 — Run the simulation

**Windows:**
```
.\runGr4sp.bat
```

**Linux / macOS:**
```bash
./runGr4sp.sh
```

The simulation runs the default scenario (`simulationSettings/VIC.yaml`). Results appear in `csv/` and `plots/` when complete.

### Step 4 — Verify your installation

One command checks the whole install at once — Java, the build, the database connection, and the model's own numerics:

```powershell
.\gradlew.bat test    # Windows
./gradlew test        # Linux / macOS
```

A correct fresh installation runs **46 tests across 10 classes, with none skipped**.

**The count is the point.** The two database-backed classes (`LoadDataIT` and `SimulationRegressionIT`) skip themselves when PostgreSQL is unreachable, so a green run reporting *fewer* tests means the database is not connected — not that there was less to check. If you see skips, revisit the PostgreSQL trust configuration and port in Step 2.

`SimulationRegressionIT` is the strongest check of the three: it runs a seeded simulation end to end and compares the year-summary output cell-by-cell against a reference committed to the repository. If it passes, your installation reproduces known-good numbers rather than merely running without crashing.

> **If you have refreshed the database, this one test will skip.** Its reference output corresponds to the shipped snapshot `backupDB/DB-2021-8-21.sql`. Once you run the scripts in `scripts/data/` your `gr4spdb` holds later data — rooftop solar to 2025 rather than 2019, demand to 2026 rather than mid-2021 — which legitimately produces a different run, so the test skips and tells you why rather than reporting a spurious failure. To run it anyway, restore the snapshot alongside your working database:
>
> ```bash
> createdb gr4spdb_ref && pg_restore -d gr4spdb_ref backupDB/DB-2021-8-21.sql
> psql -d gr4spdb_ref -f scripts/data/consumption_aes_vic.sql
> psql -d gr4spdb_ref -f scripts/data/tariffshistoric_secv_1991_1998.sql
> ./gradlew test -Dgr4sp.db.url="jdbc:postgresql://localhost:5432/gr4spdb_ref?user=postgres"
> ```

The full HTML report is written to `build/reports/tests/test/index.html`.

---

## Build from Source (VS Code)

The project uses Gradle. No manual `javac` commands needed.

- **VS Code**: open the Gradle panel (elephant icon in the left sidebar) → `gr4sp` → `Tasks` → `build` → double-click `build`
- **Terminal**:
  ```powershell
  .\gradlew.bat build   # Windows
  ./gradlew build       # Linux / macOS
  ```

Compiled classes go to `build/classes/java/main/`.

---

## Changing Simulation Settings

Scenario settings are defined in `simulationSettings/*.yaml`. The default scenario loaded at startup is `VIC.yaml`.

Key parameters:

| Parameter | Values | Description |
|---|---|---|
| `reportGeneration` | `"full"` / `"light"` | `full` saves all CSV data and plots (~10 MB); `light` saves summary files only (~75 KB) |
| `logLevel` | `"OFF"` / `"WARNING"` / `"ON"` | Simulation logging verbosity |
| `simulationDates.startDate` | `YYYY-MM-DD` | Simulation start date |
| `simulationDates.endDate` | `YYYY-MM-DD` | Simulation end date |
| `halfHourOutput` | `false` (default) / `true` | Also write `csv/VIC/VICSimDataHalfHour_seed_<N>.csv`: per 30-minute period and market (`Primary`, a secondary market if any, `off` for off-market output) the system demand, market demand, unserved energy, imports and net exports (MW), price ($/MWh), price-setting fuel (or the import link, or `unserved`), output by fuel (MW), emissions (tCO2-e) and emissions intensity (tCO2-e/MWh). Output only: every other output is unchanged. About 346 MB for 1999-2050 |
| `halfHourOutputFrom`, `halfHourOutputTo` | years (default: the whole run) | Calendar years written by `halfHourOutput` (inclusive), to keep the file small |

> **Note:** `folderOutput` is auto-detected from the working directory — do not edit it.

---

## Running Experiments (Python / EMA Workbench)

Create a conda environment with [Miniforge](https://github.com/conda-forge/miniforge) and install the experiment dependencies:

```powershell
conda create -n gr4sp python=3.12
conda activate gr4sp
pip install JPype1 pandas ipyparallel SALib numpy scipy matplotlib PyYAML openpyxl
```

Each new terminal session, re-activate the environment with `conda activate gr4sp`.

EMA Workbench itself does not need installing — it is vendored in `experiments/EMAworkbench/` and imported from there.

The energy-vulnerability assessment also needs **seaborn** and **plotly**: the notebook
`experiments/notebookGr4sp/gr4sp_energy_vulnerability_IMAP.ipynb` imports seaborn, and the vendored
`ema_workbench.analysis` it imports loads both (`plotting_util.py`, `prim.py`). `experiments/energyVulnerability/ev_headline.py`
runs the notebook's cells, so it needs them too. `ev_figure.py` and `ev_heatmap_figure.py` need only numpy, pandas and
matplotlib. Install the notebook requirements (they include seaborn, plotly and scikit-learn):

```powershell
pip install -r experiments/notebookGr4sp/requirements.txt
```

Scenarios are defined in `experiments/scenarios.yaml`, which holds the uncertainties, constants, and run settings for each one. Run a scenario by name from the `experiments/` folder:

```bash
cd experiments
python run_experiment.py BAU        # BAU, JT, LCT, or ST
python run_experiment.py JT --dry-run    # print the run plan without executing
python run_experiment.py LCT --processes 4
```

Results are written to `experiments/simulationData/gr4sp_<SCENARIO><date>.tar.gz`. Note that the sampled scenarios (JT, LCT, ST) run thousands of simulations and take hours; `BAU` is a single deterministic run and is the quickest way to check your setup works.

`settingsExperiments.json` is pre-configured — the JVM path and classpath are detected automatically. No manual editing required, but the project must have been built first (`.\gradlew.bat build`) so that `build/runtime-libs/` exists.

---

## Updating Victorian Electricity Data

Scripts in `scripts/data/` refresh `gr4spdb` with current AEMO demand/price, Open Electricity generation, ERA5 solar/temperature, and CER rooftop solar data. They use the same `gr4spdb` database as the simulation, so re-run them periodically to keep scenarios current.

Install their dependencies (in the same `gr4sp` conda environment used for experiments, or a separate one):

```powershell
conda activate gr4sp
pip install -r scripts/data/requirements.txt
```

Copy `scripts/data/.env.example` to `scripts/data/.env` and fill in the required credentials (an Open Electricity API key from [platform.openelectricity.org.au](https://platform.openelectricity.org.au), and a Copernicus Climate Data Store key from [cds.climate.copernicus.eu](https://cds.climate.copernicus.eu) — accept the ERA5 dataset's license on its download page before first use). `.env` is gitignored; never commit it.

Then run each script from the project root as needed:

```powershell
python scripts/data/fetch_aemo_demand.py          # VIC1 demand & price (AEMO NEMWeb, no API key needed)
python scripts/data/fetch_openelectricity.py       # Generation & revenue by fuel type
python scripts/data/fetch_era5.py                  # Solar irradiance & temperature (CDS; can take hours — queues per month)
python scripts/data/fetch_cer_solar.py              # Rooftop solar installations by postcode
```

Each script is idempotent — safe to re-run, and re-running `fetch_openelectricity.py` after `fetch_era5.py` backfills the `temperaturec` column from ERA5's output. See the docstring at the top of each script for what it fetches and any known data-source limitations.

---

## Reproducing the Article's Results

The methods article reports the model as it stood at its 2019 base year. Reproducing
those numbers depends on **three pinned inputs, not one** — change any of them and the
results move:

| Pinned input | What reproduces the article |
|---|---|
| **Code** | the tagged release for the article (see [Citing GR4SP](#citing-gr4sp)) |
| **Settings** | `simulationSettings/VIC.yaml`, unmodified |
| **Database** | `backupDB/DB-2021-8-21.sql` plus the table `consumption_aes_vic` (`scripts/data/consumption_aes_vic.sql`, from v0.3.5) and the SECV tariffs 1991-1998 (`scripts/data/tariffshistoric_secv_1991_1998.sql`, after v0.3.5), all loaded by `setup.ps1` / `setup.sh`; the same content as the dump DB-2026-12-09 (branch `release/database-2026-12-09`) |

> ⚠️ **Do not refresh the database before reproducing.** The scripts under `scripts/data/`
> ([Updating Victorian Electricity Data](#updating-victorian-electricity-data)) overwrite
> `gr4spdb` with current AEMO, Open Electricity, ERA5 and CER data. A refreshed database
> matches the shipped 2021 dump up to 2019 and then diverges from it by up to 23%. That
> is the intended behaviour for current work, but it will not reproduce the article. Run
> the reproduction first, or restore the dump before doing so.

The model pins its timezone to `Australia/Melbourne` (`Gr4spSim.TIMEZONE`), so results do not depend on your machine's regional settings. You do not need to change your system clock or locale to reproduce the article from anywhere in the world.

### What regenerates what: the methods article's validation (release `v0.3.5`)

The methods article (in preparation) reports the base case over 100 random seeds (seeds 1-100): the median and the 5-95 % range of
each validation statistic. The results of `v0.3.4` (R10 fixes 1 and 2: `windOutsideRecord`, `minCapMarketGen` 0 for
scheduled and semi-scheduled units; see `ASSUMPTIONS.md` A39-A40) are committed in
`experiments/validation/ensemble_2026-11-28/`; those of `v0.3.3` in `ensemble_2026-11-20/` and `ensemble_2026-11-24/`
(identical statistics). `v0.3.5` leaves every output from January 1999 unchanged (100 seeds paired with
`ensemble_2026-11-28`: `experiments/validation/mapping_mode_2026-12-01/r15/sim_check.md`), so these results stand; its
mapping-mode verification (public regime, 1920-1998) is regenerated by the scripts listed in
`experiments/validation/mapping_mode_2026-12-01/r15/verification.md`. Two sensitivities of the Supplement are committed beside them: the price events removed one at a time (`price_events_2026-12-01/`, `v0.3.4` runs that hold for `v0.3.5`: see its README) and the thesis offer rule (LCOE) as settings-only variants L1 and L2 of the `v0.3.5` base case, 100 seeds paired with `ensemble_2026-11-28` (`r8_lcoe_2026-12-02/`: settings, seed-1 check, `r8_results.md`). Beside them, the comparison of the original model (the run behind the ERSS validation table, pinned in `experiments/simulationData/VICSimData*Summary_bau19982051.csv`) with `v0.3.5`, L1 and L2 on the ERSS basis and on today's (`r19_comparison_2026-12-02/`: `README.md`, `r19_compare.md`, `r19_inputs.md`). The steps below regenerate them. Build first (`./gradlew build`), keep the shipped database, and run from the project root. Step 1 runs
the model 100 times and takes several hours; the later steps read its output directory.

| Article artefact | Command |
|---|---|
| One run of the base case, seed N (`runGr4sp.bat` / `.sh` pass no seed, so MASON seeds from the clock) | `java -Xmx3g -cp "build/classes/java/main;build/resources/main;build/runtime-libs/*" core.Gr4spSim -seed N` from the project root (`:` for `;` on Linux / macOS); about 1.5 min on a 24-core laptop, outputs in `csv/VIC/` |
| 100-seed runs and the validation table (NSE, Bias, RMSE; MAE and NRMSE in the supplement) | `python experiments/validation/seed_ensemble.py OUT_DIR 100 10` (100 seeds, 10 in parallel; writes `seed_summary.md`; give OUT_DIR as an absolute path) |
| Emissions on the inventory's July-June year | `python experiments/validation/emissions_year_basis.py OUT_DIR` |
| Tariff's wholesale term against the primary price (`tariff_wholesale_basis.md`) | `python experiments/validation/tariff_wholesale_basis.py OUT_DIR` |
| Thesis offer rule (LCOE), variants L1 and L2 (R8) | `python experiments/validation/r8_lcoe.py make|check|analyse ...` (settings and seed-1 check), then `seed_ensemble.py` and `seed_price_duration.py` on `r8_lcoe_2026-12-02/L1` and `L2`, `tariff_wholesale_basis.py` on each, and `python experiments/validation/r8_results.py` (`r8_results.md`); one-seed parameter check `r8_params.py` |
| Original model against `v0.3.5`, L1 and L2 on both bases (R19) | `python experiments/validation/r19_original_run.py`, then `python experiments/validation/r19_compare.py OUT_DIR L1_DIR L2_DIR` (the base-case, L1 and L2 run folders) and `python experiments/validation/r19_inputs.py`; needs git and tag `v0.1-article` |
| Validation figures with the seed band | `python experiments/validation/seed_band_figures.py OUT_DIR --runs OUT_DIR` (from the committed results alone: `python experiments/validation/seed_band_figures.py experiments/validation/ensemble_2026-11-28 ./out`) |
| Price duration curves; monthly price on both bases (`price_basis.md`) | `python experiments/validation/seed_price_duration.py OUT_DIR OUT_DIR 100 10` (reruns the seeds with a half-hourly log; needs `psql` on the PATH, or its path in the `PSQL` environment variable) |
| Recursive emission index: consistency and comparison with NGA Factors and AEMO CDEII | `python experiments/validation/emissions_index.py OUT_DIR OUT_DIR` |
| Numbers quoted in the validation text, with their Monte Carlo SE (`text_numbers.md`) | `python experiments/validation/ensemble_text_numbers.py OUT_DIR` (after the rows above and `seed_price_duration.py`) |
| Monte Carlo SE of the tables, seed-band coverage (`r11_mc_error.md`) | `python experiments/validation/r11_mc_error.py OUT_DIR` |
| Network losses per SPM level (`simulationSettings/network_losses_VIC.csv`) from the AER economic benchmarking RINs | `python scripts/data/network_losses_vic.py DNSP_RIN_DIR TNSP_RIN_DIR simulationSettings/network_losses_VIC.csv` (AER downloads of the five Victorian DNSPs and of AusNet Services (ET)) |
| Price events (no carbon price, Hazelwood open, gas at its 2015 price) | `python experiments/validation/price_events.py OUT_DIR EVENTS_DIR` (event runs as listed in `experiments/validation/price_events_2026-11-23/settings_changes.md`) |

`experiments/validation/README.md` explains each comparison, the record behind it and the choices made.

### What regenerates what: the earlier results (tag `v0.1-article`)

These rows reproduce the pre-repair results (thesis and the earlier article draft): one pinned run, the Sobol
sensitivity analysis and the scenario ensembles. Check out `v0.1-article` to reproduce them exactly.

| Artefact | Command |
|---|---|
| Validation statistics (one pinned run) | `python experiments/validation/validation_statistics.py` |
| Validation figures (RMSE bands) | `python experiments/validation/validation_statistics.py --figures ./out` |
| Sensitivity top-five rankings and the S1-vs-ST figure | `python experiments/sensitivity/sobol_s1_st_figure.py` |
| Scenario ensembles (BAU / JT / LCT / ST) | `python experiments/run_experiment.py <NAME>`, or `fetch_results.py` to download the published runs instead of re-running them |
| Which notebook needs which result archive | `experiments/notebookGr4sp/reproducibility/archive_manifest.csv` |

The first three read data that is committed to this repository. They need only
`numpy`, `pandas`, `openpyxl` (for the Sobol tables) and (for figures) `matplotlib` — no database, no Java build, and no
Zenodo download — so the headline numbers can be checked in a couple of minutes on a
fresh clone. `sobol_s1_st_figure.py` verifies the published rankings before it plots and
refuses to produce a figure if they do not reproduce.

Reproducing the scenario ensembles from scratch is a much larger undertaking: the
sampled scenarios run thousands of simulations and take hours. The published runs are on
Zenodo (see [Data archives](#data-archives)) and are the practical starting point.

GR4SP continues to be developed. The state of the model that reproduces the methods article is
fixed by the `v0.3.5` tag together with the database snapshot the repository ships and the table the setup scripts
add (the pre-repair
results by the `v0.1-article` tag);
see [Reproducing the Article's Results](#reproducing-the-articles-results).

---

## Analysing Results

### Plotting a single run

A run writes its results as CSVs under `csv/<AREA>/`. To turn those into figures:

```bash
python experiments/plotting/plot_run.py csv/VIC
```

This writes PNGs to `csv/VIC/plots/`. Because it reads the CSVs rather than the
simulation's memory, figures can be regenerated or restyled without re-running the model,
and they show exactly the numbers the notebooks read. Add `--list` to see which files a
run produced, `--out DIR` to choose where figures go, or `--seed N` when a directory holds
several runs. The two per-generator figures need the extra CSVs that only a
`reportGeneration: "full"` run writes; they are skipped with a note otherwise.

### Notebooks

Jupyter notebooks for scenario analysis, sensitivity analysis, and visualisation are in `experiments/notebookGr4sp/`. Open them in VS Code or JupyterLab.

Install the notebook dependencies first:

```powershell
conda activate gr4sp
pip install -r experiments/notebookGr4sp/requirements.txt
```

The notebooks analyse the results of EMA experiment runs, which are large `.tar.gz` archives that are not stored in git. The published run results are archived on Zenodo, split across versions [8320754](https://zenodo.org/records/8320754) (the 14 scenario archives) and [22172036](https://zenodo.org/records/22172036) (the validation ensemble). You can cite all versions by using the DOI [10.5281/zenodo.4667996](https://doi.org/10.5281/zenodo.4667996), which always resolves to the latest one. The fetch script merges both file lists, so one run gets them all:

```bash
cd experiments/simulationData
python fetch_results.py --list          # show what is available, download nothing
python fetch_results.py                 # fetch the 15 result archives (~2.2 GB)
python fetch_results.py --all           # also fetch the input CSV/XLSX files
python fetch_results.py JT              # fetch only archives matching a substring
```

The script skips files already present, so it is safe to re-run. Fetching only the archives a given notebook needs is usually enough — see `experiments/notebookGr4sp/reproducibility/` for which notebook depends on which archive.

---

## Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `NullPointerException` in `LoadData` | PostgreSQL not configured to trust local connections | Follow the trust configuration in Step 2 |
| `Problems reading the YAML settings in ...` | Running the simulation from somewhere other than the project root | Always run from the project root — the folder containing `simulationSettings/` |
| `gradlew: Permission denied` | Fresh clone on Linux/macOS | `chmod +x gradlew` |
| `Filename too long` during `git clone` (Windows) | Legacy 260-character path limit | `git config --system core.longpaths true`, then re-clone — or clone into a shorter path such as `C:\gr4sp` |
| Java not found during setup | `JAVA_HOME` not yet in terminal PATH | The setup script auto-detects from `JAVA_HOME`; or restart VS Code |
| `pg_restore` warnings about `adminpack` | Extension not available in newer PostgreSQL | Harmless — data is restored correctly |

---

## Data archives

One Zenodo deposit holds the data behind the published results, under the concept DOI
[10.5281/zenodo.4667996](https://doi.org/10.5281/zenodo.4667996). It always resolves to the latest one. Its versions do not
carry the same files, and a Zenodo version does not inherit the previous one's, so the version matters when
fetching rather than citing:

| Version | Record | Contents |
|---|---|---|
| 1.0 | [4667997](https://zenodo.org/records/4667997) | The PostgreSQL input database that initialises the simulation engine — generation and network assets, actors, demand, tariffs, and the historical registers. |
| 2.0 | [8320754](https://zenodo.org/records/8320754) | Additional input datasets, simulation outputs, and sensitivity and uncertainty analysis results — including the 14 scenario archives. |
| 3.0 | [22172036](https://zenodo.org/records/22172036) | The validation ensemble, the pinned business-as-usual run behind Table 4, and the EET screening table. |

`backupDB/` holds the database dumps the setup script restores from. Version 1.0 above archives the dump of 14 December 2020
(`backupDB/DB-2020-12-14.sql`, same MD5). Release `v0.3.4` reads the later dump `backupDB/DB-2021-8-21.sql`,
which is in its software archive ([10.5281/zenodo.24627790](https://doi.org/10.5281/zenodo.24627790)).
The two dumps differ in `tariffshistoric` (`average_dckwh`, 1998-2019) and in 14 re-dated rows of `total_demand_halfhour`
(1999-2010), and the model reads both tables, so reproduce `v0.3.4` with `DB-2021-8-21.sql`, not with version 1.0.

---

## Citing GR4SP

If you use GR4SP, please cite the software using the metadata in [`CITATION.cff`](CITATION.cff).

The version used in the methods article (in preparation) is the release `v0.3.5` (R15 mapping-mode repairs for the
public regime 1920-1998: pence to cents before 1966, each fuel counted once, gas matched, 1990-1998 consumption from
the Australian Energy Statistics, production and system emissions written; simulation mode from 1999 unchanged, so the
validation in `experiments/validation/ensemble_2026-11-28/` stands; verification of the public regime in
`experiments/validation/mapping_mode_2026-12-01/r15/verification.md`), [10.5281/zenodo.24765244](https://doi.org/10.5281/zenodo.24765244).
Earlier: `v0.3.4` (R10 fixes: wind outside the record in the demand target, scheduled and semi-scheduled
units in the market at any size), [10.5281/zenodo.24627790](https://doi.org/10.5281/zenodo.24627790);
`v0.3.3`, [10.5281/zenodo.24520093](https://doi.org/10.5281/zenodo.24520093) (network losses repaired and sourced;
otherwise the results of `v0.3.2`, [10.5281/zenodo.24487970](https://doi.org/10.5281/zenodo.24487970)). To cite the software regardless of version, use the
concept DOI [10.5281/zenodo.24487969](https://doi.org/10.5281/zenodo.24487969), which always resolves to the latest release.
Earlier scenario and sensitivity outputs are a separate dataset: <https://doi.org/10.5281/zenodo.4667996>.

The model and its Victorian application are documented in full in:

> Rojas Arévalo, A. M. (2022). *Sustainability transitions modelling and assessment of socio-technical energy systems: An Australian case.* PhD thesis, The University of Melbourne. <https://hdl.handle.net/11343/324500>

### Methods article — **PENDING**

A methods article describing the GR4SP suite is in preparation. The details
below will be filled in once it is available; until then, please cite the thesis above
and the software metadata in `CITATION.cff`.

<!-- PENDING: fill in on acceptance, and mirror into CITATION.cff -->
> Rojas Arévalo, A. M., et al. (year). *Title.* **Journal** — *in preparation*.
> DOI: `<pending>` · Preprint: `<pending>`

The version of the code that produces the article's results is marked by a git tag and
an accompanying release; see [Reproducing the Article's Results](#reproducing-the-articles-results)
for the three inputs that must be pinned together.

---

## Licence

GR4SP's own code is released under the MIT licence ([`LICENSE.md`](LICENSE.md)).

The repository also redistributes third-party components under their own terms — the
MASON toolkit (Academic Free License 3.0), JFreeChart and JCommon (LGPL 2.1 or later),
the EMA Workbench (BSD 3-Clause) and the remaining jars in `libraries/`. These are listed
in [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md), which also records what the LGPL
components require of anyone redistributing GR4SP.
