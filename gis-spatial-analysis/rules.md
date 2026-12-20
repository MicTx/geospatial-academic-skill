# GIS Spatial Analysis Rules

## Method Selection Rules

### Spatial Dependence

- [ ] Test for spatial autocorrelation before modeling
- [ ] If significant, use spatial model (SAR, SEM, GWR)
- [ ] Report Lagrange multiplier tests

### Scale Effects

- [ ] Consider scale of phenomenon
- [ ] Test sensitivity to distance thresholds
- [ ] Report scale used and justification

## Reporting Standards

### Required Elements

| Element | Content |
|---------|---------|
| Software | Name, version, platform |
| Coordinate system | EPSG code |
| Spatial weights | Type, parameters |
| Significance | α level, p-values |
| Effect sizes | Coefficients, CIs |

### Results Presentation

| Element | Requirement |
|---------|-------------|
| Maps | Legend, scale, north arrow |
| Tables | Full statistics |
| Diagnostics | Model fit metrics |

## Quality Checks

### Pre-analysis

- [ ] Data projected to appropriate CRS
- [ ] Spatial weights defined
- [ ] Moran test conducted

### Post-analysis

- [ ] Residuals checked for spatial dependence
- [ ] Sensitivity analysis performed
- [ ] Limitations acknowledged

## TOP SCI Requirements

### Methodological Rigor

- Justify spatial methods chosen
- Report all parameters
- Test model assumptions
- Provide robustness checks

### Reproducibility

- Complete methodology for replication
- Code/scripts if possible
- Data sources documented
