---
name: literature-search-loop
description: Automated literature search workflow using web search in a loop. Includes batch keyword search, multi-database polling, result collection, and deduplication.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Literature Search Loop Skill

This skill provides automated literature search capabilities using web search in loop. It enables batch keyword searching, multi-database polling, and systematic result collection.

---

## Part 1: Overview

### 1.1 What is Literature Search Loop?

Literature Search Loop is an automated workflow that:
- Iterates through multiple keywords
- Searches across multiple databases
- Collects results systematically
- Avoids rate limiting
- Deduplicates results

### 1.2 When to Use This Skill

- User needs to search for multiple keywords
- User wants to search across multiple databases
- User needs systematic literature collection
- User wants to avoid manual repetitive search

---

## Part 2: Core Workflow

### 2.1 Basic Flow

```
[Input: Keywords] → [Search Loop] → [Collect Results] → [Deduplicate] → [Output: Paper List]
```

### 2.2 Step-by-Step Process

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

## Part 4: Search Strategies

### 4.1 Keyword Expansion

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

### 4.2 Search Query Construction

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

## Part 5: Rate Limiting and Ethics

### 5.1 Delay Settings

| Database | Recommended Delay | Max Requests/Day |
|----------|------------------|------------------|
| Google Scholar | 5-10 seconds | ~100 |
| Web of Science | 3-5 seconds | ~200 |
| Scopus | 3-5 seconds | ~200 |
| Semantic Scholar | 2-3 seconds | ~500 |

### 5.2 Best Practices

1. **Respect Terms of Service**
   - Follow robots.txt where applicable
   - Don't overload servers
   - Use official APIs when available

2. **Implement Delays**
   - Always add delay between searches
   - Use exponential backoff on errors
   - Cache results to avoid re-searching

3. **Error Handling**
   ```python
   def search_with_retry(keyword, max_retries=3):
       for attempt in range(max_retries):
           try:
               return search(keyword)
           except RateLimitError:
               wait_time = 2 ** attempt  # exponential backoff
               print(f"Rate limited, waiting {wait_time}s")
               time.sleep(wait_time)
       return []
   ```

---

## Part 6: Search Templates

### 6.1 Geospatial Domain Templates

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

### 6.2 Custom Search Configuration

```python
# Example: Custom search configuration
config = {
    'keywords': [
        'primary': ['urban heat island', 'thermal environment'],
        'secondary': ['remote sensing', 'satellite'],
        'filters': ['2020-2024', 'peer-reviewed']
    ],
    'databases': ['google_scholar', 'wos', 'scopus'],
    'delay': 5,  # seconds
    'max_results': 100,
    'deduplicate': True
}
```

---

## Part 7: Output Format

### 7.1 JSON Output

```json
{
  "search_metadata": {
    "search_date": "2025-03-04T10:30:00",
    "total_keywords": 10,
    "total_results": 150,
    "unique_results": 120
  },
  "results": [
    {
      "id": 1,
      "title": "Urban heat island effect analysis using Landsat data",
      "authors": ["Zhang, S.", "Li, W."],
      "year": 2023,
      "journal": "Remote Sensing",
      "url": "https://doi.org/10.3390/rsxxxxx",
      "abstract": "...",
      "keywords_matched": ["urban heat island", "Landsat"],
      "database": "google_scholar",
      "citations": 25
    }
  ]
}
```

### 7.2 CSV Output

```csv
title,authors,year,journal,url,keywords_matched,database
"Urban heat island...","Zhang S.; Li W.",2023,Remote Sensing,https://...,"urban heat island; Landsat",google_scholar
```

---

## Part 8: Workflow Integration

### 8.1 Full Literature Search Workflow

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

### 8.2 Integration with Other Skills

This skill integrates with:
- **research-question-design**: Generate keywords from research gap
- **literature-screening**: Filter results
- **tools-integration**: Export to reference managers

---


> **Search Examples** — see [`references/examples.md`](references/examples.md).


*Detailed implementations, examples, and journal specs live in `references/`.*
