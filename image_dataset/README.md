# EucaNutri — Eucalyptus Image Classification

This directory documents the eucalyptus image-classification experiments and the interactive prototype developed for EucaNutri Diagnostics.

The prototype combines image classification with initial agronomic context. Its results are experimental and should support technical assessment rather than replace expert diagnosis.

## Objectives

- Prepare and document the eucalyptus image dataset.
- Train and evaluate ResNet50 and EfficientNet-B0 models.
- Reduce data leakage by splitting original photographs before augmentation.
- Make the trained models available through the Streamlit application.
- Document the limits of image-based classification for field diagnosis.

## Dataset

The dataset contains **85 original eucalyptus photographs** across six classes: Boron (B), Nitrogen (N), Phosphorus (P), Potassium (K), Normal, and Non-nutritional.

| Class | Original photographs | Augmented images in the prepared dataset |
|---|---:|---:|
| Boron (B) | 26 | 78 |
| Nitrogen (N) | 14 | 70 |
| Phosphorus (P) | 7 | 77 |
| Potassium (K) | 5 | 75 |
| Normal | 9 | 72 |
| Non-nutritional | 24 | 72 |
| **Total** | **85** | **444** |

The augmented dataset contains 529 images in total: 85 original photographs and 444 augmented images. This is a prepared dataset artifact. For the later leakage-aware evaluation, the original photographs were split first and augmentation was applied only to the training data.

The original photographs were provided by RAIZ/Navigator. Image files are maintained in the team’s restricted Nextcloud workspace and are not included in this repository.

## Data Storage and Access

- **Nextcloud:** Original photographs and prepared image datasets.
- **GitHub:** Training notebooks and technical documentation.
- **Hugging Face Hub:** Private model checkpoints.
- **Streamlit Community Cloud:** Interactive image-classification application.

Original photographs and augmented image datasets are not stored in this repository.

The Hugging Face model repository is private. Its repository identifier is not listed here because the application code provided to the team and the repository currently shown in the Hugging Face workspace use different identifiers. Confirm the configured identifier before documenting a direct model-repository link.

## Model Training and Evaluation

ResNet50 and EfficientNet-B0 were evaluated using **stratified five-fold cross-validation**. Original photographs were separated between training and validation folds before augmentation; augmented versions were restricted to the training data.

| Model | Mean cross-validation accuracy | Mean macro F1 |
|---|---:|---:|
| ResNet50 | 65.88% | 0.5930 |
| EfficientNet-B0 | 65.88% | 0.5730 |

Separate training and validation runs were used to select and export the model weights deployed in the application:

| Model | Validation accuracy | Validation macro F1 |
|---|---:|---:|
| ResNet50 | 70.59% | 0.6988 |
| EfficientNet-B0 | 64.71% | 0.5877 |

These tables report different evaluations and should not be compared as if they were results from the same test. The dataset contains only 85 original photographs, with an uneven number of images per class. These metrics are experimental and do not represent independent field validation.

## Interactive Application

The image-classification application is hosted on Streamlit:

**[Open the EucaNutri Streamlit application](https://appappeucanutri-d9xjv7zejsqxns5utmugkg.streamlit.app/)**

The application allows users to upload a eucalyptus leaf photograph and choose between ResNet50 and EfficientNet-B0. The model checkpoints are downloaded from a private Hugging Face repository.

The application source code shared by the team is maintained in a separate repository:

**[Streamlit application source code](https://github.com/joaocanaslopes/app_streamlit_eucanutri)**

## Agronomic Context

The application includes initial context controls alongside the image classification, including leaf condition, branch location, leaf colour, marginal necrosis, water stress, and the presence of insects or pests.

These rules adjust the model’s class probabilities. They are an experimental software component and have not been independently validated as agronomic diagnostic criteria. Their use does not establish a nutritional deficiency.

## Reproducibility

The image preparation and training workflows are documented in the Jupyter notebooks in `notebooks_colab/`:

- `Albumentations_hackthon.ipynb` — Image preparation and augmentation.
- `treino_hackthon.ipynb` — Model training and evaluation.

The trained checkpoints are:

- `resnet50_eucalipto.pth`
- `efficientnet_eucalipto.pth`

Access to the original photographs and private model repository requires the relevant team permissions. Reproducing the reported results also requires the same data splits, random seeds, training configuration, and model-selection process.

## Limitations and Further Work

- The number of original photographs is limited and class sizes are uneven.
- Augmented images do not replace additional independent field photographs.
- The reported metrics are experimental and do not establish performance on independent field observations.
- The agronomic post-processing rules require review and validation by domain specialists.
- Integration with the complete EucaNutri workflow, including QGIS/QField, Supabase, soil and foliar analyses, and environmental context, remains in development.

Future evaluation should use additional independent photographs and preserve separation between photographs from the same original source across training and evaluation data.

## Status

- **Original eucalyptus photographs:** 85 across six classes.
- **Leakage-aware model evaluation:** Five-fold stratified cross-validation completed.
- **ResNet50 and EfficientNet-B0:** Trained and integrated into the application.
- **Application:** Available on Streamlit; checkpoints hosted in a private Hugging Face repository.
- **Independent field validation:** Not completed.
- **Full diagnostic workflow integration:** In development.
