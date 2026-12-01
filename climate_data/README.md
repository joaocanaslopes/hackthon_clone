# EucaNutri — Climate Data Extraction & Agro-Ecological Indicators

## Overview

This directory contains the climate data extraction and agro-ecological indicator workflow developed for the EucaNutri Diagnostics project.

The objective is to provide environmental information to support the interpretation of eucalyptus nutritional conditions and investigate factors potentially associated with nutritional deficiencies.

The climate component complements historical field observations, soil and foliar analyses, and spatial information provided by RAIZ/Navigator.

The historical dataset includes **144 monitoring visits** covering the **2019–2025 period**.

## Climate Data Extraction and Agro-Ecological Indicators

Climate data and eco-hydrological indicators were extracted using the Copernicus Climate Data Store API (`cdsapi`) for the geographical sampling locations provided by RAIZ/Navigator.

The documented workflow describes ERA5-Land reanalysis data sampled four times per day: 00:00, 06:00, 12:00 and 18:00 UTC.

**Source verification is pending:** the available `era5_climate_extraction.py` references `reanalysis-era5-single-levels`, which corresponds to ERA5 rather than ERA5-Land. The source dataset and the correspondence between the published script and the documented indicators still require confirmation.

The indicators are intended to characterise temperature, precipitation, atmospheric water demand and soil moisture conditions associated with eucalyptus monitoring locations.

## Data Dimensions and Extracted Variables

### Thermal Regime

- **Mean Annual Temperature (`temp_media_anual`, °C):** Average air temperature over the annual reference period.
- **Absolute Annual Maximum Temperature (`temp_max_absoluta`, °C):** Highest temperature recorded within the annual series.
- **Absolute Annual Minimum Temperature (`temp_min_absoluta`, °C):** Lowest temperature recorded within the annual series.

### Hydrological Influx

- **Total Annual Accumulated Precipitation (`precip_total_anual`, mm):** Annual precipitation derived from accumulated water-equivalent precipitation.

### Atmospheric Demand

- **Potential Evaporation (`evap_potencial_anual`, mm):** Indicator of potential evaporation derived from reanalysis data. Accumulation and sign conventions require verification.

### Soil Moisture Dynamics

- **Volumetric Soil Water Layer 1 (`humidade_solo_l1`, m³/m³):** Soil moisture in the upper 0–7 cm layer.
- **Volumetric Soil Water Layer 2 (`humidade_solo_l2`, m³/m³):** Soil moisture in the 7–28 cm layer.

Calculation methods, temporal aggregation and units require verification against the extraction workflow before scientific interpretation.

## Derived Agro-Climatic Indicators

Three additional indicators were documented to characterise climatic and soil-water conditions.

### 1. Annual Water Balance

**Variable:** `balanco_hidrico_anual`  
**Unit:** mm

Calculated as:

`Annual Precipitation − Annual Potential Evaporation`

This provides an initial approximation of climatic water availability and potential water deficit. It is not a complete soil-water balance model.

### 2. Annual Thermal Amplitude

**Variable:** `amplitude_termica_anual`  
**Unit:** °C

Calculated as:

`Annual Maximum Temperature − Annual Minimum Temperature`

This characterises the annual temperature range and supports the investigation of thermal variability across sampling locations.

### 3. Soil Moisture Gradient

**Variable:** `gradiente_humidade_solo`  
**Unit:** m³/m³

Calculated as:

`Layer 2 Soil Moisture − Layer 1 Soil Moisture`

This represents the difference in volumetric soil moisture between the two upper soil layers and may help characterise vertical moisture variation.

## Spatial and Temporal Characteristics

| Parameter | Description |
|---|---|
| Study period | 2019–2025 |
| Historical monitoring visits | 144 |
| Source climate indicator records | 144 location–year records |
| Historical visit–year matches | 144/144 |
| Hypothetical complete seven-year panel | 1,008 location–year combinations |
| Temporal sampling described in the workflow | 00:00, 06:00, 12:00 and 18:00 UTC |
| Documented source | ERA5-Land, pending confirmation against the script |
| Approximate ERA5-Land resolution | 0.1° (approximately 9 km) |
| Documented spatial assignment | Nearest-neighbour grid-cell matching |

