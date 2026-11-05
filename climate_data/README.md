# EucaNutri — Climate Data Extraction & Agro-Ecological Indicators

## Overview

This directory contains the climate data extraction and agro-ecological indicator processing workflow developed for the EucaNutri Diagnostics project.

The objective is to provide environmental information to support the interpretation of eucalyptus nutritional conditions and investigate factors potentially associated with nutritional deficiencies.

The climate component complements the historical field observations, soil analyses, foliar analyses and spatial information provided by RAIZ/Navigator.

The study considers **144 historical monitoring visits** covering the **2019–2025 period**.

## Climate Data Extraction & Agro-Ecological Indicators (ERA5-Land)

Climate data and eco-hydrological indicators were extracted using the Copernicus Climate Data Store API (`cdsapi`) for the geographical sampling locations provided by RAIZ/Navigator.

The documented workflow uses ERA5-Land reanalysis data, with a temporal sampling of four observation times per day: 00:00, 06:00, 12:00 and 18:00 UTC.

**Source verification pending:** The available `era5_climate_extraction.py` references `reanalysis-era5-single-levels`, corresponding to ERA5 rather than ERA5-Land. The exact source dataset and correspondence between the published script and the documented indicators require confirmation.

The climate indicators are intended to characterise temperature, precipitation, atmospheric water demand and soil moisture conditions associated with eucalyptus monitoring locations.

## Data Dimensions & Extracted Variables

### Thermal Regime

- **Mean Annual Temperature (`temp_media_anual`, °C):** Average air temperature over the annual reference period.
- **Absolute Annual Maximum Temperature (`temp_max_absoluta`, °C):** Highest temperature recorded within the annual series.
- **Absolute Annual Minimum Temperature (`temp_min_absoluta`, °C):** Lowest temperature recorded within the annual series.

### Hydrological Influx

- **Total Annual Accumulated Precipitation (`precip_total_anual`, mm):** Annual precipitation derived from accumulated water-equivalent precipitation.

### Atmospheric Demand

- **Potential Evaporation (`evap_potencial_anual`, mm):** Indicator of potential evaporation derived from the reanalysis data, subject to verification of accumulation and sign conventions.

### Soil Moisture Dynamics

- **Volumetric Soil Water Layer 1 (`humidade_solo_l1`, m³/m³):** Soil moisture in the upper 0–7 cm layer.
- **Volumetric Soil Water Layer 2 (`humidade_solo_l2`, m³/m³):** Soil moisture in the 7–28 cm layer.

The calculation methods, temporal aggregation and units require verification against the extraction workflow before scientific interpretation.

## Derived Agro-Climatic Indicators

Three additional indicators were documented to characterise climatic and soil-water conditions.

### 1. Annual Water Balance

**Variable:** `balanco_hidrico_anual`

**Unit:** mm

Calculated as:

`Annual Precipitation − Annual Potential Evaporation`

This indicator provides an initial approximation of climatic water availability and potential water deficit.

It does not represent a complete soil-water balance model.

### 2. Annual Thermal Amplitude

**Variable:** `amplitude_termica_anual`

**Unit:** °C

Calculated as:

`Annual Maximum Temperature − Annual Minimum Temperature`

This indicator characterises the annual temperature range and supports the investigation of thermal variability across sampling locations.

### 3. Soil Moisture Gradient

**Variable:** `gradiente_humidade_solo`

**Unit:** m³/m³

Calculated as:

`Layer 2 Soil Moisture − Layer 1 Soil Moisture`

This indicator represents the difference in volumetric soil moisture between the two upper soil layers and may help characterise vertical moisture variation.

## Spatial and Temporal Characteristics

The documented climate workflow considers the following parameters:

| Parameter | Description |
|---|---|
| Study period | 2019–2025 |
| Historical monitoring visits | 144 |
| Current climate CSV | 144 location-year records |
| Historical visit–year matches | 144/144 |
| Hypothetical complete seven-year panel | 1,008 location-year combinations |
| Missing cells in current CSV | 21 |
| Temporal sampling | 00:00, 06:00, 12:00 and 18:00 UTC |
| Documented source | ERA5-Land, pending confirmation against the script |
| Approximate ERA5-Land resolution | 0.1° (approximately 9 km) |
| Spatial assignment | Nearest-neighbour grid-cell matching, as documented |

ERA5 and ERA5-Land provide gridded reanalysis estimates rather than direct meteorological measurements at individual eucalyptus plots.

The spatial resolution and assignment method must be confirmed against the actual source dataset and processing implementation.

## Climate Data Coverage and Quality Assessment

The preliminary climate dataset is available in:

`climate_data/clima_indicadores.csv`

The current export contains **144 location-year records**, corresponding to the 144 historical monitoring locations considered in the project.

During the exploratory data analysis, the climate records were associated with the RAIZ/Navigator historical dataset using location identifiers and monitoring years.

This resulted in **144 successful visit–year matches out of 144 monitoring visits**.

### Historical Visit Coverage vs. Complete Annual Panel

The historical RAIZ/Navigator dataset contains 144 monitoring visits distributed across 2019–2025.

The current climate CSV contains one location-year record per historical monitoring visit.

