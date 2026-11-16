# EucaNutri — Supabase Database

## Overview

This directory contains the SQL migrations and documentation for the EucaNutri PostgreSQL database hosted on Supabase.

The database consolidates forest plots, soil and foliar analyses, field visits, photographs, nutritional reference classes, and historical visual diagnoses from RAIZ and QGIS/QField sources.

## Database schemas

- `eucanutri` — Target schema for the consolidated EucaNutri database.
- `public` — Legacy and shared project objects. Migration 15 removes the listed EucaNutri legacy tables while retaining the climate tables and `v_*` views.
- `eucanutri_staging` — Temporary import schema used by some historical migration scripts. It is not present in the active Supabase database.

## Current Supabase status

The Supabase SQL Editor connection was confirmed on 2026-11-16. The database is `postgres`, the active role is `postgres`, and the `eucanutri` schema exists.

The `eucanutri` schema contains these seven tables:

- `analises_folhas`
- `analises_solo`
- `diagnose_visual`
- `fotografias`
- `parcelas_talhoes`
- `referencia_classes`
- `visitas_verif_carencia`

The `eucanutri_staging` schema is not present in the active Supabase database.

## Final data model

| Table | Purpose |
|---|---|
| `parcelas_talhoes` | Forest plots, identifiers, attributes, and geometry in EPSG:3763. |
| `analises_solo` | Individual soil samples linked directly to forest plots. |
| `analises_folhas` | Individual foliar samples linked directly to forest plots. |
| `visitas_verif_carencia` | Field visits using the EucaNutri dichotomous diagnostic key. |
| `fotografias` | Georeferenced photographs linked to visits and, where available, plots. |
| `referencia_classes` | Nutritional classification thresholds. |
| `diagnose_visual` | Historical RAIZ visual diagnosis records. |

The long-format tables `resultados_solo` and `resultados_folhas` are removed by migration 12. Laboratory qualifiers and original result text remain in the source GeoPackages and Excel files.

Soil and foliar analyses are linked to plots, not to diagnostic visits. Historical sample identifiers are retained for traceability. Historical ID 118 contains two distinct soil samples, numbered 1 and 2.

## Migration sequence

The migration files document the database build in numeric order. Migrations that read from staging require their source layers to be reimported before they can be run again.

| File | Purpose |
|---|---|
| `01_create_eucanutri_schema.sql` | Creates the `eucanutri` schema. |
| `02_create_core_tables.sql` | Creates `parcelas_talhoes`, `analises_solo`, and the long-format table `resultados_solo`. |
| `03_create_remaining_tables.sql` | Creates foliar analyses and results, field visits, photographs, reference classes, and historical visual diagnoses. |
| `04_migrate_parcelas.sql` | Migrates 169 plots from 175 source records, excluding six duplicate plot records. Requires its source tables in `eucanutri_staging`. |
| `05_migrate_soil_analyses.sql` | Loads 144 wide soil-analysis records from the 16 November 2026 GeoPackage data. Preserves the sample IDs and both samples for historical ID 118. The source rows are embedded in the migration; it does not require staging. |
| `06_migrate_foliar_analyses.sql` | Copies 190 foliar samples and 2,050 long-format results. Requires its source tables in `eucanutri_staging`. |
| `07_migrate_reference_classes.sql` | Copies 145 nutritional reference classes from staging. |
| `08_migrate_visual_diagnosis.sql` | Copies 154 historical visual diagnosis records from staging. |
| `09_migrate_field_visits.sql` | Copies four field visits using the diagnostic key from staging. |
| `10_migrate_photos.sql` | Copies 41 photographs and their point geometries from staging. |
| `11_drop_soil_columns_not_in_geopackage.sql` | Removes soil-analysis columns absent from the GeoPackage after checking they contain no values. |
| `12_drop_long_results_tables.sql` | Removes `resultados_solo` and `resultados_folhas` from the final schema. |
| `13_fix_region_tags_valley.sql` | Changes 36 visual diagnosis region values from `Tagus Valley and Sado` to `Tagus Valley`. |
| `14_regions_in_portuguese.sql` | Changes visual diagnosis region names to Portuguese, matching the plot table. |
| `15_drop_legacy_public_tables.sql` | Removes the listed legacy EucaNutri tables and functions from `public` and drops the `privado` schema. |
| `16_service_role_read_eucanutri.sql` | Grants read access to `service_role` on the `eucanutri` schema. |

## Staging and migration replay

The `eucanutri_staging` schema was used as a temporary source for migrations 04 and 06–10 and has since been removed.

Its removal does not remove data already migrated to `eucanutri`. The final `eucanutri` tables do not depend on the staging schema for normal use.

Migrations 04 and 06–10 cannot be replayed in the current database unless their source tables are restored from the original GeoPackages. The source layers must be reimported into staging before those migrations are run again.

Do not rerun migrations against tables that already contain migrated data. The pre-migration checks are designed to stop when target tables are not empty.

## Data preservation and validation

- Copy migrations preserve source data and include validation checks where applicable.
- QGIS plot IDs are preserved.
- Soil and foliar samples retain their historical origin IDs and sample numbers.
- The two soil samples associated with historical ID 118 are stored as separate records.
- Spatial data uses EPSG:3763.
- Long-format laboratory results are not part of the final Supabase schema; original qualifiers and text values are retained in the source files.

## Legacy data exclusions

Migration 15 removes the following legacy tables from `public`: `parcelas_talhoes`, `visita`, `amostra_solo`, `amostra_folha`, `diagnose_visual`, `referencia_classes`, `foto`, and `historico`.

As documented in that migration, legacy photo, visit, and history records are not fully represented in the EucaNutri target tables. The climate tables, `catalogo_condicoes_externas`, `matriz_decisao_imagem`, and `v_*` views are retained.

## Credentials

The repository `.gitignore` excludes `.env`. Keep database passwords and connection strings in local environment variables or other secure configuration, and never commit them to the repository.
