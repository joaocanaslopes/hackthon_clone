# EucaNutri — Eucalyptus Image Classification

Development of an image-based classification prototype for identifying nutritional conditions in eucalyptus leaves, using photographs provided by RAIZ/Navigator.

## Objectives

- Prepare and expand the eucalyptus image dataset.
- Train and evaluate deep learning models for nutritional classification.
- Compare ResNet50 and EfficientNet-B0 architectures.
- Integrate initial agronomic criteria to complement visual predictions.
- Provide an interactive classification prototype.

## Dataset

The original dataset contains **85 eucalyptus photographs**, distributed across six classes:

| Class | Original Images | Augmented Images | Total |
|---|---:|---:|---:|
| Boron (B) | 26 | 78 | 104 |
| Nitrogen (N) | 14 | 70 | 84 |
| Phosphorus (P) | 7 | 77 | 84 |
| Potassium (K) | 5 | 75 | 80 |
| Normal | 9 | 72 | 81 |
| Non-nutritional | 24 | 72 | 96 |
| **Total** | **85** | **444** | **529** |

Data augmentation was used to expand the original dataset, applying transformations including rotations, horizontal and vertical flips, brightness and contrast adjustments, and blur.

The original RAIZ/Navigator photographs are not included in this repository.

## Model Training and Evaluation

Two convolutional neural network architectures were trained and evaluated using the augmented eucalyptus image dataset.

- **Training images:** 423
- **Evaluation images:** 106
- **Training epochs:** 10

| Model | Evaluation Accuracy |
|---|---:|
| ResNet50 | 99.06% |
| EfficientNet-B0 | 88.68% |

These results correspond to the evaluation reported in the training notebooks.

## Interactive Prototype

The trained models are available through an interactive application hosted on Hugging Face Spaces.

**[Open EucaNutri Image Classifier](https://huggingface.co/spaces/Rainozita/navigator.predict)**

The application allows users to upload eucalyptus leaf photographs, select between ResNet50 and EfficientNet-B0, and obtain classification predictions across the six classes.

### Agronomic Context Integration

Initial rule-based post-processing was introduced to complement image classification and address observed confusion between visually similar nutritional conditions.

The prototype incorporates information about leaf condition and plant location, allowing predictions to be adjusted using agronomic criteria, particularly when assessing boron and potassium deficiencies.

These adjustments represent an initial integration of visual classification with the EucaNutri dichotomous-key methodology. The complete diagnostic workflow remains under development.

## Reproducibility

The experiments are documented in the following Jupyter notebooks, available in `notebooks_colab/`:

- `Albumentations_hackthon.ipynb` — Dataset preparation and image augmentation.
- `treino_hackthon.ipynb` — Model training and evaluation.

The trained model checkpoints are hosted on Hugging Face Spaces:

- `resnet50_eucalipto.pth`
- `efficientnet_eucalipto.pth`

The notebooks document the experimental training workflow. The Hugging Face application provides access to the deployed models without requiring users to repeat the training process.

## Limitations and Future Development

The current prototype focuses on image-based classification supported by initial agronomic rules. Further development will investigate integration with the complete dichotomous key, field observations, foliar and soil analyses, and environmental information.

The system is intended to support nutritional assessment and technical interpretation, rather than replace specialist diagnosis.

## Status

- **Dataset preparation and augmentation:** Completed.
- **ResNet50 and EfficientNet-B0 training:** Completed.
- **Interactive Hugging Face prototype:** Available.
- **Initial agronomic post-processing:** Implemented.
- **Integration with the complete EucaNutri diagnostic system:** In development.
