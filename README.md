# EucaNutri Diagnostics 🌿

**Green Data Science Hackathon 2026 | RAIZ / Navigator**

EucaNutri Diagnostics is a decision-support system under development for identifying potential nutritional deficiencies in eucalyptus trees through image classification, a dichotomous key, field observations, laboratory analyses and environmental information.

## Quick Access

| Resource | Access |
|---|---|
| **Project Dashboard** | Run locally using the instructions below |
| **EucaNutri Streamlit Application** | [Open Application](https://appappeucanutri-d9xjv7zejsqxns5utmugkg.streamlit.app/) |
| **Supabase Database** | [Open Supabase Dashboard](https://supabase.com/dashboard/project/gcwxfaihhanxpltnigjl) |
| **Reports** | Available through the Project Dashboard and the team's restricted Nextcloud workspace |

Some resources require authorisation from the project team.

### Open the Project Dashboard

From the repository root, run:

    python3 -m http.server 8000 --directory dashboard

Open **http://localhost:8000** in your browser.

The dashboard provides access to project progress, reports, interactive maps, technical developments and available demonstrations.

For additional information, see the documentation in **dashboard/**.

## Project Overview

The project focuses on four nutritional deficiencies in eucalyptus:

- Nitrogen (N)
- Phosphorus (P)
- Potassium (K)
- Boron (B)

The objective is to support field technicians in identifying possible nutritional disorders while considering alternative causes such as drought, frost, waterlogging, pests, diseases and herbicide damage.

The system is designed to combine visual evidence with historical laboratory results and environmental context, without replacing expert assessment.

## System Architecture

EucaNutri uses the following applications, data stores and shared workspaces:

| Component | Purpose |
|---|---|
| **QGIS / QField** | Georeferenced field observations and dichotomous-key assessment |
| **GeoPackage** | Local spatial data storage and offline field workflow |
| **Supabase / PostGIS** | Centralised storage of plots, laboratory analyses, photographs and diagnostic observations |
| **Hugging Face Hub** | Private hosting of model checkpoints used by the image-classification application |
| **Streamlit** | Interactive image classification and preliminary nutritional assessment |
| **Nextcloud** | Shared workspace for project data, GIS working files, reports and documentation |

A working GeoPackage copy was prepared in Nextcloud for the consolidated 169-plot dataset, while the original was preserved. Direct QGIS–PostgreSQL access and operational synchronisation remain to be confirmed.

The integration between these components remains under development.

## Data and Database

The consolidated Supabase database includes:

| Dataset | Records |
|---|---:|
| Georeferenced plots | 169 |
| Soil analysis samples | 144 |
| Foliar analysis samples | 190 |
| Historical visual diagnoses | 154 |
| Historical photographs | 41 |
| Reference classifications | 145 |
| Diagnostic visits | 4 |

Historical soil and foliar analyses are associated with plots through **id_parcela**, independently of diagnostic visits.

Historical photographs are stored in **fotografias** and linked to plots. A separate **fotos_visitas** table was created for new photographs associated with diagnostic visits.

The database migration and data-quality audit were completed for the agreed scope. Operational synchronisation between the GeoPackage and Supabase remains to be validated.

**Supabase project URL:**  
https://gcwxfaihhanxpltnigjl.supabase.co

Access to the database is restricted to authorised team members.

## Image Classification

The experimental eucalyptus image-classification prototype uses six classes: N, P, K, B, normal and non-nutritional.

The dataset contains 85 original photographs. The revised training process separates original photographs into training and validation data before applying augmentation, reducing the risk of augmented versions of the same photograph appearing in both sets.

Five-fold stratified cross-validation produced the following mean results:

| Model | Mean accuracy | Mean macro F1 |
|---|---:|---:|
| ResNet50 | 65.88% | 0.5930 |
| EfficientNet-B0 | 65.88% | 0.5730 |

Separate training/validation runs were used to produce the model weights for deployment:

| Model | Validation accuracy | Validation macro F1 |
|---|---:|---:|
| ResNet50 | 70.59% | 0.6988 |
| EfficientNet-B0 | 64.71% | 0.5877 |

These results come from different evaluations and should not be compared as if they were the same test. Given the limited number of original photographs, the metrics remain experimental and do not constitute independent field validation.

Both model architectures are integrated into the Streamlit application. Their checkpoints are hosted on Hugging Face.

**Application:**  
https://appappeucanutri-d9xjv7zejsqxns5utmugkg.streamlit.app/

## Dichotomous Key and Field Assessment

A preliminary dichotomous key has been developed to support the interpretation of visible nutritional symptoms and potential non-nutritional causes.

The QGIS/QField workflow includes structured forms for field observations, symptom characterisation, diagnostic hypotheses and technical review.

The complete diagnostic rules, field-recording workflow and synchronisation still require operational validation.

## Climate and External Factors

The climate component includes 144 preliminary location-year records associated with historical monitoring data from 2019–2025. The indicators cover temperature, precipitation, potential evaporation, soil moisture and derived agro-climatic variables.

The external-context work is organised around four priority factors: water deficit, waterlogging, frost and soil pH. A database structure for this work has been developed in Supabase. Technical details are documented in the dedicated external-factors folder and README.

The integration of environmental information into the visit-based diagnostic workflow remains under validation.

Further details on climate data extraction are available in **climate_data/README.md**.

## Reports

Project reports, presentations and supporting materials document technical progress, scientific findings, limitations and next steps.

The dashboard provides access to the project progress history and available presentation materials. Complete reports and controlled project documentation are maintained in the team's restricted Nextcloud workspace.

## Repository Documentation

Technical details are maintained within the relevant project directories.

| Directory | Documentation |
|---|---|
| **dashboard/** | Project dashboard, progress data and visualisations |
| **climate_data/** | Climate extraction, indicators and methodological documentation |
| **image_dataset/** | Image datasets, experiments and evaluation |
| **CoLeaf_Study/** | External methodological image-classification study |
| **dichotomous_key/** | Nutritional assessment logic and supporting documentation |
| **soil_data/** | Soil-related information |
| **analysis/** | Data analysis and exploratory research |
| **scripts/** | Processing and supporting scripts |

Some directories contain preliminary documentation or demonstration components.

## Validation and Limitations

EucaNutri is a research and development prototype.

Visual predictions, historical laboratory information and environmental indicators provide complementary evidence but do not independently confirm a nutritional deficiency.

The complete system requires further validation of diagnostic rules, image classification, environmental indicators and interoperability between its components.

## Team

| Member | Role |
|---|---|
| Dandara Costa | Rapporteur |
| Fernanda Chácara | Data Engineer |
| João Lopes | Model Developer |
| Catarina Silva | Data Scientist |
| João Faia | Domain Expert |
| Lourenço Carvalho | Project Manager |

## Confidentiality

Project data are subject to the confidentiality and usage conditions established with RAIZ/Navigator.

Confidential plot coordinates, laboratory records, field photographs, personal information and access credentials must not be published without authorisation.

## Project Reference

EucaNutri Diagnostics was developed for the **Green Data Science Hackathon 2026**, based on the challenge proposed by Ana Quintela and Jonas Salvador.

## License

The project code licence remains to be defined by the team. Access to the repository does not grant permission to redistribute confidential datasets.
