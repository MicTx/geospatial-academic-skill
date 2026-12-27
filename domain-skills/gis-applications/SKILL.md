---
name: gis-applications
description: Specialized skill for writing GIS application papers. Invoke when user needs to write papers about geographic information systems, spatial analysis, spatial data mining, or WebGIS development.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# GIS Application Research Paper Writing Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../../AGENT.md#paper-loop)。

This skill provides specialized guidance for writing research papers in GIS domain, focusing on spatial analysis, spatial modeling, and GIS applications.

---

## Part 1: GIS Paper Structure

### 1.1 Standard Structure

```
1. Title
   - Application domain + GIS technique + "A case study of..."
   - Example: "WebGIS-based real-time flood monitoring system: Design and implementation"

2. Abstract
   - Problem: GIS application need
   - Method: GIS techniques employed
   - Results: Key outcomes
   - Conclusion: Practical significance

3. Keywords (5-7)
   - GIS-related terms
   - Application domain
   - Technical terms

4. Introduction
   - Section 1.1: Application background
   - Section 1.2: GIS role and significance
   - Section 1.3: Literature review
   - Section 1.4: Research objectives

5. Theoretical Basis / Methodology
   - Section 2.1: [Theory/Principle 1]
   - Section 2.2: [Theory/Principle 2]

6. Case Study / Application
   - Section 3.1: Study area
   - Section 3.2: Data sources
   - Section 3.3: System design / Analysis method
   - Section 3.4: Implementation

7. Results
   - Section 4.1: [Finding 1]
   - Section 4.2: [Finding 2]

8. Discussion
   - Section 5.1: Practical implications
   - Section 5.2: Limitations

9. Conclusion
```

---

## Part 2: Spatial Analysis Methods

### 2.1 Spatial Query and Selection

**Template:**
```
Spatial query was performed to identify target features.
The selection criteria include:

1. [Criterion 1]: [Description]
   - Using [operation type] operation
   - Threshold: [Value]

2. [Criterion 2]: [Description]
   - Buffer distance: [Value] meters
   - Intersection with [layer]

As a result, [X] features were selected from [total],
accounting for [X]% of the study area.
```

### 2.2 Buffer Analysis

**Template:**
```
Buffer analysis was conducted to identify areas within [distance]
of [target feature type].

Three buffer zones were created:
- Zone 1: 0-[X] m (core zone)
- Zone 2: [X]-[Y] m (transition zone)
- Zone 3: [Y]-[Z] m (influence zone)

The buffer operation was performed using [software/method],
and the total buffered area is [X] km².
```

### 2.3 Network Analysis

**Template:**
```
Network analysis was conducted using [road network dataset].
The network consists of [X] nodes and [Y] edges.

**Shortest Path Analysis:**
The OD matrix was computed for [X] origin-destination pairs.
The average travel time is [X] minutes.

**Service Area Analysis:**
Service areas were calculated for [facility type]
with travel time thresholds of 5, 10, and 15 minutes.
[X]% of the population is within 10-minute reach.
```

### 2.4 Spatial Interpolation

**Methods:**
| Method | Application | Parameters |
|--------|------------|------------|
| IDW | Point data interpolation | Power (p=2) |
| Kriging | Optimal interpolation | Variogram model |
| Spline | Smooth surface | Tension/Smoothing |
| TIN | Terrain modeling | Breaklines |

**Template:**
```
Spatial interpolation was performed using [method].
For IDW, the power parameter was set to [X],
which provides optimal balance between local and global effects.

The interpolation accuracy was validated using [cross-validation method],
with RMSE of [X] and R² of [X].
```

### 2.5 Terrain Analysis

**Template:**
```
Terrain analysis was conducted using the DEM with [resolution].

**Elevation Derivatives:**
- Slope: Calculated using [method], ranging from [X]° to [Y]°
- Aspect: Categorized into [X] classes (N, NE, E, etc.)
- Hillshade: Computed with solar azimuth [X]° and altitude [Y]°

**Hydrological Analysis:**
- Flow direction: D8 algorithm
- Catchment areas: [X] sub-basins delineated
- Stream network: Extracted using threshold of [X] cells
```

