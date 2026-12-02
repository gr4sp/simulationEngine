# R15: Victoria's electricity consumption in the AES and in the model input (written by `r15_aes_consumption.py`)

AES 2020 Table F covers FY1974-FY2019 (financial years ending 30 June), so 1990-1998 is in it. It is consumption by sector, not generation: total = all sectors; final = total minus Division D (power stations' own use and network losses).

Model input / AES total in FY1974-FY1989 (recorded generation): 0.886 to 1.020 (mean 0.928); model input / AES final: 1.064 to 1.221 (mean 1.111).

| Financial year | Model input (GWh) | AES total (GWh) | AES Division D (GWh) | AES final (GWh) | Model / AES total (ratio) | Model / AES final (ratio) |
|---|---|---|---|---|---|---|
| FY1985 | 28,030 | 28,083 | 4,861 | 23,222 | 0.998 | 1.207 |
| FY1986 | 26,700 | 29,167 | 4,889 | 24,278 | 0.915 | 1.100 |
| FY1987 | 29,200 | 31,111 | 5,194 | 25,917 | 0.939 | 1.127 |
| FY1988 | 31,863 | 33,917 | 5,361 | 28,556 | 0.939 | 1.116 |
| FY1989 | 35,055 | 37,444 | 5,917 | 31,528 | 0.936 | 1.112 |
| FY1990 | 34,280 | 38,222 | 5,806 | 32,417 | 0.897 | 1.057 |
| FY1991 | 34,201 | 38,472 | 5,833 | 32,639 | 0.889 | 1.048 |
| FY1992 | 36,087 | 38,917 | 6,194 | 32,722 | 0.927 | 1.103 |
| FY1993 | 37,966 | 39,639 | 6,000 | 33,639 | 0.958 | 1.129 |
| FY1994 | 39,834 | 39,222 | 5,806 | 33,417 | 1.016 | 1.192 |
| FY1995 | 41,691 | 40,222 | 6,056 | 34,167 | 1.037 | 1.220 |
| FY1996 | 43,534 | 40,083 | 5,833 | 34,250 | 1.086 | 1.271 |
| FY1997 | 45,363 | 41,167 | 5,833 | 35,333 | 1.102 | 1.284 |
| FY1998 | 43,271 | 44,250 | 7,194 | 37,056 | 0.978 | 1.168 |
