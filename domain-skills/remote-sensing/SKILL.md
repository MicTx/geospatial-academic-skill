---
name: remote-sensing
description: Specialized skill for writing remote sensing research papers. Invoke when user needs to write papers about remote sensing data processing, image classification, change detection, or land surface parameter retrieval.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Remote Sensing Research Paper Writing Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../../AGENT.md#paper-loop)。

This skill provides specialized guidance for writing research papers in the remote sensing domain, focusing on sensor selection, preprocessing, classification, and validation.

---

## Part 1: Remote Sensing Paper Structure

### 1.1 Standard Structure

```
1. Title
   - Sensor + Target + Method/Application
   - Example: "Land cover classification using Sentinel-2 MSI and random forest: A case study of..."

2. Abstract (250-350 words)
   - Background: Remote sensing significance
   - Data: Sensor, area, period
   - Methods: Preprocessing + Main algorithm
   - Results: Accuracy metrics
   - Conclusion: Main contribution

3. Keywords (5-7)
   - Sensor names
   - Application domain
   - Method type

4. Introduction
   - Section 1.1: Remote sensing background
   - Section 1.2: Sensor characteristics
   - Section 1.3: Literature review
   - Section 1.4: Research gap and objectives

5. Study Area
   - Location map
   - Climate/Physical characteristics

6. Data and Methods (CORE)
   - Section 3.1: Remote sensing data
   - Section 3.2: Reference data
   - Section 3.3: Preprocessing
   - Section 3.4: Feature extraction
   - Section 3.5: Classification/Retrieval
   - Section 3.6: Accuracy assessment

7. Results
   - Section 4.1: Preprocessing results
   - Section 4.2: Classification/Retrieval results
   - Section 4.3: Accuracy assessment
   - Section 4.4: Temporal analysis (if applicable)

8. Discussion
   - Section 5.1: Method comparison
   - Section 5.2: Sensor comparison
   - Section 5.3: Limitations

9. Conclusion

10. Supplementary materials
```

---

## Part 2: Sensor Selection and Justification

### 2.1 Common Sensors

| Sensor | Platform | Spatial Resolution | Temporal Resolution | Bands | Best For |
|--------|----------|--------------------|---------------------|-------|----------|
| Landsat 8/9 OLI | Satellite | 30m (15m PAN) | 16 days | 11 | Land cover, change detection |
| Sentinel-2 MSI | Satellite | 10-60m | 5 days | 13 | Land cover, vegetation |
| MODIS | Satellite | 250-1000m | Daily | 36 | Global, daily monitoring |
| VIIRS | Satellite | 750m | Daily | 22 | Night lights, daily |
| GF-1/2 | Satellite | 1-8m | 2-4 days | Multi | High-resolution mapping |
| aerial imagery | Aircraft | 0.1-5m | On-demand | RGB/NIR | Local scale |

### 2.2 Sensor Selection Template

```
**Template for justifying sensor selection:**

The [sensor name] data were selected for this study because:
1. Spatial resolution: The [X] m resolution is appropriate for capturing [target features]
2. Spectral bands: [specific bands] are suitable for [target class] discrimination
3. Temporal coverage: The [time period] dataset provides sufficient observations
4. Availability: Data are freely available from [source]

For example:
"The Sentinel-2 MSI data were selected for this study because: (1) the 10m spatial resolution in the visible and NIR bands enables accurate delineation of land cover boundaries; (2) the red-edge bands (B5, B6, B7) are particularly useful for vegetation analysis; (3) the 5-day revisit time allows for comprehensive temporal analysis; and (4) data are freely available from the Copernicus Open Access Hub."
```

### 2.3 Multi-Sensor Fusion Justification

```
**Template:**

To leverage the complementary advantages of different sensors, we fused [Sensor A] and [Sensor B]:
- [Sensor A] provides [advantage 1]
- [Sensor B] provides [advantage 2]
- Fusion is expected to improve [specific aspect]

The fusion approach includes: [brief method]
```

---

## Part 3: Preprocessing Description

### 3.1 Optical Remote Sensing Preprocessing

**Standard Preprocessing Chain:**

| Step | Description | Tools | Reference |
|------|-------------|-------|-----------|
| 1. Radiometric calibration | Convert DN to radiance/reflectance | Sen2Cor, FLAASH | Chander et al., 2009 |
| 2. Atmospheric correction | Remove atmospheric effects | Sen2Cor, MODTRAN | Liang et al., 1997 |
| 3. Geometric correction | Orthorectification, registration | ERDAS, ENVI | |
| 4. Cloud masking | Remove cloud-contaminated pixels | Fmask, QA bands | Zhu et al., 2015 |
| 5. Compositing | Generate composite images | Temporal averaging | |

### 3.2 Preprocessing Description Template