### 2.6 Spatial Statistics

**Template:**
```
**Spatial Autocorrelation:**
Moran's I was calculated to assess spatial autocorrelation.
The result (I = [X], p < 0.05) indicates [significant clustering/dispersion].

**Hot Spot Analysis (Getis-Ord Gi*):**
Hot spots and cold spots were identified at significance level of 0.05.
[Figure X] shows the z-score distribution.

**Spatial Regression:**
Spatial lag model was applied to account for spatial dependence.
The spatial coefficient (ρ = [X]) is significant (p < 0.05),
confirming the presence of spatial spillover effects.
```

---

## Part 3: GIS System Development

### 3.1 System Architecture

**Template:**
```
The GIS system adopts a [Client-Server/Browser-Server/Three-tier] architecture.

**Client Layer:**
- Frontend: [Technology, e.g., React + Leaflet]
- Functions: [User interface, map interaction]

**Business Logic Layer:**
- Backend: [Technology, e.g., Python/Django, Node.js]
- GIS Engine: [GeoServer/MapServer/PostGIS]
- Functions: [Spatial analysis, data processing]

**Data Layer:**
- Spatial Database: [PostgreSQL/PostGIS, GeoServer]
- Data Format: [Shapefile, GeoJSON, GeoTIFF]

Figure X illustrates the system architecture.
```

### 3.2 WebGIS Implementation

**Template:**
```
The WebGIS application was developed using [technology stack].

**Map Display:**
- Base map: [OpenStreetMap/Baidu Map/Gaode Map]
- Projection: Web Mercator (EPSG:3857)

**Functions:**
1. [Function 1]: Implemented using [library/method]
2. [Function 2]: Implemented using [library/method]

**Performance:**
- Initial load time: [X] seconds
- Map pan/zoom: [smooth/with delay]
- Spatial query response: [X] seconds for [Y] features
```

### 3.3 Database Design

**Template:**
```
The spatial database was designed using [PostGIS/Oracle Spatial].

**Tables:**
- [Table 1]: [Purpose]
  - Primary key: [field]
  - Spatial column: [field] (geometry type)
  - Index: [spatial index on field]

- [Table 2]: [Purpose]
  - ...

**Spatial Index:**
R-tree index was created on the geometry column for efficient
spatial queries. The query performance improved by [X]% after indexing.
```

---

## Part 4: Spatial Decision Support

### 4.1 Site Selection

**Template:**
```
**Multi-criteria Site Selection:**

Criteria were identified based on [literature/expert opinion]:
1. [Criterion 1]: Weight [X]%, Threshold: [value]
2. [Criterion 2]: Weight [X]%, Threshold: [value]
3. [Criterion 3]: Weight [X]%, Threshold: [value]

**Weighting Method:**
Analytical Hierarchy Process (AHP) was used to determine weights.
The consistency ratio (CR = [X]) is acceptable (< 0.1).

**Analysis:**
Boolean overlay was applied to combine criteria.
The final suitable areas cover [X] km², [X]% of the study area.

Figure X shows the suitability map with [X] classes.
```

### 4.2 Spatial Optimization

**Template:**
```
**Location-Allocation Optimization:**

Objective: Minimize total travel distance to facilities

Constraints:
- Number of facilities: [X]
- Minimum demand threshold: [Y]
- Maximum distance: [Z] km

Results:
- Optimal locations: [X] sites selected
- Total coverage: [X]% of demand points
- Average distance: [X] km

The optimization was solved using [GIS built-in/heuristic/exact] method.
```

---

## Part 5: Data Quality and Validation

### 5.1 Data Sources Description

**Template:**
```
**Spatial Data:**
- Road network: [Source, e.g., OSM, year], [X] km total
- Land use: [Source, year], [resolution]
- DEM: [Source], [resolution]
- Points of interest: [Source], [X] points

**Attribute Data:**
- [Data type 1]: [Source], [X] records
- [Data type 2]: [Source], [X] records

**Data Quality:**
- Positional accuracy: RMSE < [X] m
- Attribute accuracy: [X]%
- Completeness: [X]%
```

