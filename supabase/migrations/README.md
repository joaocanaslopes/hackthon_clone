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

## Data Quality

Detailed findings and validation limitations are documented in the EucaNutri_Data_Quality_Audit.docx, available in the project's Nextcloud Documentation folder
