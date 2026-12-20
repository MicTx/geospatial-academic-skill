---
name: literature-screening
description: Automated literature screening workflow. Includes title and abstract filtering, inclusion and exclusion criteria, relevance scoring, and systematic review support.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Literature Screening Skill

This skill provides automated literature screening capabilities for systematic reviews and literature surveys. It enables title/abstract filtering, relevance scoring, and systematic review workflows.

---

## Part 1: Overview

### 1.1 What is Literature Screening?

Literature screening is the process of:
- Filtering papers by inclusion/exclusion criteria
- Scoring relevance
- Managing systematic review workflow
- Tracking screening decisions

### 1.2 When to Use This Skill

- Conducting systematic review
- Building literature database
- Filtering search results
- Identifying relevant papers

---

## Part 2: Screening Criteria

### 2.1 Inclusion Criteria

**Common Inclusion Criteria:**

| Criterion | Description | Example |
|-----------|-------------|---------|
| Language | Paper language | English, Chinese |
| Year | Publication year range | 2015-2024 |
| Document Type | Type of publication | Article, Conference |
| Topic | Related to topic | Urban heat island |
| Method | Specific methods | Remote sensing |

**Template:**
```
Inclusion Criteria:
1. Published in English
2. Published between 2015-2024
3. Peer-reviewed journal or conference
4. Focuses on urban heat island
5. Uses remote sensing methods
```

### 2.2 Exclusion Criteria

**Common Exclusion Criteria:**

| Criterion | Description | Example |
|-----------|-------------|---------|
| Language | Non-English | Non-English |
| Type | Not research | Editorial, Opinion |
| Topic | Off-topic | Not related |
| Quality | Low quality | No validation |
| Duplicate | Duplicate | Same study |

**Template:**
```
Exclusion Criteria:
1. Not in English or Chinese
2. Published before 2010
3. Editorials, opinions, letters
4. Not related to urban heat island
5. No remote sensing data used
```

### 2.3 Criteria Definition Template

```python
# Define screening criteria
SCREENING_CRITERIA = {
    'inclusion': [
        {
            'name': 'language',
            'type': 'exclude_values',
            'values': ['non-english'],  # Exclude if contains these
            'fields': ['title', 'abstract']
        },
        {
            'name': 'year_range', 
            'type': 'range',
            'min': 2015,
            'max': 2024,
            'field': 'year'
        },
        {
            'name': 'topic_relevance',
            'type': 'keyword_required',
            'keywords': ['urban heat island', 'UHI', 'thermal'],
            'fields': ['title', 'abstract'],
            'logic': 'OR'  # any keyword
        },
        {
            'name': 'method',
            'type': 'keyword_preferred',
            'keywords': ['remote sensing', 'satellite', 'Landsat'],
            'fields': ['title', 'abstract', 'methods']
        }
    ],
    'exclusion': [
        {
            'name': 'not_original_research',
            'type': 'exclude_keywords',
            'keywords': ['editorial', 'opinion', 'review'],
            'fields': ['title']
        },
        {
            'name': 'off_topic',
            'type': 'exclude_keywords',
            'keywords': ['meteorological', 'climate modeling'],
            'fields': ['title', 'abstract']
        }
    ]
}
```

---


> **Implementation & Relevance Scoring** — see [`references/implementation-and-scoring.md`](references/implementation-and-scoring.md).

## Part 5: PRISMA Flow Diagram

### 5.1 Screening Workflow (PRISMA-Compliant)

```
┌─────────────────────────────────────────┐
│         Identification                │
│    (through database searching)       │
│         N = X papers                 │
└─────────────────┬───────────────────┘
                    │
┌─────────────────▼───────────────────┐
│         Screening                    │
│      (title and abstract)            │
│    Excluded: N = Y papers            │
│    - Not relevant                    │
│    - Wrong language                  │
│    - Wrong type                      │
└─────────────────┬───────────────────┘
                    │
┌─────────────────▼───────────────────┐
│         Eligibility                  │
│     (full text assessed)            │
│    Excluded: N = Z papers            │
│    - No full text                    │
│    - Wrong methodology               │
└─────────────────┬───────────────────┘
                    │
┌─────────────────▼───────────────────┐
│           Included                   │
│      N = final papers               │
└─────────────────────────────────────┘
```

### 5.2 PRISMA Template

```python
def generate_prisma_flowchart(screening_results: Dict) -> str:
    """
    Generate PRISMA flowchart text
    
    Args:
        screening_results: Results from screening
        
    Returns:
        PRISMA flowchart description
    """
    return f"""
    PRISMA Flow Diagram
    
    Identification:
    - Records identified through database searching: {screening_results['initial_count']}
    - After duplicate removal: {screening_results['after_dedup']}
    
    Screening:
    - Records screened: {screening_results['screened_count']}
    - Records excluded: {screening_results['excluded_count']}
    
    Eligibility:
    - Full-text articles assessed: {screening_results['fulltext_count']}
    - Full-text articles excluded: {screening_results['fulltext_excluded']}
    
    Included:
    - Studies included in qualitative synthesis: {screening_results['included_qualitative']}
    - Studies included in quantitative synthesis: {screening_results['included_quantitative']}
    """
```

