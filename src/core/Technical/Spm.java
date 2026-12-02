// Uses sim.engine from MASON to schedule the SPMs.

package core.Technical;

import core.Relationships.ActorAssetRelationship;
import core.Gr4spSim;
import core.Relationships.Arena;
import core.Relationships.Bid;
import sim.engine.*;

import java.util.*;


public class Spm implements Steppable, Asset, java.io.Serializable  {
    private static final long serialVersionUID = 1;

    private int id;
    //For the Technical layout
    //Generators
    private ArrayList<Generator> generators;

    //Contained SPMs
    private ArrayList<Spm> spms_contained;

    //Distribution Network
    private ArrayList<NetworkAssets> network_assets;

    //Storage
    private ArrayList<Storage> storages;
    private boolean hasStorage;

    //Interface: Connection Point
    private ArrayList<ConnectionPoint> spm_interface;
    //For the societal layout

    //Some performance metrics
    //Efficiency
    private double efficiency;

    //Generation metrics
    private double genAvailable; //generation available in the SPM (in and off spot)
    private double genEmissionIntensityIndex; //emissions from the SPM

    //Visualization Parameters
    public double diameter;

    //Indicators
    public double currentEmissions; //operational emissions

    //Ownerships
    //TODO: add list of owners

    ArrayList<ActorAssetRelationship> assetRelationships;


    public Spm(int id, ArrayList<Spm> spms_contained, ArrayList<Generator> generators, ArrayList<NetworkAssets> network_assets, ArrayList<Storage> storages, ArrayList<ConnectionPoint> spm_interface) {
        this.id = id;
        this.spms_contained = spms_contained;
        this.generators = generators;
        this.network_assets = network_assets;
        this.hasStorage = (storages.isEmpty() == false);
        this.storages = storages;
        this.spm_interface = spm_interface;
        this.diameter = 50.0;
        this.assetRelationships = new ArrayList<>();

        this.currentEmissions = 0;

        this.genAvailable = 0;
        this.genEmissionIntensityIndex = 0;

    }


    //Get currently active generators in 1 array, this is used before the spot market
    public void getActiveGensThisSPM(Date today, ArrayList<Generator> gens) {
        for (Generator g : generators) {
            //Has started today or earlier?
            if (g.getStart().before(today) || g.getStart().equals(today)) {
                //Has not finished operations?
                if (g.getEnd().after(today)) {
                        gens.add(g);
                }
            }
        }
    }


    //Get currently active generators in 1 list, used before spot market
    public void getActiveGensAllSPM(Date today, ArrayList<Generator> gens) {

        getActiveGensThisSPM(today, gens);

        //Recursively get active generators contained in SPM
        for (Spm scontained : spms_contained) {
            scontained.getActiveGensAllSPM(today, gens);
        }
    }

    //Calculates recursively the network losses from Generation to Consumer through each level of SPM traversed
    public double computeRecursiveNetworksLosses(Spm spm) {
        double networkLoss = 0.0;

        //Compute average loss across networks of current SPM
        if (spm.network_assets.size() > 0) {
            for (NetworkAssets n : spm.network_assets) {
                networkLoss += n.getGridLosses();
            }
            networkLoss /= spm.network_assets.size();
        }
        //Sum the (avg, if contains more than 1 spm as a direct child) Network Losses of Contained SPMs
        //Each level of SPM is averaged, but each network loss of an SPM is summed
        if (spm.spms_contained.size() > 0) {
            for (Spm s : spm.spms_contained) {
                networkLoss += spm.computeRecursiveNetworksLosses(s);
            }
        }

        return networkLoss;
    }

    //Calculates the network losses of current SPM
    public double computeNetworksLosses(Date today) {
        double networkLoss = 0.0;

        //Mean loss over the network assets active on this date. 24 Nov 2026: the sum used to be divided by all the
        //SPM's assets, retired owners included (transmission: 2 active of 12 rows, 10 % read as 1.7 %)
        int active = 0;
        for (NetworkAssets n : network_assets) {
            //Has started today or earlier, and has not finished operations?
            if ((n.getStart().before(today) || n.getStart().equals(today)) && n.getEnd().after(today)) {
                networkLoss += n.getGridLosses();
                active++;
            }
        }
        if (active > 0) networkLoss /= active;

        return networkLoss;
    }

    //Recursively get Total available Generation in each spm contained in this SPM
    public double getTotalGenerationInSPMs() {

        double totalGeneration = this.getGenAvailable();

        for (Spm scontained : spms_contained) {
            totalGeneration += scontained.getTotalGenerationInSPMs();
        }

        return totalGeneration;
    }

    //Recursively normalize each contained SPM with Total Capacity
    public void normalizeEmissionIntensityIndexRecursively(double totalCapacity) {
        this.genEmissionIntensityIndex /= totalCapacity;

        for (Spm scontained : spms_contained) {
            scontained.normalizeEmissionIntensityIndexRecursively(totalCapacity);
        }
    }

