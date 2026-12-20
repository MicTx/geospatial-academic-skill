---
name: literature-deduplication
description: Literature deduplication workflow. Includes exact matching, fuzzy matching, DOI-based deduplication, and similarity detection for academic papers.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Literature Deduplication Skill

This skill provides automated deduplication capabilities for academic literature. It detects and removes duplicate papers based on various matching strategies.

---

## Part 1: Overview

### 1.1 What is Literature Deduplication?

Deduplication is the process of identifying and removing duplicate papers from search results or literature databases.

### 1.2 Why Deduplication Matters

- Avoid double counting in systematic reviews
- Save review time
- Ensure accurate meta-analysis
- Clean literature database

---

## Part 2: Deduplication Strategies

### 2.1 Strategy Comparison

| Strategy | Accuracy | Speed | Use Case |
|----------|----------|-------|----------|
| DOI Exact Match | Very High | Very Fast | When DOIs available |
| Title Exact Match | High | Fast | Clean titles |
| Title Fuzzy Match | Medium-High | Medium | Typos, variants |
| URL Match | High | Fast | Same source |
| Similarity Score | Medium | Slow | Cross-database |

### 2.2 Recommended Strategy Hierarchy

```
1. DOI Match (if available)
   ↓
2. URL Match
   ↓
3. Exact Title Match
   ↓
4. Fuzzy Title Match (with threshold)
   ↓
5. Combined Similarity Match
```

---


> **Implementation & Advanced Matching** — see [`references/implementation-and-matching.md`](references/implementation-and-matching.md).

## Part 5: Handling Edge Cases

### 5.1 Version Detection

```python
def detect_versions(papers: List[Dict]) -> List[List[Dict]]:
    """
    Detect paper versions (e.g., preprint, published)
    
    Returns:
        List of version groups
    """
    groups = []
    
    # Group by title similarity
    title_groups = group_by_title(papers, threshold=0.9)
    
    for group in title_groups:
        # Check if different versions
        versions = {
            'preprint': [],
            'published': [],
            'other': []
        }
        
        for paper in group:
            source = paper.get('source', '').lower()
            if 'arxiv' in source or 'preprint' in source:
                versions['preprint'].append(paper)
            elif 'doi' in paper:
                versions['published'].append(paper)
            else:
                versions['other'].append(paper)
                
        # Keep the published version as primary
        if versions['published']:
            groups.append(versions)
        else:
            groups.append(group)
            
    return groups
```

### 5.2 Conference Proceedings

```python
def match_conference_journal(papers: List[Dict]) -> List[Dict]:
    """
    Match conference papers with journal publications
    
    Often the same research is published in both 
    conference and journal
    """
    conference = [p for p in papers if 'conference' in p.get('type', '').lower()]
    journal = [p for p in papers if 'journal' in p.get('type', '').lower()]
    
    matches = []
    
    for conf in conference:
        conf_title = normalize_title(conf.get('title', ''))
        
        for jour in journal:
            jour_title = normalize_title(jour.get('title', ''))
            
            if calculate_similarity(conf_title, jour_title) > 0.85:
                matches.append({
                    'conference': conf,
                    'journal': jour,
                    'similarity': calculate_similarity(conf_title, jour_title)
                })
                
    return matches
```

---

## Part 6: Statistics and Reporting

### 6.1 Deduplication Report

```python
def generate_deduplication_report(results: Dict) -> str:
    """
    Generate deduplication report
    
    Args:
        results: Results from deduplicate()
        
    Returns:
        Report string
    """
    original = results['original_count']
    unique = results['unique_count']
    duplicates = results['duplicate_count']
    
    report = f"""
    Literature Deduplication Report
    ================================
    
    Original papers: {original}
    Unique papers: {unique}
    Duplicates found: {duplicates}
    Deduplication rate: {duplicates/original*100:.1f}%
    
    Duplicate Groups: {len(results.get('duplicate_groups', []))}
    """
    
    # Add duplicate details
    if results.get('duplicate_groups'):
        report += "\n\nDuplicate Details:"
        for i, group in enumerate(results['duplicate_groups'][:5], 1):
            report += f"\n\nGroup {i}: {len(group)} papers"
            for paper in group[:3]:
                title = paper.get('title', 'Unknown')[:50]
                report += f"\n  - {title}..."
                
    return report
```

### 6.2 Output Format

```json
{
  "deduplication_date": "2025-03-04",
  "original_count": 500,
  "unique_count": 420,
  "duplicate_count": 80,
  "deduplication_rate": 0.16,
  "method": "smart_deduplication",
  "duplicate_groups": [
    {
      "group_id": 1,
      "count": 3,
      "primary_paper": {
        "title": "...",
        "doi": "...",
        "year": 2023
      },
      "duplicates": [
        {"title": "...", "source": "Google Scholar"},
        {"title": "...", "source": "Web of Science"}
      ]
    }
  ]
}
```

---

## Part 7: Integration Examples

### Example 1: Basic Deduplication

```python
# Load papers from search
papers = load_json('search_results.json')

# Deduplicate
deduper = LiteratureDeduplicator(threshold=0.85)
results = deduper.deduplicate(papers)

print(f"Unique: {results['unique_count']}")
print(f"Duplicates: {results['duplicate_count']}")

# Save unique papers
save_json(results['unique_papers'], 'unique_papers.json')
```

### Example 2: Multi-Source Deduplication

```python
# Papers from multiple sources
google_scholar = load_papers('google_scholar.json')
wos = load_papers('wos.json')
scopus = load_papers('scopus.json')

# Combine
all_papers = google_scholar + wos + scopus

# Smart deduplication
results = smart_deduplicate(all_papers)

# Report
print(generate_deduplication_report(results))
```

---

## Part 8: Quality Assurance

### 8.1 Validation Checklist

- [ ] Checked DOI normalization
- [ ] Verified title preprocessing
- [ ] Set appropriate thresholds
- [ ] Reviewed duplicate samples
- [ ] Documented decisions

### 8.2 Common Pitfalls

| Pitfall | Solution |
|---------|-----------|
| Too strict threshold | Lower to 0.8-0.85 |
| Missing variants | Use fuzzy matching |
| Different title formats | Normalize before comparison |
| Ignore year | Include year in matching |

---

## Part 9: Integration

This skill integrates with:
- **literature-search-loop**: Input from search results
- **literature-screening**: After deduplication
- **results-export**: Export unique papers

---

## Invocation Examples

This skill should be invoked when:
- "Deduplicate search results"
- "Remove duplicate papers"
- "Detect paper versions"
- "Match conference/journal papers"
- "Generate deduplication report"

*Detailed implementations, examples, and journal specs live in `references/`.*
