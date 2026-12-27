---
name: gis-spatial-analysis
description: Comprehensive GIS and spatial analysis methods for geospatial research. Covers spatial autocorrelation (Moran's I), hotspot analysis, spatial regression, and geostatistics.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# GIS Spatial Analysis

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides comprehensive GIS and spatial analysis methods for geospatial research.

---

## Part 1: Spatial Analysis Methods

### 1.1 Spatial Autocorrelation

| Method | Description | Application |
|--------|-------------|-------------|
| Moran's I | Global autocorrelation | Overall clustering |
| Geary's C | Local differences | Dissimilarity |
| Join Count | Categorical data | Spatial association |
| Getis-Ord Gi* | Hot spot detection | Local clusters |

### 1.2 Spatial Regression

| Method | Description | Application |
|--------|-------------|-------------|
| OLS | Ordinary least squares | Baseline |
| SAR | Spatial autoregressive | Spatial dependence |
| SEM | Spatial error model | Spatial dependence in error |
| GWR | Geographically weighted | Non-stationarity |

### 1.3 Point Pattern Analysis

| Method | Description | Application |
|--------|-------------|-------------|
| Kernel Density | Continuous surface | Hot spots |
| Nearest Neighbor | Clustering degree | Point distribution |
| Ripley's K | Multi-distance | Scale dependence |
| K-function | Second-order effects | Pattern at scales |

---

## Part 2: Spatiotemporal Analysis

### 2.1 Spatiotemporal Patterns

| Method | Description |
|--------|-------------|
| ST-Scan | Emerging hot spot detection |
| Emerging Hot Spot | Trend analysis |
| Local Moran's I (t) | Time-space clusters |
| Space-time cube | Visualization |

### 2.2 Spatiotemporal Modeling

| Method | Application |
|--------|-------------|
| Space-time autoregressive | Forecasting |
| Panel spatial models | Cross-sectional dependence |
| Spatial difference-in-differences | Causal inference |

### 2.3 Movement Analysis

| Method | Description |
|--------|-------------|
| Trajectory analysis | Movement patterns |
| Origin-destination | Flow patterns |
| Space-time accessibility | Accessibility measures |

---

## Part 3: Spatial Modeling

### 3.1 Interpolation Methods

| Method | Description | Best For |
|--------|-------------|----------|
| IDW | Inverse distance weighting | Smooth surfaces |
| Kriging | Geostatistical | Optimal prediction |
| Spline | Smooth interpolation | Terrain |
| Radial basis | Neural network | Complex surfaces |

### 3.2 Network Analysis

| Method | Application |
|--------|-------------|
| Shortest path | Optimal routes |
| Service area | Coverage areas |
| OD matrix | Origin-destination flows |
| Location-allocation | Facility placement |

### 3.3 Surface Analysis

| Method | Description |
|--------|-------------|
| Slope/Aspect | Terrain derivatives |
| Viewshed | Visibility analysis |
| Flow direction | Hydrological modeling |
| Terrain classification | Landform identification |

---

## Part 4: Spatial Weights Matrix

### 4.1 Weights Matrix Types

| Type | Description | Best For |
|------|-------------|----------|
| Contiguity | Shared boundary | Polygons |
| Distance band | Fixed distance | Points |
| K-nearest | K neighbors | Uneven distribution |
| Inverse distance | Distance decay | Continuous phenomena |

### 4.2 Weights Selection

| Consideration | Recommendation |
|---------------|----------------|
| Data distribution | Contiguity for polygons |
| Scale | Distance threshold based on range |
| Sensitivity | Test multiple specifications |
| Normalization | Row standardization common |

---

## Part 5: TOP SCI Reporting Standards

### 5.1 Method Reporting

| Element | Required |
|---------|----------|
| Software | Name, version |
| Parameters | All values specified |
| Spatial weights | Definition, justification |
| Significance level | α reported |

### 5.2 Results Reporting

| Element | Description |
|---------|-------------|
| Maps | Clear, properly scaled |
| Statistics | Values, p-values, CIs |
| Diagnostics | Model fit, residuals |

### 5.3 Common Issues

| Issue | Solution |
|-------|----------|
| Spatial dependence ignored | Use spatial models |
| Scale effect ignored | Multi-scale analysis |
| Modifiable Areal Unit | Sensitivity analysis |

---

## Invocation Examples

This skill should be invoked when:
- "Conduct spatial analysis"
- "Perform hotspot analysis"
- "Run spatial regression"
- "Spatial autocorrelation test"
- "空间自相关分析"
- "如何做热点分析"
- "空间回归模型"
