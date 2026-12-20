# Data Acquisition Rules

## Source Citation Rules

### Required Elements

- [ ] Data provider/creator
- [ ] Publication date/version
- [ ] Data title
- [ ] Access date and URL
- [ ] License (if applicable)

### Citation Format

```
Author/Provider. (Year). Title. Publisher. URL. (Accessed: Date)
```

## Quality Check Rules

### Data Quality

- [ ] Accuracy assessment reported
- [ ] Spatial resolution appropriate
- [ ] Temporal coverage sufficient
- [ ] Missing data documented

### Preprocessing

- [ ] All preprocessing steps documented
- [ ] Software and version noted
- [ ] Parameters specified
- [ ] Quality metrics calculated

## Preprocessing Standards

### Remote Sensing

| Step | Must Report |
|------|-------------|
| Atmospheric correction | Method, software |
| Cloud masking | Threshold, software |
| Resampling | Method, target resolution |
| Compositing | Temporal window, criteria |

### Geospatial

| Step | Must Report |
|------|-------------|
| Projection | EPSG code |
| Buffer distance | Unit, distance |
| Aggregation | Method, unit |

## TOP SCI Requirements

### Data Description

- Complete data sources with citations
- Data collection methodology
- Quality assessment metrics
- Known limitations

### Reproducibility

- Sufficient detail for replication
- Code/scripts provided if possible
- Parameters documented
- Processing chain described
