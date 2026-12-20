# Reference & Table Extraction

> Extracted from `../SKILL.md`. Loaded on demand.

## Part 4: Reference Extraction

### 4.1 Bibliography Parsing

```python
import re

def extract_references(text: str) -> List[Dict]:
    """
    Extract references from bibliography section
    
    Returns:
        List of reference dictionaries
    """
    # Find references section
    ref_start = text.lower().find('references')
    if ref_start == -1:
        ref_start = text.lower().find('bibliography')
        
    if ref_start == -1:
        return []
        
    ref_text = text[ref_start:]
    
    # Split by numbered references
    numbered_refs = re.findall(
        r'\[?(\d+)\]?[.\s]+(.*?)(?=\[?\d+\]?[.\s]+|$)',
        ref_text,
        re.DOTALL
    )
    
    references = []
    for num, ref in numbered_refs:
        references.append({
            'number': num,
            'text': ref.strip()[:500],  # Limit length
            'authors': extract_ref_authors(ref),
            'year': extract_ref_year(ref),
            'title': extract_ref_title(ref)
        })
        
    return references


def extract_ref_authors(ref_text: str) -> str:
    """Extract authors from reference text"""
    # Authors usually at beginning
    match = re.match(r'^[^0-9]+', ref_text)
    if match:
        authors = match.group(0)
        return authors.split(',')[0].strip()  # First author
    return ''


def extract_ref_year(ref_text: str) -> str:
    """Extract year from reference"""
    year_match = re.search(r'\((?:19|20)\d{2}\)', ref_text)
    if year_match:
        return year_match.group(0).strip('()')
    return ''


def extract_ref_title(ref_text: str) -> str:
    """Extract title from reference"""
    # Title often in quotes or after authors
    title_match = re.search(r'"([^"]+)"', ref_text)
    if title_match:
        return title_match.group(1)
    return ''
```

### 4.2 Citation Network

```python
def extract_citations(text: str) -> List[str]:
    """
    Extract in-text citations
    
    Returns:
        List of cited reference numbers
    """
    # Match patterns like [1], [1,2], [1-3], [1,2,3]
    citation_pattern = r'\[(\d+(?:[,-]\d+)*)\]'
    matches = re.findall(citation_pattern, text)
    
    citations = []
    for match in matches:
        # Expand ranges like 1-3
        for part in match.split(','):
            if '-' in part:
                start, end = part.split('-')
                citations.extend(range(int(start), int(end) + 1))
            else:
                citations.append(int(part))
                
    return list(set(citations))
```

---

## Part 5: Table Extraction

### 5.1 Using pdfplumber

```python
import pdfplumber

def extract_tables(pdf_path: str) -> List[List[List[str]]]:
    """
    Extract tables from PDF
    
    Returns:
        List of tables, each table is list of rows
    """
    tables = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_tables = page.extract_tables()
            
            if page_tables:
                tables.extend(page_tables)
                
    return tables


def tables_to_dataframe(tables: List) -> List[pd.DataFrame]:
    """Convert tables to pandas DataFrames"""
    import pandas as pd
    
    dfs = []
    for table in tables:
        if table:
            # Filter out None values
            clean_table = [[cell or '' for cell in row] for row in table]
            df = pd.DataFrame(clean_table[1:], columns=clean_table[0])
            dfs.append(df)
            
    return dfs
```

---


