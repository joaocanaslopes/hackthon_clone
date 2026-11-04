
# EucaNutri Diagnostics 🌿

Nutritional diagnosis support system for eucalyptus trees — Green Data Science Hackathon 2026 | RAIZ

## About the Project

EucaNutri Diagnostics aims to help field technicians identify potential nutritional deficiencies in eucalyptus trees by combining photographs, a dichotomous key, leaf and soil analyses, and environmental data.

The goal is to bring this information together in a simple interface, allowing users to record observations, explore possible causes, and generate a report containing the photograph and analysis results.

**Status:** In development. The features described represent the prototype's work plan.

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

There is no pre-prepared training dataset. The classes and modeling approach will be adjusted according to the quality and coverage of the available data.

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

The technology stack, dependencies, and execution commands will be documented after the initial implementation.

## Challenge Reference

Project developed based on the challenge EucaNutri Diagnostics — Smart decision-support system for eucalyptus nutritional diagnosis using field, laboratory and spatial data, presented by Ana Quintela and Jonas Salvador at the Green Data Science Hackathon in October 2026.

## License

The code license will be defined by the team. Making the code available does not imply authorization to disclose or reuse the data provided as part of the challenge.

---

# Dashboard e relatório quinzenal

`dashboard/`: protótipo estático com a visão do projeto e o balanço quinzenal baseado em metas, resultados documentados e evidências disponíveis.

`dashboard/data/progress.json`: fonte do ponto de situação apresentado em **Evolução do Projeto**. Atualizar o período, resultados, limitações, métricas e estado dos marcos após rever a documentação e os artefactos do projeto. O estado não é calculado a partir de commits, autores ou pastas alteradas; não se apresenta um percentual global porque os marcos têm critérios diferentes.

O balanço atual distingue:

- O baseline experimental CoLeaf (dados externos) dos resultados reportados para o protótipo com imagens de eucalipto; estes últimos não equivalem a validação diagnóstica em campo.
- A cobertura dos dados ERA5-Land face ao universo de 144 localizações × 7 anos, incluindo campos em falta.
- Os objetivos do desafio (incluindo as 140–160 parcelas previstas) dos registos reais já validados.
- As métricas de avaliação reportadas, a expansão por data augmentation e os resultados validados independentemente.

`image_dataset/metadata.csv` contém apenas dados fictícios de demonstração e não deve ser contabilizado como dataset real. As pastas `dichotomous_key/`, `models/`, `soil_data/` e `analysis/` ainda incluem documentação placeholder.

`scripts/generate_indicators.py` gera indicadores de demonstração a partir desses metadados; não alimenta os resultados reportados nem gera ou valida o ponto de situação.

As figuras do relatório quinzenal estão incluídas em `dashboard/media/` e apresentadas na página inicial como fluxo proposto e chave dicotómica preliminar. A chave e a integração do fluxo continuam pendentes de validação.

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

Open `http://localhost:8000` and verify that **Evolução do Projeto** shows the biweekly report, evidence-based milestones, and explicit limitations. The home page includes the report figures and distinguishes reported prototype metrics from field validation.

## Privacy and Accuracy

- Do not add plot coordinates, personal data, tokens, confidential lab records, or field photographs to `dashboard/`. Only include approved report diagrams and aggregates.
- Ensure Cloudflare Access protects production and preview URLs.
- A private GitHub repository does not make the Pages website private.
- Do not present demo values, external CoLeaf performance, or unverified records as validated EucaNutri results.

Review and update `dashboard/data/progress.json` manually each week against the source documents listed in its `sources` field.
