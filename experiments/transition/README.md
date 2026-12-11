# Transition timing

Calibration data for a commissioning delay of new generation, for later work on future transition scenarios. Not
used by the base case (the delay is 0).

`scripts/data/commissioning_slippage_vic.py GENINFO_XLSX db_pipeline.csv OUT_DIR` follows every Victorian project in
the model's pipeline (`generationassets`, DB-2021-8-21) into AEMO's Generation Information file and writes
`commissioning_slippage_VIC.csv` (realised delay per project) and `installed_vs_isp2020_VIC.csv` (installed capacity
against the ISP 2020 path). Outputs are not committed.
