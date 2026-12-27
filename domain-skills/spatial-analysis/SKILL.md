---
name: spatial-analysis
description: Specialized skill for writing spatial and spatiotemporal analysis papers. Invoke when user needs to write papers about spatial statistics, spatial econometrics, spatiotemporal pattern mining, or geographic correlation analysis.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Spatial and Spatiotemporal Analysis Research Paper Writing Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../../AGENT.md#paper-loop)。

This skill provides specialized guidance for writing research papers involving spatial and spatiotemporal analysis methods.

---

## Part 1: Paper Structure

### 1.1 Standard Structure

```
1. Title
   - Method + Phenomena + "in [area]"
   - Example: "Spatiotemporal evolution of regional inequality in China: A spatial panel data analysis"

2. Abstract
   - Research question
   - Data and methods
   - Key findings
   - Implications

3. Keywords
   - Spatial statistics terms
   - Method terms
   - Application domain

4. Introduction
   - Research context
   - Literature review
   - Gap identification
   - Objectives

5. Theoretical Framework
   - Spatial dependence theory
   - Spatiotemporal dynamics

6. Data and Methods
   - Data sources
   - Variables
   - Spatial analysis methods
   - Statistical models

7. Results
   - Spatial pattern analysis
   - Temporal trends
   - Model results

8. Discussion
   - Mechanism interpretation
   - Policy implications
   - Limitations

9. Conclusion
```

---

## Part 2: Spatial Autocorrelation

### 2.1 Global Moran's I

**Template:**
```
**Global Spatial Autocorrelation:**

Moran's I statistic was calculated to measure overall spatial autocorrelation.

I = [X]
Expected I = E(I) = -1/(n-1) = [X]
Z-value = [X]
P-value = [X]

Interpretation:
The significant positive Moran’s I (p < 0.05) indicates [strong/weak] spatial clustering.
High values tend to cluster near other high values (positive autocorrelation).
```

### 2.2 Local Moran's I (LISA)

**Template:**
**
Local Spatial Autocorrelation:**

LISA analysis was conducted to identify local clusters and outliers.

**Cluster Types:**
- High-High (HH): [X]% of observations
- Low-Low (LL): [X]% of observations
- High-Low (HL): [X]% of observations
- Low-High (LH): [X]% of observations

Figure X shows the LISA cluster map.
Significant clusters (p < 0.05) are concentrated in [regions].
```

---

## Part 3: Spatial Regression

### 3.1 Spatial Lag Model (SAR)

**Template:**
```
**Spatial Lag Model:**

The spatial lag model accounts for spatial autocorrelation in the dependent variable:

y = ρWy + Xβ + ε

where:
- y: dependent variable
- W: spatial weight matrix
- ρ: spatial autoregressive coefficient
- X: independent variables
- β: coefficients
- ε: error term

**Estimation:**
Method: Maximum Likelihood (ML)
Log-likelihood: [X]
AIC: [X]
BIC: [X]