The 144 location–year records correspond to the historical monitoring visits. They are not a complete seven-year panel for every location. A complete panel for 144 distinct locations would contain 1,008 location–year combinations, but that panel is not necessarily required to associate climate conditions with historical visits.

ERA5 and ERA5-Land provide gridded reanalysis estimates rather than direct meteorological measurements at individual eucalyptus plots. The spatial resolution and assignment method must be confirmed against the source dataset and processing implementation.

## Climate Data Coverage and Quality Assessment

The repository climate dataset is available in:

`climate_data/clima_indicadores.csv`

The repository CSV contains **144 location–year records** and **21 empty cells across three records**. The historical analysis reported **144 successful visit–year matches out of 144 monitoring visits**.

The Supabase export of `clima_indicadores_anuais` also returned **144 records**. The export reviewed contained no blank CSV fields, but the repository CSV and Supabase export have not been compared row by row. The difference in missing-value representation should therefore not be treated as resolved.

## Supabase Context View and Current Validation

Climate data are available through Supabase structures that associate indicators with project plots. Read-only SQL checks confirmed the current record counts and the availability of the indicators.

The `public.clima_contexto_parcelas_anuais` view returned **169 plot-linked records for 169 plots**, covering 2019–2025 and associated with **138 distinct climate locations**.

Five indicators were populated in all 169 records: soil moisture at levels L1 and L2, annual precipitation, annual water balance and minimum temperature. All 169 records are classified as preliminary; none is marked as ready for modelling.

The `public.clima_parcelas_associacao` view returned **176 plot–location associations**:

- 137 primary intersection candidates;
- 30 primary nearest-location candidates;
- 2 primary nearest-location associations requiring review;
- 7 non-primary intersection candidates.

The two associations requiring review remain unresolved. The plot–location correspondence is therefore not fully validated.

The `public.ce_contextos_visita` table returned **zero records** in the documented query. The relationship between a visit, its plot and date, and the corresponding climate context has not yet been tested. The availability of plot-level climate data in Supabase does not establish a completed visit-based diagnostic integration.

## Missing Values and Outstanding Checks

The repository CSV's empty cells and the Supabase export require reconciliation. The earlier structural matching confirms that climate records can be associated with historical visits; it does not establish that every variable is complete or scientifically validated.

Further verification is required for:

- The actual year coverage and missing-value distribution in the repository CSV.
- The difference between the repository CSV and the Supabase export.
- Coordinate conversion and matching with the ERA5 or ERA5-Land grid.
- Temperature aggregation and units.
- Precipitation accumulation and conversion to millimetres.
- Potential evaporation accumulation and sign conventions.
- Physical consistency of the derived annual water balance.
- Soil moisture aggregation and interpretation.

The indicators should therefore continue to be treated as preliminary.

## Repository Files

| File | Description |
|---|---|
| `era5_climate_extraction.py` | Climate data extraction and processing code exported from Google Colab. |
| `clima_indicadores.csv` | Preliminary climate and agro-ecological indicators associated with historical monitoring visits. |
| `README.md` | Documentation of the climate workflow, variables, coverage, limitations and integration status. |

The extraction script was moved from `scripts/` to `climate_data/` to keep climate-related components together. The original code was preserved during this relocation.

## Reproducing the Extraction

The extraction workflow uses the Copernicus Climate Data Store API.

The main Python dependencies include:

- `cdsapi`
- `pandas`
- `xarray`
- `netCDF4`

The current script contains Google Colab-specific functionality and should not be assumed to run directly as a standalone Python script without adaptation.

### Copernicus API Configuration

The extraction requires a valid Copernicus API credential. Configure it through the `CDSAPI_KEY` environment variable or an appropriate secret-management mechanism.

Never hard-code credentials in the script or commit them to the repository. Any previously exposed credentials should be revoked or rotated.

## Integration with Historical RAIZ/Navigator Data

Climate indicators are intended to complement the historical database developed by the EucaNutri data engineering team. Historical records include field visits, soil and foliar analyses, visual nutritional assessments and stand characteristics.

