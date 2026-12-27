---
name: tools-integration
description: Tools integration skill for geospatial academic writing. Includes advanced literature search strategies, visualization code templates, and common utility scripts.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Geospatial Academic Writing Tools Integration Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides advanced tool integration for geospatial academic writing, including literature search strategies, visualization code templates, and common utility tools.

---


## When to Use This Skill

This skill provides code templates and tool recommendations for geospatial research: literature search, Python/R visualization, statistical analysis, utility scripts, and LaTeX. Detailed code templates live in `references/` below; load the relevant file when generating code.

## Code Templates (in references/)

| Template | Reference File | Covers |
|----------|--------------|--------|
| Advanced Literature Search | [`references/literature-search.md`](references/literature-search.md) | Database selection, boolean query construction, and result-parsing templates. |
| Python & Geospatial Visualization Templates | [`references/python-visualization.md`](references/python-visualization.md) | Matplotlib/Seaborn templates plus Geopandas and Folium geospatial visualization code. |
| Statistical Analysis Templates | [`references/statistical-analysis.md`](references/statistical-analysis.md) | Descriptive, correlation, regression, and spatial statistics code templates. |
| Common Utility Scripts | [`references/utility-scripts.md`](references/utility-scripts.md) | Batch file processing, coordinate conversion, data cleaning, and raster I/O utilities. |
| LaTeX Templates | [`references/latex-templates.md`](references/latex-templates.md) | LaTeX document skeletons, table, figure, and equation templates. |
| Publication-Ready Visualization (Enhanced) | [`references/publication-visualization.md`](references/publication-visualization.md) | Advanced multi-panel figures, journal-quality styling, and export-at-scale code. |

## Part 7: Tool Recommendations

### 7.1 Writing Tools

| Tool | Purpose | Integration |
|------|---------|-------------|
| Overleaf | LaTeX editing | Cloud |
| Zotero | Reference management | Browser, Word |
| Grammarly | Grammar check | Browser |
| Thesarus.com | Synonyms | Web |

### 7.2 Analysis Tools

| Tool | Purpose | Language |
|------|---------|----------|
| QGIS | GIS analysis | GUI |
| ArcGIS | GIS analysis | GUI |
| Google Earth Engine | Cloud computing | JavaScript/Python |
| SNAP | Satellite data | GUI |
| ENVI | Image processing | GUI |

### 7.3 Visualization Tools

| Tool | Purpose | Output |
|------|---------|--------|
| Inkscape | Vector editing | SVG, PDF |
| Adobe Illustrator | Professional | PDF, EPS |
| Tableau | Interactive | Web |
| PowerPoint | Basic | PNG, PPTX |

---

## Invocation Examples

This skill should be invoked when:
- "Help search for remote sensing papers"
- "Generate Python code for classification map"
- "Calculate accuracy metrics"
- "Create LaTeX table"
- "Download Landsat/Sentinel data"

---


## Part 9: Figure Checklist

### Before Submission

- [ ] Resolution 300+ dpi
- [ ] Clear fonts (8-12pt)
- [ ] All axes labeled with units
- [ ] Colorblind-friendly colors
- [ ] Legends clear and complete
- [ ] Figure numbers sequential
- [ ] No pixelation
- [ ] Correct file format

### For Maps

- [ ] Scale bar included
- [ ] North arrow included
- [ ] Legend included
- [ ] Coordinate reference stated
- [ ] Study area clear

### For Multi-Panel

- [ ] Panels labeled (a), (b), etc.
- [ ] Consistent styling
- [ ] Appropriate panel size
- [ ] Clear panel arrangement

*All code templates are in `references/`. Load the specific file matching your task.*