A complete seven-year climate panel for 144 distinct locations would contain 1,008 location-year combinations.

However, such a panel is not necessarily required to associate climatic conditions with the historical monitoring visits.

Therefore, the difference between 144 and 1,008 records should not automatically be interpreted as 864 missing observations.

The required temporal coverage depends on the intended analysis and the definition of the climate observation period.

### Missing Values and Outstanding Checks

The current CSV contains **21 empty cells**.

The exploratory matching confirms that climate records can be associated structurally with the historical visits. It does not establish that all climatic variables are complete or scientifically validated.

Further verification is required for:

- The actual year coverage of the exported records.
- Missing values and their distribution across variables.
- Coordinate conversion and matching with the ERA5 grid.
- Temperature aggregation and units.
- Precipitation accumulation and conversion to millimetres.
- Potential evaporation accumulation and sign conventions.
- Physical consistency of the derived annual water balance.
- Soil moisture aggregation and interpretation.

The current indicators should therefore be treated as preliminary.

## Repository Files

| File | Description |
|---|---|
| `era5_climate_extraction.py` | Climate data extraction and processing code exported from Google Colab. |
| `clima_indicadores.csv` | Preliminary climate and agro-ecological indicators associated with historical monitoring visits. |
| `README.md` | Documentation of the climate data workflow, variables, coverage, limitations and planned integration. |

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

Any previously exposed credentials should be revoked or rotated.

### Execution Environment

The available `era5_climate_extraction.py` originated from a Google Colab notebook and includes notebook-specific commands.

It should not be assumed to run directly as a standalone Python script without adaptation.

The exact reproducibility of the published indicators, including evaporation, soil moisture and derived variables, remains to be verified against the available code and source data.

## Integration with Historical RAIZ/Navigator Data

The climate indicators are intended to complement the historical database developed by the EucaNutri data engineering team.

The historical records include field visits, soil analyses, foliar analyses, visual nutritional assessments and stand characteristics.

### Exploratory Data Integration

An initial exploratory integration was completed by associating climate records with the **144 historical monitoring visits**, using location identifiers and monitoring years.

The analysis confirmed 144/144 visit–year matches.

This establishes an initial structural link between the climate indicators and the historical RAIZ/Navigator observations.

However, this matching does not constitute a completed operational database integration.

### Planned Database and Diagnostic Integration

The next development stage will investigate how validated climate indicators can be incorporated into the centralised EucaNutri data architecture.

Potential applications include:

- Associating climate conditions with historical soil and foliar analyses.
- Investigating environmental influences on eucalyptus nutritional status.
- Distinguishing nutritional symptoms from conditions potentially associated with water stress or temperature extremes.
- Supporting the selection of environmental predictors for future models.

**The climate indicators have not yet been confirmed as integrated into the Supabase database or the operational GeoPackage.**

## Implications for Model Development

The exploratory analysis identified climate indicators as one of five candidate groups of variables for future model development:

1. Leaf nutrient concentrations.
2. Soil properties.
3. Visual diagnosis.
4. Climate indicators.
5. Stand characteristics.

Climate variables may help characterise environmental conditions that influence nutrient availability, nutrient uptake and visible symptoms.

However, the final predictor selection has not yet been defined.

Before modelling, the team must establish the prediction target, evaluate data completeness, validate environmental indicators and prevent data leakage between predictors and target variables.

The climate indicators are therefore considered potential explanatory variables rather than validated predictors of nutritional deficiencies.

## Data Quality and Limitations

The climate component has progressed from initial extraction to preliminary exploratory integration.

Nevertheless, the following limitations remain:

1. The exact ERA5 or ERA5-Land source must be confirmed.
2. The correspondence between the published script and all documented variables requires verification.
3. The current CSV contains 21 empty cells.
4. The temporal coverage must be assessed against the intended modelling objective.
5. Precipitation, evaporation and water-balance calculations require methodological validation.
6. Spatial matching must be checked against the original coordinates and reanalysis grid.
7. Operational integration with the centralised database remains pending.

Until these checks are completed, the indicators should not be presented as a fully validated climate dataset.

## Future Development

The next development stages will focus on:

- Validating the climate extraction and indicator calculations.
- Assessing temporal coverage and missing values.
- Investigating additional environmental variables relevant to eucalyptus nutrition.
- Integrating validated climate indicators with historical soil, foliar and field observation data.
- Exploring relationships between environmental conditions and nutritional symptoms.
- Supporting the development of the integrated EucaNutri diagnostic system.

## Data Access and Confidentiality

Climate information is retrieved through the Copernicus Climate Data Store, subject to the applicable access and usage conditions.

The original RAIZ/Navigator records used to identify sampling locations are maintained in the team's restricted Nextcloud workspace.

Confidential plot information and access credentials must not be published in this repository.

## Status

- **Initial climate extraction workflow:** Developed.
- **Preliminary climate indicators:** Available.
- **Exploratory matching with historical visits:** Completed (144/144).
- **Complete temporal coverage:** Not yet established.
- **Hydrological indicator validation:** Pending.
- **Source dataset and processing reproducibility:** Pending confirmation.
- **Operational integration with Supabase/GeoPackage:** Not yet completed.
- **Additional environmental variables:** Under investigation.
