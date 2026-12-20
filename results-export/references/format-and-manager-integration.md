# Format-Specific Export & Reference Manager Integration

> Extracted from `../SKILL.md`. Loaded on demand.

## Part 3: Format-Specific Export

### 3.1 BibTeX Export

```python
def export_bibtex(papers: List[Dict], filepath: str):
    """
    Export papers to BibTeX format
    
    Args:
        papers: List of paper dictionaries
        filepath: Output file path
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        for i, paper in enumerate(papers):
            # Generate citation key
            key = generate_bibtex_key(paper)
            
            # Determine entry type
            entry_type = determine_entry_type(paper)
            
            # Write entry
            f.write(f"@{entry_type}{{{key},\n")
            
            for field in ['title', 'author', 'year', 'journal', 'volume', 
                        'number', 'pages', 'doi', 'abstract', 'keywords']:
                if paper.get(field):
                    value = paper[field]
                    if isinstance(value, list):
                        value = ' and '.join(value)
                    value = escape_bibtex(str(value))
                    f.write(f"  {field} = {{{value}}},\n")
                    
            f.write("}\n\n")


def generate_bibtex_key(paper: Dict) -> str:
    """Generate BibTeX citation key"""
    # Format: AuthorYearFirstWord
    authors = paper.get('authors', [])
    if authors:
        first_author = authors[0].split()[-1].lower()
    else:
        first_author = 'unknown'
        
    year = paper.get('year', '0000')
    title_words = paper.get('title', '').split()[:2]
    title_key = ''.join([w[:3].lower() for w in title_words])
    
    return f"{first_author}{year}{title_key}"


def escape_bibtex(text: str) -> str:
    """Escape special BibTeX characters"""
    replacements = {
        '&': r'\&',
        '%': r'\%',
        '$': r'\$',
        '#': r'\#',
        '_': r'\_',
        '{': r'\{',
        '}': r'\}',
    }
    for char, escape in replacements.items():
        text = text.replace(char, escape)
    return text


def determine_entry_type(paper: Dict) -> str:
    """Determine BibTeX entry type"""
    source = paper.get('source', '').lower()
    
    if 'conference' in source:
        return 'inproceedings'
    elif 'arxiv' in source:
        return 'misc'  # or 'online'
    else:
        return 'article'
```

### 3.2 RIS Export

```python
def export_ris(papers: List[Dict], filepath: str):
    """
    Export papers to RIS format
    
    RIS format is used by EndNote, Zotero, Mendeley
    """
    type_mapping = {
        'article': 'JOUR',
        'conference': 'CONF',
        'book': 'BOOK',
        'thesis': 'THES',
        'web': 'ELEC'
    }
    
    field_mapping = {
        'title': 'TI',
        'authors': 'AU',
        'year': 'PY',
        'journal': 'JO',
        'volume': 'VL',
        'issue': 'IS',
        'pages': 'SP',
        'doi': 'DO',
        'abstract': 'AB',
        'keywords': 'KW',
        'url': 'UR'
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        for paper in papers:
            # Entry type
            entry_type = type_mapping.get(paper.get('type', 'article'), 'JOUR')
            f.write(f"TY  - {entry_type}\n")
            
            # Fields
            for paper_field, ris_field in field_mapping.items():
                value = paper.get(paper_field)
                if value:
                    if isinstance(value, list):
                        for v in value:
                            f.write(f"{ris_field}  - {v}\n")
                    else:
                        f.write(f"{ris_field}  - {value}\n")
                        
            f.write("ER  - \n\n")
```

### 3.3 Excel Export