    /**
     * If spot market has started, combine emissions intensity from spot and out of spot, normalized by total capacity used.
     * Compute emissionIntensity based on Merit Order bids in Spot Market
     *
     * @param state
     * @param gensInSpmActive
     */
    public void computeCDEIISpotMarket(SimState state, ArrayList<Generator> gensInSpmActive) {
        Gr4spSim data = (Gr4spSim) state;

        /**
         * In SPOT
         */
        double totalGenerationInSpot = 0.0;
        double CDEInSpot = 0.0;

        Calendar c = Calendar.getInstance();
        c.setTime(data.getCurrentSimDate());
        int currentYear = c.get(Calendar.YEAR);

        //Get Arena from Gr4spSim
        Arena a = data.getArenaByName("spot");

        //Compute capacity from successful bidders from THIS SPM .
        /**
         * Primary Spot
         * */
        for (Generator g : gensInSpmActive) {
                if( ! g.getInPrimaryMarket() ) continue;

            //Total MWh generated by a generator in this SPM  *  its emmission intensity
            CDEInSpot += g.getMonthlyGeneratedMWh() * g.getEmissionsFactor(currentYear);
            totalGenerationInSpot += g.getMonthlyGeneratedMWh();

        }
        /**
         * Secondary Spot
         * */
        if( currentYear < data.settings.getBaseYearConsumptionForecast() ) {
            if (data.settings.existsMarket("secondary")) {
                for (Generator g : gensInSpmActive) {
                    if (!g.getInSecondaryMarket()) continue;

                    //Total MWh generated by a generator in this SPM  *  its emmission intensity
                    CDEInSpot += g.getMonthlyGeneratedMWh() * g.getEmissionsFactor(currentYear);
                    totalGenerationInSpot += g.getMonthlyGeneratedMWh();

                }
            }
        }else{
            if (data.settingsAfterBaseYear.existsMarket("secondary")) {
                for (Generator g : gensInSpmActive) {
                    if (!g.getInSecondaryMarket()) continue;

                    //Total MWh generated by a generator in this SPM  *  its emmission intensity
                    CDEInSpot += g.getMonthlyGeneratedMWh() * g.getEmissionsFactor(currentYear);
                    totalGenerationInSpot += g.getMonthlyGeneratedMWh();

                }
            }
        }
        /**
         * Out SPOT
         */

        //Get the emission factor of generators within THIS spm OUT spot market
        double totalGenerationOutSpot = 0.0;
        double CDEOffSpot = 0.0;

        //It uses the same available capacity (capacity factors) used by bidders in markets
        for (Generator g : gensInSpmActive) {
            if( g.getInPrimaryMarket() || g.getInSecondaryMarket() ) continue;

            CDEOffSpot += g.getMonthlyGeneratedMWh() * g.getEmissionsFactor(currentYear);
            totalGenerationOutSpot += g.getMonthlyGeneratedMWh();
        }

        //Normalize using the total capacity
        this.genAvailable = totalGenerationInSpot + totalGenerationOutSpot;

        //CDE (not normalized yet - see function normalizeEmissionIntensityIndexRecursively() )
        this.genEmissionIntensityIndex = CDEInSpot + CDEOffSpot;
    }

    /**
     * Computes Indicators and starts with recursion level 0 by default
     *
     * @param state
     * @param consumption
     */
    public void computeIndicators(SimState state, double consumption) {
        computeIndicators(state, consumption, 0);
    }

    /**
     * Recursive computation of indicators
     *
     * @param state
     * @param consumption
     * @param recursionLevel
     */
    public void computeIndicators(SimState state, double consumption, int recursionLevel) {
        computeIndicators(state, consumption, recursionLevel, null);
    }

