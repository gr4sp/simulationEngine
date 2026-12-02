# R17 point 7: the shape of `domestic_consumers` (written by `r17_domestic_consumers.py`)

Rows: 120, 1902-2021, one per year (month(s) [np.int32(1)]). Values, not sources: the table is described, nothing is looked up.

- Years where the yearly addition changes (a new straight-line segment starts): 71. Every year from 1903 to 1960; then only in 1961, 1966, 1971, 1976, 1981, 1986, 1991, 2006, 2011, 2016, and 2017, 2019, 2020.
- 1961-2016: straight lines between 1961, 1966, 1971, 1976, 1981, 1986, 1991, 2006, 2011, 2016, all census years; no break at 1996 or 2001 (one line 1991-2006). This is the thesis's "constant yearly additions between censuses" with the censuses it names (to 1991, then 2006-2016).
- Before 1961: a different addition every year, as for values recorded year by year.
- So the table follows the census rule from 1961, while the thesis has consumers recorded by hand to 1984 and forecast to 1993. Which series the table holds in 1961-1993 (consumers or dwellings) cannot be told from the values.
- Values at census years (count): 1961 781,533, 1966 881,517, 1971 1,010,186, 1976 1,121,578, 1981 1,238,945, 1986 1,346,760, 1991 1,435,380, 2006 1,869,388, 2011 2,031,229, 2016 2,242,283.
- From 2019, table / population (medium forecast, persons): 2019 0.3789, 2020 0.3767, 2021 0.3744 (the thesis: 38 % from 2016). 2017-2018 additions: 2017 94,470, 2018 84,636; 2016-2019 is not one line.