---

## Part 6: Batch Processing

### 6.1 Large Dataset Handling

```python
import csv
from pathlib import Path

def batch_screen_papers(input_file: str, 
                       output_file: str,
                       criteria: Dict,
                       batch_size: int = 100):
    """
    Screen papers in batches
    
    Args:
        input_file: Input CSV/JSON file
        output_file: Output file path
        criteria: Screening criteria
        batch_size: Papers per batch
    """
    papers = load_papers(input_file)
    screener = LiteratureScreener(criteria)
    
    all_results = []
    total = len(papers)
    
    for i in range(0, total, batch_size):
        batch = papers[i:i+batch_size]
        results = screener.screen(batch)
        
        # Save intermediate results
        save_results(results, f"{output_file}.part{i//batch_size}")
        
        print(f"Processed {min(i+batch_size, total)}/{total}")
        
    # Final summary
    final_results = {
        'total': total,
        'included': len(screener.screened),
        'excluded': len(screener.excluded),
        'inclusion_rate': len(screener.screened) / total if total > 0 else 0
    }
    
    save_results(final_results, output_file)
    return final_results
```

---

## Part 7: Quality Assurance

### 7.1 Double Screening

```python
def double_screen(papers: List[Dict], 
                criteria: Dict,
                conflict_resolution: str = 'consensus') -> Dict:
    """
    Double screening with two independent reviewers
    
    Args:
        papers: Papers to screen
        criteria: Screening criteria
        conflict_resolution: 'consensus' or 'third_party'
        
    Returns:
        Screening results with agreement metrics
    """
    screener1 = LiteratureScreener(criteria)
    screener2 = LiteratureScreener(criteria)
    
    results1 = screener1.screen(papers)
    results2 = screener2.screen(papers)
    
    # Calculate agreement
    agreements = 0
    conflicts = []
    
    for i, (p1, p2) in enumerate(zip(results1['results'], 
                                      results2['results'])):
        if p1['include'] == p2['include']:
            agreements += 1
        else:
            conflicts.append({
                'paper': i,
                'reviewer1': p1['include'],
                'reviewer2': p2['include']
            })
    
    agreement_rate = agreements / len(papers) if papers else 0
    
    # Resolve conflicts
    if conflict_resolution == 'consensus':
        resolved = consensus_resolution(conflicts, papers)
        
    return {
        'agreement_rate': agreement_rate,
        'conflicts': conflicts,
        'resolved_results': resolved
    }
```

### 7.2 Quality Checklist

- [ ] Screening criteria clearly defined
- [ ] At least two independent reviewers
- [ ] Inter-rater reliability calculated
- [ ] Conflicts resolved properly
- [ ] PRISMA flowchart generated
- [ ] Excluded studies documented

---

## Part 8: Integration Examples

### Example 1: Basic Screening

```python
# Define criteria
criteria = {
    'inclusion': [
        {'name': 'topic', 'keywords': ['urban heat island', 'UHI']},
        {'name': 'method', 'keywords': ['remote sensing', 'satellite']}
    ],
    'exclusion': [
        {'name': 'type', 'keywords': ['editorial', 'opinion']}
    ]
}

# Screen papers
papers = load_papers('search_results.json')
screener = LiteratureScreener(criteria)
results = screener.screen(papers)

print(f"Included: {len(results['included_papers'])}")
print(f"Excluded: {len(results['excluded_papers'])}")
```

### Example 2: Relevance Scoring

```python
# Add relevance scoring
keywords = {
    'primary': ['urban heat island', 'UHI'],
    'secondary': ['land surface temperature', 'thermal'],
    'methods': ['Landsat', 'Sentinel', 'MODIS']
}

for paper in results['included_papers']:
    paper['relevance'] = calculate_relevance(paper, keywords)

# Rank and filter
ranked = rank_and_filter(results['included_papers'], 
                         min_relevance=0.5,
                         top_n=50)
```

---

## Part 9: Output Formats

### 9.1 Screening Report

```json
{
  "screening_date": "2025-03-04",
  "total_papers": 500,
  "screening_results": {
    "included": 120,
    "excluded": 380
  },
  "inclusion_rate": 0.24,
  "exclusion_reasons": {
    "off_topic": 150,
    "wrong_language": 50,
    "wrong_type": 30,
    "no_remote_sensing": 100,
    "old_publication": 50
  },
  "relevance_distribution": {
    "high": 40,
    "medium": 50,
    "low": 30
  }
}
```

---

## Part 10: Integration

This skill integrates with:
- **literature-search-loop**: Input from search
- **literature-deduplication**: Pre-screen deduplication
- **results-export**: Export screening results

---

## Invocation Examples

This skill should be invoked when:
- "Screen literature for systematic review"
- "Filter papers by criteria"
- "Calculate relevance scores"
- "Generate PRISMA flowchart"
- "Perform double screening"

*Detailed implementations, examples, and journal specs live in `references/`.*
