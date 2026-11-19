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

```bash
python3 -m http.server 8000 --directory dashboard
```

Open **http://localhost:8000** in your browser.

The dashboard provides access to project progress, reports, interactive maps, technical developments and available demonstrations.

For additional information, see the documentation in `dashboard/`.

## Project Overview

The project focuses on four nutritional deficiencies in eucalyptus:

- Nitrogen (N)
- Phosphorus (P)
- Potassium (K)
- Boron (B)

The objective is to support field technicians in identifying possible nutritional disorders while considering alternative causes such as drought, frost, waterlogging, pests, diseases and herbicide damage.

The system is designed to combine visual evidence with historical laboratory results and environmental context, without replacing expert assessment.

## System Architecture

EucaNutri is organised around four complementary components:

| Component | Purpose |
|---|---|
| **QGIS / QField** | Georeferenced field observations and dichotomous-key assessment |
| **GeoPackage** | Local spatial data storage and offline field workflow |
| **Supabase / PostGIS** | Centralised storage of plots, laboratory analyses, photographs and diagnostic observations |
| **Streamlit** | Interactive image classification and preliminary nutritional assessment |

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

Historical soil and foliar analyses are associated with plots through `id_parcela`, independently of diagnostic visits.

Historical photographs are stored in `fotografias` and linked to plots. A separate `fotos_visitas` table was created for new photographs associated with diagnostic visits.

The database migration and data quality audit were completed for the agreed scope. GeoPackage alignment and operational synchronisation remain pending.

**Supabase project URL:**  
https://gcwxfaihhanxpltnigjl.supabase.co

Access to the database is restricted to authorised team members.

## Image Classification

The experimental eucalyptus image classification prototype uses six classes: N, P, K, B, normal and non-nutritional.

The initial dataset contains 85 original photographs, expanded to 529 images through data augmentation.

Two architectures were evaluated:

| Model | Reported Accuracy |
|---|---:|
| ResNet50 | 99.06% |
| EfficientNet-B0 | 88.68% |

These are experimental evaluation results, not independent field validation. The evaluation methodology requires correction to prevent data leakage between augmented images.

The current interactive application is developed in **Streamlit**, with model files hosted through Hugging Face.

**Application:**  
https://appappeucanutri-d9xjv7zejsqxns5utmugkg.streamlit.app/

## Dichotomous Key and Field Assessment

A preliminary dichotomous key has been developed to support the interpretation of visible nutritional symptoms and potential non-nutritional causes.

The QGIS/QField workflow includes structured forms for field observations, symptom characterisation, diagnostic hypotheses and technical review.

The complete diagnostic rules, field recording workflow and synchronisation still require operational validation.

## Climate and External Factors

The climate component includes 144 preliminary location-year records associated with historical monitoring data from 2019–2025.

The indicators cover temperature, precipitation, potential evaporation, soil moisture and derived agro-climatic variables.

An external factors database structure has also been developed in Supabase to support future contextual assessment.

Climate source verification, indicator calculations, environmental thresholds and operational database integration remain under validation.

Further details are available in `climate_data/README.md`.

## Reports

Project reports, presentations and supporting materials document technical progress, scientific findings, limitations and next steps.

The dashboard provides access to the project progress history and available presentation materials.

Complete reports and controlled project documentation are maintained in the team's restricted Nextcloud workspace.

## Repository Documentation

Technical details are maintained within the relevant project directories.

| Directory | Documentation |
|---|---|
| `dashboard/` | Project dashboard, progress data and visualisations |
| `climate_data/` | Climate extraction, indicators and methodological documentation |
| `image_dataset/` | Image datasets, experiments and evaluation |
| `CoLeaf_Study/` | External methodological image classification study |
| `dichotomous_key/` | Nutritional assessment logic and supporting documentation |
| `soil_data/` | Soil-related information |
| `analysis/` | Data analysis and exploratory research |
| `scripts/` | Processing and supporting scripts |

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
