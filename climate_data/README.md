# EucaNutri — Climate Data Extraction & Agro-Ecological Indicators

## Overview

This directory contains the climate data extraction and agro-ecological indicator processing workflow developed for the EucaNutri Diagnostics project.

The objective is to provide environmental information that can support the interpretation of eucalyptus nutritional conditions and the investigation of factors potentially associated with nutritional deficiencies.

The climate component is intended to complement historical field observations, soil analyses, foliar analyses and spatial information provided by RAIZ/Navigator.

The initial study covers **144 geographic sampling locations** and the **2019–2025 period**.

## Climate Data Extraction & Agro-Ecological Indicators (ERA5-Land)

Climate data and eco-hydrological indicators were programmatically extracted using the official Copernicus Climate Data Store API (`cdsapi`) for the 144 geographic coordinates included in this study and the 2019–2025 period.

**Current coverage requires validation:** `clima_indicadores.csv` contains 144 location-year rows for 144 locations, not the full 1,008-row panel expected from 144 locations × 7 years. The file also has 21 empty cells. Treat it as an incomplete export until the location/year combinations, missing values, and coordinates have been reconciled.

Data were documented as originating from the **ERA5-Land land component reanalysis** dataset. The extraction workflow uses a temporal sampling of 6-hour intervals (00:00, 06:00, 12:00, and 18:00 UTC).

Although coastal-boundary nulls were intended to be filtered, the current export still contains empty cells and must be checked before interpreting the indicators.

**Source verification pending:** The available extraction script references `reanalysis-era5-single-levels`, corresponding to ERA5 rather than ERA5-Land. The exact data source and correspondence between the published script and the complete set of indicators require confirmation.

## Data Dimensions & Extracted Variables

### Thermal Regime

- **Mean Annual Temperature (`temp_media_anual`, °C):** Average air temperature over the reference period.
- **Absolute Annual Maximum Temperature (`temp_max_absoluta`, °C):** Highest recorded temperature within the annual series.
- **Absolute Annual Minimum Temperature (`temp_min_absoluta`, °C):** Lowest recorded temperature within the annual series.

### Hydrological Influx

- **Total Annual Accumulated Precipitation (`precip_total_anual`, mm):** Annual precipitation derived from accumulated water-equivalent precipitation.

### Atmospheric Demand

- **Potential Evaporation (`evap_potencial_anual`, mm):** Indicator of atmospheric evaporative demand under the assumptions of the source dataset and processing methodology.

### Soil Moisture Dynamics

- **Volumetric Soil Water Layer 1 (`humidade_solo_l1`, m³/m³):** Soil moisture in the upper 0–7 cm layer.
- **Volumetric Soil Water Layer 2 (`humidade_solo_l2`, m³/m³):** Soil moisture in the 7–28 cm layer.

The calculation methods, temporal aggregation and units require verification against the extraction workflow before these variables are used in scientific analyses.

## Derived Agro-Climatic Indicators

Three additional indicators were documented to characterise climatic and soil-water conditions.

### 1. Annual Water Balance

**Variable:** `balanco_hidrico_anual`

**Unit:** mm

Calculated as:

`Annual Precipitation − Annual Potential Evaporation`

This indicator is intended to provide an initial approximation of climatic water availability and potential water deficit.

It is not a complete soil-water balance model.

### 2. Annual Thermal Amplitude

**Variable:** `amplitude_termica_anual`

**Unit:** °C

Calculated as:

`Annual Maximum Temperature − Annual Minimum Temperature`

This indicator characterises the annual temperature range and may support the investigation of thermal variability across sampling locations.

### 3. Soil Moisture Gradient

**Variable:** `gradiente_humidade_solo`

Calculated as:

`Layer 2 Soil Moisture − Layer 1 Soil Moisture`

This indicator represents the difference in volumetric soil moisture between the two upper soil layers and may help characterise vertical moisture variation.

## Spatial and Temporal Characteristics

The documented climate workflow uses the following parameters:

