---
name: research-paper-writing
description: Complete workflow for designing, writing, and polishing geospatial domain research articles. Invoke when user needs to write original research papers in GIS, remote sensing, or spatial analysis fields.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Geospatial Domain Research Paper Writing Skill

This skill provides a complete atomic workflow for designing, writing, and polishing research articles in the geospatial domain (GIS, remote sensing, spatial analysis, urban planning).

## When to Invoke This Skill

- User asks to write an original research paper in geospatial domain
- User needs to design a research article structure
- User wants to understand research paper writing patterns
- User asks to create a research framework for GIS/RS topics

---

## Part 1: Article Structure Model (Geospatial IMRAD)

### 1.1 Standard Structure (Geospatial-Optimized IMRAD)

```
1. Title
   - Research object + Method/Technique + "A case study of..." or "An approach for..."
   - Example: "Spatiotemporal evolution of urban heat islands in Beijing: A remote sensing and meteorological analysis"

2. Abstract (250-350 words)
   - Background (1-2 sentences): Context and significance
   - Methods (1-2 sentences): Data sources and methods used
   - Results (2-3 sentences): Key findings with quantitative metrics
   - Conclusions (1-2 sentences): Main contributions and implications

3. Keywords (5-7)
   - Domain terms + Method terms + Study area

4. Introduction (2-4 pages)
   - Section 1.1: General Background
     - Global/regional trends
     - Policy context
   - Section 1.2: Literature Review
     - What has been done
     - Existing methods and their limitations
   - Section 1.3: Research Gap
     - What is missing or insufficient
     - Why current approaches are inadequate
   - Section 1.4: Research Objectives
     - 3-5 specific research questions
     - Contribution statement

5. Study Area (0.5-1 page)
   - Location and extent (with location map)
   - Physical characteristics
   - Socioeconomic context (if relevant)

6. Data and Methods (4-8 pages) - CRITICAL SECTION
   - Section 3.1: Data Sources
     - Table 1: Data summary (source, resolution, period, application)
   - Section 3.2: Methodology
     - Framework/flowchart
     - Step-by-step description
   - Section 3.3: Accuracy Assessment
     - Evaluation metrics
     - Validation approach

7. Results (4-8 pages)
   - Section 4.1: [Finding 1]
   - Section 4.2: [Finding 2]
   - Section 4.3: [Finding 3]
   - Each with figures and tables

8. Discussion (3-5 pages)
   - Section 5.1: Interpretation of Results
     - Explain why results occur
   - Section 5.2: Comparison with Previous Studies
     - Agreement/disagreement with literature
   - Section 5.3: Limitations
     - Methodological constraints
     - Data limitations

9. Conclusion (1 page)
   - Summary of findings
   - Scientific contributions
   - Policy/Application implications (if applicable)
   - Future research directions

10. Acknowledgments
11. References

12. Supplementary Materials (if applicable)
```

### 1.2 Structural Patterns for Geospatial Research

**Pattern A: Method-Application Research**
```
- Novel method/proposed approach
- Case study application
- Comparative analysis
```

**Pattern B: Spatiotemporal Analysis**
```
- Spatial pattern analysis
- Temporal trend analysis
- Driving mechanism analysis
```

**Pattern C: Comparative Study**
```
- Multi-source data comparison
- Multi-method comparison
- Multi-scale analysis
```

---

## Part 2: Content Logic Model

### 2.1 Introduction Logic Flow

```
[Broad Context] → [Specific Problem] → [Literature Status] → [Gap Identification] → [Research Objectives]
```

**Example Structure:**
1. Urban heat island (UHI) is a critical environmental issue (Global context)
2. Beijing has experienced rapid urbanization leading to severe UHI (Specific context)
3. Previous studies have used Landsat (L-3), MODIS (L-4), and in-situ data (L-5)
4. However, most studies focus on surface temperature, ignoring the interaction with local meteorology (Gap)
5. This study aims to (Objectives):
   - Quantify spatiotemporal patterns of UHI in Beijing
   - Analyze the relationship between UHI and land cover changes
   - Identify driving factors using meteorological data

### 2.2 Methods Section Logic

```
[Data Overview] → [Preprocessing] → [Core Method] → [Validation] → [Reproducibility]
```

**Critical Components:**
- **Data**: Source, resolution, temporal coverage, quality control
- **Processing**: Step-by-step with sufficient detail for replication
- **Parameters**: Specific values, justification for choices
- **Validation**: Metrics, baseline methods, statistical significance