```
**Template:**

The Level-1C Sentinel-2 data were preprocessed using the following steps:

1. Atmospheric correction: The Sen2Cor processor (v2.8) was applied to retrieve bottom-of-atmosphere (BOA) reflectance.

2. Cloud masking: Cloud and cloud shadow pixels were identified using the scene classification layer (SCL) provided by Sen2Cor, with additional threshold-based refinement.

3. Bad pixel removal: Pixels with negative reflectance values or abnormally high values (>10000) were masked.

4. Spatial subset: A subset covering the study area was extracted to reduce data volume.

All preprocessing was performed using SNAP (v8.0) and Python (v3.9).
```

### 3.3 Thermal Remote Sensing Specific

**LST Retrieval Methods:**

| Method | Sensor | Accuracy | Complexity | Reference |
|--------|--------|----------|------------|-----------|
| Single-channel | Landsat | ±1K | Medium | Jiménez-Muñoz et al. |
| Split-window | AVHRR, MODIS | ±1K | Low | Wan & Dozier |
| Temperature-emissivity separation | ASTER | ±1.5K | High | Gillespie et al. |

**LST Description Template:**
```
"Land surface temperature (LST) was retrieved from [sensor] thermal infrared data using the [method] algorithm. For Landsat 8 TIRS, the single-channel algorithm (Jiménez-Muñoz et al., 2014) was applied:

LST = [TIRS10] + [coefficient] × ([TIRS10] - [TIRS11]) + [coefficient]

where TIRS10 and TIRS11 are at-sensor brightness temperatures (K) in bands 10 and 11.
The emissivity was estimated using the NDVI threshold method (Valor & Caselles, 1996)."
```

---

## Part 4: Feature Extraction

### 4.1 Spectral Features

**Basic Spectral Indices:**

| Index | Formula | Application |
|-------|---------|-------------|
| NDVI | (NIR-Red)/(NIR+Red) | Vegetation |
| NDBI | (SWIR1-NIR)/(SWIR1+NIR) | Built-up |
| NDWI | (Green-NIR)/(Green+NIR) | Water |
| NDBaI | (SWIR1-SWIR2)/(SWIR1+SWIR2) | Bare soil |
| EVI | 2.5(NIR-Red)/(NIR+6Red-7.5Blue+1) | Vegetation (improved) |

### 4.2 Texture Features

**GLCM (Gray Level Co-occurrence Matrix):**

| Feature | Description | Application |
|---------|-------------|-------------|
| Mean | Average gray level | General |
| Variance | Dispersion of gray levels | Heterogeneity |
| Homogeneity | Closeness to diagonal | Smoothness |
| Contrast | Local intensity variation | Edges |
| Entropy | Randomness | Complexity |
| ASM | Angular second moment | Uniformity |

**Template:**
```
"Texture features were extracted using the Gray Level Co-occurrence Matrix (GLCM) with a window size of 3×3 pixels and a step size of 1. Eight GLCM properties (mean, variance, homogeneity, contrast, dissimilarity, entropy, second moment, and correlation) were computed for each band."
```

### 4.3 Temporal Features

**Time Series Indices:**
- Annual maximum/minimum
- Seasonal amplitude
- Phenological metrics (SOS, EOS, LOS)
- Trend (linear regression slope)

---

## Part 5: Classification Methods

### 5.1 Method Comparison

| Method | Type | Advantages | Limitations | Best For |
|--------|------|------------|-------------|----------|
| Maximum Likelihood | Parametric | Well-established | Normal distribution assumption | Medium resolution |
| Random Forest | Ensemble | Robust, no overfitting | Black box | Multi-source data |
| SVM | Kernel | Good for high-dim | Parameter sensitive | Small samples |
| CNN | Deep learning | Feature learning | Requires large data | High resolution |
| U-Net | Deep learning | End-to-end | Requires many samples | Semantic segmentation |

### 5.2 Classification Description Template

```
**For Random Forest:**

"The random forest classifier (Breiman, 2001) was implemented using the scikit-learn library (v0.24). The classifier consists of 500 decision trees with the following parameters: max_depth = None, min_samples_split = 2, min_samples_leaf = 1, max_features = 'sqrt'. The number of trees (500) was determined through preliminary experiments, showing stable accuracy beyond this threshold."

**For Deep Learning:**

"The U-Net architecture (Ronneberger et al., 2015) was implemented using TensorFlow (v2.8). The network consists of an encoder path with four downsampling blocks and a decoder path with four upsampling blocks. The model was trained for 100 epochs with a batch size of 8, learning rate of 1e-4, and Adam optimizer. Data augmentation including rotation, flip, and brightness adjustment was applied to increase training samples."
```

---

## Part 6: Accuracy Assessment

### 6.1 Confusion Matrix-Based Metrics

```
Overall Accuracy (OA) = (TP + TN) / (TP + TN + FP + FN) × 100%

Kappa = (OA - P_e) / (1 - P_e)

where P_e = (TP + FN)(TP + FP) + (FP + TN)(FN + TN) / N²

Producer's Accuracy (PA) = TP / (TP + FN) × 100%
User's Accuracy (UA) = TP / (TP + FP) × 100%

F1-Score = 2 × (Precision × Recall) / (Precision + Recall)
where Precision = TP / (TP + FP), Recall = TP / (TP + FN)
```

