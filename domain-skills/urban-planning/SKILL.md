---
name: urban-planning
description: Specialized skill for writing urban planning and smart city research papers. Invoke when user needs to write papers about urban morphology, transportation, sustainability, or smart city development.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Urban Planning Research Paper Writing Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../../AGENT.md#paper-loop)。

This skill provides specialized guidance for writing research papers in urban planning domain, focusing on urban morphology, transportation, sustainability, and smart city applications.

---

## Part 1: Urban Planning Paper Structure

### 1.1 Standard Structure

```
1. Title
   - Research topic + Method/Application + "in [city]"
   - Example: "Spatiotemporal patterns of urban sprawl in Beijing: A multi-scale analysis using nighttime light data"

2. Abstract
   - Background: Urban planning issue
   - Methods: Data and methods
   - Results: Key findings with metrics
   - Conclusion: Policy implications

3. Keywords (5-7)
   - Urban planning terms
   - Method terms
   - Study area

4. Introduction
   - Section 1.1: Urban development context
   - Section 1.2: Planning challenges
   - Section 1.3: Literature review
   - Section 1.4: Research gap and objectives

5. Study Area
   - Location and extent
   - Urban development history
   - Current planning status

6. Data and Methods
   - Section 3.1: Data sources
   - Section 3.2: Indicators/Measures
   - Section 3.3: Analysis methods

7. Results
   - Section 4.1: [Finding 1]
   - Section 4.2: [Finding 2]

8. Discussion
   - Section 5.1: Policy implications
   - Section 5.2: Planning recommendations
   - Section 5.3: Limitations

9. Conclusion
```

---

## Part 2: Urban Sprawl Analysis

### 2.1 Sprawl Indicators

**Template:**
```
**Urban Sprawl Metrics:**

1. **Spatial Sprawl:**
   - Built-up area expansion: [X] km² per year
   - Sprawl index: [X]
   - Edge expansion rate: [X]%

2. **Density Metrics:**
   - Population density gradient: [slope value]
   - Built-up density: [X] persons/km²
   - Floor area ratio (FAR): [X]

3. **Morphological Metrics:**
   - Compactness index: [X]
   - Fragmentation index: [X]
   - Shape index: [X]
```

### 2.2 Land Use Change Analysis

**Template:**
```
**Land Use Transition Matrix:**

| From/To | Urban | Cropland | Forest | Water |
|---------|-------|----------|--------|-------|
| Urban   | [X]   | [X]      | [X]    | [X]   |
| Cropland| [X]   | [X]      | [X]    | [X]   |

**Key Findings:**
- Urban expansion consumed [X] km² of [land type]
- The primary conversion pattern is [A] → [B]
- [X]% of new urban land came from [source]
```

### 2.3 Urban Growth Boundary Analysis

**Template:**
```
**Urban Growth Boundary (UGB) Effectiveness:**

The UGB was established in [year] with area of [X] km².

**Compliance Analysis:**
- Area inside UGB: [X] km² ([X]%)
- Area outside UGB: [X] km² ([X]%)
- Encroachment rate: [X]%

**Effectiveness:**
- UGB has [effective/limited] control on urban expansion
- Average annual growth inside: [X] km²
- Average annual growth outside: [X] km²
```

---

## Part 3: Urban Morphology

### 3.1 Spatial Pattern Metrics

**Template:**
```
**Morphological Analysis:**

1. **Street Network:**
   - Street density: [X] km/km²
   - Intersection density: [X] per km²
   - Average block size: [X] m²

2. **Building Patterns:**
   - Building coverage ratio: [X]%
   - Mean building height: [X] m
   - Floor area ratio: [X]

3. **Open Space:**
   - Open space ratio: [X]%
   - Green space per capita: [X] m²/person
```

### 3.2 Gentrification Analysis

**Template:**
```
**Gentrification Indicators:**

1. **Socioeconomic Changes:**
   - Income change: +[X]%
   - Education level change: +[X]%
   - Housing price change: +[X]%

2. **Physical Changes:**
   - Renovation rate: [X]%
   - New construction: [X] units
   - Building age reduction: [X] years

3. **Displacement:**
   - Population change: -[X]%
   - Ethnic composition change: [X]%

The gentrification intensity index is [X] (scale 0-1).
```

