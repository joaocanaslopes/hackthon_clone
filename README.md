# EucaNutri Diagnostics 🌿

Nutritional diagnosis support system for eucalyptus trees — Green Data Science Hackathon 2026 | RAIZ

## About the Project

EucaNutri Diagnostics aims to help field technicians identify potential nutritional deficiencies in eucalyptus trees by combining photographs, a dichotomous key, leaf and soil analyses, and environmental data.

The goal is to bring this information together in a simple interface, allowing users to record observations, explore possible causes, and generate a report containing the photograph and analysis results.

**Status:** In development. An initial image classification prototype is available, while integration of the complete diagnostic system remains in progress.

## The Problem

Nutritional deficiency symptoms can be confused with the effects of drought, frost, pests, diseases, waterlogging, or herbicide damage.

Furthermore, field and laboratory information is scattered across different files, making integrated analysis and data updates more difficult.

The project aims to organize this information and support the identification of potential deficiencies in:

- Nitrogen (N)
- Phosphorus (P)
- Potassium (K)
- Boron (B)

## Team

| Member | Role |
|---|---|
| Dandara | Rapporteur |
| Fernanda | Data Engineer |
| João Lopes | Model Developer |
| Catarina | Data Scientist |
| João Faia | Domain Expert |
| Lourenço | Project Manager |

## Work Plan

### 1. Dataset Preparation and Model Training

Organize the available data and images to develop an experimental model for detecting symptoms of nutritional deficiencies.

**Main tasks:**

- Assess the quality, quantity, and classification of the images.
- Define the analysis classes according to the available data.
- Harmonize identifiers, units, and metadata.
- Prepare training, validation, and test sets.
- Train and evaluate the model.
- Document results, errors, and limitations.

**Expected outcome:** A documented dataset and an initial model with reproducible evaluation.

### 2. Dichotomous Key Interface for Field Use

Create a sequence of questions to help technicians interpret the observed symptoms.

**Main tasks:**

- Structure questions about symptom location, leaf age, coloration, necrosis, and deformation.
- Validate decision paths with the domain expert.
- Develop a simple interface for field use.
- Record answers and present possible diagnoses, including inconclusive results.

**Expected outcome:** An interactive dichotomous key with a traceable decision path.

### 3. Integration of External Conditions

Add data that makes it possible to contextualize symptoms and explore potential influences on the nutritional status of eucalyptus trees.

**Main tasks:**

- Integrate field records, leaf analyses, and soil analyses.
- Associate environmental and spatial information with the plots.
- Explore variables such as precipitation, temperature, and soil moisture, depending on availability.
- Analyze factors that may cause symptoms similar to those of nutritional deficiencies.
- Assess the contribution of these data to interpretation and to the models.

**Expected outcome:** Integrated data and an analysis of potential external influences.

### 4. Final Interface and Report with Photograph

Bring the previous components together into a single workflow.

**Main tasks:**

- Allow users to take or upload a photograph.
- Associate the image with an observation and, when possible, with a plot.
- Integrate the model results, dichotomous key results, and contextual data.
- Generate a report containing the photograph, diagnostic hypotheses, supporting evidence, and limitations.
- Allow users to view and export results.
- Support the import of new annual records.

**Expected outcome:** An integrated prototype with a viewable and exportable report.

## Current Prototype — Eucalyptus Image Classification

An initial eucalyptus nutritional deficiency classification prototype has been developed using real eucalyptus leaf photographs provided by RAIZ/Navigator.

The original dataset contained **85 photographs**, expanded to **529 images** through data augmentation, across six classes: nitrogen (N), phosphorus (P), potassium (K), boron (B), normal and non-nutritional.

Two deep learning architectures were trained and evaluated:

| Model | Evaluation Accuracy |
|---|---:|
| ResNet50 | 99.06% |
| EfficientNet-B0 | 88.68% |

The prototype allows users to upload eucalyptus leaf photographs, select between the two models and obtain nutritional classification predictions.