### 6.2 Validation Design

**Training/Testing Split:**
- Random split: 70/30 or 80/20
- Stratified sampling: Maintain class proportions
- Spatial independence: Testing points > 1 pixel apart

**Cross-Validation:**
- K-fold (typically k=5 or k=10)
- Leave-one-out for small samples

### 6.3 Accuracy Assessment Template

```
"Accuracy assessment was conducted using an independent validation dataset. The validation points were randomly selected from high-resolution imagery and field surveys, ensuring spatial independence from training samples.

A confusion matrix was constructed to calculate overall accuracy (OA), user's accuracy (UA), producer's accuracy (PA), and the kappa statistic (Table X). The statistical significance of the classification was evaluated using the McNemar test (Foody, 2004).

Results show that the proposed method achieved an overall accuracy of [X]% with a kappa coefficient of [X], indicating [substantial/almost perfect] agreement (Landis & Koch, 1977)."
```

---

## Part 7: Change Detection Methods

### 7.1 Change Detection Approaches

| Category | Method | Application |
|----------|--------|-------------|
| Pixel-based | Image differencing | Binary change |
| Pixel-based | Post-classification | Thematic change |
| Object-based | Object-level comparison | Urban expansion |
| Time-series | LandTrendr | Forest disturbance |
| Time-series | CCDC | Continuous monitoring |

### 7.2 Change Detection Template

```
"Change detection was performed using the [method] approach:

1. Preprocessing: Both images were atmospherically corrected to surface reflectance and coregistered to sub-pixel accuracy (RMSE < 0.5 pixels).

2. Difference calculation: [If pixel-based: NDVI difference / If classification: Class transition matrix]

3. Threshold determination: The threshold for change/no-change was determined using the ROC curve analysis.

4. Change area extraction: Changed areas were identified by applying the optimal threshold.

The change detection results were validated using [validation data source], achieving an overall accuracy of [X]%."
```

---

## Part 8: Data and Methods Writing Checklist

### 8.1 Data Description Checklist

- [ ] Sensor name and platform
- [ ] Spatial resolution (m)
- [ ] Temporal coverage (dates)
- [ ] Number of scenes/acquisitions
- [ ] Spectral bands used
- [ ] Data source (where downloaded)
- [ ] Level of processing (L1/L2/L3)
- [ ] Cloud cover percentage

### 8.2 Preprocessing Checklist

- [ ] Radiometric calibration (method, coefficients)
- [ ] Atmospheric correction (method, software)
- [ ] Geometric correction (method, accuracy)
- [ ] Cloud/shadow masking (method)
- [ ] Resampling (if different resolutions)
- [ ] Study area extraction

### 8.3 Classification Checklist

- [ ] Number of classes
- [ ] Class definitions
- [ ] Training samples (number, source)
- [ ] Classifier (name, library)
- [ ] Key parameters
- [ ] Feature set

### 8.4 Validation Checklist

- [ ] Validation sample source
- [ ] Number of validation points
- [ ] Spatial distribution (map)
- [ ] Confusion matrix
- [ ] OA, Kappa reported
- [ ] Per-class accuracy

---

## Part 9: Common Issues and Solutions

### 9.1 Method Justification Issues

| Problem | Solution |
|---------|----------|
| No justification for sensor | Explain spatial/temporal/spectral requirements |
| No comparison with other methods | Include baseline methods (MLC, SVM) |
| Parameters not specified | Report all key parameters with values |
| Preprocessing steps unclear | Provide flowchart + software versions |

### 9.2 Validation Issues

| Problem | Solution |
|---------|----------|
| No independent validation | Split data, use separate dataset |
| Training/validation overlap | Spatial separation |
| Insufficient sample size | Calculate required samples |
| No per-class accuracy | Report class-wise metrics |
| No statistical test | Add McNemar or other tests |

### 9.3 Results Presentation Issues

| Problem | Solution |
|---------|----------|
| Only maps, no numbers | Add accuracy table |
| Maps not showing location | Add study area inset |
| No temporal analysis | Add time series if multi-date |
| No error analysis | Add confusion matrix |

---

## Part 10: Top Remote Sensing Journals

| Journal | Impact Factor | Focus | Word Limit |
|---------|---------------|-------|------------|
| Remote Sensing of Environment | 12.0 | Methods, applications | 8000 |
| ISPRS J. PRS | 8.0 | Methods | 8000 |
| IEEE TGARS | 6.5 | Algorithms | 8000 |
| Remote Sensing | 5.0 | Broad | 15000 |
| Journal of Geophysical Research | 5.0 | Earth science | 8000 |
| GIScience & Remote Sensing | 4.5 | GIS integration | 8000 |

---

## Invocation Examples

This skill should be invoked when:
- "Write a remote sensing classification paper"
- "Describe Landsat/Sentinel data preprocessing"
- "Write accuracy assessment section"
- "Compare classification methods for remote sensing"
- "Design change detection study"