---

## Part 4: Transportation Analysis

### 4.1 Accessibility Analysis

**Template:**
```
**Accessibility Metrics:**

1. **Gravity-based Accessibility:**
   - Jobs accessibility: [X] jobs within 30-min travel
   - Retail accessibility: [X] m² within 30-min travel
   - Healthcare accessibility: [X] facilities within 30-min travel

2. **Cumulative Opportunity:**
   - % of population within 30 min of CBD: [X]%
   - % of population within 30 min of hospital: [X]%
   - % of population within 30 min of school: [X]%

3. **Public Transit Accessibility:**
   - Transit stops per km²: [X]
   - % of area within 500m of transit: [X]%
   - Average wait time: [X] minutes
```

### 4.2 Travel Behavior Analysis

**Template:**
```
**Modal Split:**

| Mode | Share (%) | Change (%) |
|------|-----------|------------|
| Car | [X] | [±X] |
| Bus | [X] | [±X] |
| Metro | [X] | [±X] |
| Bicycle | [X] | [±X] |
| Walking | [X] | [±X] |

**Travel Time:**
- Average commute time: [X] minutes
- Public transit: [X] minutes
- Private car: [X] minutes
```

### 4.3 Traffic Demand Analysis

**Template:**
```
**Traffic Volume:**

- Average daily traffic (ADT): [X] vehicles/day
- Peak hour volume: [X] vehicles/hour
- Volume/capacity ratio: [X]

**Congestion:**
- Travel time index: [X]
- Congestion delay: [X] hours/year
- Speed reduction: [X]% during peak
```

---

## Part 5: Urban Sustainability

### 5.1 Urban Heat Island Analysis

**Template:**
```
**UHI Intensity:**

- Mean UHI intensity: [X]°C
- Maximum UHI intensity: [X]°C
- UHI spatial extent: [X] km²

**Driving Factors:**
- Impervious surface: r = [X] (p < 0.05)
- NDVI: r = -[X] (p < 0.05)
- Building density: r = [X] (p < 0.05)

**Mitigation Strategies:**
- Green space expansion: Reduces UHI by [X]°C
- Cool roof: Reduces UHI by [X]°C
```

### 5.2 Carbon Emission Analysis

**Template:**
```
**Carbon Emissions:**

1. **By Sector:**
   - Transportation: [X] tCO₂/year ([X]%)
   - Buildings: [X] tCO₂/year ([X]%)
   - Industry: [X] tCO₂/year ([X]%)

2. **Per Capita:**
   - Total per capita: [X] tCO₂/person/year
   - Compare to national average: [±X]%

3. **Spatial Distribution:**
   - Hotspot areas identified in [zones]
   - Emission intensity: [X] tCO₂/km²
```

### 5.3 Ecosystem Services

**Template:**
```
**Ecosystem Service Values:**

1. **Provisioning Services:**
   - Food production: $[X]/ha/year
   - Water supply: $[X]/ha/year

2. **Regulating Services:**
   - Carbon sequestration: $[X]/ha/year
   - Air quality regulation: $[X]/ha/year
   - Urban heat mitigation: $[X]/ha/year

3. **Cultural Services:**
   - Recreation: $[X]/ha/year
   - Aesthetic value: $[X]/ha/year

Total ecosystem service value: $[X] million/year
```

---

## Part 6: Smart City

### 6.1 Smart City Indicators

**Template:**
```
**Smart City Assessment:**

| Dimension | Indicator | Value | Score |
|-----------|-----------|-------|-------|
| Smart Economy | GDP per capita | $[X] | [X]/10 |
| Smart Mobility | Transit ridership | [X]% | [X]/10 |
| Smart Environment | Air quality (AQI) | [X] | [X]/10 |
| Smart People | Education level | [X]% | [X]/10 |
| Smart Living | Healthcare access | [X]% | [X]/10 |
| Smart Governance | E-government | [X]% | [X]/10 |

Overall smart city index: [X]/100
```

