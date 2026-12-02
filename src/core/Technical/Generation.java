package core.Technical;

import java.util.ArrayList;
import java.util.Calendar;
import java.util.Date;

public class Generation implements java.io.Serializable {

    public Date date;
    public Float volumeDollarMWh;
    public Float temperature;

    public Float solarRooftopPVdollarGWh;
    public Float solarRooftopPVGWh;

    public Float solarUtilitydollarGWh;
    public Float solarUtilityGWh;

    public Float windDollarGWh;
    public Float windGWh;

    public Float hydroDollarGWh;
    public Float hydroGWh;

    public Float batteryDollarGWh;
    public Float batteryGWh;

    public Float gasOcgtDollarGWh;
    public Float gasOcgtGWh;

    public Float gasSteamDollarGWh;
    public Float gasSteamGWh;

    public Float brownCoalDollarGWh;
    public Float brownCoalGWh;

    public Float importsDollarGWh;
    public Float importsGWh;

    public Float exportsDollarGWh;
    public Float exportsGWh;

    public Float totalGWh;

    public Generation( Generation g ){
        this.date = g.date;
        this.volumeDollarMWh = g.volumeDollarMWh;
        this.temperature = g.temperature;
        this.solarRooftopPVdollarGWh = g.solarRooftopPVdollarGWh;
        this.solarRooftopPVGWh = g.solarRooftopPVGWh;
        this.solarUtilitydollarGWh = g.solarUtilitydollarGWh;
        this.solarUtilityGWh = g.solarUtilityGWh;
        this.windDollarGWh = g.windDollarGWh;
        this.windGWh = g.windGWh;
        this.hydroDollarGWh = g.hydroDollarGWh;
        this.hydroGWh = g.hydroGWh;
        this.batteryDollarGWh = g.batteryDollarGWh;
        this.batteryGWh = g.batteryGWh;
        this.gasOcgtDollarGWh = g.gasOcgtDollarGWh;
        this.gasOcgtGWh = g.gasOcgtGWh;
        this.gasSteamDollarGWh = g.gasSteamDollarGWh;
        this.gasSteamGWh = g.gasSteamGWh;
        this.brownCoalDollarGWh = g.brownCoalDollarGWh;
        this.brownCoalGWh = g.brownCoalGWh;
        this.importsDollarGWh = g.importsDollarGWh;
        this.importsGWh = g.importsGWh;
        this.exportsDollarGWh = g.exportsDollarGWh;
        this.exportsGWh = g.exportsGWh;
        this.totalGWh = g.totalGWh - this.exportsGWh;
    }
    public Generation(Date date, Float volumeDollarMWh, Float temperature, Float solarRooftopPVdollarGWh, Float solarRooftopPVGWh,
                      Float solarUtilitydollarGWh, Float solarUtilityGWh, Float windDollarGWh, Float windGWh, Float hydroDollarGWh,
                      Float hydroGWh, Float batteryDollarGWh, Float batteryGWh, Float gasOcgtDollarGWh, Float gasOcgtGWh, Float gasSteamDollarGWh,
                      Float gasSteamGWh, Float brownCoalDollarGWh, Float brownCoalGWh, Float importsDollarGWh, Float importsGWh, Float exportsDollarGWh,
                      Float exportsGWh) {
        this.date = date;
        this.volumeDollarMWh = volumeDollarMWh;
        this.temperature = temperature;
        this.solarRooftopPVdollarGWh = solarRooftopPVdollarGWh;
        this.solarRooftopPVGWh = solarRooftopPVGWh;
        this.solarUtilitydollarGWh = solarUtilitydollarGWh;
        this.solarUtilityGWh = solarUtilityGWh;
        this.windDollarGWh = windDollarGWh;
        this.windGWh = windGWh;
        this.hydroDollarGWh = hydroDollarGWh;
        this.hydroGWh = hydroGWh;
        this.batteryDollarGWh = batteryDollarGWh;
        this.batteryGWh = batteryGWh;
        this.gasOcgtDollarGWh = gasOcgtDollarGWh;
        this.gasOcgtGWh = gasOcgtGWh;
        this.gasSteamDollarGWh = gasSteamDollarGWh;
        this.gasSteamGWh = gasSteamGWh;
        this.brownCoalDollarGWh = brownCoalDollarGWh;
        this.brownCoalGWh = brownCoalGWh;
        this.importsDollarGWh = importsDollarGWh;
        this.importsGWh = importsGWh;
        this.exportsDollarGWh = exportsDollarGWh;
        this.exportsGWh = exportsGWh;
        this.totalGWh = this.exportsGWh + this.brownCoalGWh + this.gasSteamGWh + this.gasOcgtGWh + this.batteryGWh
                + this.hydroGWh + this.windGWh + this.solarUtilityGWh + this.solarRooftopPVGWh;
    }

    public ArrayList<Generator> filterGens(ArrayList<Generator> gens, String fuelType) {
        ArrayList<Generator> filteredGens = new ArrayList<Generator>();

        for (Generator g : gens) {
            if (g.getFuelSourceDescriptor().equalsIgnoreCase(fuelType))
                filteredGens.add(g);
        }
        return filteredGens;
    }

    //R15 (2 Dec 2026): units whose fuel name matches the pattern (find, case-insensitive), e.g. "gas" for every fuel
    //name that contains gas ("Gas", "Gas Pipeline", "Landfill Methane / Landfill Gas")
    public ArrayList<Generator> filterGens(ArrayList<Generator> gens, java.util.regex.Pattern fuelPattern) {
        ArrayList<Generator> filteredGens = new ArrayList<Generator>();

        for (Generator g : gens) {
            if (fuelPattern.matcher(g.getFuelSourceDescriptor()).find())
                filteredGens.add(g);
        }
        return filteredGens;
    }

