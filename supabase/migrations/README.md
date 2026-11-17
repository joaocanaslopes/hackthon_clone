# EucaNutri — Supabase Database

## Overview

This directory contains the database schema definitions, migration scripts, and technical documentation for the EucaNutri project.

The database integrates historical nutritional information provided by RAIZ with spatial data managed through QGIS/QField, supporting the development of a system for identifying potential nutritional deficiencies in eucalyptus.

PostgreSQL/PostGIS, hosted on Supabase, provides the relational and spatial data infrastructure.

## 1. Database architecture

The consolidated project database is maintained in the `eucanutri` schema and contains seven tables.

| Table | Purpose |
|---|---|
| `parcelas_talhoes` | Forest plots, attributes, QGIS identifiers, and spatial geometries |
| `analises_solo` | Historical soil laboratory samples |
| `analises_folhas` | Historical foliar laboratory samples |
| `fotografias` | Georeferenced photographs associated with forest plots |
| `visitas_verif_carencia` | Field observation records and supporting diagnostic information |
| `diagnose_visual` | Historical visual diagnosis records provided by RAIZ |
| `referencia_classes` | Nutritional classification thresholds |

### Data relationships

Forest plots constitute the central entity.

- Soil and foliar analyses are linked directly to plots, independently of diagnostic visits.
- Photographs are associated with plots and may optionally be associated with field visits.
- Field visits are linked to plots.
- Historical visual diagnoses remain separate from new field observations.
- Nutritional reference classes support the interpretation of laboratory measurements.

The dichotomous diagnostic key is a planned component of the EucaNutri application and has not yet been implemented as an operational diagnostic workflow.

## 2. Data sources

**RAIZ:** Original laboratory analyses, nutritional measurements, historical observations, and reference information.

**QGIS/QField:** Forest plot identifiers, geometries, geographical attributes, and field records.

**Nextcloud:** Original and processed project datasets, including Excel files, GeoPackages, and photographic resources.

**Supabase:** Consolidated relational and spatial data used by the project.

The original datasets remain the reference for interpreting historical measurements and investigating data transformations.

## 3. Current data status

The following record counts and relationships were verified during the migration audit.

| Dataset | Records | Verification |
|---|---:|---|
| Forest plots | 169 | Unique plot identifiers and geometries |
| Soil analyses | 144 | Unique sample identifiers and valid plot references |
| Foliar analyses | 190 | Unique sample identifiers and valid plot references |
| Photographs | 41 | All associated with plots through verified spatial matching |
| Field visits | 4 | Valid plot references |
| Historical visual diagnoses | 154 | Unique identifiers |
| Nutritional reference classes | 145 | Unique identifiers and complete required classification fields |

The original plot dataset contained 175 records. Six duplicate plot records were excluded from the consolidated dataset while preserving the selected QGIS identifiers.

Historical soil identifier 118 represents two distinct samples, which are maintained as separate records.

These results establish the verified structural integrity of the consolidated records. They do not constitute independent certification of laboratory measurements.

## 4. Data quality and laboratory interpretation

Data quality checks cover record counts, identifier uniqueness, plot relationships, spatial correspondence, historical sample identification, and comparisons with the processed RAIZ laboratory datasets.

Laboratory classifications were compared with the processed dataset, including N, P, K, and B. Specific detection-limit classifications for phosphorus and potassium were also assessed against the available nutritional reference thresholds.

The database stores numerical measurements and nutritional classes. However, certain original laboratory results contain qualifiers or annotations, such as `<5`, `<0.5`, `s/r`, and `129.8*`, which are not fully represented in the consolidated numerical fields.

These results require consultation of the original source files before quantitative interpretation. Detection limits must not be treated automatically as exact measured concentrations.

Detailed findings, verified results, and remaining limitations are documented in:

`docs/data_quality_audit.md`

## 5. Migration history

Database changes are documented in the numbered SQL files under `migrations/`.

The migration history covers schema creation, table definitions, spatial and laboratory data loading, structural simplification, region standardization, legacy object removal, and access permissions.

The final schema contains seven tables. The intermediate long-format tables `resultados_solo` and `resultados_folhas` were removed as part of the approved simplification.

The historical `eucanutri_staging` schema is no longer present in the active database.

Some migration scripts depend on staging data and cannot be replayed without restoring their original source tables. Existing migrations must not be rerun against populated production tables without reviewing their preconditions and effects.

The migration scripts document the database construction history; the current schema and audit results describe the verified operational state.

## 6. Known limitations

- Original laboratory qualifiers and annotations are not fully represented in the final database tables.
- Some historical records from the former `public` schema were excluded during consolidation, as documented in migration 15.
- The dichotomous diagnostic key and automated image-based nutritional recognition are not yet operational components of the database workflow.
- Structural data validation must be distinguished from independent agronomic validation and laboratory measurement certification.

## 7. Repository organization

- `migrations/` — Versioned database migration scripts.
- `scripts/` — Supporting database processing scripts, where applicable.
- `docs/` — Technical documentation and audit reports.
- `README.md` — Overview of the database architecture and current state.

## 8. Security and maintenance

The database contains project information supplied by RAIZ and must remain accessible only to authorized project participants.

Database credentials, passwords, and connection strings must not be committed to GitHub. Local environment files are excluded through `.gitignore`.

Future changes to the database should preserve QGIS identifiers, historical sample traceability, and the documented relationships between plots, laboratory analyses, photographs, and field observations.

Changes affecting existing records should be reviewed and validated before being applied to the production database.
