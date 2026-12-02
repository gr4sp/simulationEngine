# R17 point 2: the size of each R15 fix, by decade (written by `r15_fix_sizes.py`)

Seed 1, mapping mode 1920-1998. One fix added at a time: v0.3.4; + pence to cents and coal counted once (`gas_exact`, gas matched as in v0.3.4); + gas matched (`gas_any`); + AES 1990-1998 (`gas_any_aes`, the final run). Change = decade mean after the step minus before. The pence fix changes only the tariff and the coal fix only emissions: the emissions and consumption calculation reads no tariff. Decade values are means of the years (1990s: 1990-1998).

## Checks

- emissions: steps add up to final - v0.3.4, largest difference 0.00e+00.
- tariff: steps add up to final - v0.3.4, largest difference 0.00e+00.
- consumption: steps add up to final - v0.3.4, largest difference 0.00e+00.
- Tariff change from the gas and AES steps, any year: largest 0.00e+00 c/kWh.
- Consumption change from the pence, coal and gas steps, any year: largest 0.00e+00 GWh.
- Tariff, gas_exact / v0.3.4: 1920-1966 0.833333 to 0.833333; 1967-1998 0.00e+00 c/kWh.

## Total emissions (Mt CO2-e/yr)

| Decade | v0.3.4 (Mt CO2-e/yr) | Pence to cents (Mt CO2-e/yr) | Coal counted once (Mt CO2-e/yr) | Gas matched (Mt CO2-e/yr) | AES 1990-1998 (Mt CO2-e/yr) | Final (Mt CO2-e/yr) |
|---|---|---|---|---|---|---|
| 1920s | 0.84 | 0 | -0.27 | 0 | 0 | 0.57 |
| 1930s | 1.75 | 0 | -0.70 | 0 | 0 | 1.05 |
| 1940s | 3.33 | 0 | -1.16 | 0 | 0 | 2.17 |
| 1950s | 6.72 | 0 | -1.73 | 0 | 0 | 4.99 |
| 1960s | 13.97 | 0 | -2.01 | 0 | 0 | 11.96 |
| 1970s | 25.87 | 0 | -2.14 | +0.04 | 0 | 23.77 |
| 1980s | 38.22 | 0 | -1.19 | +0.74 | 0 | 37.77 |
| 1990s | 52.79 | 0 | 0 | +0.43 | -3.20 | 50.01 |

## Tariff AVG (real 2019 c/kWh)

| Decade | v0.3.4 (real 2019 c/kWh) | Pence to cents (real 2019 c/kWh) | Coal counted once (real 2019 c/kWh) | Gas matched (real 2019 c/kWh) | AES 1990-1998 (real 2019 c/kWh) | Final (real 2019 c/kWh) |
|---|---|---|---|---|---|---|
| 1920s | 259.4 | -43.2 | 0 | 0 | 0 | 216.2 |
| 1930s | 163.0 | -27.2 | 0 | 0 | 0 | 135.9 |
| 1940s | 98.2 | -16.4 | 0 | 0 | 0 | 81.8 |
| 1950s | 55.1 | -9.2 | 0 | 0 | 0 | 45.9 |
| 1960s | 34.6 | -4.0 | 0 | 0 | 0 | 30.6 |
| 1970s | 22.3 | 0 | 0 | 0 | 0 | 22.3 |
| 1980s | 30.2 | 0 | 0 | 0 | 0 | 30.2 |
| 1990s | 30.5 | 0 | 0 | 0 | 0 | 30.5 |

## Consumption (GWh/yr)

| Decade | v0.3.4 (GWh/yr) | Pence to cents (GWh/yr) | Coal counted once (GWh/yr) | Gas matched (GWh/yr) | AES 1990-1998 (GWh/yr) | Final (GWh/yr) |
|---|---|---|---|---|---|---|
| 1920s | 435 | 0 | 0 | 0 | 0 | 435 |
| 1930s | 909 | 0 | 0 | 0 | 0 | 909 |
| 1940s | 1,798 | 0 | 0 | 0 | 0 | 1,798 |
| 1950s | 4,058 | 0 | 0 | 0 | 0 | 4,058 |
| 1960s | 9,117 | 0 | 0 | 0 | 0 | 9,117 |
| 1970s | 17,076 | 0 | 0 | 0 | 0 | 17,076 |
| 1980s | 27,838 | 0 | 0 | 0 | 0 | 27,838 |
| 1990s | 39,830 | 0 | 0 | 0 | -2,348 | 37,482 |