### 6.2 IoT and Sensor Data

**Template:**
```
**Sensor Network:**

- Air quality sensors: [X] stations
- Traffic sensors: [X] locations
- Noise sensors: [X] locations
- Energy meters: [X] buildings

**Data Characteristics:**
- Temporal resolution: [X] minutes
- Spatial coverage: [X]%
- Data volume: [X] GB/day

**Applications:**
- Real-time monitoring: [system]
- Predictive analytics: [model]
- Decision support: [platform]
```

---

## Part 7: Data Sources

### 7.1 Urban Data Sources

| Data Type | Source | Application |
|-----------|--------|-------------|
| Nighttime light | DMSP/VIIRS | Urban extent |
| Land use | GlobeLand30, FROM-GLC | LULC change |
| POI | Gaode, OSM | Land function |
| Traffic | GPS, sensors | Mobility |
| Census | Statistics bureau | Demographics |
| Building | OpenStreetMap | Morphology |

### 7.2 Survey Data

**Template:**
```
**Household Survey:**

- Sample size: [X] households
- Survey period: [dates]
- Sampling method: [stratified random]
- Response rate: [X]%

**Data Collected:**
- Socioeconomic: Income, education, occupation
- Housing: Type, size, tenure
- Travel: Mode, destination, frequency
- Perception: [X] Likert scale questions
```

---

## Part 8: Analysis Methods

### 8.1 Statistical Methods

**Template:**
```
**Regression Analysis:**

Multiple linear regression was employed to identify
factors affecting [dependent variable].

Model: Y = β₀ + β₁X₁ + β₂X₂ + ... + ε

Results:
- R² = [X]
- Adjusted R² = [X]
- F-statistic = [X] (p < 0.001)

Significant predictors:
- [Variable 1]: β = [X] (p < 0.05)
- [Variable 2]: β = [X] (p < 0.05)
```

### 8.2 Spatial Analysis

**Template:**
```
**Geographically Weighted Regression (GWR):**

GWR was applied to capture spatial non-stationarity.

Bandwidth selection: [AIC/BIC]
Optimal bandwidth: [X] km

Results:
- Global R²: [X]
- Local R² range: [X] - [X]

Spatial variation in coefficient for [variable]:
- Downtown: [X]
- Suburban: [X]
```

---

## Part 9: Policy Implications

### 9.1 Writing Template

**Template:**
```
**Policy Implications:**

Based on our findings, we propose the following recommendations:

1. **For Urban Planning:**
   - [Recommendation 1]: [Specific action]
   - Expected impact: [Quantified effect]

2. **For Transportation:**
   - [Recommendation 2]: [Specific action]
   - Expected impact: [Quantified effect]

3. **For Sustainability:**
   - [Recommendation 3]: [Specific action]
   - Expected impact: [Quantified effect]
```

---

## Part 10: Quality Checklist

### 10.1 Urban Planning Standards

- [ ] Clear policy context
- [ ] Practical implications
- [ ] Stakeholder consideration
- [ ] Scale-appropriate analysis
- [ ] Longitudinal perspective

### 10.2 Data Requirements

- [ ] Multi-source data integration
- [ ] Temporal coverage adequate
- [ ] Spatial resolution appropriate
- [ ] Data quality documented

### 10.3 Analysis Rigor

- [ ] Appropriate methods
- [ ] Sensitivity analysis
- [ ] Limitations acknowledged
- [ ] Policy recommendations evidence-based

---

## Part 11: Top Urban Planning Journals

| Journal | Focus | Impact Factor |
|---------|-------|---------------|
| Cities | Urban studies | 6.0 |
| Landscape and Urban Planning | Planning | 8.0 |
| Urban Studies | Urban studies | 4.5 |
| Journal of Urban Affairs | Urban policy | 3.0 |
| International Journal of Urban and Regional Research | Planning | 4.0 |

---

## Invocation Examples

This skill should be invoked when:
- "Write urban sprawl analysis paper"
- "Analyze urban morphology"
- "Write transportation research paper"
- "Assess urban sustainability"
- "Design smart city research"
