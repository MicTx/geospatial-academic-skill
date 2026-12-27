---
name: literature-search-loop
description: Automated literature search workflow using web search in a loop. Includes batch keyword search, multi-database polling, result collection, and deduplication.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-12-27
---

# Literature Search Loop Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

Use [the search adapter](references/implementation.md) for authorized public queries. The bundled provider covers Crossref. Other sources require an authorized host connector or a local export. Record coverage separately for each source.

---

## Overview

### What is Literature Search Loop?

Literature Search Loop is an automated workflow that:
- Iterates through multiple keywords
- Searches across multiple databases
- Collects results systematically
- Respects source-specific rate limits
- Deduplicates results

### When to Use This Skill

- User needs to search for multiple keywords
- User wants to search across multiple databases
- User needs systematic literature collection
- User wants to avoid manual repetitive search

---

## Core Workflow

### Basic Flow

```
[Input: Keywords] → [Search Loop] → [Collect Results] → [Deduplicate] → [Output: Paper List]
```

### Step-by-Step Process

**Step 1: Prepare Keywords**
```
Primary Keywords:
- "urban heat island"
- "UHI"
- "urban thermal environment"

Secondary Keywords:
- "remote sensing"
- "land surface temperature"
- "Landsat"
- "Sentinel"

Search Combinations:
- urban heat island + remote sensing
- UHI + land surface temperature
- urban thermal environment + Landsat
```

**Step 2: Database Selection**
```
Priority Databases:
1. Google Scholar (broad coverage)
2. Web of Science (high quality)
3. Scopus (comprehensive)
4. Semantic Scholar (AI-powered)
```

**Step 3: Search Execution**
```
For each keyword combination:
    1. Execute search
    2. Collect titles and abstracts
    3. Extract metadata (authors, year, citations)
    4. Store results
    5. Wait [delay] seconds
    6. Continue to next keyword
```

---


> **Python Implementation** — see [`references/implementation.md`](references/implementation.md).

## Search Strategies

### Keyword Expansion

**Technique 1: Synonym Expansion**
```
Base: "urban heat island"
Synonyms:
- urban heat island
- urban heat
- urban thermal anomaly
- urban hot island
- city heat island
```

**Technique 2: Method Expansion**
```
Base: "remote sensing"
Methods:
- remote sensing
- satellite imagery
- earth observation
- satellite data
- geospatial
```

**Technique 3: Application Expansion**
```
Base: "classification"
Applications:
- classification
- mapping
- detection
- monitoring
- change detection
```

### Search Query Construction

**Basic Query:**
```
"urban heat island" AND "remote sensing"
```

**Advanced Query:**
```
("urban heat island" OR "urban thermal") 
AND ("remote sensing" OR "satellite") 
AND ("Landsat" OR "Sentinel" OR "MODIS")
NOT ("review" OR "survey")
```

**Database-Specific Query:**

Google Scholar:
```
"urban heat island" remote sensing -review +filter
```

Web of Science:
```
TS=("urban heat island") AND TS=(remote sensing)
```

Scopus:
```
TITLE-ABS-KEY("urban heat island") AND TITLE-ABS-KEY(remote sensing)
```

---

## Rate Limiting and Ethics

遵守来源的访问限制与授权。按顺序检索，使用[规则](./rules.md)规定的间隔和数量上限。检索失败时记录错误并暂停。仅成功的空响应可记零命中。

## Search Templates

### Geospatial Domain Templates

**Template 1: Urban Heat Island**
```
Keywords:
- "urban heat island"
- "UHI intensity"
- "urban thermal environment"
- "land surface temperature"
- "thermal remote sensing"

Databases:
- Google Scholar
- Web of Science
- Scopus
```

**Template 2: Land Use Change**
```
Keywords:
- "land use land cover change"
- "LULC"
- "urban sprawl"
- "land cover classification"
- "remote sensing change detection"

Databases:
- Google Scholar
- Web of Science
```

**Template 3: Deep Learning for Remote Sensing**
```
Keywords:
- "deep learning" AND "remote sensing"
- "convolutional neural network" AND "satellite"
- "CNN" AND "image classification"
- "semantic segmentation" AND "remote sensing"

Databases:
- Google Scholar
- IEEE Xplore
```

### 配置和输出

使用[检索实现](references/implementation.md)与[配置](../literature-workflow/references/example.json)。保留来源、检索时间、关键词、原始记录及各批次上限。区分查询失败、结果被截断与零命中。

## Workflow Integration

### Full Literature Search Workflow

```
1. Define Research Topic
   └── Identify key concepts
   
2. Generate Keywords
   ├── Synonym expansion
   ├── Method expansion
   └── Application expansion
   
3. Execute Search Loop
   ├── For each keyword
   │   ├── Search databases
   │   ├── Collect results
   │   └── Apply delay
   └── Collect all results
   
4. Deduplicate
   ├── By title
   ├── By DOI
   └── By URL
   
5. Filter and Rank
   ├── By year
   ├── By citations
   └── By relevance
   
6. Export
   ├── JSON format
   ├── CSV format
   └── BibTeX format
```

### Integration with Other Skills

This skill integrates with:
- **research-question-design**: Generate keywords from research gap
- **literature-screening**: Filter results
- **tools-integration**: Export to reference managers

---


> **Search Examples** — see [`references/examples.md`](references/examples.md).
