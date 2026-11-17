# EucaNutri — Supabase Database

## Overview

The EucaNutri database integrates historical nutritional data provided by RAIZ with spatial information from QGIS/QField, supporting the development of a system for identifying potential nutritional deficiencies in eucalyptus.

PostgreSQL/PostGIS, hosted on Supabase, provides the project's relational and geospatial data infrastructure.

## Database Structure

The `eucanutri` schema contains seven tables:

| Table | Description | Records |
|---|---|---:|
| `parcelas_talhoes` | Georeferenced forest plots and attributes | 169 |
| `analises_solo` | Soil laboratory analyses | 144 |
| `analises_folhas` | Foliar laboratory analyses | 190 |
| `fotografias` | Georeferenced photographs | 41 |
| `visitas_verif_carencia` | Field observation records | 4 |
| `diagnose_visual` | Historical visual diagnosis records | 154 |
| `referencia_classes` | Nutritional classification thresholds | 145 |

### Data Relationships

- Forest plots are the central entity, identified by UUIDs generated in QGIS/QField.
- Soil and foliar analyses are linked directly to plots, independently of field visits.
- All 41 photographs are spatially associated with their corresponding plots. Links to diagnostic visits are optional.
- Historical visual diagnoses are maintained separately from field visits.
- Nutritional reference classes support the interpretation of laboratory results.

The dichotomous diagnostic key and automated image recognition are planned functionalities and are not yet operational.

## Data Sources

- **RAIZ:** Historical laboratory analyses, nutritional measurements and visual diagnosis records.
- **QGIS/QField:** Plot identifiers, geometries and field observations.
- **Nextcloud:** Original and processed datasets, GeoPackages and photographs.
- **Supabase:** Consolidated relational and geospatial database.

## Data Quality

The consolidated database has undergone structural and laboratory migration checks, including:

- Record counts, identifier uniqueness and relational integrity.
- Spatial validation and association of all 41 photographs with forest plots.
- Preservation of 144 soil samples, including two distinct samples under historical ID 118.
- Verification of 190 foliar analyses and their plot relationships.
- Comparison of laboratory values and nutritional classifications against the processed RAIZ dataset.

Some original laboratory results contain qualifiers or annotations not fully represented in the numerical database fields. The original source files remain the reference for interpreting these results.

Detailed findings and validation limitations are documented in the [Data Quality Audit](docs/data_quality_audit.md).
