# Price events on v0.3.4, with Monte Carlo SE (R16)

Script `experiments/validation/price_events_mcse.py`. Effect = base minus the run without the event, seed by seed (21 seeds: 1-20 and 42; base = ensemble_2026-11-28). Median (5 % to 95 %), rounded so that the MCSE of the median (bootstrap B = 2,000, numpy default_rng(20261128)) is below one unit of the last digit. Prices nominal $/MWh, calendar-year mean of monthly prices.

## No carbon price

| Year | Price effect ($/MWh) | Emissions effect (Mt CO2-e) | Coal effect (TWh) | Gas effect (TWh) | MCSE of the price median ($/MWh) | v0.3.3 price median ($/MWh) | Change v0.3.3 to v0.3.4 ($/MWh) |
|---|---|---|---|---|---|---|---|
| 2011 | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | 0.00 | +0.0 | +0.0 |
| 2012 | +15.3 (+13.9 to +15.6) | -0.1 (-0.1 to +0.0) | -0.1 (-0.2 to +0.0) | +0.1 (+0.0 to +0.2) | 0.10 | +15.3 | +0.0 |
| 2013 | +30 (+29 to +31) | -0.12 (-0.16 to -0.08) | -0.10 (-0.14 to -0.07) | +0.10 (+0.07 to +0.14) | 0.11 | +30.2 | +0.0 |
| 2014 | +10 (+0 to +10) | -0.1 (-0.1 to +0.0) | -0.1 (-0.1 to +0.0) | +0.06 (-0.01 to +0.09) | 1.26 | +4.2 | +0.9 |
| 2015 | +0.00 (-0.03 to +0.11) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | 0.00 | -0.0 | -0.0 |

## Hazelwood open to 2019

| Year | Price effect ($/MWh) | Emissions effect (Mt CO2-e) | Coal effect (TWh) | Gas effect (TWh) | MCSE of the price median ($/MWh) | v0.3.3 price median ($/MWh) | Change v0.3.3 to v0.3.4 ($/MWh) |
|---|---|---|---|---|---|---|---|
| 2016 | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | 0.00 | +0.0 | +0.0 |
| 2017 | +60 (+50 to +90) | -3 (-4 to -3) | -3 (-4 to -3) | +3 (+3 to +4) | 4.22 | +61.5 | -0.4 |
| 2018 | +70 (+50 to +80) | -3.4 (-3.7 to -3.1) | -2.9 (-3.4 to -2.4) | +2.9 (+2.4 to +3.4) | 3.34 | +66.6 | -0.1 |
| 2019 | +60 (+50 to +70) | -3.0 (-3.3 to -2.7) | -2 (-3 to -2) | +2 (+2 to +3) | 3.63 | +61.0 | -0.2 |

## Gas price held at 2015

| Year | Price effect ($/MWh) | Emissions effect (Mt CO2-e) | Coal effect (TWh) | Gas effect (TWh) | MCSE of the price median ($/MWh) | v0.3.3 price median ($/MWh) | Change v0.3.3 to v0.3.4 ($/MWh) |
|---|---|---|---|---|---|---|---|
| 2015 | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | 0.00 | +0.0 | +0.0 |
| 2016 | +2 (+1 to +4) | +0.02 (+0.01 to +0.04) | +0.02 (+0.01 to +0.04) | -0.02 (-0.04 to -0.01) | 0.21 | +1.7 | -0.0 |
| 2017 | +31 (+27 to +36) | +0.01 (+0.00 to +0.02) | +0.02 (+0.01 to +0.03) | -0.02 (-0.03 to -0.01) | 0.81 | +30.9 | +0.3 |
| 2018 | +34 (+30 to +40) | +0.02 (+0.00 to +0.03) | +0.02 (+0.00 to +0.03) | -0.01 (-0.04 to +0.00) | 0.91 | +33.8 | +0.1 |
| 2019 | +30 (+25 to +33) | +0.01 (+0.00 to +0.02) | +0.01 (+0.00 to +0.04) | -0.02 (-0.05 to -0.01) | 0.82 | +30.0 | -0.2 |

## Hazelwood open and gas price held at 2015, together

