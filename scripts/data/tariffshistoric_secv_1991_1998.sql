-- R23 (9 Dec 2026, Angela): SECV residential tariffs 1991-1998 replace the "Baseline Tariff dummy" rows (ids 1876-1883,
-- no source). Same columns as the 1988-1990 rows ("SECV Residential GD&GR plus Water and Space Heating Y&J"):
--   GD/GR first 1020 kWh per quarter -> "First_X_units_per_qu" (c/kWh)
--   GD/GR balance                    -> "Balance_units_per_qu" (c/kWh)
--   Y6/YT, J6/JT off-peak load-managed storage heating (open to all) -> "YandJ_Water_and_space_heating_1984" (c/kWh)
--   access charge (1991) / supply charge (1992-) per domestic account -> "Minimum_charge__($/per_quarter)_1982" ($/quarter)
-- average_dckwh = mean of the three c/kWh columns; the $/quarter charge is stored but not averaged (INPUTS.md rule; the
-- 1982-1990 rows that average their minimum charge are kept as mapped, R15).
-- Rows dated 1 January (cpi_conversion is keyed by 1 January; each row runs one year), holding the schedule that took
-- effect in July of that year.
-- Sources (scans in Sandbox/papers/GR4SPMethod_MethodsX/, values read from the page images):
--   1991: SECV Annual Report 1990-91, Appendix 15 "Electricity prices", pp. 136-137, published 21 June 1991, meters read
--         on or after 1 July 1991.
--   1992: SECV Annual Report 1991-92, Appendix 14, pp. 126-127, published 24 June 1992, from 1 July 1992; same values in
--         Victoria Government Gazette G24, 24 June 1992, pp. 1555-1560.
--   1993: SECV Annual Report 1992-93, Appendix 14, pp. 150-151, published 13 July 1993, meter readings on or after
--         13 July 1993; same values in Victoria Government Gazette S50, 13 July 1993, pp. 1-7.
--   1994-1998: the 13 July 1993 schedule held: the last SECV schedule published before the restructuring of the
--         sector (Electricity Industry Act 1993; distribution businesses separated in 1994 and sold 1995), used as the
--         default tariff until the spot market starts (startDateSpotMarket 1999-01-01). Decision, not a source.
BEGIN;
UPDATE tariffshistoric SET
  casestudy_area = 'Residential Victoria',
  organisation_tariff_name = 'SECV Residential GD&GR plus Water and Space Heating Y&J',
  "TUoS Block_1_(c/kWh)" = NULL,
  "Residential_3_rooms_or_less_""GB""/""GD""/""GR""_First_X_units_per_qu" = 11.72,
  "Residential_3_rooms_or_less_""GB""/""GD""/""GR""_Balance_units_per_qu" = 12.30,
  "YandJ_Water_and_space_heating_1984" = 3.21,
  "I_J_/""GD""/""GR""_Minimum_charge__($/per_quarter)_1982" = 14.22,
  average_dckwh = round((11.72 + 12.30 + 3.21) / 3.0, 8)
WHERE id = 1876 AND date = '1991-01-01';

UPDATE tariffshistoric SET
  casestudy_area = 'Residential Victoria',
  organisation_tariff_name = 'SECV Residential GD&GR plus Water and Space Heating Y&J',
  "TUoS Block_1_(c/kWh)" = NULL,
  "Residential_3_rooms_or_less_""GB""/""GD""/""GR""_First_X_units_per_qu" = 12.01,
  "Residential_3_rooms_or_less_""GB""/""GD""/""GR""_Balance_units_per_qu" = 12.61,
  "YandJ_Water_and_space_heating_1984" = 3.29,
  "I_J_/""GD""/""GR""_Minimum_charge__($/per_quarter)_1982" = 14.58,
  average_dckwh = round((12.01 + 12.61 + 3.29) / 3.0, 8)
WHERE id = 1877 AND date = '1992-01-01';

UPDATE tariffshistoric SET
  casestudy_area = 'Residential Victoria',
  organisation_tariff_name = 'SECV Residential GD&GR plus Water and Space Heating Y&J',
  "TUoS Block_1_(c/kWh)" = NULL,
  "Residential_3_rooms_or_less_""GB""/""GD""/""GR""_First_X_units_per_qu" = 11.87,
  "Residential_3_rooms_or_less_""GB""/""GD""/""GR""_Balance_units_per_qu" = 12.50,
  "YandJ_Water_and_space_heating_1984" = 3.74,
  "I_J_/""GD""/""GR""_Minimum_charge__($/per_quarter)_1982" = 33.93,
  average_dckwh = round((11.87 + 12.50 + 3.74) / 3.0, 8)
WHERE id = 1878 AND date = '1993-01-01';

UPDATE tariffshistoric SET
  casestudy_area = 'Residential Victoria',
  organisation_tariff_name = 'SECV Residential GD&GR plus Y&J, 13 July 1993 schedule held (last before restructuring)',
  "TUoS Block_1_(c/kWh)" = NULL,
  "Residential_3_rooms_or_less_""GB""/""GD""/""GR""_First_X_units_per_qu" = 11.87,
  "Residential_3_rooms_or_less_""GB""/""GD""/""GR""_Balance_units_per_qu" = 12.50,
  "YandJ_Water_and_space_heating_1984" = 3.74,
  "I_J_/""GD""/""GR""_Minimum_charge__($/per_quarter)_1982" = 33.93,
  average_dckwh = round((11.87 + 12.50 + 3.74) / 3.0, 8)
WHERE id BETWEEN 1879 AND 1883 AND date BETWEEN '1994-01-01' AND '1998-01-01';

COMMENT ON TABLE tariffshistoric IS 'Tariffs from the beggining of the electricity system. Various sources (Applications and proceedings before SECV, SECV annual reports). 1991-1993: SECV annual reports 1990-91 App. 15, 1991-92 App. 14, 1992-93 App. 14; 1994-1998: the 13 July 1993 schedule held, the last before the restructuring of the sector, as default until the spot market (R23, scripts/data/tariffshistoric_secv_1991_1998.sql).';
COMMIT;
