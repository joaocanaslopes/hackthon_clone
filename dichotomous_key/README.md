# EucaNutri — Dichotomous Key

This directory documents the preliminary dichotomous key developed to support field assessment of eucalyptus symptoms.

The key is intended to help field technicians record visible symptoms and consider possible nutritional and non-nutritional explanations. It supports preliminary assessment and does not replace expert diagnosis.

## Field Assessment

The QGIS/QField workflow includes structured fields for recording field observations, characterising symptoms, and documenting diagnostic hypotheses.

The key focuses on the four nutrients considered by the EucaNutri project:

- Nitrogen (N)
- Phosphorus (P)
- Potassium (K)
- Boron (B)

Potential non-nutritional causes are also considered when interpreting visible symptoms.

## Relationship to Image Classification

The Streamlit image-classification application provides a complementary assessment based on a leaf photograph and selected agronomic context.

The dichotomous key and image classifier are separate components. Their results have not yet been validated as a single, integrated diagnostic workflow.

## Validation Status

The key and its field-recording forms are preliminary. The rules, conditional paths, and resulting hypotheses still require technical review and validation by domain specialists.

Operational integration with Supabase, the GeoPackage, and the complete QGIS/QField workflow also remains to be demonstrated.

## Limitations

- A visual symptom does not independently confirm a nutritional deficiency.
- Similar symptoms may have nutritional or non-nutritional causes.
- The key should be interpreted alongside available field, laboratory, and environmental evidence.
- Diagnostic hypotheses require review by a qualified specialist.

## Status

- **Preliminary dichotomous key:** Developed.
- **QGIS/QField field-recording forms:** Prepared.
- **Technical and domain validation:** Pending.
- **Integration with the complete EucaNutri workflow:** In development.
