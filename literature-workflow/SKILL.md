---
name: literature-workflow
description: Comprehensive literature research workflow combining search, screening, deduplication, and export. End-to-end workflow for systematic reviews and academic research.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Literature Research Workflow Skill

This skill provides a comprehensive end-to-end workflow for literature research, integrating search, screening, deduplication, and export capabilities.

---

## Part 1: Overview

### 1.1 Complete Workflow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    LITERATURE RESEARCH WORKFLOW                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐ │
│  │  Define  │───▶│  Search  │───▶│ Dedupe   │───▶│ Screening│ │
│  │ Keywords │    │   Loop   │    │          │    │          │ │
│  └──────────┘    └──────────┘    └──────────┘    └──────────┘ │
│       │                                                  │       │
│       │                   ┌──────────┐                  │       │
│       └─────────────────▶│  Export  │◀─────────────────┘       │
│                          │          │                          │
│                          └──────────┘                          │
└─────────────────────────────────────────────────────────────────────┘
```

### 1.2 When to Use This Skill

- Systematic literature review
- Building literature database
- Research paper preparation
- Meta-analysis preparation
- Literature survey

---

## Part 2: Workflow Configuration

### 2.1 Configuration Template

```python
LITERATURE_WORKFLOW_CONFIG = {
    # Research settings
    'research_topic': 'Urban Heat Island',
    'keywords': {
        'primary': [
            'urban heat island',
            'UHI',
            'urban thermal environment'
        ],
        'secondary': [
            'remote sensing',
            'land surface temperature',
            'Landsat',
            'Sentinel'
        ],
        'exclude': [
            'review',
            'editorial',
            'meteorological station'
        ]
    },
    
    # Search settings
    'search': {
        'databases': ['google_scholar', 'wos', 'scopus'],
        'delay': 5,  # seconds
        'max_results': 100,
        'year_range': (2015, 2024)
    },
    
    # Deduplication settings
    'deduplication': {
        'method': 'smart',  # doi, title, smart
        'title_threshold': 0.85,
        'combined_threshold': 0.8
    },
    
    # Screening settings
    'screening': {
        'inclusion_criteria': [
            {'name': 'topic', 'keywords': ['urban heat island', 'UHI']},
            {'name': 'method', 'keywords': ['remote sensing', 'satellite']}
        ],
        'exclusion_criteria': [
            {'name': 'type', 'keywords': ['review', 'editorial']}
        ],
        'relevance_threshold': 0.5
    },
    
    # Export settings
    'export': {
        'formats': ['json', 'csv', 'bibtex', 'ris'],
        'include_metadata': True,
        'zotero_upload': False
    }
}
```

### 2.2 Step-by-Step Configuration

```python
def configure_workflow(topic: str, 
                      primary_keywords: List[str],
                      **options) -> Dict:
    """
    Configure literature workflow
    
    Args:
        topic: Research topic
        primary_keywords: Main search keywords
        **options: Additional configuration
        
    Returns:
        Workflow configuration dictionary
    """
    config = {
        'research_topic': topic,
        'keywords': {
            'primary': primary_keywords,
            'secondary': options.get('secondary', []),
            'exclude': options.get('exclude', [])
        },
        'search': {
            'databases': options.get('databases', ['google_scholar']),
            'delay': options.get('delay', 5),
            'max_results': options.get('max_results', 100)
        },
        'deduplication': {
            'method': options.get('dedup_method', 'smart'),
            'title_threshold': options.get('title_threshold', 0.85)
        },
        'screening': {
            'inclusion_criteria': options.get('inclusion', []),
            'exclusion_criteria': options.get('exclusion', [])
        },
        'export': options.get('export_formats', ['json'])
    }
    
    return config
```

---


> **Implementation & Workflow Examples** — see [`references/implementation-and-examples.md`](references/implementation-and-examples.md).

## Part 5: Progress Tracking

### 5.1 Progress Callback

```python
def progress_callback(step: str, progress: float, message: str):
    """
    Progress callback function
    
    Args:
        step: Current step name
        progress: Progress percentage (0-100)
        message: Status message
    """
    bar_length = 30
    filled = int(bar_length * progress / 100)
    bar = '█' * filled + '░' * (bar_length - filled)
    
    print(f"[{bar}] {progress:.0f}% {step}: {message}")


class ProgressWorkflow(LiteratureWorkflow):
    def __init__(self, config: Dict, callback=None):
        super().__init__(config)
        self.callback = callback or progress_callback
        
    def _search(self):
        self.callback('Search', 10, 'Searching databases...')
        # ... search code
        self.callback('Search', 30, f'Found {len(self.results["search"])} papers')
        
    def _deduplicate(self):
        self.callback('Deduplication', 40, 'Finding duplicates...')
        # ... dedup code
        self.callback('Deduplication', 60, f'{len(self.results["deduplicated"])} unique')
        
    def _screen(self):
        self.callback('Screening', 70, 'Applying criteria...')
        # ... screening code
        self.callback('Screening', 90, f'{len(self.results["screened"])} included')
        
    def _export(self):
        self.callback('Export', 100, 'Saving results...')
        # ... export code
