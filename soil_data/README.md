# EucaNutri — Soil Data

This directory documents the soil-related data and validation checks used in the EucaNutri Diagnostics project.

Soil information is considered alongside field observations, image classification, foliar analyses, and environmental context. The records provide supporting evidence for technical assessment; they do not independently confirm a nutritional deficiency.

## Data Sources and Structures

Soil information is available in Supabase through two main data structures:

| Data structure | Content |
|---|---|
| `contexto_pedologico_parcelas` | Cartographic soil properties associated with project plots and soil layers. |
| `solo_triagem_laboratorial` | Laboratory screening results for selected soil conditions. |

The cartographic view combines plot identifiers from `eucanutri.parcelas_talhoes`, soil properties from `solo.propriedades_parcela`, and layer information from `solo.camadas`.

## Cartographic Soil Properties

The `contexto_pedologico_parcelas` view returned **483 records** associated with **169 plots**.

| Check | Result |
|---|---:|
| Total records | 483 |
| Plots represented | 169 |
| Numeric values available | 309 |
| Text classifications available | 483 |
| Records with coverage information | 483 |
| Property records matched to a plot and soil layer | 483 |
| Records without a matching plot | 0 |
| Records without a matching soil layer | 0 |

These checks confirm the structural correspondence of the returned records with plots and soil layers. They do not validate the scientific suitability or interpretation of each soil property.

## Laboratory Screening

The laboratory screening view returned **330 records** across CE10, CE11, and CE12.

| Condition | Records | Values available | Thresholds available | Current interpretation |
|---|---:|---:|---:|---|
| CE10 | 144 | 144 | 144 | Criterion not reached; the surface samples are not comparable with the 100–200 cm Tasmania reference profile. |
| CE11 | 144 | 144 | 144 | 80 records marked “criterion not reached” and 64 marked “preliminary signal”; the surface samples are not comparable with the 100–200 cm Tasmania reference profile. |
| CE12 | 42 | 42 | 0 | Not assessable; the conductivity extraction method has not been confirmed. |

The screening statuses are preliminary. In particular, the presence of values and thresholds does not resolve the comparability limitation for CE10 and CE11 or the method uncertainty for CE12.

## Validation Scope and Limitations

The SQL checks confirmed that the cartographic view returns soil-property records linked to plots and soil layers, and that the laboratory screening view returns the record counts shown above.

The checks were structural and focused on record availability and correspondence. They did not constitute a complete technical validation of soil variables, laboratory methods, thresholds, or diagnostic criteria.

Soil data should therefore be interpreted together with their source, layer, sampling method, units, validation status, and known comparability limitations.

## Integration Status

Soil properties are associated with plots. Historical soil and foliar laboratory analyses are linked directly to plots and are independent of diagnostic visits.

The use of soil information in a visit-based diagnostic workflow still depends on the availability and validation of the relevant plot, visit, date, and contextual records. End-to-end operational integration with QGIS/QField and the GeoPackage remains to be tested.

## Data Access and Confidentiality

Project soil data are maintained in restricted project workspaces and authorised Supabase structures. Confidential plot information and laboratory records must not be published without authorisation.

## Status

- **Cartographic soil-property view:** 483 records linked to 169 plots; no unmatched plot or soil-layer records in the checked result.
- **Laboratory screening view:** 330 records across CE10, CE11, and CE12.
- **CE10 and CE11 comparability:** Limited; surface samples do not match the 100–200 cm Tasmania reference profile.
- **CE12 assessment:** Pending confirmation of the conductivity extraction method and thresholds.
- **Technical and diagnostic validation:** Incomplete.
- **Operational field integration:** Not yet demonstrated.