### 2.3 Results Section Logic

```
[Present Main Finding] → [Provide Evidence] → [Quantify with Statistics] → [Visualize with Figures]
```

**For each result:**
- State the finding clearly
- Support with data (table/statistic)
- Explain in 1-2 sentences
- Reference relevant figures

### 2.4 Discussion Section Logic

```
[What: Summarize Key Findings] → [Why: Interpret Mechanisms] → [Compare: Contextualize with Literature] → [Limitations: Acknowledge Constraints] → [Future: Suggest Directions]
```

---

## Part 3: Geospatial-Specific Writing Guidelines

### 3.1 Coordinate System and Projection

**Essential Elements:**
- Always specify coordinate reference system (CRS)
- Example: "All spatial data were projected to WGS 84 UTM Zone 50N (EPSG:32650)"
- Include datum transformation if applicable
- Note: Geographic coordinates (lat/long) vs. Projected coordinates (meters)

**Common CRS for Geospatial Research:**
| Region | Recommended CRS |
|--------|-----------------|
| Global | WGS84 (EPSG:4326) |
| China mainland | CGCS2000 / Gaode Krueger |
| Europe | ETRS89 |
| US | NAD83 |
| Regional studies | Local UTM zone |

### 3.2 Accuracy Assessment Metrics

**Classification Accuracy:**
```
Overall Accuracy (OA) = (TP + TN) / (TP + TN + FP + FN)
Kappa = (OA - P_e) / (1 - P_e)
Producer's Accuracy = TP / (TP + FN)
User's Accuracy = TP / (TP + FP)
F1-Score = 2 * (Precision * Recall) / (Precision + Recall)
```

**Regression Accuracy:**
```
RMSE = sqrt(mean((predicted - observed)^2))
MAE = mean(|predicted - observed|)
R² = 1 - SS_res / SS_tot
```

**Spatial Accuracy:**
```
Mean Absolute Error (MAE) in meters
Root Mean Square Error (RMSE) in meters
```

**Template for Reporting:**
"The classification results were evaluated using a confusion matrix. Overall accuracy reached 87.5%, with a Kappa coefficient of 0.82. Table X shows the detailed accuracy metrics for each land cover class."

### 3.3 Data Source Description Templates

**Remote Sensing Data:**
```
[name] imagery was acquired from [source/platform]
with a spatial resolution of [X m], spectral resolution of [bands],
temporal coverage from [date1] to [date2].
The data were preprocessed including [radiometric calibration,
atmospheric correction, geometric correction] using [software/method].
```

**Geospatial Big Data:**
```
[Data type, e.g., POI] data were collected from [source, e.g., Gaode API]
covering the period from [date1] to [date2].
The dataset contains [X] POIs categorized into [Y] functional types.
Each record includes [attributes, e.g., location, category, name].
```

**Meteorological Data:**
```
Meteorological data including [variables, e.g., temperature, humidity, wind speed]
were obtained from [source, e.g., China Meteorological Administration]
for the period [dates] at [temporal resolution, e.g., daily].
```

### 3.4 Study Area Description Template

**Template:**
```
The study area covers [city/region name] located in [province/country],
with coordinates ranging from [minLon]°E to [maxLon]°E latitude
and [minLat]°N to [maxLat]°N longitude (Figure 1).
The total area is approximately [X] km².

The region experiences a [climate type] climate with mean annual temperature
of [X]°C and annual precipitation of [X] mm.
According to [statistics year], the population is [X] million,
with [X]% urbanization rate.

[If urban study]: The city has experienced rapid urbanization since [year],
with built-up area expanding from [X] km² in [year] to [X] km² in [year].
```

### 3.5 Spatial Visualization Guidelines

**Location Map (Study Area):**
- Use standard map elements: north arrow, scale bar, coordinate grid
- Include location inset (national/regional context)
- Use clear boundaries
- Label major geographic features

**Thematic Maps:**
- Use appropriate color schemes:
  - Sequential: for continuous data (temperature, density)
  - Diverging: for data with critical midpoint
  - Categorical: for discrete classes
- Include legend with all symbols
- Use consistent classification for temporal comparisons

**Best Practices:**
- All maps should have: title, legend, scale, north arrow, coordinate reference
- Use equal-area projections for density analysis
- Avoid 3D distortions unless necessary
- Label axes with units

