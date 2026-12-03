# R8: do the parameters listed as inactive move spot prices under L1 or L2? (written by `r8_params.py`)

Seed 1, 1999-2019, annual mean of the monthly primary spot price (nominal $/MWh), each run against the same settings unperturbed. `basePrice+10` = `priceChangePercentage*` +10 % for every generator type (every `basePriceMWh` x 1.10, as `experiments/connector.py` applies it); `learning0.10` = `learningCurve` 0.05 -> 0.10; `inflation0.05` = `annualInflation` 0.033 -> 0.05. Settings edited in `VIC.yaml` and `VICfuture.yaml`.

| Variant | Parameter change | Mean price unperturbed 1999-2019 ($/MWh) | Mean price perturbed 1999-2019 ($/MWh) | Mean change ($/MWh) | Largest annual change ($/MWh) | Years changed (count of 21) |
|---|---|---|---|---|---|---|
| base | basePrice+10 | 31.72 | 31.74 | +0.02 | 0.88 | 21 |
| base | learning0.10 | 31.72 | 31.72 | +0.00 | 0.00 | 0 |
| base | inflation0.05 | 31.72 | 31.72 | +0.00 | 0.00 | 0 |
| L1 | basePrice+10 | 39.19 | 42.08 | +2.88 | 5.27 | 21 |
| L1 | learning0.10 | 39.19 | 37.39 | -1.81 | 9.80 | 17 |
| L1 | inflation0.05 | 39.19 | 39.19 | +0.00 | 0.00 | 0 |
| L2 | basePrice+10 | 33.28 | 36.22 | +2.94 | 4.97 | 21 |
| L2 | learning0.10 | 33.28 | 33.28 | +0.00 | 0.00 | 0 |
| L2 | inflation0.05 | 33.28 | 33.28 | +0.00 | 0.00 | 0 |