| Parameter | Description |
|---|---|
| Study period | 2019–2025 |
| Sampling locations | 144 |
| Expected complete panel | 1,008 location-year records |
| Current CSV coverage | 144 records |
| Missing cells | 21 |
| Temporal sampling | 00:00, 06:00, 12:00 and 18:00 UTC |
| Documented source | ERA5-Land, pending confirmation against the script |
| Approximate ERA5-Land resolution | 0.1° (approximately 9 km) |
| Spatial assignment | Nearest-neighbour grid-cell matching, as documented |

The spatial resolution and assignment method must be confirmed against the actual source dataset and processing implementation.

ERA5 and ERA5-Land provide gridded reanalysis estimates rather than direct measurements at individual eucalyptus plots.

## Repository Files

| File | Description |
|---|---|
| `era5_climate_extraction.py` | Climate data extraction and processing code exported from Google Colab. |
| `clima_indicadores.csv` | Preliminary climate and agro-ecological indicators for the historical sampling locations. |
| `README.md` | Documentation of the climate data workflow, variables, limitations and planned integration. |

The extraction script was moved from `scripts/` to `climate_data/` to keep the climate-related components together.

The original code was preserved during this relocation.

## Reproducing the Extraction

The extraction workflow uses the Copernicus Climate Data Store API.

The main Python dependencies include:

- `cdsapi`
- `pandas`
- `xarray`
- `netCDF4`

The current script also contains Google Colab-specific functionality.

### Copernicus API Configuration

The extraction requires a valid Copernicus API credential.

Configure the credential through the `CDSAPI_KEY` environment variable or an appropriate secret-management mechanism.

Never hard-code credentials in the script or commit them to the repository.

### Execution Environment

The available `era5_climate_extraction.py` originated from a Google Colab notebook and includes notebook-specific commands.

It should not be assumed to run directly as a standalone Python script without adaptation.

The exact reproducibility of the published indicators, including evaporation, soil moisture and derived variables, remains to be verified against the available code and source data.

## Integration with Historical RAIZ/Navigator Data

The climate indicators are intended to complement the historical database developed by the EucaNutri data engineering team.

The historical records include:

- Field visits and plot information.
- Soil analyses.
- Foliar analyses.
- Visual nutritional assessments.
- Spatial information associated with sampling locations.

The planned integration will associate climatic variables with the corresponding plots and observation periods.

This will support exploratory analysis of how environmental conditions may influence eucalyptus nutritional status or contribute to symptoms that resemble nutritional deficiencies.

The integration with the centralised PostgreSQL/Supabase database and the complete diagnostic application remains under development.

## Data Quality and Limitations

The current climate indicators should be considered preliminary.

The main outstanding validation requirements are:

1. Confirming the exact ERA5 or ERA5-Land source dataset.
2. Verifying that the extraction script reproduces all documented variables and derived indicators.
3. Reconciling the 144 available location-year records with the expected 1,008 records.
4. Investigating the 21 empty cells in the current CSV.
5. Validating temperature, precipitation, evaporation and soil moisture aggregation methods.
6. Confirming spatial matching between sampling coordinates and climate grid cells.
7. Checking temporal correspondence between climatic indicators and historical field observations.

Until these checks are completed, the indicators should not be presented as a fully validated climate dataset.

## Future Development

The next development stages will focus on:

- Completing and validating the climate data coverage.
- Investigating additional environmental variables relevant to eucalyptus nutrition.
- Integrating climate indicators with the historical soil, foliar and field observation datasets.
- Exploring potential relationships between environmental conditions and nutritional symptoms.
- Supporting the development of the integrated EucaNutri diagnostic system.

## Data Access and Confidentiality

Climate information is retrieved through the Copernicus Climate Data Store, subject to the applicable access and usage conditions.

The original RAIZ/Navigator records used to identify sampling locations are maintained in the team's restricted Nextcloud workspace.

Confidential plot information and access credentials must not be published in this repository.

## Status

- **Initial climate extraction workflow:** Developed.
- **Preliminary climate indicators:** Available.
- **Complete spatial and temporal coverage:** Not yet validated.
- **Source dataset and processing reproducibility:** Pending confirmation.
- **Integration with historical RAIZ/Navigator data:** In development.
- **Additional environmental variables:** Under investigation.