**Interactive prototype:** [EucaNutri — Hugging Face Spaces](https://huggingface.co/spaces/Rainozita/navigator.predict)

### Agronomic Context Integration

Initial agronomic post-processing rules have been incorporated into the prototype to complement image-based predictions.

These rules consider leaf condition and plant location, helping to distinguish visually similar nutritional conditions, particularly when assessing boron and potassium deficiencies.

This represents an initial integration of visual classification with the EucaNutri dichotomous-key methodology. Integration with the complete dichotomous key, field observations, laboratory analyses and environmental information remains under development.

## Planned User Workflow

1. The technician creates an observation and associates it with the plot and date.
2. The technician takes or uploads a photograph.
3. The technician answers the dichotomous key questions.
4. The application combines the model results with the answers and available data.
5. The technician views and exports the report.

## Available Data

The challenge brief anticipates data from approximately 140–160 plots sampled since 2019, with one collection per plot, mostly stored in Excel files.

| Source | Information |
|---|---|
| Field records | Observed symptoms and plot identifiers |
| Leaf analyses | Nutrient concentrations and nutritional classifications |
| Soil analyses | Analytical results for the plots |
| Images and visual guide | Photographs of symptoms and interpretation guidelines |
| Spatial context | Plot locations and potential enrichment with external data |

An initial eucalyptus image dataset has been prepared for model development, comprising 85 original photographs expanded to 529 images through data augmentation. Additional field, laboratory and environmental datasets are being organised for integration into the broader diagnostic system.

Enrichment using sources such as IPMA, DGT, IFN, or LiDAR will be evaluated during development.

## Deliverables

- Integrated database and data dictionary.
- Image dataset with classes and metadata.
- Code for data preparation, analysis, training, and validation.
- Experimental symptom detection model.
- Interactive dichotomous key.
- Interface for data exploration, maps, and results.
- Report for each observation, including the photograph.
- Import of annual records and export of information.
- Final demonstration and documentation of limitations and next steps.

## Validation and Limitations

Model performance will be evaluated by class, with confusion matrix analysis and classification error assessment. The dichotomous key decision paths and diagnostic hypotheses will be reviewed by the domain expert.

The data split must prevent images from the same plot or observation from appearing simultaneously in the training and evaluation sets.

The results are intended to support decision-making. Confirming a nutritional deficiency requires specialist assessment and, where applicable, leaf and soil analyses.

## Confidentiality

- Comply with the confidentiality agreement and the applicable data usage conditions.
- Anonymize or generalize plot locations in shared materials.
- Keep confidential data, credentials, and sensitive files out of the repository.
- Document the origin of the data and the transformations performed.

## Installation and Execution

The eucalyptus image classification prototype is available on [Hugging Face Spaces](https://huggingface.co/spaces/Rainozita/navigator.predict), where users can upload photographs and select between ResNet50 and EfficientNet-B0.

The source notebooks are available in `image_dataset/notebooks_colab/`. Detailed training instructions and dependencies will be documented in the dataset's technical README.

Installation and execution instructions for the complete integrated EucaNutri system remain under development.

## Challenge Reference

Project developed based on the challenge EucaNutri Diagnostics — Smart decision-support system for eucalyptus nutritional diagnosis using field, laboratory and spatial data, presented by Ana Quintela and Jonas Salvador at the Green Data Science Hackathon in October 2026.

## License

The code license will be defined by the team. Making the code available does not imply authorization to disclose or reuse the data provided as part of the challenge.

---

# Dashboard and Biweekly Report

`dashboard/`: static prototype with a project overview and a biweekly update based on goals, documented results, and available evidence.

`dashboard/data/progress.json`: source for the results shown on the home page and under **Project Progress**. Each milestone includes a description of its scope, documented evidence, status, and next step. Update these fields, the reporting period, metrics, and limitations after reviewing the project documentation and artifacts. Status is not calculated from commits, authors, or changed folders. No overall completion percentage is shown because milestones have different criteria.

The current update distinguishes:

- The CoLeaf experimental baseline (external data) from reported results for the prototype using eucalyptus images; neither result constitutes independent field diagnostic validation.
- The 144 climate records structurally matched to historical visits from a hypothetical complete 144-location × 7-year panel; the panel is not assumed to be required, and source, missing fields, coordinates, units, and aggregation still require verification.
- Challenge targets (including the anticipated 140–160 plots) from actual records that have been validated.
- Reported evaluation metrics and data augmentation from independently validated results.

`image_dataset/metadata.csv` contains fictional demonstration data only and must not be counted as a real dataset. The `dichotomous_key/`, `models/`, `soil_data/`, and `analysis/` folders still contain placeholder documentation.

`scripts/generate_indicators.py` generates demonstration indicators from this metadata; it does not supply the reported results or generate or validate the project update.

The figures from the biweekly report are included in `dashboard/media/` and shown on the home page as a proposed workflow and preliminary dichotomous key. The key and workflow integration still require validation.

For now, the Laboratory Analyses and Geo Explorer tabs are hidden from navigation; the modules remain in the prototype. The EucaNutri AI demo is limited to documented progress, results and limitations, and next steps in `dashboard/data/progress.json`. It does not query GitHub in real time or answer questions outside this scope.

## Cloudflare Pages Build Settings

For Git-connected Pages projects:

| Setting | Value |
|---|---|
| Root directory | Repository root (default) |
| Build command | `python3 scripts/generate_indicators.py` |
| Build output directory | `dashboard` |
| Production branch | `main` (if your primary branch is named `main`) |

## Local Test

From the repository root:

```bash
python3 scripts/generate_indicators.py
python3 -m http.server 8000 --directory dashboard
```

Open `http://localhost:8000` and verify that the home page and **Project Progress** show the same documented metrics. Each milestone should explain its scope below the title and separate documented results from next steps; reported prototype metrics must remain clearly distinguished from field validation.

## Privacy and Accuracy

- Do not add plot coordinates, personal data, tokens, confidential lab records, or field photographs to `dashboard/`. Only include approved report diagrams and aggregates.
- Ensure Cloudflare Access protects production and preview URLs.
- A private GitHub repository does not make the Pages website private.
- Do not present demo values, external CoLeaf performance, or unverified records as validated EucaNutri results.

Review and update `dashboard/data/progress.json` manually for each reporting period against the source documents listed in its `sources` field.