**Results:**
ρ = [X] (p < 0.05), indicating significant spatial spillover.
A 1-unit increase in [neighbor's] [variable] leads to [X] unit increase in [local variable].

R² = [X]
```

### 3.2 Spatial Error Model (SEM)

**Template:**
```
**Spatial Error Model:**

The spatial error model accounts for spatial autocorrelation in the error term:

y = Xβ + λWε + μ

where:
- λ: spatial autocorrelation coefficient
- Wε: spatially autocorrelated error
- μ: i.i.d. error

**Estimation:**
Method: Maximum Likelihood (ML)
λ = [X] (p < 0.05), confirming spatial dependence in errors.

The significant λ indicates that [unobserved factors] are spatially correlated.
```

### 3.3 Geographically Weighted Regression (GWR)

**Template:**
```
**Geographically Weighted Regression:**

GWR allows coefficients to vary spatially:

y(i) = β₀(i) + β₁(i)X₁ + β₂(i)X₂ + ... + ε(i)

**Bandwidth Selection:**
Method: [AIC/BIC/Cross-validation]
Optimal bandwidth: [X] km

**Results:**
Global R²: [X]
Local R² range: [X] - [X]

**Spatial Variation of Key Coefficients:**
[Variable] coefficient varies from [min] to [max]:
- Highest in [region]: [X]
- Lowest in [region]: [X]

This indicates [interpretation of spatial variation].
```

---

## Part 4: Spatiotemporal Analysis

### 4.1 Space-Time Cube

**Template:**
```
**Space-Time Cube Analysis:**

A space-time cube was constructed with:
- X dimension: Longitude
- Y dimension: Latitude
- Z dimension: Time ([X] time steps)

Emerging Hot Spot Analysis:
- **Sustained hot spots**: [X] locations
- **Sustained cold spots**: [X] locations
- **New hot spots**: [X] locations
- **Diminishing hot spots**: [X] locations

Figure X illustrates the space-time cube with emerging patterns.
```

### 4.2 Panel Spatial Regression

**Template:**
```
**Spatial Panel Data Model:**

The spatial panel model accounts for both spatial and temporal dependence:

y_it = ρW_y_it + X_itβ + μ_i + λ_t + ε_it

where:
- μ_i: individual (spatial unit) fixed effects
- λ_t: time fixed effects

**Model Selection:**
Hausman test: [statistic], p-value = [X]
[Fixed/Random] effects selected.

**Results:**
ρ = [X] (p < 0.05): significant spatial dependence
Time coefficient: [X] (p < 0.05): significant temporal trend

R² within = [X]
R² between = [X]
```

---

## Part 5: Point Pattern Analysis

### 5.1 Complete Spatial Randomness

**Template:**
```
**Complete Spatial Randomness (CSR) Test:**

The CSR hypothesis was tested using:

1. **Clark-Evans R statistic:**
   R = [X]
   R > 1: clustered
   R = 1: random
   R < 0: regular

   Z = [X], p < 0.05: Significantly [clustered/regular]

2. **Quadrat analysis:**
   Variance/Mean ratio = [X]
   >1: clustered, <1: regular, =1: random
```

### 5.2 Kernel Density Estimation

**Template:**
```
**Kernel Density Estimation:**

KDE was applied to estimate point intensity:

λ(u) = Σᵢ K((u-xᵢ)/h)

where:
- K: kernel function (Gaussian)
- h: bandwidth = [X] meters

**Bandwidth Selection:**
Method: [Silverman's rule / Cross-validation]
Optimal h = [X] m

**Hotspot Identification:**
Hotspots (above [X]th percentile):
- Total hotspot area: [X] km²
- Number of hotspots: [X]
- Mean hotspot size: [X] km²
```

### 5.3 Ripley's K-function

**Template:**
```
**Ripley's K-function:**

K-function was computed to analyze multi-scale clustering:

K(d) = [estimated value]

**Envelope Test:**
- 99 simulations
- Observed K(d) [above/below/between] envelope
- Significant clustering at distances [d₁] to [d₂] km
- No significant pattern at distances [d₃] km and above
```

---

## Part 6: Geodetector

### 6.1 Factor Detector

**Template:**
**
Factor Detector:**

Geodetector was used to assess the explanatory power of factors:

q = 1 - Σᵢₙᵢσ²ᵢ / nσ²

where:
- n: total sample size
- nᵢ: sample size in stratum i
- σ²: total variance
- σ²ᵢ: variance in stratum i

**Results:**

| Factor | q-value | Interpretation |
|--------|---------|----------------|
| [Variable 1] | [X] | [Strong/moderate/weak] explanatory power |
| [Variable 2] | [X] | ... |
| [Variable 3] | [X] | ... |

The factor with highest explanatory power is [X] (q = [X]).
```

### 6.2 Interaction Detector

**Template:**
```
**Interaction Detector:**

The interaction between factors was analyzed:

| Factor A | Factor B | Interaction | Type |
|----------|----------|-------------|------|
| [X] | [Y] | [q(A∩B)] | [Enhancing/Weakened/Nonlinear] |

**Types:**
- Enhancing: q(A∩B) > q(A) + q(B)
- Weakened: q(A∩B) < min(q(A), q(B))
- Nonlinear: q(A∩B) < q(A) + q(B) but > min(q(A), q(B))
```

---

## Part 7: Spatial Data Sources

### 7.1 Common Spatial Data

| Data | Source | Application |
|------|--------|-------------|
| Administrative boundaries | GADM, NGCC | Spatial units |
| Census data | Statistics bureau | Socioeconomic |
| Nighttime light | DMSP/VIIRS | Economic activity |
| Road network | OSM, Baidu | Network analysis |
| POI | Gaode, OSM | Urban functions |

### 7.2 Weight Matrix

**Template:**
```
**Spatial Weight Matrix:**

A [queen/contiguous/k-nearest] spatial weight matrix was constructed:

W_ij = 1/d^α_ij

where:
- d_ij: distance between units i and j
- α = [X]: distance decay parameter

**Parameter Selection:**
- Row-standardized for interpretation
- Distance threshold: [X] km (based on [criterion])
- K-nearest neighbors: [X] (for irregular units)
```

---

## Part 8: Model Diagnostics

### 8.1 Model Comparison

**Template:**
```
**Model Comparison:**

| Model | Log-L | AIC | BIC | R² |
|-------|-------|-----|-----|-----|
| OLS | [X] | [X] | [X] | [X] |
| SEM | [X] | [X] | [X] | [X] |
| SAR | [X] | [X] | [X] | [X] |
| GWR | [X] | - | - | [X] |

**Selection Criteria:**
- [Lowest AIC/BIC / Likelihood ratio test]
- Best model: [X]
```

### 8.2 Diagnostics

**Template:**
```
**Diagnostic Tests:**

1. **Lagrange Multiplier (LM) tests:**
   - LM-lag: [X], p-value: [X]
   - LM-error: [X], p-value: [X]
   - Robust LM-lag: [X], p-value: [X]
   - Robust LM-error: [X], p-value: [X]

2. **Interpretation:**
   LM-error significant but LM-lag not → SEM preferred
   Both significant → [Robust version] preferred
```

---

## Part 9: Visualization

### 9.1 Spatial Pattern Maps

| Type | Application | Tools |
|------|-------------|-------|
| Choropleth | Attribute values | QGIS, ArcGIS |
| LISA cluster | Local autocorrelation | GeoDa, PySAL |
| Hot/cold spots | Significance map | ArcGIS |
| Bivariate map | Two variables | QGIS |

### 9.2 Temporal Visualization

**Template:**
```
**Time Series Maps:**

To illustrate temporal evolution, we created [X] maps at [interval]:
- [Year 1]: [Key pattern]
- [Year 2]: [Key pattern]
- ...

Animated visualization shows [trend description].
```

---

## Part 10: Quality Checklist

### 10.1 Methodological Rigor

- [ ] Spatial dependence tested
- [ ] Appropriate spatial model selected
- [ ] Weight matrix justified
- [ ] Model diagnostics reported

### 10.2 Interpretation

- [ ] Spatial effects interpreted
- [ ] Mechanism explained
- [ ] Limitations acknowledged

### 10.3 Reproducibility

- [ ] Data sources documented
- [ ] Parameter values specified
- [ ] Software and version noted

---

## Part 11: Top Journals

| Journal | Focus | Impact Factor |
|---------|-------|---------------|
| IJGIS | Spatial methods | 6.0 |
| Spatial Economic Analysis | Spatial econometrics | 3.0 |
| Journal of Geographical Systems | Spatial analysis | 3.0 |
| Computers, Environment and Urban Systems | GIS applications | 5.0 |

---

## Invocation Examples

This skill should be invoked when:
- "Write spatial autocorrelation analysis paper"
- "Apply spatial regression models"
- "Analyze spatiotemporal patterns"
- "Use Geodetector for factor analysis"
- "Write point pattern analysis paper"