| Year | Price effect ($/MWh) | Emissions effect (Mt CO2-e) | Coal effect (TWh) | Gas effect (TWh) | MCSE of the price median ($/MWh) | v0.3.3 price median ($/MWh) | Change v0.3.3 to v0.3.4 ($/MWh) |
|---|---|---|---|---|---|---|---|
| 2016 | +2 (+1 to +4) | +0.02 (+0.01 to +0.04) | +0.02 (+0.01 to +0.04) | -0.02 (-0.04 to -0.01) | 0.21 | +1.7 | -0.0 |
| 2017 | +60 (+50 to +90) | -3 (-4 to -3) | -3 (-4 to -3) | +3 (+3 to +4) | 4.04 | +64.4 | -0.2 |
| 2018 | +70 (+50 to +80) | -3.4 (-3.7 to -3.1) | -2.9 (-3.4 to -2.4) | +2.9 (+2.3 to +3.4) | 3.35 | +67.0 | -0.1 |
| 2019 | +60 (+50 to +70) | -2.9 (-3.3 to -2.7) | -2 (-3 to -2) | +2 (+2 to +3) | 3.50 | +61.7 | -0.2 |

## Interaction: joint effect minus the sum of the single effects

| Year | Price effect ($/MWh) | Emissions effect (Mt CO2-e) | Coal effect (TWh) | Gas effect (TWh) | MCSE of the price median ($/MWh) | v0.3.3 price median ($/MWh) | Change v0.3.3 to v0.3.4 ($/MWh) |
|---|---|---|---|---|---|---|---|
| 2016 | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) | 0.00 | +0.0 | +0.0 |
| 2017 | -28 (-32 to -25) | +0.00 (-0.01 to +0.01) | +0.00 (-0.02 to +0.01) | +0.01 (+0.00 to +0.02) | 0.89 | -28.2 | -0.2 |
| 2018 | -33 (-39 to -29) | -0.01 (-0.03 to +0.01) | -0.01 (-0.03 to +0.02) | +0.01 (-0.02 to +0.03) | 0.83 | -33.0 | -0.2 |
| 2019 | -29 (-32 to -24) | +0.00 (-0.02 to +0.02) | -0.01 (-0.03 to +0.00) | +0.01 (+0.00 to +0.05) | 0.90 | -29.4 | +0.1 |

## Carbon price, month by month (July 2012 to June 2014)

Monthly price effect ($/MWh): smallest monthly median -89.9 (2014-01), largest 33.3 (2012-07); lowest 5th percentile -176.0, highest 95th percentile 37.2; largest MCSE 15.84.

| Month | Price effect ($/MWh) |
|---|---|
| 2012-07 | +30 (+30 to +40) |
| 2012-08 | +31 (+28 to +34) |
| 2012-09 | +30 (+29 to +33) |
| 2012-10 | +31 (+30 to +32) |
| 2012-11 | +30 (+21 to +31) |
| 2012-12 | +27 (+24 to +28) |
| 2013-01 | +27 (+22 to +29) |
| 2013-02 | +30 (+27 to +32) |
| 2013-03 | +26 (+22 to +28) |
| 2013-04 | +30 (+28 to +32) |
| 2013-05 | +31 (+29 to +33) |
| 2013-06 | +31 (+30 to +32) |
| 2013-07 | +32 (+31 to +33) |
| 2013-08 | +32 (+31 to +33) |
| 2013-09 | +31 (+30 to +32) |
| 2013-10 | +31 (+30 to +31) |
| 2013-11 | +31 (+27 to +32) |
| 2013-12 | +31 (+30 to +32) |
| 2014-01 | -100 (-200 to +0) |
| 2014-02 | +23 (+19 to +26) |
| 2014-03 | +28 (+26 to +31) |
| 2014-04 | +28 (+26 to +31) |
| 2014-05 | +31 (+30 to +33) |
| 2014-06 | +31 (+29 to +33) |

## The 2017 step: annual price 2017 minus 2016, seed by seed

| Run | Step 2016 to 2017 ($/MWh) |
|---|---|
| base (closure and gas rise in the inputs) | +60 (+50 to +90) |
| Hazelwood open (gas rise only) | +0 (-6 to +4) |
| gas held (closure only) | +30 (+20 to +60) |
| both removed | -1 (-4 to +0) |