### Exploratory Data Integration

An initial exploratory integration associated climate records with the **144 historical monitoring visits**, using location identifiers and monitoring years. The analysis confirmed **144/144 visit–year matches**.

This establishes an initial structural link with the historical observations. It does not constitute a completed visit-based diagnostic integration.

### Supabase and Planned Diagnostic Integration

Supabase now provides a plot-linked climate context view with 169 records. The remaining integration work includes reviewing the two plot–location associations, confirming the climate extraction and calculation methods, and testing the visit–plot–date linkage once visit-context records are available.

Operational integration with QGIS/QField and the GeoPackage, including synchronisation and offline behaviour, remains to be validated.

Potential applications include:

- Associating climate conditions with historical soil and foliar analyses.
- Investigating environmental influences on eucalyptus nutritional status.
- Distinguishing nutritional symptoms from conditions potentially associated with water stress or temperature extremes.
- Supporting the selection of environmental variables for future models.

## Implications for Model Development

Climate indicators are one of five candidate groups of variables for future model development:

1. Leaf nutrient concentrations.
2. Soil properties.
3. Visual diagnosis.
4. Climate indicators.
5. Stand characteristics.

Climate variables may help characterise environmental conditions that influence nutrient availability, nutrient uptake and visible symptoms. The final predictor selection has not yet been defined.

Before modelling, the team must establish the prediction target, evaluate data completeness, validate environmental indicators and prevent data leakage between predictors and target variables. Climate indicators are therefore potential explanatory variables, not validated predictors of nutritional deficiencies.

## Data Quality and Limitations

The climate component has progressed from extraction and exploratory matching to plot-linked context views in Supabase. The following limitations remain:

1. The exact ERA5 or ERA5-Land source must be confirmed.
2. The correspondence between the published script and documented variables requires verification.
3. The 21 empty cells in the repository CSV must be reconciled with the Supabase export.
4. Temporal coverage must be assessed against the intended modelling objective.
5. Precipitation, evaporation and water-balance calculations require methodological validation.
6. Spatial matching must be checked against the original coordinates and reanalysis grid.
7. Two plot–location associations require review.
8. All 169 plot-context records remain preliminary and none is marked as ready for modelling.
9. Visit-context and GeoPackage/QGIS/QField integration remain untested.

Until these checks are completed, the indicators should not be presented as a fully validated climate dataset.

## Future Development

The next development stages will focus on:

- Confirming the climate source dataset and extraction workflow.
- Reconciling the repository CSV with the Supabase export.
- Validating indicator calculations and units.
- Assessing temporal coverage and missing values.
- Reviewing the two plot–location associations.
- Testing the visit–plot–date linkage when visit-context records are available.
- Validating integration with the operational GeoPackage and QGIS/QField workflow.
- Exploring relationships between environmental conditions and nutritional symptoms.

## Data Access and Confidentiality

Climate information is retrieved through the Copernicus Climate Data Store, subject to the applicable access and usage conditions.

The original RAIZ/Navigator records used to identify sampling locations are maintained in the team's restricted Nextcloud workspace.

Confidential plot information and access credentials must not be published in this repository.

## Status

- **Initial climate extraction workflow:** Developed; source verification pending.
- **Repository climate CSV:** 144 location–year records; 21 empty cells remain to be reconciled.
- **Exploratory matching with historical visits:** Completed (144/144).
- **Supabase source indicator table:** 144 records returned; export requires reconciliation with the repository CSV.
- **Supabase plot-context view:** 169 plot-linked records; indicators available, all records preliminary.
- **Plot–location associations:** 169 primary and 7 alternative associations; 2 primary associations require review.
- **Visit-context integration:** Not tested; the context table returned no records.
- **Complete temporal coverage:** Not established as a full seven-year panel.
- **Hydrological indicator validation:** Pending.
- **Source dataset and processing reproducibility:** Pending confirmation.
- **Operational integration with GeoPackage/QGIS/QField:** Pending validation.
- **Additional environmental variables:** Under investigation.