```

### 5.2 Status Report

```python
def generate_status_report(workflow: LiteratureWorkflow) -> str:
    """Generate current status report"""
    return f"""
    Literature Research Workflow Status
    ==================================
    
    Topic: {workflow.metadata.get('topic', 'N/A')}
    
    Steps Completed:
    {', '.join(workflow.metadata.get('steps_completed', [])) or 'None'}
    
    Statistics:
    - Search results: {workflow.metadata.get('total_papers', 0)}
    - After deduplication: {workflow.metadata.get('unique_papers', 0)}
    - Final screened: {workflow.metadata.get('final_papers', 0)}
    
    Duration: {workflow.metadata.get('end_time', 'In progress')}
    """
```

---

## Part 6: Error Handling

### 6.1 Robust Workflow

```python
class RobustLiteratureWorkflow(LiteratureWorkflow):
    def run(self, checkpoint_file: str = None) -> Dict:
        """
        Run workflow with error handling and checkpoints
        """
        try:
            return super().run()
            
        except Exception as e:
            print(f"Error at step {self.metadata['steps_completed'][-1]}: {e}")
            
            # Save checkpoint
            if checkpoint_file:
                self._save_checkpoint(checkpoint_file)
                
            # Try to continue from checkpoint
            if checkpoint_file and os.path.exists(checkpoint_file):
                print("Attempting to continue from checkpoint...")
                return self._continue_from_checkpoint(checkpoint_file)
                
            raise
            
    def _save_checkpoint(self, filepath: str):
        """Save current progress"""
        checkpoint = {
            'config': self.config,
            'results': self.results,
            'metadata': self.metadata
        }
        
        with open(filepath, 'w') as f:
            json.dump(checkpoint, f)
            
        print(f"Checkpoint saved to {filepath}")
```

---

## Part 7: Integration with MCP

### 7.1 MCP Tool Integration

```python
# This shows how MCP tools integrate with the workflow

def search_with_mcp(keywords: List[str], num_results: int = 10):
    """
    Use MCP web-search for literature search
    """
    results = []
    
    for kw in keywords:
        # Use MCP web-search
        search_results = web_search(
            query=f"{kw} remote sensing",
            num_results=num_results
        )
        
        for item in search_results:
            results.append({
                'title': item.get('title'),
                'url': item.get('link'),
                'snippet': item.get('snippet'),
                'source': 'google_scholar'
            })
            
        time.sleep(3)  # Rate limiting
        
    return results
```

---

## Part 8: Best Practices

### 8.1 Workflow Tips

1. **Start Small**: Test with fewer keywords first
2. **Save Checkpoints**: Enable checkpoint for long workflows
3. **Monitor Progress**: Use progress callbacks
4. **Handle Errors**: Implement robust error handling
5. **Review Results**: Always manually verify final papers

### 8.2 Quality Checklist

- [ ] Keywords carefully selected
- [ ] Appropriate databases chosen
- [ ] Delay settings respected
- [ ] Deduplication threshold appropriate
- [ ] Screening criteria clear
- [ ] Results manually verified
- [ ] Exported to multiple formats

---

## Part 9: Statistics and Reporting

### 9.1 Final Report

```python
def generate_final_report(results: Dict) -> str:
    """Generate comprehensive final report"""
    meta = results['metadata']
    
    return f"""
    Literature Research Complete
    ========================
    
    Topic: {meta['topic']}
    
    Timeline:
    - Started: {meta['start_time']}
    - Completed: {meta['end_time']}
    
    Statistics:
    - Initial search results: {meta['total_papers']}
    - After deduplication: {meta['unique_papers']}
    - Final papers: {meta['final_papers']}
    
    Inclusion rate: {meta['final_papers']/meta['total_papers']*100:.1f}%
    
    Steps completed:
    {', '.join(meta['steps_completed'])}
    
    Output files:
    - literature_results.json
    - literature_results.csv
    - literature.bib
    - literature.ris
    """
```

---

## Part 10: Integration Summary

This workflow integrates all literature skills:
- **literature-search-loop**: Search
- **literature-deduplication**: Deduplicate  
- **literature-screening**: Screen
- **results-export**: Export

---

## Invocation Examples

This skill should be invoked when:
- "Run complete literature workflow"
- "Systematic review from start to finish"
- "Build literature database"
- "Quick literature search"
- "End-to-end research pipeline"

*Detailed implementations, examples, and journal specs live in `references/`.*
