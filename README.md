
# greends-hack2026-glob-nutrition

Hackathon Problem 3 for RAIZ/Navigator

**Eucalyptus Nutritional Diagnosis Decision-Support System — Green Data Science Hackathon 2026 | RAIZ**

## About the Project

This project aims to help field technicians identify potential nutritional deficiencies in eucalyptus trees by combining photographs, a dichotomous key, leaf and soil analyses, and environmental data.

The goal is to bring this information together in a simple interface, allowing users to record observations, explore potential causes, and generate a report containing the photograph and analysis results.

> **Status:** Under development. The features described below represent the planned scope of the prototype.

## The Problem

Symptoms of nutritional deficiencies can be confused with the effects of drought, frost, pests, diseases, waterlogging, or herbicide damage.

Furthermore, field and laboratory information is scattered across different files, making integrated analysis and data updates more difficult.

The project aims to organize this information and support the identification of potential deficiencies in:

- **Nitrogen (N)**
- **Phosphorus (P)**
- **Potassium (K)**
- **Boron (B)**

## Team

| **Member** | **Role** |
| --- | --- |
| Dandara | Rapporteur |
| Fernanda | Data Engineer |
| João Lopes | Model Developer |
| Catarina | Data Scientist |
| João Faia | Domain Expert |
| Lourenço | Project Manager |

## Work Plan

### 1. Dataset Preparation and Model Training

Organize the available data and images to develop an experimental model for detecting nutritional deficiency symptoms.

**Main tasks:**

- Assess image quality, quantity, and labeling.
- Define analysis classes based on the available data.
- Standardize identifiers, units, and metadata.
- Prepare training, validation, and test datasets.
- Train and evaluate the model.
- Document results, errors, and limitations.

**Expected outcome:** A documented dataset and an initial model with reproducible evaluation results.

### 2. Dichotomous Key Interface for Field Use

Develop a sequence of questions to help field technicians interpret observed symptoms.

**Main tasks:**

- Structure questions about symptom location, leaf age, coloration, necrosis, and deformities.
- Validate decision paths with the domain expert.
- Develop a simple interface suitable for field use.
- Record responses and present potential diagnoses, including inconclusive results.

**Expected outcome:** An interactive dichotomous key with a traceable decision path.

### 3. Integration of External Conditions

Incorporate additional data to contextualize symptoms and explore potential influences on the nutritional status of eucalyptus trees.

**Main tasks:**

- Integrate field records and leaf and soil analyses.
- Link environmental and spatial information to sampling plots.
- Explore variables such as precipitation, temperature, and soil moisture, depending on data availability.
- Analyze factors that may cause symptoms similar to nutritional deficiencies.
- Assess the contribution of these data to interpretation and modeling.

**Expected outcome:** Integrated data and an analysis of potential external influences.

### 4. Final Interface and Photo-Based Report

Combine the previous components into a single user workflow.

**Main tasks:**

- Allow users to take or upload a photograph.
- Link the image to an observation and, when possible, to a sampling plot.
- Integrate results from the model, dichotomous key, and contextual data.
- Generate a report containing the photograph, diagnostic hypotheses, supporting evidence, and limitations.
- Allow users to view and export results.
- Support the import of new annual records.

**Expected outcome:** An integrated prototype with viewable and exportable reports.

## Planned User Workflow

1. The field technician creates an observation and records the sampling plot and date.
2. The technician takes or uploads a photograph.
3. The technician answers the questions in the dichotomous key.
4. The application combines model predictions with the responses and available contextual data.
5. The technician reviews and exports the report.

## Available Data

The challenge description indicates data from approximately **140–160 sampling plots sampled since 2019**, with one sampling event per plot, primarily stored in Excel files.

| **Data Source** | **Information** |
| --- | --- |
| Field records | Observed symptoms and sampling plot identifiers |
| Leaf analyses | Nutrient concentrations and nutritional classifications |
| Soil analyses | Analytical results from sampling plots |
| Images and visual guide | Photographs of symptoms and interpretation guidelines |
| Spatial context | Sampling plot locations and potential enrichment with external data |

No pre-prepared training dataset is currently available. The classes and modeling approach will be adjusted according to the quality and coverage of the available data.

Data enrichment using sources such as IPMA, DGT, IFN, or LiDAR will be evaluated during development.

## Deliverables

- Integrated database and data dictionary.
- Image dataset with classes and metadata.
- Code for data preparation, analysis, training, and validation.
- Experimental model for nutritional deficiency symptom detection.
- Interactive dichotomous key.
- Interface for exploring data, maps, and results.
- Observation-level reports, including photographs.
- Annual record import and data export functionality.
- Final demonstration and documentation of limitations and next steps.

## Validation and Limitations

Model performance will be evaluated for each class, including confusion matrix analysis and classification error assessment. The dichotomous key decision paths and diagnostic hypotheses will be reviewed by the domain expert.

Data splitting must prevent images from the same sampling plot or observation from appearing in both training and evaluation datasets.

**The results are intended to support decision-making. Confirming a nutritional deficiency requires expert assessment and, where applicable, leaf and soil analyses.**

## Confidentiality

- Comply with the confidentiality agreement and data usage conditions.
- Anonymize or generalize sampling plot locations in shared materials.
- Keep confidential data, credentials, and sensitive files out of the repository.
- Document data sources and all transformations performed.

## Installation and Usage

The technology stack, dependencies, and execution commands will be documented after the initial implementation.

## Challenge Reference

This project is based on the challenge **EucaNutri Diagnostics — Smart decision-support system for eucalyptus nutritional diagnosis using field, laboratory and spatial data**, presented by **Ana Quintela and Jonas Salvador** at the Green Data Science Hackathon in October 2026.

## License

The code license will be defined by the team. Making the source code available does not imply permission to disclose or reuse data provided as part of the challenge.
