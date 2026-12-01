Written by `python experiments/validation/ensemble_text_numbers.py experiments/validation/ensemble_2026-11-20 experiments/validation/ensemble_2026-11-28 --out experiments/validation/ensemble_2026-11-28/text_numbers.md`. Bootstrap MCSE: B = 2000, numpy default_rng(20261128) per number. Decimals supported: largest d with MCSE(median) < 10^-d (Angela's rule, 30 Nov 2026); the 5 % and 95 % values take the same digit. 'Article' = the value the draft or REPO_REQUESTS R12/R13 quotes.

## ensemble_2026-11-20

| Number | Unit | Median (5 % to 95 %), all digits | MCSE of the median (5 %, 95 %) | Decimals supported | Printed by the rule | Article |
|---|---|---|---|---|---|---|
| years compared (annual price) | years | 1999-2020 (22) | | | |  |
| years with the median annual price below the record | count | 20; at or above: 2009, 2011 | | | |  |
| annual price band width (5-95 %), median year 1999-2019 | $/MWh | 8.8294 | 1.3514 | -1 | 10 | 8.8 |
| annual price band width (5-95 %), 2017 | $/MWh | 38.1915 | 5.2843 | -1 | 40 | 39.0 |
| mean recorded half-hourly price 1999-2019 (record) | $/MWh | 45.69 | none | | | 45.69 / 45.7 |
| mean half-hourly price gap 1999-2019, record minus simulated | $/MWh | 12.2284 (10.1088 to 13.8610) | 0.1587 (0.2238, 0.1920) | 0 | 12 (10 to 14) | 12.1 (10.1 to 13.7); text 12 (10 to 14) |
| weighting effect, demand- minus time-weighted monthly price, mean 1999-2019 | $/MWh | 3.4595 (2.6315 to 4.5478) | 0.0775 (0.1080, 0.1349) | 1 | 3.5 (2.6 to 4.5) | 3.4 |
| weighting effect, record (record) | $/MWh | 3.75 | none | | | 3.8 |
| tariff wholesale term, 2019 | $/MWh | tariff_wholesale_basis.csv not in this ensemble | | | |  |
| annual imports, mean 1999-2019 | GWh/yr | 20.3847 (16.4352 to 25.9127) | 0.5023 (0.4104, 0.4473) | 0 | 20 (16 to 26) | 20.52 (16.57 to 26.21); text 21 |
| brown coal sets the price, lowest year of the seed medians (2018) | % of half-hours | 31.3071 | 0.2141 | 0 | 31 | 31.0 (2018); text 31 |
| brown coal sets the price, highest year of the seed medians (1999) | % of half-hours | 76.8465 | 0.1012 | 0 | 77 | 75.9 (1999); text 76 |
| recorded brown coal output, mean 2005-04 to 2020-06 (record) | GWh/month | 3842.58 | none | | | 3,842.6 |
| brown coal bias | GWh/month | 57.0156 (46.6170 to 66.1725) | 0.9217 (1.4982, 0.8714) | 0 | 57 (47 to 66) | 61.0 (50.7 to 70.3); text +61 |
| brown coal bias as % of the recorded mean | % | 1.4838 (1.2132 to 1.7221) | 0.0240 (0.0390, 0.0227) | 1 | 1.5 (1.2 to 1.7) | 1.6 |
| tbl:fuel Coal generation (monthly) NSE | - | 0.8873 (0.8756 to 0.8965) | 0.0012 (0.0007, 0.0012) | 2 | 0.89 (0.88 to 0.90) | 0.89 (0.87 to 0.89) |
| tbl:fuel Coal generation (monthly) RMSE | GWh/month | 188.0416 (180.1951 to 197.5093) | 1.0273 (1.0194, 0.5276) | -1 | 190 (180 to 200) | 189.9 (181.7 to 199.6) |
| tbl:fuel Gas generation (monthly) NSE | - | -1.3103 (-1.6566 to -1.0507) | 0.0234 (0.0731, 0.0482) | 1 | -1.3 (-1.7 to -1.1) | -1.35 (-1.71 to -1.07) |
| tbl:fuel Gas generation (monthly) Bias | GWh/month | 7.2882 (-1.2201 to 17.5722) | 0.9550 (0.8444, 1.5033) | 0 | 7 (-1 to 18) | 9.0 (0.4 to 19.6) |
| tbl:fuel Gas generation (monthly) RMSE | GWh/month | 154.7828 (145.8262 to 165.9765) | 0.7815 (1.7333, 2.2802) | 0 | 155 (146 to 166) | 156.0 (146.3 to 167.7) |
| tbl:fuel Hydro generation (monthly, input) NSE | - | 0.9746 (0.9629 to 0.9830) | 0.0009 (0.0020, 0.0009) | 3 | 0.975 (0.963 to 0.983) | 0.98 (0.97 to 0.99) |
| tbl:fuel Hydro generation (monthly, input) Bias | GWh/month | -3.7044 (-4.6032 to -2.8666) | 0.0681 (0.1756, 0.0601) | 1 | -3.7 (-4.6 to -2.9) | -3.4 (-4.3 to -2.6) |
| tbl:fuel Hydro generation (monthly, input) RMSE | GWh/month | 14.4170 (11.8098 to 17.4295) | 0.2589 (0.3391, 0.4527) | 0 | 14 (12 to 17) | 13.6 (10.8 to 16.9) |
| tbl:fuel Rooftop PV generation (monthly, input) RMSE | GWh/month | 9.5474 (9.3851 to 9.7657) | 0.0131 (0.0171, 0.0284) | 1 | 9.5 (9.4 to 9.8) | 9.5 |
| tbl:fuel RE share (monthly) RMSE | pp | 1.5463 (1.5317 to 1.5648) | 0.0015 (0.0014, 0.0046) | 2 | 1.55 (1.53 to 1.56) | 1.54 |
| simulated gas output in January, mean 2005-2020 | GWh/day | 7.3379 (6.4470 to 8.4984) | 0.0457 (0.0756, 0.1318) | 1 | 7.3 (6.4 to 8.5) | 7 |
| simulated gas output in April, mean 2005-2020 | GWh/day | 2.3901 (1.7392 to 3.0680) | 0.0530 (0.0593, 0.1134) | 1 | 2.4 (1.7 to 3.1) | 2 |
| recorded gas output by calendar month, 2005-04 to 2020-06 | GWh/day | 1: 5.5, 2: 4.8, 3: 4.1, 4: 5.4, 5: 5.2, 6: 5.7, 7: 5.1, 8: 4.8, 9: 5.0, 10: 3.9, 11: 4.8, 12: 3.6 | | | | 3.6 to 5.7 |
| simulated coal output in January, mean 2005-2020 | GWh/day | 128.5981 (127.3488 to 129.5975) | 0.0417 (0.1501, 0.1019) | 1 | 128.6 (127.3 to 129.6) |  |
| simulated coal output in April, mean 2005-2020 | GWh/day | 125.4437 (124.7716 to 126.0776) | 0.0458 (0.1142, 0.0424) | 1 | 125.4 (124.8 to 126.1) |  |
| recorded coal output by calendar month, 2005-04 to 2020-06 | GWh/day | 1: 129.7, 2: 131.3, 3: 129.0, 4: 122.1, 5: 122.2, 6: 128.6, 7: 127.6, 8: 128.1, 9: 122.1, 10: 123.5, 11: 123.6, 12: 127.9 | | | | about 122 in Apr-May and Sep-Nov, 128 to 131 in summer and winter |
| July-June emissions 2000, inventory minus seed median | Mt CO2-e | 5.5290 | 0.0053 | 2 | 5.53 |  |
| July-June emissions 2001, inventory minus seed median | Mt CO2-e | 4.3562 | 0.0082 | 2 | 4.36 |  |
| July-June emissions 2002, inventory minus seed median | Mt CO2-e | 3.8537 | 0.0060 | 2 | 3.85 |  |
| July-June emissions 2003, inventory minus seed median | Mt CO2-e | 2.4550 | 0.0072 | 2 | 2.45 |  |
| July-June emissions 2004, inventory minus seed median | Mt CO2-e | 4.2900 | 0.0100 | 2 | 4.29 |  |
| July-June emissions shortfall 2000-2004, smallest year | Mt CO2-e | 2.4550 | 0.0072 | 2 | 2.45 | 2.2 |
| July-June emissions shortfall 2000-2004, largest year | Mt CO2-e | 5.5290 | 0.0053 | 2 | 5.53 | 5.5 |
| July-June emissions shortfall 2000-2004, mean | Mt CO2-e | 4.0968 | 0.0032 | 2 | 4.10 | 4.0 |
| calendar-year emissions NSE, GHGE (annual) | - | 0.6957 (0.6787 to 0.7083) | 0.0010 (0.0023, 0.0013) | 2 | 0.70 (0.68 to 0.71) | 0.69 (2005-2018) |
| calendar-year emissions NSE, GHGE (annual, full) | - | 0.3712 (0.3516 to 0.3848) | 0.0011 (0.0026, 0.0009) | 2 | 0.37 (0.35 to 0.38) | 0.37 (1999-2018) |
| generation over sent-out energy | % | no run folders run_s<seed>/ for this ensemble | | | |  |

## ensemble_2026-11-28

| Number | Unit | Median (5 % to 95 %), all digits | MCSE of the median (5 %, 95 %) | Decimals supported | Printed by the rule | Article |
|---|---|---|---|---|---|---|
| years compared (annual price) | years | 1999-2020 (22) | | | |  |
| years with the median annual price below the record | count | 20; at or above: 2009, 2011 | | | |  |
| annual price band width (5-95 %), median year 1999-2019 | $/MWh | 8.8028 | 1.4640 | -1 | 10 | 8.8 |
| annual price band width (5-95 %), 2017 | $/MWh | 38.9783 | 5.2826 | -1 | 40 | 39.0 |
| mean recorded half-hourly price 1999-2019 (record) | $/MWh | 45.69 | none | | | 45.69 / 45.7 |
| mean half-hourly price gap 1999-2019, record minus simulated | $/MWh | 12.1275 (10.1138 to 13.7222) | 0.1559 (0.2711, 0.1998) | 0 | 12 (10 to 14) | 12.1 (10.1 to 13.7); text 12 (10 to 14) |
| weighting effect, demand- minus time-weighted monthly price, mean 1999-2019 | $/MWh | 3.4226 (2.5802 to 4.5012) | 0.0771 (0.1078, 0.1620) | 1 | 3.4 (2.6 to 4.5) | 3.4 |
| weighting effect, record (record) | $/MWh | 3.75 | none | | | 3.8 |
| tariff wholesale term lowered by the off-market price, 2019 (primary minus all-markets) | $/MWh | 0.9715 (0.7759 to 1.4059) | 0.0297 (0.0242, 0.0638) | 1 | 1.0 (0.8 to 1.4) | 0.97 (0.78 to 1.41) |
| annual imports, mean 1999-2019 | GWh/yr | 20.5169 (16.5660 to 26.2090) | 0.5367 (0.3599, 0.4112) | 0 | 21 (17 to 26) | 20.52 (16.57 to 26.21); text 21 |
| brown coal sets the price, lowest year of the seed medians (2018) | % of half-hours | 30.9903 | 0.2359 | 0 | 31 | 31.0 (2018); text 31 |
| brown coal sets the price, highest year of the seed medians (1999) | % of half-hours | 75.8562 | 0.0793 | 1 | 75.9 | 75.9 (1999); text 76 |
| recorded brown coal output, mean 2005-04 to 2020-06 (record) | GWh/month | 3842.58 | none | | | 3,842.6 |
| brown coal bias | GWh/month | 61.0007 (50.7162 to 70.2811) | 0.9368 (1.4889, 0.8948) | 0 | 61 (51 to 70) | 61.0 (50.7 to 70.3); text +61 |
| brown coal bias as % of the recorded mean | % | 1.5875 (1.3198 to 1.8290) | 0.0244 (0.0387, 0.0233) | 1 | 1.6 (1.3 to 1.8) | 1.6 |
| tbl:fuel Coal generation (monthly) NSE | - | 0.8851 (0.8730 to 0.8948) | 0.0012 (0.0007, 0.0012) | 2 | 0.89 (0.87 to 0.89) | 0.89 (0.87 to 0.89) |
| tbl:fuel Coal generation (monthly) RMSE | GWh/month | 189.8885 (181.6730 to 199.6286) | 1.0057 (1.0345, 0.5578) | -1 | 190 (180 to 200) | 189.9 (181.7 to 199.6) |
| tbl:fuel Gas generation (monthly) NSE | - | -1.3455 (-1.7136 to -1.0652) | 0.0240 (0.0767, 0.0463) | 1 | -1.3 (-1.7 to -1.1) | -1.35 (-1.71 to -1.07) |
| tbl:fuel Gas generation (monthly) Bias | GWh/month | 9.0423 (0.3791 to 19.5566) | 0.9468 (0.8984, 1.4780) | 0 | 9 (0 to 20) | 9.0 (0.4 to 19.6) |
| tbl:fuel Gas generation (monthly) RMSE | GWh/month | 155.9576 (146.3435 to 167.7474) | 0.7980 (1.6564, 2.3765) | 0 | 156 (146 to 168) | 156.0 (146.3 to 167.7) |
| tbl:fuel Hydro generation (monthly, input) NSE | - | 0.9773 (0.9650 to 0.9857) | 0.0008 (0.0027, 0.0008) | 3 | 0.977 (0.965 to 0.986) | 0.98 (0.97 to 0.99) |
| tbl:fuel Hydro generation (monthly, input) Bias | GWh/month | -3.3742 (-4.3274 to -2.5567) | 0.0597 (0.1461, 0.0676) | 1 | -3.4 (-4.3 to -2.6) | -3.4 (-4.3 to -2.6) |
| tbl:fuel Hydro generation (monthly, input) RMSE | GWh/month | 13.6452 (10.8016 to 16.9271) | 0.2549 (0.2890, 0.6343) | 0 | 14 (11 to 17) | 13.6 (10.8 to 16.9) |
| tbl:fuel Rooftop PV generation (monthly, input) RMSE | GWh/month | 9.5474 (9.3851 to 9.7657) | 0.0131 (0.0171, 0.0284) | 1 | 9.5 (9.4 to 9.8) | 9.5 |
| tbl:fuel RE share (monthly) RMSE | pp | 1.5440 (1.5293 to 1.5633) | 0.0014 (0.0023, 0.0041) | 2 | 1.54 (1.53 to 1.56) | 1.54 |
| simulated gas output in January, mean 2005-2020 | GWh/day | 7.3602 (6.4551 to 8.5262) | 0.0443 (0.0769, 0.1272) | 1 | 7.4 (6.5 to 8.5) | 7 |
| simulated gas output in April, mean 2005-2020 | GWh/day | 2.4015 (1.7583 to 3.0882) | 0.0590 (0.0602, 0.1155) | 1 | 2.4 (1.8 to 3.1) | 2 |
| recorded gas output by calendar month, 2005-04 to 2020-06 | GWh/day | 1: 5.5, 2: 4.8, 3: 4.1, 4: 5.4, 5: 5.2, 6: 5.7, 7: 5.1, 8: 4.8, 9: 5.0, 10: 3.9, 11: 4.8, 12: 3.6 | | | | 3.6 to 5.7 |
| simulated coal output in January, mean 2005-2020 | GWh/day | 128.7422 (127.4839 to 129.7422) | 0.0391 (0.1484, 0.1032) | 1 | 128.7 (127.5 to 129.7) |  |
| simulated coal output in April, mean 2005-2020 | GWh/day | 125.6429 (124.9177 to 126.2743) | 0.0483 (0.1086, 0.0424) | 1 | 125.6 (124.9 to 126.3) |  |
| recorded coal output by calendar month, 2005-04 to 2020-06 | GWh/day | 1: 129.7, 2: 131.3, 3: 129.0, 4: 122.1, 5: 122.2, 6: 128.6, 7: 127.6, 8: 128.1, 9: 122.1, 10: 123.5, 11: 123.6, 12: 127.9 | | | | about 122 in Apr-May and Sep-Nov, 128 to 131 in summer and winter |
| July-June emissions 2000, inventory minus seed median | Mt CO2-e | 5.5239 | 0.0053 | 2 | 5.52 |  |
| July-June emissions 2001, inventory minus seed median | Mt CO2-e | 4.3455 | 0.0086 | 2 | 4.35 |  |
| July-June emissions 2002, inventory minus seed median | Mt CO2-e | 3.7874 | 0.0063 | 2 | 3.79 |  |
| July-June emissions 2003, inventory minus seed median | Mt CO2-e | 2.2425 | 0.0075 | 2 | 2.24 |  |
| July-June emissions 2004, inventory minus seed median | Mt CO2-e | 3.9990 | 0.0106 | 1 | 4.0 |  |
| July-June emissions shortfall 2000-2004, smallest year | Mt CO2-e | 2.2425 | 0.0075 | 2 | 2.24 | 2.2 |
| July-June emissions shortfall 2000-2004, largest year | Mt CO2-e | 5.5239 | 0.0053 | 2 | 5.52 | 5.5 |
| July-June emissions shortfall 2000-2004, mean | Mt CO2-e | 3.9797 | 0.0034 | 2 | 3.98 | 4.0 |
| calendar-year emissions NSE, GHGE (annual) | - | 0.6870 (0.6699 to 0.7000) | 0.0011 (0.0023, 0.0015) | 2 | 0.69 (0.67 to 0.70) | 0.69 (2005-2018) |
| calendar-year emissions NSE, GHGE (annual, full) | - | 0.3734 (0.3535 to 0.3870) | 0.0012 (0.0025, 0.0008) | 2 | 0.37 (0.35 to 0.39) | 0.37 (1999-2018) |
| generation without rooftop over AEMO sent-out energy, 2011-12 | % above | 10.7222 (10.6684 to 10.7379) | 0.0027 (0.0162, 0.0013) | 2 | 10.72 (10.67 to 10.74) |  |
| generation without rooftop over AEMO sent-out energy, 2012-13 | % above | 10.2110 (10.1925 to 10.2217) | 0.0009 (0.0053, 0.0011) | 3 | 10.211 (10.192 to 10.222) |  |
| generation without rooftop over AEMO sent-out energy, 2013-14 | % above | 9.1920 (9.1158 to 9.2050) | 0.0049 (0.0207, 0.0007) | 2 | 9.19 (9.12 to 9.20) |  |
| generation without rooftop over AEMO sent-out energy, 2014-15 | % above | 7.3786 (7.3557 to 7.3873) | 0.0008 (0.0058, 0.0014) | 3 | 7.379 (7.356 to 7.387) |  |
| generation without rooftop over AEMO sent-out energy, 2015-16 | % above | 8.2165 (8.2056 to 8.2244) | 0.0008 (0.0032, 0.0006) | 3 | 8.217 (8.206 to 8.224) |  |
| generation without rooftop over AEMO sent-out energy, 2016-17 | % above | 8.1236 (8.0323 to 8.1492) | 0.0032 (0.0268, 0.0025) | 2 | 8.12 (8.03 to 8.15) |  |
| generation without rooftop over AEMO sent-out energy, 2017-18 | % above | 9.1961 (9.1038 to 9.2341) | 0.0050 (0.0165, 0.0030) | 2 | 9.20 (9.10 to 9.23) |  |
| generation without rooftop over AEMO sent-out energy, 2018-19 | % above | 10.0641 (9.9960 to 10.1089) | 0.0033 (0.0124, 0.0059) | 2 | 10.06 (10.00 to 10.11) |  |
| generation without rooftop over AEMO sent-out energy, 2019-20 | % above | 10.1377 (10.0813 to 10.1714) | 0.0027 (0.0082, 0.0028) | 2 | 10.14 (10.08 to 10.17) |  |
| generation over sent-out, lowest year of 2011-12 to 2019-20 (2014-15) | % above | 7.3786 | 0.0008 | 3 | 7.379 | 7 |
| generation over sent-out, highest year of 2011-12 to 2019-20 (2011-12) | % above | 10.7222 | 0.0027 | 2 | 10.72 | 11 |
