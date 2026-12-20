# Implementation & Advanced Matching

> Extracted from `../SKILL.md`. Loaded on demand.

## Part 3: Implementation

### 3.1 Deduplicator Class

```python
import re
from typing import List, Dict, Set, Tuple
from difflib import SequenceMatcher

class LiteratureDeduplicator:
    def __init__(self, threshold: float = 0.85):
        """
        Initialize deduplicator
        
        Args:
            threshold: Similarity threshold for fuzzy matching (0-1)
        """
        self.threshold = threshold
        self.papers = []
        self.duplicates = []
        
    def deduplicate(self, papers: List[Dict]) -> Dict:
        """
        Deduplicate list of papers
        
        Args:
            papers: List of paper dictionaries
            
        Returns:
            Deduplication results
        """
        self.papers = papers
        unique_papers = []
        duplicate_groups = []
        seen = set()
        
        for i, paper in enumerate(papers):
            paper_id = self._get_paper_id(paper)
            
            # Check if already processed
            if paper_id in seen:
                continue
                
            # Find duplicates for this paper
            duplicates = self._find_duplicates(paper, papers[i+1:])
            
            if duplicates:
                # This is the original, keep it
                duplicate_groups.append([paper] + duplicates)
                seen.add(paper_id)
                for dup in duplicates:
                    seen.add(self._get_paper_id(dup))
            else:
                # No duplicates found, keep as unique
                unique_papers.append(paper)
                
        return {
            'original_count': len(papers),
            'unique_count': len(unique_papers),
            'duplicate_count': len(papers) - len(unique_papers),
            'duplicate_groups': duplicate_groups,
            'unique_papers': unique_papers
        }
    
    def _get_paper_id(self, paper: Dict) -> str:
        """Get unique identifier for paper"""
        # Priority: DOI > URL > Title
        if paper.get('doi'):
            return f"doi:{paper['doi'].lower()}"
        if paper.get('url'):
            return f"url:{paper['url'].lower()}"
        if paper.get('title'):
            return f"title:{paper['title'].lower().strip()}"
        return f"id:{id(paper)}"
```

### 3.2 DOI-Based Deduplication

```python
def deduplicate_by_doi(papers: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """
    Deduplicate by DOI
    
    Args:
        papers: List of papers with DOIs
        
    Returns:
        (unique_papers, duplicate_papers)
    """
    seen_dois = {}
    unique = []
    duplicates = []
    
    for paper in papers:
        doi = normalize_doi(paper.get('doi', ''))
        
        if not doi:
            # Keep papers unique.append(paper)
            continue
            
 without DOI
                   if doi in seen_dois:
            # Duplicate found
            duplicates.append({
                'original': seen_dois[doi],
                'duplicate': paper,
                'reason': 'DOI match'
            })
        else:
            seen_dois[doi] = paper
            unique.append(paper)
            
    return unique, duplicates


def normalize_doi(doi: str) -> str:
    """Normalize DOI format"""
    if not doi:
        return ''
    
    # Remove common prefixes
    doi = re.sub(r'^https?://(?:dx\.)?doi\.org/', '', doi)
    doi = re.sub(r'^doi:', '', doi)
    
    return doi.lower().strip()
```

### 3.3 Title-Based Deduplication

```python
def deduplicate_by_title(papers: List[Dict], 
                         threshold: float = 0.85) -> Tuple[List[Dict], List[Dict]]:
    """
    Deduplicate by title similarity
    
    Args:
        papers: List of papers
        threshold: Similarity threshold (0-1)
        
    Returns:
        (unique_papers, duplicate_papers)
    """
    unique = []
    duplicates = []
    
    for i, paper in enumerate(papers):
        title = normalize_title(paper.get('title', ''))
        
        # Check against all unique papers
        is_duplicate = False
        for j, u_paper in enumerate(unique):
            u_title = normalize_title(u_paper.get('title', ''))
            similarity = calculate_similarity(title, u_title)
            
            if similarity >= threshold:
                duplicates.append({
                    'original': u_paper,
                    'duplicate': paper,
                    'similarity': similarity,
                    'reason': f"Title similarity: {similarity:.2f}"
                })
                is_duplicate = True
                break
                
        if not is_duplicate:
            unique.append(paper)
            
    return unique, duplicates


def normalize_title(title: str) -> str:
    """Normalize title for comparison"""
    if not title:
        return ''
    
    # Lowercase
    title = title.lower()
    
    # Remove punctuation
    title = re.sub(r'[^\w\s]', '', title)
    
    # Remove extra spaces
    title = ' '.join(title.split())
    
    return title


def calculate_similarity(s1: str, s2: str) -> float:
    """Calculate string similarity using SequenceMatcher"""
    if not s1 or not s2:
        return 0.0
    return SequenceMatcher(None, s1, s2).ratio()
```

