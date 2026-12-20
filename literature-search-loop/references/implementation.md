# Python Implementation

> Extracted from `../SKILL.md`. Loaded on demand.

## Part 3: Implementation

### 3.1 Python Implementation

```python
import time
import json
from datetime import datetime

class LiteratureSearchLoop:
    def __init__(self, delay=3):
        self.delay = delay  # seconds between searches
        self.results = []
        
    def search(self, keywords, databases=['google_scholar']):
        """
        Execute literature search in loop
        
        Args:
            keywords: List of search keywords
            databases: List of databases to search
            
        Returns:
            List of search results
        """
        for keyword in keywords:
            print(f"Searching: {keyword}")
            
            for db in databases:
                try:
                    results = self._search_database(keyword, db)
                    self.results.extend(results)
                    print(f"  Found {len(results)} results from {db}")
                except Exception as e:
                    print(f"  Error searching {db}: {e}")
                    
            # Delay to avoid rate limiting
            time.sleep(self.delay)
            
        return self.results
    
    def _search_database(self, keyword, database):
        """
        Search specific database
        
        This would integrate with MCP web-search tool
        """
        # Placeholder for actual implementation
        # Would use web-search MCP tool here
        pass
    
    def export_results(self, filename):
        """Export results to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        print(f"Exported {len(self.results)} results to {filename}")
```

### 3.2 MCP Integration

```python
def search_with_mcp(keywords, num_results=10):
    """
    Use MCP web-search for literature search
    
    Args:
        keywords: Search keywords
        num_results: Number of results per search
        
    Returns:
        List of paper information
    """
    results = []
    
    for kw in keywords:
        # Use web-search MCP
        search_result = web_search(
            query=f"{kw} remote sensing site:scholar.google.com OR site:doi.org",
            num_results=num_results
        )
        
        # Parse results
        for item in search_result:
            paper = {
                'title': item.get('title', ''),
                'url': item.get('link', ''),
                'snippet': item.get('snippet', ''),
                'keyword': kw,
                'search_date': datetime.now().isoformat()
            }
            results.append(paper)
            
        # Delay between searches
        time.sleep(2)
        
    return results
```

---