---


> **Paragraph-Level Design Templates** — see [`references/paragraph-templates.md`](references/paragraph-templates.md). [(287, 456)]
> **Sentence-Level Templates** — see [`references/sentence-templates.md`](references/sentence-templates.md). [(457, 540)]
> **Figure and Table Specifications** — see [`references/figure-table-specs.md`](references/figure-table-specs.md). [(541, 586)]
> **Common Issues and Solutions** — see [`references/common-issues.md`](references/common-issues.md). [(628, 663)]
> **Journal Guidelines & MCP Tools** — see [`references/tools-and-journals.md`](references/tools-and-journals.md). [(717, 813)]
> **TOP SCI vs Top Chinese Research Writing** — see [`references/mode-specific-writing.md`](references/mode-specific-writing.md). [(845, 944)]

## Part 7: Writing Quality Checklist

### 7.1 Scientific Rigor

- [ ] Research questions are clearly stated
- [ ] Methods are described in sufficient detail for replication
- [ ] Data sources and preprocessing are documented
- [ ] Accuracy assessment is comprehensive
- [ ] Limitations are acknowledged

### 7.2 Structure and Flow

- [ ] Logical progression from introduction to conclusion
- [ ] Clear connections between sections
- [ ] Results directly address research objectives
- [ ] Discussion interprets findings in context

### 7.3 Geospatial Standards

- [ ] Coordinate systems are specified
- [ ] Spatial data resolution is reported
- [ ] Map elements are complete (scale, north arrow, legend)
- [ ] Projection is appropriate for analysis type

### 7.4 Language and Style

- [ ] Clear and concise sentences
- [ ] Consistent terminology
- [ ] Appropriate use of passive/active voice
- [ ] Correct grammar and spelling
- [ ] SI units used consistently

### 7.5 Citation Quality

- [ ] Recent literature (last 5 years) is prominent
- [ ] Key references from top journals included
- [ ] Self-citation is reasonable
- [ ] All citations are accurate

---


## Part 9: Research Workflow (Atomic Tasks)

### Task 1: Research Design
- [ ] Define research questions
- [ ] Identify data sources
- [ ] Select methodology
- [ ] Design validation approach

### Task 2: Data Collection
- [ ] Acquire remote sensing data
- [ ] Collect geospatial big data
- [ ] Obtain auxiliary data (meteorological, socioeconomic)
- [ ] Document data sources and preprocessing

### Task 3: Data Processing
- [ ] Preprocess remote sensing data
- [ ] Extract features
- [ ] Apply methods/algorithms
- [ ] Generate results

### Task 4: Accuracy Assessment
- [ ] Prepare validation dataset
- [ ] Calculate accuracy metrics
- [ ] Perform statistical tests
- [ ] Document validation approach

### Task 5: Results Analysis
- [ ] Analyze spatial patterns
- [ ] Identify temporal trends
- [ ] Explore relationships
- [ ] Interpret findings

### Task 6: Manuscript Writing
- [ ] Write Introduction
- [ ] Write Study Area
- [ ] Write Methods
- [ ] Write Results
- [ ] Write Discussion and Conclusion

### Task 7: Figure and Table Preparation
- [ ] Create location map
- [ ] Design methodology flowchart
- [ ] Generate results figures
- [ ] Prepare summary tables

### Task 8: Revision and Polishing
- [ ] Check logical flow
- [ ] Verify citations
- [ ] Polish language
- [ ] Format according to target journal

---


## Quick Reference Index

| Need | Go To |
|------|-------|
| Structure template | Part 1 |
| Geospatial-specific guidelines | Part 3 |
| Paragraph templates | Part 4 |
| Sentence templates | Part 5 |
| Figure/Table specs | Part 6 |
| Writing checklist | Part 7 |
| Common issues | Part 8 |
| Workflow tasks | Part 9 |
| Journal guidelines | Part 10 |
| MCP tools | Part 11 |

---

## Invocation Examples

This skill should be invoked when:
- "Write a research paper on [geospatial topic]"
- "Design a research article framework for [RS/GIS topic]"
- "Help with methods section for [specific method]"
- "Create a workflow for writing geospatial research paper"
- "What are the key components of a geospatial research article?"
- "写一篇遥感研究论文"
- "帮我写 SCI 论文"
- "中文核心期刊研究论文怎么写"

---


*Detailed templates, tool mappings, and mode-specific guidance live in `references/`.*
