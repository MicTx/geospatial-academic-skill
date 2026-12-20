# Implementation & Workflow Examples

> Extracted from `../SKILL.md`. Loaded on demand.

## Part 3: Implementation

### 3.1 Main Workflow Class

```python
from typing import Dict, List, Any
from datetime import datetime
import json

class LiteratureWorkflow:
    """
    Complete literature research workflow
    """
    
    def __init__(self, config: Dict):
        """
        Initialize workflow
        
        Args:
            config: Workflow configuration
        """
        self.config = config
        self.results = {
            'search': [],
            'deduplicated': [],
            'screened': [],
            'exported': {}
        }
        self.metadata = {
            'start_time': datetime.now().isoformat(),
            'topic': config.get('research_topic', ''),
            'steps_completed': []
        }
        
    def run(self) -> Dict:
        """
        Run complete workflow
        
        Returns:
            Final results and metadata
        """
        # Step 1: Search
        print("Step 1: Running literature search...")
        self._search()
        self.metadata['steps_completed'].append('search')
        
        # Step 2: Deduplicate
        print("Step 2: Deduplicating results...")
        self._deduplicate()
        self.metadata['steps_completed'].append('deduplication')
        
        # Step 3: Screen
        print("Step 3: Screening papers...")
        self._screen()
        self.metadata['steps_completed'].append('screening')
        
        # Step 4: Export
        print("Step 4: Exporting results...")
        self._export()
        self.metadata['steps_completed'].append('export')
        
        # Complete metadata
        self.metadata['end_time'] = datetime.now().isoformat()
        self.metadata['total_papers'] = len(self.results['search'])
        self.metadata['unique_papers'] = len(self.results['deduplicated'])
        self.metadata['final_papers'] = len(self.results['screened'])
        
        return {
            'results': self.results,
            'metadata': self.metadata
        }
    
    def _search(self):
        """Execute search step"""
        from literature_search_loop import LiteratureSearchLoop
        
        keywords = self._generate_search_keywords()
        
        searcher = LiteratureSearchLoop(
            delay=self.config['search']['delay']
        )
        
        self.results['search'] = searcher.search(
            keywords=keywords,
            databases=self.config['search']['databases']
        )
        
        print(f"  Found {len(self.results['search'])} papers")
        
    def _deduplicate(self):
        """Execute deduplication step"""
        from literature_deduplication import LiteratureDeduplicator
        
        deduper = LiteratureDeduplicator(
            threshold=self.config['deduplication']['title_threshold']
        )
        
        result = deduper.deduplicate(self.results['search'])
        
        self.results['deduplicated'] = result['unique_papers']
        
        print(f"  Unique papers: {result['unique_count']}")
        
    def _screen(self):
        """Execute screening step"""
        from literature_screening import LiteratureScreener
        
        screener = LiteratureScreener(
            criteria=self.config['screening']
        )
        
        result = screener.screen(self.results['deduplicated'])
        
        self.results['screened'] = result['included_papers']
        
        print(f"  Screened papers: {len(result['included_papers'])}")
        
    def _export(self):
        """Execute export step"""
        from results_export import LiteratureExporter
        
        exporter = LiteratureExporter(self.results['screened'])
        
        for fmt in self.config['export']['formats']:
            if fmt == 'json':
                exporter.export_json('literature_results.json')
            elif fmt == 'csv':
                exporter.export_csv('literature_results.csv')
            elif fmt == 'bibtex':
                export_bibtex(self.results['screened'], 'literature.bib')
            elif fmt == 'ris':
                export_ris(self.results['screened'], 'literature.ris')
                
        self.results['exported']['formats'] = self.config['export']['formats']
        
        print(f"  Exported to: {', '.join(self.config['export']['formats'])}")
    
    def _generate_search_keywords(self) -> List[str]:
        """Generate search keywords from config"""
        keywords = []
        
        # Primary keywords
        for pk in self.config['keywords']['primary']:
            keywords.append(pk)
            
        # Combined with secondary
        for pk in self.config['keywords']['primary']:
            for sk in self.config['keywords']['secondary']:
                keywords.append(f"{pk} {sk}")
                
        return keywords
    
    def save_report(self, filepath: str):
        """Save workflow report"""
        report = {
            'topic': self.metadata['topic'],
            'start_time': self.metadata['start_time'],
            'end_time': self.metadata['end_time'],
            'statistics': {
                'search_results': self.metadata['total_papers'],
                'unique_after_dedup': self.metadata['unique_papers'],
                'final_screened': self.metadata['final_papers']
            },
            'steps_completed': self.metadata['steps_completed']
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
```

### 3.2 Quick Start Function

```python
def quick_literature_search(topic: str, 
                          primary_keywords: List[str],
                          databases: List[str] = None,
                          year_range: tuple = None) -> Dict:
    """
    Quick literature search with sensible defaults
    
    Args:
        topic: Research topic
        primary_keywords: Main keywords
        databases: Databases to search
        year_range: (min_year, max_year)
        
    Returns:
        Search results
    """
    # Configure
    config = {
        'research_topic': topic,
        'keywords': {
            'primary': primary_keywords,
            'secondary': [],
            'exclude': ['review', 'editorial']
        },
        'search': {
            'databases': databases or ['google_scholar'],
            'delay': 5,
            'max_results': 50
        },
        'deduplication': {
            'method': 'title',
            'title_threshold': 0.85
        },
        'screening': {
            'inclusion_criteria': [
                {'name': 'topic', 'keywords': primary_keywords}
            ],
            'exclusion_criteria': []
        },
        'export': {
            'formats': ['json', 'csv']
        }
    }
    
    # Run workflow
    workflow = LiteratureWorkflow(config)
    return workflow.run()
```

---

## Part 4: Workflow Examples

### Example 1: Urban Heat Island Systematic Review

```python
# Configure for UHI systematic review
config = {
    'research_topic': 'Urban Heat Island Remote Sensing',
    'keywords': {
        'primary': [
            'urban heat island',
            'UHI intensity',
            'urban thermal environment'
        ],
        'secondary': [
            'remote sensing',
            'land surface temperature',
            'Landsat',
            'Sentinel',
            'thermal satellite'
        ],
        'exclude': [
            'meteorological station only',
            'climate modeling'
        ]
    },
    'search': {
        'databases': ['google_scholar', 'wos', 'scopus'],
        'delay': 5,
        'max_results': 200,
        'year_range': (2015, 2024)
    },
    'deduplication': {
        'method': 'smart',
        'title_threshold': 0.85,
        'combined_threshold': 0.8
    },
    'screening': {
        'inclusion_criteria': [
            {'name': 'topic', 'keywords': ['urban heat island']},
            {'name': 'method', 'keywords': ['remote sensing', 'satellite']}
        ],
        'exclusion_criteria': [
            {'name': 'type', 'keywords': ['review', 'editorial', 'meta-analysis']}
        ],
        'relevance_threshold': 0.5
    },
    'export': {
        'formats': ['json', 'csv', 'bibtex', 'ris'],
        'zotero_upload': True
    }
}

# Run workflow
workflow = LiteratureWorkflow(config)
results = workflow.run()

print(f"Search: {results['metadata']['total_papers']}")
print(f"Unique: {results['metadata']['unique_papers']}")
print(f"Screened: {results['metadata']['final_papers']}")
```

### Example 2: Quick Search

```python
# Quick search for preliminary research
results = quick_literature_search(
    topic='Deep Learning Remote Sensing',
    primary_keywords=['deep learning remote sensing'],
    databases=['google_scholar'],
    year_range=(2020, 2024)
)

# Access results
papers = results['results']['screened']
```

---


