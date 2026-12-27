---
name: data-acquisition
description: Acquire and process multi-source data for empirical geospatial studies. Covers remote sensing (Landsat, Sentinel), geospatial big data, census, and environmental data sources with preprocessing guidance.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Data Acquisition

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill helps researchers acquire and process multi-source data for empirical studies.

---

## Part 1: Remote Sensing Data

### 1.1 Major Satellite Systems

| Satellite | Spatial Resolution | Temporal Resolution | Application |
|-----------|-------------------|---------------------|--------------|
| Sentinel-2 | 10-60m | 5 days | Land cover, vegetation |
| Landsat 8/9 | 15-100m | 16 days | Long-term analysis |
| MODIS | 250-1000m | Daily | Large scale, time series |
| Planet | 3-5m | Daily | High resolution |
| LiDAR | Point cloud | On-demand | Elevation, structure |

### 1.2 Data Sources

| Source | URL | Type |
|--------|-----|------|
| Google Earth Engine | code.earthengine.google.com | Cloud computing |
| USGS EarthExplorer | earthexplorer.usgs.gov | Landsat, DEM |
| ESA Copernicus | scihub.copernicus.eu | Sentinel |
| Microsoft Planetary Computer | planetarycomputer.microsoft.com | Analysis-ready |

### 1.3 Data Selection Criteria

| Criterion | Consideration |
|-----------|---------------|
| Spatial resolution | Match study scale |
| Temporal resolution | Match phenomenon dynamics |
| Spectral bands | Required for analysis |
| Data quality | Cloud cover, gaps |
| Cost | Free vs commercial |

---

## Part 2: Geospatial Data

### 2.1 Vector Data Sources

| Data Type | Sources |
|-----------|---------|
| Administrative boundaries | GADM, Natural Earth |
| Transportation | OpenStreetMap |
| Land use | GlobeLand30, FROM-GLC |
| POI data | Gaode, Baidu |

### 2.2 Demographic Data

| Source | Content |
|--------|---------|
| World Bank | Development indicators |
| China Statistical Yearbook | Provincial data |
| NASA SEDAC | Gridded population |
| Google Mobility | Movement data |

### 2.3 Data Quality Assessment

| Metric | Description |
|--------|-------------|
| Accuracy | Correctness of values |
| Completeness | Missing data percentage |
| Consistency | Temporal and spatial coherence |
| Timeliness | Currency of data |

---

## Part 3: Data Preprocessing

### 3.1 Remote Sensing Preprocessing

| Step | Description | Tools |
|------|-------------|-------|
| Radiometric correction | Convert DN to reflectance | Sen2Cor, LEDAPS |
| Geometric correction | Registration to map | QGIS, ENVI |
| Atmospheric correction | Remove atmospheric effects | SNAP, FLAASH |
| Cloud masking | Remove clouds/shadows | s2cloudless |
| Resampling | Match pixel resolution | GDAL |

### 3.2 Spatial Data Processing

| Operation | Description |
|-----------|-------------|
| Projection transformation | Convert coordinate systems |
| Spatial join | Combine datasets by location |
| Buffer analysis | Create distance zones |
| Overlay analysis | Combine feature classes |
| Network analysis | shortest path, service area |

### 3.3 Data Quality Control

- [ ] Check for missing values
- [ ] Verify coordinate systems
- [ ] Assess spatial extent alignment
- [ ] Validate temporal coverage
- [ ] Document data lineage

---

## Part 4: Data Integration

### 4.1 Multi-source Integration

```
Data Integration =
  (Spatial alignment) + (Temporal alignment) + (Semantic alignment)
```

### 4.2 Integration Methods

| Method | Application |
|--------|-------------|
| Spatial join | Points to polygons |
| Temporal matching | Same time period |
| Aggregation | Dissolve to administrative units |
| Interpolation | Point to raster |

### 4.3 Integration Quality

- [ ] Spatial resolution consistency
- [ ] Temporal period matching
- [ ] Attribute compatibility
- [ ] Coordinate system alignment

---

## Part 5: TOP SCI Data Standards

### 5.1 Data Reporting Requirements

| Element | Required |
|---------|----------|
| Data sources | Complete citations |
| Preprocessing | All steps documented |
| Quality assessment | Accuracy metrics |
| Limitations | Known issues |

### 5.2 Data Availability

| Requirement | Action |
|-------------|--------|
| Published data | Cite source |
| Proprietary data | Describe access |
| Generated data | Provide code/procedure |
| Sensitive data | Explain restrictions |

---

## Invocation Examples

This skill should be invoked when:
- "Find data for my study"
- "How to get satellite data"
- "Download Landsat/Sentinel data"
- "Where to find population data"
- "数据获取"
- "如何下载遥感数据"
- "找不到研究数据怎么办"