### 5.2 Accuracy Assessment

**Template:**
```
The accuracy of spatial analysis results was validated
using [method: independent validation/ground truth/cross-validation].

**Point-level Accuracy:**
[X] sample points were collected from [source].
The positional error has mean [X] m and RMSE [X] m.

**Area-level Accuracy:**
Comparison with ground truth shows:
- Overall accuracy: [X]%
- Kappa: [X]

**Sensitivity Analysis:**
Results are stable within parameter variation of ±[X]%.
```

---

## Part 6: Visualization Guidelines

### 6.1 Map Design

**Elements Required:**
- Title
- Legend
- Scale bar
- North arrow
- Coordinate grid (if applicable)
- Data source attribution

**Color Schemes:**
- Sequential: For ranked data (e.g., density)
- Diverging: For data with midpoint (e.g., change)
- Categorical: For discrete classes (e.g., land use)

### 6.2 Spatial Visualization Types

| Type | Application | Tools |
|------|-------------|-------|
| Choropleth map | Area data | QGIS, ArcGIS |
| Proportional symbol | Point data | QGIS, Python |
| Flow map | Movement data | ArcGIS, D3.js |
| Heat map | Density | Leaflet, Mapbox |
| 3D visualization | Terrain, buildings | ArcGIS 3D, Cesium |

---

## Part 7: Common GIS Analysis Descriptions

### 7.1 Buffer and Overlay

**Template:**
```
First, buffer zones were created around [target features]
at distances of [X] m, [Y] m, and [Z] m.

Then, spatial overlay was performed between the buffer zones
and [secondary layer] to identify [characteristic].

The overlay result shows that [X]% of [feature type]
is located within [distance] of [target].
```

### 7.2 Network Analysis

**Template:**
```
The road network dataset comprises [X] km of roads,
including [X] km of highways, [X] km of primary roads,
and [X] km of secondary roads.

Network analysis was conducted using ArcGIS Network Analyst.
Travel time was estimated based on road class and speed limits.

The results reveal that [X]% of the study area
is within [X] minutes travel time to [facility type].
```

### 7.3 Geocoding and Georeferencing

**Template:**
```
Address geocoding was performed using [service/method].
Out of [X] addresses, [Y] were successfully geocoded (success rate: [X]%).

The geocoded points were projected to [CRS],
and a spatial offset of [X] m was observed based on ground truth validation.

For image georeferencing, [X] control points were used.
The RMS error is [X] pixels, meeting the required accuracy of [threshold].
```

---

## Part 8: Quality Checklist

### 8.1 Method Description

- [ ] GIS software and version specified
- [ ] Spatial analysis methods explained
- [ ] Parameters documented
- [ ] Data sources clearly stated

### 8.2 Spatial Reference

- [ ] Coordinate reference system specified
- [ ] Projection parameters provided
- [ ] Datum transformation noted (if applicable)

### 8.3 Results Validation

- [ ] Accuracy assessment conducted
- [ ] Sensitivity analysis performed
- [ ] Limitations acknowledged

### 8.4 Visualization

- [ ] Maps include all required elements
- [ ] Appropriate symbology used
- [ ] Legends clear and complete

---

## Part 9: Top GIS Journals

| Journal | Focus | Impact Factor |
|---------|-------|---------------|
| IJGIS | GIS methods | 6.0 |
| GIScience & Remote Sensing | GIS integration | 4.5 |
| Applied Geography | Applications | 5.0 |
| Computers, Environment and Urban Systems | Urban GIS | 5.0 |
| Transactions in GIS | GIS methods | 3.0 |

---

## Invocation Examples

This skill should be invoked when:
- "Write a GIS application paper"
- "Describe spatial analysis methods"
- "Design WebGIS system"
- "Write site selection analysis"
- "Perform network analysis"