    /**
     * systemGens: the units active today in this SPM and every SPM it contains, collected once at the top of the
     * recursion (recursionLevel 0) and passed down (R15, 2 Dec 2026).
     */
    private void computeIndicators(SimState state, double consumption, int recursionLevel,
                                   ArrayList<Generator> systemGens) {
        Gr4spSim data;
        data = (Gr4spSim) state;

        Date today = data.getCurrentSimDate();

        /**
         * Get the emission factor of generators
         */

        //If spot hasn't started, get historic information of generation per fuel type using all generators
        if (data.getStartSpotMarketDate().after(today)) {

            if (systemGens == null) {
                systemGens = new ArrayList<Generator>();
                this.getActiveGensAllSPM(today, systemGens);
            }

            ArrayList<Generator> activeGens = new ArrayList<Generator>();

            //Get Active gens in this SPM
            this.getActiveGensThisSPM(today, activeGens);

            //R15 (2 Dec 2026): each fuel's recorded generation is shared among that fuel's units of the whole system
            //by nameplate capacity (Generation.CDEFuelType), so this SPM's term holds only its own units' share and
            //each fuel is counted once over the SPMs. Before R15 each SPM took the whole of every fuel it holds,
            //scaled by its share of the capacity of all fuels below it (C(this SPM) / C(this SPM and below)), which
            //counted brown coal at SPM 9 and again at SPM 5.

            //compute Emission Factor t-CO2/MWh from historic generation contributions
            Generation genData = data.getMonthly_generation_register().get(today);

            this.genEmissionIntensityIndex = genData.computeGenEmissionIntensity(activeGens, systemGens,
                    data.settings.getHistoricGasFuelsPattern(), today);

        } else {

            ArrayList<Generator> gensInSpmActive = new ArrayList<Generator>();

            //Get Active gens In/Out spot market in this SPM
            this.getActiveGensThisSPM(today, gensInSpmActive);

            //If spot market has started, combine emissions intensity from spot and out of spot, normalized by total capacity used
            //Compute emissionIntensity based on Merit Order bids in Spot Market
            this.computeCDEIISpotMarket(data, gensInSpmActive);

        }


        //Compute network losses
        //Sourced losses per SPM level (networkLossesFile) when set, otherwise the SPM's network assets
        double networkLosses = data.getNetworkLoss(this.id, today, computeNetworksLosses(today));

        //Base Case, when an SPM doesn't contain any other SPM but contains generators
        this.genEmissionIntensityIndex = (1 / (1 - networkLosses)) * this.genEmissionIntensityIndex;

        //Recursion through SPMs

        for (Spm s_inside : spms_contained) {
            s_inside.computeIndicators(state, consumption, recursionLevel + 1, systemGens);
            this.genEmissionIntensityIndex += (1 / (1 - networkLosses)) * s_inside.getGenEmissionIntensityIndex();
        }

        //When recursion has finished, compute normalized CDEII
        if (recursionLevel == 0) {

            //If spot has not started, The historic data is already normalized with the total generation
            if (data.getStartSpotMarketDate().after(today)) {
                //Direct Operational Generators Emissions = Generated E * EmissionIntensityIndex (CDEIII)
                //Emission factor t-CO2/MWh * consumption in MWh
                this.currentEmissions = consumption * this.getGenEmissionIntensityIndex();
            }else{
                //If spot has started, normalize the EmissionIntensityIndex
                double totalGeneration = this.getTotalGenerationInSPMs();
                this.normalizeEmissionIntensityIndexRecursively(totalGeneration);
                //Direct Operational Generators Emissions = Generated E * EmissionIntensityIndex (CDEIII)
                //Emission factor t-CO2/MWh * consumption in MWh
                this.currentEmissions = consumption * this.getGenEmissionIntensityIndex();
            }



        }

    }


//    Get the emission factor of all genereators (This and contained SPM)
//    ArrayList<Generator> activeGensAllSPM = this.getActiveGensAllSPM(today);
//    double emissionFactorAllGenerators = genData.computeGenEmissionIntensity(activeGensAllSPM);


    @Override
    public double diameter() {
        return diameter;
    }

    @Override
    public String toString() {
        return "Spm [id=" + id + ", spms_contained=" + spms_contained + ", generators=" + generators + ", network_assets=" + network_assets + ", storages=" + storages
                + ", hasStorage=" + hasStorage + ", spm_interface=" + spm_interface +
                "efficiency=" + efficiency + "]";
    }

    @Override
    public void addAssetRelationship(ActorAssetRelationship newAssetRel) {
        this.assetRelationships.add(newAssetRel);
    }

    public double getGenAvailable() {
        return genAvailable;
    }

    public double getGenEmissionIntensityIndex() {
        return genEmissionIntensityIndex;
    }

    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }

    public ArrayList<Spm> getSpms_contained() {
        return spms_contained;
    }

    public void setSpms_contained(ArrayList<Spm> spms_contained) {
        this.spms_contained = spms_contained;
    }

    public ArrayList<Generator> getGenerators() {
        return generators;
    }


    public void setGenerators(ArrayList<Generator> generators) {
        this.generators = generators;
    }

    public void addGenerator(Generator generator) {
        this.generators.add(generator);
    }

    public boolean isHasStorage() {
        return hasStorage;
    }


    public void setHasStorage(boolean hasStorage) {
        this.hasStorage = hasStorage;
    }


    public double getEfficiency() {
        return efficiency;
    }


    public void setEfficiency(double efficiency) {
        this.efficiency = efficiency;
    }

    public static long getSerialversionuid() {
        return serialVersionUID;
    }


    public void step(SimState state) {
        Gr4spSim data = (Gr4spSim) state;

        Date today = data.getCurrentSimDate();


    }

}
    