    /**
     * Emissions (t CO2-e) of one SPM's share of a fuel's recorded generation.
     * R15 (2 Dec 2026): the fuel's state-wide generation (MWh) is shared among the units of that fuel by nameplate
     * capacity, over the units of the whole system (systemGens), and this SPM keeps the share of its own units
     * (activeGens). Summed over the SPMs, each fuel's generation is counted once:
     * sum over SPMs = MWh x sum_g(C_g x EF_g) / sum_g(C_g), g = every active unit of the fuel.
     * Before R15 the capacities were summed over this SPM's units only, so every SPM holding a unit of the fuel took
     * the whole of the fuel's generation (coal counted at SPM 9 and again at SPM 5).
     */
    public double CDEFuelType(int currentYear, ArrayList<Generator> activeGens, ArrayList<Generator> systemGens,
                              float MWh, ArrayList<Generator> filteredGens, ArrayList<Generator> filteredSystemGens) {

        //Total capacity of the fuel in the whole system
        double sumCapacity = 0;
        for (Generator g : filteredSystemGens)
            sumCapacity += g.getMaxCapacity();
        if (sumCapacity == 0) return 0;

        //Capacity-weighted emission factor of this SPM's units of the fuel, over the fuel's system capacity
        double emissionFactor = 0;
        for (Generator g : filteredGens)
            emissionFactor += (g.getMaxCapacity() * g.getEmissionsFactor(currentYear)) / sumCapacity;

        return emissionFactor * MWh;
    }

    public double CDEFuelType(int currentYear, ArrayList<Generator> activeGens, ArrayList<Generator> systemGens,
                              float MWh, String fuelType) {
        return CDEFuelType(currentYear, activeGens, systemGens, MWh, filterGens(activeGens, fuelType),
                filterGens(systemGens, fuelType));
    }


    /**
     * Emission intensity (t CO2-e/MWh of the month's total) of one SPM's share of the recorded generation, before the
     * spot market. activeGens: units of this SPM; systemGens: units of the whole system (all SPMs); gasFuels: pattern
     * of the fuel names that take the recorded gas generation (gas_ocgt_gwh, gas_steam_gwh).
     */
    public float computeGenEmissionIntensity(ArrayList<Generator> activeGens, ArrayList<Generator> systemGens,
                                             java.util.regex.Pattern gasFuels, Date today) {

        Calendar c = Calendar.getInstance();
        c.setTime(today);
        int currentYear = c.get(Calendar.YEAR);

        // Average emmission factors NSW and SA from "existing Generation" tab Snapshots xls. Includes all generation fuel types.
        double emissionsNSW = 0.78; //Steam turbine - Black Coal, also OCGT - Distillate, CCGT - gas,Cogeneration - Natural gas
        double emissionsSA = 0.84; // Steam turbine - Black Coal, OCGT - Distillate, CCGT - gas, Steam turbine - Natural gas

        //Find out the total Emission Factor of all fuel types combined.
        float CDE = 0;

        if (solarRooftopPVGWh > 0.0)
            CDE += CDEFuelType(currentYear, activeGens, systemGens, solarRooftopPVGWh * 1000, "Solar");

        if (solarUtilityGWh > 0.0)
            CDE += CDEFuelType(currentYear, activeGens, systemGens, solarUtilityGWh * 1000, "Solar");

        if (windGWh > 0.0)
            CDE += CDEFuelType(currentYear, activeGens, systemGens, windGWh * 1000, "Wind");
        if (hydroGWh > 0.0)
            CDE += CDEFuelType(currentYear, activeGens, systemGens, hydroGWh * 1000, "Water");
        if (batteryGWh > 0.0)
            CDE += CDEFuelType(currentYear, activeGens, systemGens, batteryGWh * 1000, "Battery");
        //R15: the recorded gas generation goes to every unit whose fuel name matches gasFuels (settings
        //historicGasFuels); before R15 the name had to be exactly "Gas", which no unit of 1969-1998 has ("Gas Pipeline")
        ArrayList<Generator> gasGens = filterGens(activeGens, gasFuels);
        ArrayList<Generator> gasSystemGens = filterGens(systemGens, gasFuels);
        if (gasOcgtGWh > 0.0)
            CDE += CDEFuelType(currentYear, activeGens, systemGens, gasOcgtGWh * 1000, gasGens, gasSystemGens);
        if (gasSteamGWh > 0.0)
            CDE += CDEFuelType(currentYear, activeGens, systemGens, gasSteamGWh * 1000, gasGens, gasSystemGens);
        if (brownCoalGWh > 0.0)
            CDE += CDEFuelType(currentYear, activeGens, systemGens, brownCoalGWh * 1000, "Brown Coal");

        //If no emissions are accounted, it's because we only use renewables onsite and we are not at an generation SPM
        if(CDE == 0.0) return (float)0.0;

        //R15: imports are shared among the SPMs by their share of the system's capacity, so they are counted once
        if (importsGWh > 0.0) {
            double capThis = 0, capSystem = 0;
            for (Generator g : activeGens) capThis += g.getMaxCapacity();
            for (Generator g : systemGens) capSystem += g.getMaxCapacity();
            if (capSystem > 0)
                CDE += ((emissionsNSW + emissionsSA) / 2) * importsGWh * 1000 * (capThis / capSystem);
        }

        //return emissions intensity in tCO2-e/MWh
        return CDE / (totalGWh * 1000);
    }
}


