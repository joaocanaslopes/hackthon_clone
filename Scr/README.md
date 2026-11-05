# EucaNutri — Historical Data Processing

## Overview

This directory is dedicated to the Python scripts developed by Fernanda Chácara for processing, standardising and validating historical field and laboratory data provided by RAIZ/Navigator.

The processing workflow covers records from **2019 to 2025**, including field observations, foliar analyses, soil analyses and visual nutritional assessments.

The objective is to transform the original Excel workbook into structured, documented datasets suitable for consultation, quality assessment and subsequent integration with the EucaNutri diagnostic system.

## Data Sources

The original data were provided by RAIZ/Navigator in an Excel workbook containing historical records from 2019 to 2025.

The workbook includes annual worksheets (`T2019` to `T2025`) containing soil analyses, foliar analyses and visual diagnosis records, together with a summary of sampling visits.

The source data are maintained in the team's restricted Nextcloud workspace and are not included in this GitHub repository.

## Processing Workflow

The processing pipeline performs the following operations:

1. Reads the historical Excel workbook and identifies the analytical blocks within each annual worksheet.
2. Standardises column names, units and data formats across different years.
3. Organises field visits and assigns sample identifiers to repeated observations.
4. Converts analytical values into structured numerical records, preserving qualifiers for detection limits, pending results and outliers.
5. Calculates nutritional concentration and fertility classes using the reference limits from Fabres et al. (2005).
6. Performs data quality checks, including duplicate detection, missing information, inconsistent records and comparisons with the original RAIZ classifications.
7. Generates an Excel workbook for consultation, a SQLite database and a GeoPackage for geospatial applications.

## Python Scripts

The processing workflow consists of six Python scripts:

| Script | Description |
|---|---|
| `clean_data.py` | Main processing pipeline. Reads the source workbook, standardises records, integrates analytical tables and generates the final outputs. |
| `data_dictionary.py` | Creates the data dictionary and documentation within the Excel output. |
| `database.py` | Generates the SQLite database and GeoPackage, including relational tables and spatial visit records. |
| `excel_format.py` | Applies formatting, filters and nutritional classification colours to the Excel workbook. |
| `quality_checks.py` | Performs data quality checks and generates the quality assessment log. |
| `reference_classes.py` | Defines the nutritional reference limits and classification functions based on Fabres et al. (2005). |

The scripts are maintained together because the main processing script imports functions from the other modules.

The Python source files will be added to this directory by the data engineering team.

## Processed Data

The initial historical processing documented the following records:

| Dataset | Records |
|---|---:|
| Field visits | 144 |
| Foliar samples | 190 |
| Soil samples | 144 |
| Visual diagnosis forms | 154 |
| Foliar analytical values | 2,050 |
| Soil analytical values | 1,737 |
| **Total analytical values** | **3,787** |

These figures refer to the documented historical processing and may differ from subsequent database updates.

## Generated Outputs

The main processing script generates three files:

| Output | Purpose |
|---|---|
| `eucanutri_visualizacao.xlsx` | Consultation workbook containing analytical tables, reference classes, a data dictionary and quality assessment information. |
| `eucanutri.sqlite` | Relational SQLite database for querying historical records using tools such as DBeaver. |
| `eucanutri.gpkg` | GeoPackage containing historical tables and georeferenced visit records for use in QGIS. |

### Nextcloud Storage

The processed outputs are maintained in the team's shared Nextcloud workspace.

**Excel and SQLite:**

`Problem2026-03/data/Processed/databases/`

**GeoPackage:**

`Problem2026-03/data/Processed/eucanutri.gpkg`

The GeoPackage remains in its current location to preserve existing QGIS project references.

The original Python scripts are also maintained in:

`Problem2026-03/Scr/`

## Requirements

The processing scripts use the following Python libraries:

- `pandas`
- `openpyxl`
- `geopandas`
- `pyogrio`

They also use standard Python libraries, including `sqlite3`, `os`, `re` and `sys`.

## Execution

Once the Python scripts have been added to this directory, keep all six files together.

From the repository root, execute:

```bash
python Scr/clean_data.py <source_excel.xlsx> <output_directory>
```

Replace `<source_excel.xlsx>` with the path to the original RAIZ workbook and `<output_directory>` with the desired destination for the generated files.

If no output directory is specified, the script uses `saida` by default.

The script generates the Excel consultation workbook, SQLite database and GeoPackage.

**Important:** The processing scripts recreate the output databases. Use a separate output directory for testing and avoid overwriting the existing processed datasets in Nextcloud.

## Data Quality and Validation

The processing workflow includes checks for missing records, duplicated observations, inconsistent analytical values, incomplete field forms and differences between calculated nutritional classes and the original RAIZ classifications.

Nutritional classes are calculated using the reference limits from Fabres et al. (2005), with comparisons against the colour-coded classifications in the source Excel workbook.

Issues requiring further confirmation are documented in the `data_quality` worksheet of the generated Excel file.

## Current Development

The historical data processing workflow provides a structured foundation for the EucaNutri diagnostic system.

Further development includes integration with the centralised PostgreSQL/Supabase database, spatial plot information, field photographs and environmental datasets.

The Supabase database is being developed separately and is not an automatic output of these scripts.

## Data Access and Confidentiality

The original and processed RAIZ/Navigator datasets are maintained in Nextcloud for authorised project members.

This repository is intended to contain processing code and technical documentation, but not the confidential source workbook or generated databases.

Data access, reproduction and redistribution must comply with the conditions established for the EucaNutri project.
