# Experiments Design

> Extracted from `../SKILL.md`. Loaded on demand.

## Part 4: Experiments Design

### 4.1 Study Areas and Data

**Data Selection Criteria:**
- Representative of typical use cases
- Availability of ground truth
- Diverse conditions (cloud cover, seasonality)
- Standard benchmark status

**Template:**
```
To validate the proposed method, we conducted experiments
on [X] study areas with varying characteristics:

**Study Area 1: [Name]**
- Location: [Coordinates]
- Characteristics: [Climate, land cover, etc.]
- Data: [Satellite, date, resolution]

**Study Area 2: [Name]**
...
```

### 4.2 Comparison Methods

**Selection Criteria:**
- State-of-the-art methods
- Classic/baseline methods
- Methods with similar assumptions
- Published in reputable venues

**Template:**
```
The proposed method was compared with [X] existing methods:

1. **Method A (Author, Year)**: [Brief description]
   - Representative of [category]
   - Widely used as baseline

2. **Method B (Author, Year)**: [Brief description]
   - Most similar to our approach in [aspect]
   - Competitive performance in [task]

3. **[Baseline]**: [Simple baseline for comparison]
```

### 4.3 Evaluation Metrics

**For Regression/Retrieval:**
```
- Root Mean Square Error (RMSE)
- Mean Absolute Error (MAE)
- Coefficient of Determination (R²)
- Correlation Coefficient (r)
- Structural Similarity Index (SSIM)
```

**For Classification:**
```
- Overall Accuracy (OA)
- Kappa Coefficient
- F1-Score (per class and macro)
- Producer's/User's Accuracy
```

**For Image/Interpolation:**
```
- Peak Signal-to-Noise Ratio (PSNR)
- Spectral Angle Mapper (SAM)
- Spatial Correlation Coefficient
```

---


