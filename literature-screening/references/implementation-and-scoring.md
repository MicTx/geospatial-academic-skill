# Implementation & Relevance Scoring

> Extracted from `../SKILL.md`. Loaded on demand.

## Part 3: Implementation

### 3.1 Basic Screening Class

```python
import re
from typing import List, Dict, Any

class LiteratureScreener:
    def __init__(self, criteria: Dict):
        self.criteria = criteria
        self.results = []
        self.screened = []
        self.excluded = []
        
    def screen(self, papers: List[Dict]) -> Dict:
        """
        Screen list of papers
        
        Args:
            papers: List of paper dictionaries
            
        Returns:
            Dictionary with screened results
        """
        for paper in papers:
            decision = self._screen_paper(paper)
            paper['screening_decision'] = decision
            
            if decision['include']:
                self.screened.append(paper)
            else:
                self.excluded.append(paper)
                
        return {
            'total': len(papers),
            'included': len(self.screened),
            'excluded': len(self.excluded),
            'included_papers': self.screened,
            'excluded_papers': self.excluded
        }
    
    def _screen_paper(self, paper: Dict) -> Dict:
        """Screen single paper"""
        reasons = []
        include = True
        
        # Check inclusion criteria
        for criterion in self.criteria.get('inclusion', []):
            if not self._check_criterion(paper, criterion):
                include = False
                reasons.append(f"Failed inclusion: {criterion['name']}")
                
        # Check exclusion criteria
        for criterion in self.criteria.get('exclusion', []):
            if self._check_criterion(paper, criterion):
                include = False
                reasons.append(f"Failed exclusion: {criterion['name']}")
                
        return {
            'include': include,
            'reasons': reasons
        }
    
    def _check_criterion(self, paper: Dict, criterion: Dict) -> bool:
        """Check if paper meets criterion"""
        # Implementation depends on criterion type
        pass
```

### 3.2 Keyword Matching

```python
def keyword_match(text: str, keywords: List[str], 
                 logic: str = 'OR', case_sensitive: bool = False) -> bool:
    """
    Match keywords in text
    
    Args:
        text: Text to search
        keywords: List of keywords
        logic: 'OR' (any match) or 'AND' (all match)
        case_sensitive: Case sensitivity
        
    Returns:
        True if matches criteria
    """
    if not text or not keywords:
        return False
        
    if not case_sensitive:
        text = text.lower()
        keywords = [k.lower() for k in keywords]
    
    matches = [kw in text for kw in keywords]
    
    if logic == 'OR':
        return any(matches)
    else:  # AND
        return all(matches)


def fuzzy_keyword_match(text: str, keywords: List[str], 
                        threshold: float = 0.8) -> bool:
    """
    Fuzzy keyword matching using substring matching
    
    Args:
        text: Text to search
        keywords: List of keywords
        threshold: Similarity threshold
        
    Returns:
        True if any keyword matches above threshold
    """
    text_lower = text.lower()
    
    for keyword in keywords:
        keyword_lower = keyword.lower()
        
        # Direct substring match
        if keyword_lower in text_lower:
            return True
            
        # Partial match (e.g., "UHI" matches "urban heat island")
        words = keyword_lower.split()
        if any(word in text_lower for word in words if len(word) > 3):
            return True
            
    return False
```

### 3.3 Title-Abstract Screening

```python
def screen_title_abstract(paper: Dict, 
                          include_keywords: Dict,
                          exclude_keywords: List[str]) -> Dict:
    """
    Screen paper based on title and abstract
    
    Args:
        paper: Paper with title, abstract
        include_keywords: Keywords that should be present
        exclude_keywords: Keywords that should NOT be present
        
    Returns:
        Screening result
    """
    title = paper.get('title', '').lower()
    abstract = paper.get('abstract', '').lower()
    text = f"{title} {abstract}"
    
    # Check exclusion first (fast fail)
    for kw in exclude_keywords:
        if kw.lower() in text:
            return {
                'include': False,
                'reason': f"Excluded keyword: {kw}",
                'score': 0
            }
    
    # Check inclusion
    score = 0
    matched_included = []
    
    for category, keywords in include_keywords.items():
        category_match = any(kw.lower() in text for kw in keywords)
        if category_match:
            score += 1
            matched_included.append(category)
    
    # Calculate relevance score
    max_score = len(include_keywords)
    relevance = score / max_score if max_score > 0 else 0
    
    include = score > 0
    
    return {
        'include': include,
        'reason': 'Matched: ' + ', '.join(matched_included) if include else 'No match',
        'score': score,
        'relevance': relevance,
        'matched_categories': matched_included
    }
```

---

## Part 4: Relevance Scoring

### 4.1 Scoring Framework

```python
RELEVANCE_SCORE = {
    # Title contains keyword (high weight)
    'title_exact_match': 5,
    'title_keyword_match': 3,
    
    # Abstract contains keyword
    'abstract_exact_match': 3,
    'abstract_keyword_match': 2,
    
    # Method mentioned
    'method_mentioned': 2,
    
    # Study area relevant
    'study_area_relevant': 1,
    
    # Recent publication
    'recent_year': 1
}


def calculate_relevance(paper: Dict, keywords: Dict) -> float:
    """
    Calculate relevance score
    
    Args:
        paper: Paper dictionary
        keywords: Keyword dictionary
        
    Returns:
        Relevance score (0-1)
    """
    score = 0
    max_score = 15  # Sum of all possible scores
    
    title = paper.get('title', '').lower()
    abstract = paper.get('abstract', '').lower()
    
    # Title scoring
    for kw in keywords.get('primary', []):
        if kw.lower() in title:
            score += RELEVANCE_SCORE['title_exact_match']
        elif any(word in title for word in kw.lower().split()):
            score += RELEVANCE_SCORE['title_keyword_match']
    
    # Abstract scoring
    for kw in keywords.get('secondary', []):
        if kw.lower() in abstract:
            score += RELEVANCE_SCORE['abstract_exact_match']
            
    # Method scoring
    for method in keywords.get('methods', []):
        if method.lower() in abstract:
            score += RELEVANCE_SCORE['method_mentioned']
    
    # Normalize to 0-1
    return min(score / max_score, 1.0)
```

### 4.2 Ranking and Filtering

```python
def rank_and_filter(papers: List[Dict], 
                   min_relevance: float = 0.5,
                   top_n: int = None) -> List[Dict]:
    """
    Rank papers by relevance and filter
    
    Args:
        papers: List of papers with scores
        min_relevance: Minimum relevance threshold
        top_n: Return top N papers
        
    Returns:
        Filtered and ranked papers
    """
    # Filter by minimum relevance
    filtered = [p for p in papers if p.get('relevance', 0) >= min_relevance]
    
    # Sort by relevance
    ranked = sorted(filtered, key=lambda x: x.get('relevance', 0), reverse=True)
    
    # Return top N if specified
    if top_n:
        ranked = ranked[:top_n]
        
    return ranked
```

---