```python
import pandas as pd

def export_excel(papers: List[Dict], filepath: str, 
                include_sheets: Dict = None):
    """
    Export papers to Excel with multiple sheets
    
    Args:
        papers: List of papers
        filepath: Output file path
        include_sheets: Sheets to include
    """
    df = pd.DataFrame(papers)
    
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        # Main sheet
        df.to_excel(writer, sheet_name='Papers', index=False)
        
        # Summary by year
        if 'year' in df.columns:
            year_summary = df.groupby('year').size().reset_index(name='count')
            year_summary.to_excel(writer, sheet_name='By Year', index=False)
            
        # Summary by journal
        if 'journal' in df.columns:
            journal_summary = df.groupby('journal').size().reset_index(name='count')
            journal_summary = journal_summary.sort_values('count', ascending=False)
            journal_summary.to_excel(writer, sheet_name='By Journal', index=False)
            
        # Summary by keywords
        if 'keywords' in df.columns:
            keywords = df['keywords'].dropna().str.split(';').explode()
            keyword_summary = keywords.str.strip().value_counts().reset_index()
            keyword_summary.columns = ['Keyword', 'Count']
            keyword_summary.to_excel(writer, sheet_name='By Keywords', index=False)
```

---

## Part 4: Reference Manager Integration

### 4.1 Zotero Integration

```python
from pydantic import ZoteroLib

class ZoteroExporter:
    def __init__(self, api_key: str, library_id: str, 
                 library_type: str = 'user'):
        """
        Initialize Zotero exporter
        
        Args:
            api_key: Zotero API key
            library_id: Your library ID
            library_type: 'user' or 'group'
        """
        self.zotero = ZoteroLib(api_key, library_id, library_type)
        
    def upload_papers(self, papers: List[Dict]) -> Dict:
        """
        Upload papers to Zotero
        
        Returns:
            Upload results
        """
        results = {'success': 0, 'failed': 0, 'errors': []}
        
        for paper in papers:
            try:
                # Convert to Zotero format
                zotero_item = self._convert_to_zotero(paper)
                
                # Upload
                self.zotero.create_item(zotero_item)
                results['success'] += 1
                
            except Exception as e:
                results['failed'] += 1
                results['errors'].append({
                    'title': paper.get('title', 'Unknown'),
                    'error': str(e)
                })
                
        return results
    
    def _convert_to_zotero(self, paper: Dict) -> Dict:
        """Convert paper to Zotero format"""
        item = {
            'itemType': 'journalArticle',
            'title': paper.get('title', ''),
            'creators': [
                {'creatorType': 'author', 'firstName': a.split()[0], 
                 'lastName': ' '.join(a.split()[1:])}
                for a in paper.get('authors', [])
            ],
            'date': str(paper.get('year', '')),
            'publicationTitle': paper.get('journal', ''),
            'volume': paper.get('volume', ''),
            'issue': paper.get('issue', ''),
            'pages': paper.get('pages', ''),
            'DOI': paper.get('doi', ''),
            'url': paper.get('url', ''),
            'abstractNote': paper.get('abstract', '')
        }
        
        return item
```

### 4.2 EndNote Integration

```python
def export_endnote(papers: List[Dict], filepath: str):
    """
    Export papers to EndNote format (.enw)
    
    EndNote format is similar to RIS but with different structure
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        for paper in papers:
            # Start entry
            f.write("%0 Journal Article\n")
            
            # Authors
            for author in paper.get('authors', []):
                f.write(f"%A {author}\n")
                
            # Title
            if paper.get('title'):
                f.write(f"%T {paper['title']}\n")
                
            # Journal
            if paper.get('journal'):
                f.write(f"%J {paper['journal']}\n")
                
            # Year
            if paper.get('year'):
                f.write(f"%D {paper['year']}\n")
                
            # Volume, Issue, Pages
            if paper.get('volume'):
                f.write(f"%V {paper['volume']}\n")
            if paper.get('issue'):
                f.write(f("%N {paper['issue']}\n")
            if paper.get('pages'):
                f.write(f"%P {paper['pages']}\n")
                
            # DOI
            if paper.get('doi'):
                f.write(f"%M {paper['doi']}\n")
                
            # Abstract
            if paper.get('abstract'):
                f.write(f"%X {paper['abstract']}\n")
                
            # Keywords
            for kw in paper.get('keywords', []):
                f.write(f"%K {kw}\n")
                
            f.write("\n")
```

---


