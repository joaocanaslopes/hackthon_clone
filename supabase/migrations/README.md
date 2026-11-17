# EucaNutri — Supabase Database

## Overview

This directory contains the database migrations and technical documentation for the EucaNutri project.

The database consolidates historical nutritional data provided by RAIZ with spatial information from QGIS/QField, supporting the development of a system for identifying potential nutritional deficiencies in eucalyptus.

PostgreSQL/PostGIS, hosted on Supabase, provides the project's relational and spatial database infrastructure.

## Database structure

The `eucanutri` schema contains seven tables:

| Table | Description | Records |
|---|---|---:|
| `parcelas_talhoes` | Georeferenced forest plots and attributes | 169 |
| `analises_solo` | Soil laboratory analyses linked to plots | 144 |
| `analises_folhas` | Foliar laboratory analyses linked to plots | 190 |
| `fotografias` | Georeferenced photographs linked to plots | 41 |
| `visitas_verif_carencia` | Field observation records | 4 |
| `diagnose_visual` | Historical RAIZ visual diagnosis records | 154 |
| `referencia_classes` | Nutritional classification thresholds | 145 |

### Data relationships

- Forest plots are the central entity.
- Soil and foliar analyses are linked directly to plots, not to field visits.
- All 41 existing photographs have been associated with their respective plots through spatial matching.
- Photographs may optionally be linked to diagnostic visits.
- Historical visual diagnoses remain separate from field visits.

The dichotomous diagnostic key and automated image recognition are planned functionalities and are not yet operational.

## Data sources

- **RAIZ:** Original laboratory analyses and historical nutritional information.
- **QGIS/QField:** Plot identifiers, geometries and field observations.
- **Nextcloud:** Original datasets, processed Excel files, GeoPackages and photographs.
- **Supabase:** Consolidated relational and spatial database.

## Data quality

The database has undergone structural and laboratory migration checks, including:

- Record counts, identifier uniqueness and relational integrity.
- Spatial association of all 41 photographs with forest plots.
- Preservation of 144 soil samples, including two distinct samples under historical ID 118.
- Verification of 190 foliar analyses.
- Comparison of laboratory values and nutritional classifications with the processed RAIZ dataset.

Some original laboratory results contain qualifiers or annotations that are not fully represented in the numerical database fields. The original Excel files remain the reference for interpreting these results.

Detailed findings are documented in [Data Quality Audit](docs/data_quality_audit.md).

## Repository structure

- `migrations/` — SQL files documenting database creation and migration.
- `docs/` — Database-specific technical documentation.
- `README.md` — Overview of the current database.

The historical `eucanutri_staging` schema is no longer present. The final database contains seven tables, without the intermediate long-format laboratory result tables.
