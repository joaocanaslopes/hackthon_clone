### Climate Data Extraction & Agro-Ecological Indicators (ERA5-Land)
Climate data and eco-hydrological indicators were programmatically extracted using the official Copernicus Climate Data Store API (`cdsapi`) for the 144 geographic coordinates included in this study across the 2019–2025 period. 

To ensure high environmental accuracy, data were sourced from the **ERA5-Land land component reanalysis** dataset. A standard synoptic temporal sampling of 6-hour intervals (00:00, 06:00, 12:00, and 18:00 UTC) was adopted to monitor sub-diurnal fluctuations. Missing or null records at strictly coastal boundaries (e.g., specific coordinate clusters experiencing land-sea mask edge effects) were systematically filtered out to secure statistical consistency.

#### Data Dimensions & Extracted Variables:
* **Thermal Regime:** Mean Annual Temperature (`temp_media_anual`, °C), Absolute Annual Maximum Temperature (`temp_max_absoluta`, °C), and Absolute Annual Minimum Temperature (`temp_min_absoluta`, °C).
* **Hydrological Influx:** Total Annual Accumulated Precipitation (`precip_total_anual`, mm) corrected from daily water equivalent accumulation.
* **Atmospheric Demand:** Potential Evaporation (`evap_potencial_anual`, mm), expressing the total water volume that could evaporate under unrestricted water availability.
* **Soil Moisture Dynamics:** Volumetric Soil Water Layer 1 (`humidade_solo_l1`, $m^3 \cdot m^{-3}$, 0–7 cm depth) and Layer 2 (`humidade_solo_l2`, $m^3 \cdot m^{-3}$, 7–28 cm depth).

#### Derived Agro-Climatic Matrices (Calculated Indicators):
1. **Annual Water Balance (`balanco_hidrico_anual`, mm):** Modeled as $Precipitation - Potential\ Evaporation$ to isolate regional drought thresholds and chronic water deficits.
2. **Annual Thermal Amplitude (`amplitude_termica_anual`, °C):** Computed as $Maximum\ Temp - Minimum\ Temp$ to track microclimatic continentality.
3. **Soil Moisture Gradient (`gradiente_humidade_solo`):** Derived as $Layer\ 2\ Moisture - Layer\ 1\ Moisture$ to evaluate vertical water retention profiles and surface drying stress.

* **Data Source:** ERA5-Land reanalysis via Copernicus Climate Data Store (CDS).
* **Resolution:** High-resolution native spatial grid (~0.1° $\approx$ 9 km grid mapping via nearest-neighbor assignment).
