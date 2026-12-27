---
name: results-export
description: Literature results export and format conversion. Supports JSON, CSV, BibTeX, RIS, and Excel formats, and integration with reference managers like Zotero and EndNote.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Literature Results Export Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides comprehensive export capabilities for literature search results. It supports multiple formats and integrates with popular reference managers.

---

## Part 1: Overview

### 1.1 Export Formats

| Format | Use Case | Software |
|--------|-----------|-----------|
| JSON | Data interchange | Python, JavaScript |
| CSV | Spreadsheets | Excel, Google Sheets |
| BibTeX | LaTeX | Overleaf, TeX |
| RIS | Reference managers | Zotero, EndNote |
| Excel | Analysis | Excel |
| Markdown | Documentation | Notion, Obsidian |

### 1.2 When to Use This Skill

- Export search results to readable format
- Import to reference manager
- Create bibliography
- Generate reports

---

## Part 2: Implementation

### 2.1 Export Library

```python
import json
import csv
from typing import List, Dict, Any
from pathlib import Path

class LiteratureExporter:
    def __init__(self, papers: List[Dict]):
        """
        Initialize exporter
        
        Args:
            papers: List of paper dictionaries
        """
        self.papers = papers
        
    def export_json(self, filepath: str, indent: int = 2):
        """Export to JSON"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.papers, f, ensure_ascii=False, indent=indent)
            
    def export_csv(self, filepath: str):
        """Export to CSV"""
        if not self.papers:
            return
            
        # Get all keys
        keys = set()
        for paper in self.papers:
            keys.update(paper.keys())
            
        # Write CSV
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=sorted(keys))
            writer.writeheader()
            writer.writerows(self.papers)
```

---


> **Format-Specific Export & Reference Manager Integration** — see [`references/format-and-manager-integration.md`](references/format-and-manager-integration.md).

## Part 5: Report Generation

### 5.1 Search Report

```python
def generate_search_report(papers: List[Dict], output_file: str):
    """
    Generate comprehensive search report
    
    Args:
        papers: List of papers
        output_file: Output file path
    """
    from datetime import datetime
    
    report = []
    report.append("# Literature Search Report")
    report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"\nTotal Papers: {len(papers)}")
    
    # Year distribution
    years = [p.get('year') for p in papers if p.get('year')]
    if years:
        report.append("\n## Year Distribution")
        year_counts = {}
        for y in years:
            year_counts[y] = year_counts.get(y, 0) + 1
        for year in sorted(year_counts.keys()):
            report.append(f"- {year}: {year_counts[year]}")
            
    # Journal distribution
    journals = [p.get('journal') for p in papers if p.get('journal')]
    if journals:
        report.append("\n## Top Journals")
        journal_counts = {}
        for j in journals:
            journal_counts[j] = journal_counts.get(j, 0) + 1
        for journal, count in sorted(journal_counts.items(), 
                                     key=lambda x: -x[1])[:10]:
            report.append(f"- {journal}: {count}")
            
    # Write report
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))
```

### 5.2 Markdown Export

```python
def export_markdown(papers: List[Dict], filepath: str):
    """
    Export papers to Markdown format
    
    Good for Notion, Obsidian, documentation
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("# Literature Database\n\n")
        
        for i, paper in enumerate(papers, 1):
            f.write(f"## {i}. {paper.get('title', 'Untitled')}\n\n")
            
            # Authors
            authors = paper.get('authors', [])
            if authors:
                f.write(f"**Authors:** {', '.join(authors)}\n\n")
                
            # Journal and Year
            journal = paper.get('journal', '')
            year = paper.get('year', '')
            if journal or year:
                f.write(f"**Published:** {journal} ({year})\n\n")
                
            # DOI
            doi = paper.get('doi', '')
            if doi:
                f.write(f"**DOI:** [{doi}](https://doi.org/{doi})\n\n")
                
            # Abstract
            abstract = paper.get('abstract', '')
            if abstract:
                f.write(f"**Abstract:** {abstract[:500]}")
                if len(abstract) > 500:
                    f.write("...\n")
                f.write("\n\n")
                
            # Keywords
            keywords = paper.get('keywords', [])
            if keywords:
                f.write(f"**Keywords:** {', '.join(keywords)}\n\n")
                
            f.write("---\n\n")
```

---

## Part 6: Integration Examples

### Example 1: Export to Multiple Formats

```python
# Load papers
papers = load_json('search_results.json')

# Export to all formats
exporter = LiteratureExporter(papers)

# Export
exporter.export_json('papers.json')
exporter.export_csv('papers.csv')
export_bibtex(papers, 'papers.bib')
export_ris(papers, 'papers.ris')
export_excel(papers, 'papers.xlsx')
export_markdown(papers, 'papers.md')

print("Exported to 6 formats")
```

### Example 2: Zotero Upload

```python
import os

# Initialize Zotero exporter
# Credentials come from environment variables — never hardcode API keys.
zot = ZoteroExporter(
    api_key=os.environ['ZOTERO_API_KEY'],
    library_id=os.environ['ZOTERO_LIBRARY_ID'],
    library_type='user'
)

# Upload papers
results = zot.upload_papers(papers)

print(f"Success: {results['success']}")
print(f"Failed: {results['failed']}")
```

---

## Part 7: Quality Checklist

### Before Export

- [ ] Verified all paper data
- [ ] Selected appropriate format
- [ ] Checked encoding (UTF-8)
- [ ] Validated DOIs

### After Export

- [ ] Opened file to verify
- [ ] Checked special characters
- [ ] Verified reference manager import

---

## Part 8: Format Comparison

| Format | Pros | Cons |
|--------|------|-------|
| JSON | Flexible, machine-readable | Not human-readable |
| CSV | Universal, Excel-compatible | Limited structure |
| BibTeX | LaTeX integration | Complex syntax |
| RIS | Reference managers | Limited fields |
| Excel | Analysis, visualization | Proprietary |
| Markdown | Documentation, Notion | Limited formatting |

---

## Part 9: Integration

This skill integrates with:
- **literature-search-loop**: Export search results
- **literature-screening**: Export screened papers
- **literature-deduplication**: Export unique papers

---

## Invocation Examples

This skill should be invoked when:
- "Export papers to JSON/CSV/BibTeX"
- "Import papers to Zotero/EndNote"
- "Generate search report"
- "Create bibliography"
- "Export for analysis"

*Detailed implementations, examples, and journal specs live in `references/`.*
