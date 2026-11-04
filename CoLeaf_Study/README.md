# CoLeaf Study — EucaNutri Diagnostics

Exploratory study of nutritional deficiency classification using the CoLeaf-DB dataset, investigating the potential and limitations of image-based diagnosis and its future application to eucalyptus nutritional assessment.

## Objectives

- Evaluate image quality, identify duplicates and potential label conflicts.
- Prepare reproducible training, validation and test datasets.
- Experiment with ResNet50 for nutritional deficiency classification.
- Compare experimental performance with the results reported in the original CoLeaf publication.
- Investigate methodologies that could be adapted to eucalyptus and the potential contribution of environmental, soil and foliar data to nutritional diagnosis.

## Dataset

CoLeaf-DB, Version 2: https://data.mendeley.com/datasets/brfgw46wzb/2

The original dataset is hosted on Mendeley Data. Images are not stored in this repository.

## Experimental Results

**Experiment 01 — Dataset Exploration**

Initial investigation of image quality, duplicates and visual similarities across four nutritional deficiency classes.

**Experiment 02 — ResNet50 Classification**

- 617 original images across six classes.
- 591 unique images; 585 selected for modelling.
- Training accuracy: **79.65%**
- Validation accuracy: **77.78%**
- Test accuracy: **60.87%**
- Test macro F1-score: **48.58%**

The original CoLeaf publication reported **87.75% accuracy**, approximately 26.88 percentage points higher than our test result. However, the experiments used different class selections, dataset partitions and training configurations, so the results are not directly comparable.

The main limitations involved the classification of multiple nutritional deficiencies, insufficient healthy leaf images and reduced generalisation performance. These findings also highlight the importance of investigating complementary agronomic and environmental information when developing nutritional diagnostic approaches.

## Reproducibility

Both experiments are available as Jupyter notebooks in this repository.

Experiment 02 supports two execution modes:

- `evaluate`: loads the previously trained model without retraining.
- `train`: performs a new training run.

The study notebooks, source code, and experimental results are available in the GitHub repository under CoLeaf_Study.

The trained ResNet50 model and complete experiment backup are available on Nextcloud:

`Problem2026-03 / Sources / CoLeaf_Study`

Backup file: `EucaNutri_CoLeaf_Experiment_02_FINAL.zip`

To reproduce the evaluation, open Experiment 02 in Google Colab, keep `EXPERIMENT_MODE = "evaluate"`, and upload the backup file when prompted. No retraining is required.

## Next Steps

The CoLeaf study established a functional and reproducible ResNet50 image classification workflow, providing a methodological foundation for EucaNutri Diagnostics.

Future work will focus on adapting this approach to eucalyptus images and investigating how visual classification can be combined with foliar and soil analyses, environmental conditions, and structured field observations to support more reliable nutritional assessments.

The existing CoLeaf model will serve as an experimental reference. Its applicability to eucalyptus remains to be evaluated using appropriate eucalyptus datasets.

## Status

- **Experiment 01:** Completed — Initial dataset exploration and quality assessment.
- **Experiment 02:** Completed and validated — Six-class ResNet50 baseline with 60.87% test accuracy.
- **CoLeaf Study:** Completed as an exploratory methodological study.
- **EucaNutri Integration:** Next development phase — Adaptation and validation using eucalyptus data.