---

## Part 4: Advanced Matching

### 4.1 Author-Based Matching

```python
def match_by_authors(paper1: Dict, paper2: Dict) -> float:
    """
    Calculate author similarity
    
    Args:
        paper1: First paper
        paper2: Second paper
        
    Returns:
        Similarity score (0-1)
    """
    authors1 = normalize_authors(paper1.get('authors', []))
    authors2 = normalize_authors(paper2.get('authors', []))
    
    if not authors1 or not authors2:
        return 0.0
        
    # Jaccard similarity
    set1 = set(authors1)
    set2 = set(authors2)
    
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    
    return intersection / union if union > 0 else 0.0


def normalize_authors(authors: List[str]) -> List[str]:
    """Normalize author names"""
    normalized = []
    
    for author in authors:
        # Convert to last name format
        author = author.strip()
        
        # Handle "First Last" format
        parts = author.split()
        if len(parts) >= 2:
            # Use last name only
            normalized.append(parts[-1].lower())
        else:
            normalized.append(author.lower())
            
    return normalized
```

### 4.2 Combined Similarity

```python
def calculate_combined_similarity(paper1: Dict, paper2: Dict, 
                                weights: Dict = None) -> float:
    """
    Calculate combined similarity score
    
    Args:
        paper1: First paper
        paper2: Second paper
        weights: Weights for each factor
        
    Returns:
        Combined similarity score
    """
    if weights is None:
        weights = {
            'title': 0.4,
            'doi': 0.3,
            'authors': 0.2,
            'year': 0.1
        }
    
    scores = {}
    
    # Title similarity
    title_sim = calculate_similarity(
        normalize_title(paper1.get('title', '')),
        normalize_title(paper2.get('', ''))
    )
    scores['title'] = title_sim
    
    # DOI exact match
    doi1 = normalize_doi(paper1.get('doi', ''))
    doi2 = normalize_doi(paper2.get('doi', ''))
    scores['doi'] = 1.0 if doi1 and doi1 == doi2 else 0.0
    
    # Author similarity
    scores['authors'] = match_by_authors(paper1, paper2)
    
    # Year match
    year1 = paper1.get('year', 0)
    year2 = paper2.get('year', 0)
    scores['year'] = 1.0 if year1 and year1 == year2 else 0.0
    
    # Weighted sum
    total = sum(scores[k] * weights.get(k, 0) for k in weights)
    
    return total
```

### 4.3 Smart Deduplication

```python
def smart_deduplicate(papers: List[Dict]) -> Dict:
    """
    Multi-stage smart deduplication
    
    Strategy:
    1. DOI exact match
    2. URL exact match  
    3. Title exact match
    4. Title fuzzy match (>0.9)
    5. Combined similarity (>0.8)
    """
    # Stage 1: DOI match
    doi_groups = group_by_doi(papers)
    
    # Keep first from each DOI group
    candidates = []
    for group in doi_groups.values():
        candidates.append(group[0])
    
    # Stage 2: URL match
    url_groups = group_by_url(candidates)
    
    candidates = []
    for group in url_groups.values():
        candidates.append(group[0])
        
    # Stage 3-5: Title similarity
    unique = []
    for paper in candidates:
        is_dup = False
        for existing in unique:
            sim = calculate_combined_similarity(paper, existing)
            if sim > 0.8:
                is_dup = True
                break
        if not is_dup:
            unique.append(paper)
            
    return {
        'unique': unique,
        'duplicates': len(papers) - len(unique)
    }
```

---


