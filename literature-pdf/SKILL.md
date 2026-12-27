---
name: literature-pdf
description: Literature PDF processing and extraction. Includes text extraction, metadata parsing, reference extraction, and academic paper analysis.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Literature PDF Processing Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides comprehensive PDF processing capabilities for academic literature, including text extraction, metadata parsing, and reference extraction.

---

## Part 1: Overview

### 1.1 Capabilities

| Capability | Description |
|-----------|-------------|
| Text Extraction | Extract text from PDF |
| Metadata Parsing | Parse title, authors, abstract |
| Reference Extraction | Extract bibliography |
| Table Extraction | Parse tables from papers |
| Figure Extraction | Extract figures/images |

### 1.2 Tools Used

| Tool | Purpose |
|------|---------|
| PyPDF2 | Basic PDF text extraction |
| pdfplumber | Table extraction |
| PyMuPDF (fitz) | Fast text extraction |
| pdfminer | Detailed analysis |

---

## Part 2: Text Extraction

### 2.1 Basic Text Extraction

```python
import PyPDF2

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from PDF
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Extracted text
    """
    text = []
    
    with open(pdf_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text.append(page.extract_text())
            
    return '\n'.join(text)


# Using PyMuPDF (faster)
import fitz  # PyMuPDF

def extract_text_fast(pdf_path: str) -> str:
    """Fast text extraction using PyMuPDF"""
    doc = fitz.open(pdf_path)
    text = []
    
    for page in doc:
        text.append(page.get_text())
        
    return '\n'.join(text)
```

### 2.2 Section-Based Extraction

```python
def extract_sections(text: str) -> Dict[str, str]:
    """
    Extract paper sections
    
    Returns:
        Dictionary of section_name -> section_text
    """
    sections = {
        'abstract': '',
        'introduction': '',
        'methodology': '',
        'results': '',
        'discussion': '',
        'conclusion': '',
        'references': ''
    }
    
    current_section = None
    lines = text.split('\n')
    
    section_keywords = {
        'abstract': ['abstract', 'summary'],
        'introduction': ['introduction', '1.', 'i.'],
        'methodology': ['method', 'methodology', '2.', 'ii.'],
        'results': ['result', '3.', 'iii.'],
        'discussion': ['discussion', '4.', 'iv.'],
        'conclusion': ['conclusion', '5.', 'v.'],
        'references': ['reference', 'bibliography', 'references']
    }
    
    for line in lines:
        line_lower = line.lower().strip()
        
        # Check if line is a section header
        for section, keywords in section_keywords.items():
            if any(kw in line_lower for kw in keywords):
                if len(line) < 50:  # Likely a header
                    current_section = section
                    break
                    
        if current_section:
            sections[current_section] += line + '\n'
            
    return sections
```

---

## Part 3: Metadata Extraction

### 3.1 Title and Authors

```python
import re

def extract_title_authors(text: str) -> Dict:
    """
    Extract title and authors from text
    
    Returns:
        {'title': '...', 'authors': [...]}
    """
    lines = text.split('\n')
    
    # Title is usually first non-empty line
    title = ''
    for line in lines[:10]:
        if len(line.strip()) > 10:
            title = line.strip()
            break
            
    # Authors usually follow title
    authors = []
    for line in lines[:20]:
        # Look for author patterns (names with affiliations)
        if ',' in line and len(line) < 200:
            potential_authors = [a.strip() for a in line.split(',')]
            if all(len(a.split()) <= 4 for a in potential_authors if a):
                authors = potential_authors
                break
                
    return {'title': title, 'authors': authors}


def extract_doi(text: str) -> str:
    """Extract DOI from text"""
    doi_pattern = r'10\.\d{4,}/[^\s]+'
    match = re.search(doi_pattern, text)
    return match.group(0) if match else ''


def extract_year(text: str) -> str:
    """Extract publication year"""
    year_pattern = r'(?:19|20)\d{2}'
    matches = re.findall(year_pattern, text)
    # Most likely first occurrence
    return matches[0] if matches else ''
```

### 3.2 Abstract Extraction

```python
def extract_abstract(text: str) -> str:
    """
    Extract abstract from paper
    
    Returns:
        Abstract text
    """
    # Find abstract section
    abstract_start = text.lower().find('abstract')
    
    if abstract_start == -1:
        return ''
        
    # Find end (usually Introduction or Keywords)
    abstract_end = text.lower().find('introduction', abstract_start)
    if abstract_end == -1:
        abstract_end = text.lower().find('keywords', abstract_start)
        
    abstract = text[abstract_start:abstract_end]
    
    # Clean up
    abstract = re.sub(r'^abstract[\s:]*', '', abstract, flags=re.IGNORECASE)
    abstract = abstract.strip()
    
    return abstract[:2000]  # Limit length
```

---


> **Reference & Table Extraction** — see [`references/extraction-details.md`](references/extraction-details.md).

## Part 6: Figure Extraction

### 6.1 Image Extraction

```python
import fitz  # PyMuPDF
from PIL import Image
import io

def extract_images(pdf_path: str, output_dir: str):
    """
    Extract images from PDF
    
    Args:
        pdf_path: Path to PDF
        output_dir: Directory to save images
    """
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    doc = fitz.open(pdf_path)
    image_count = 0
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        images = page.get_images()
        
        for img_index, img in enumerate(images):
            xref = img[0]
            base_image = doc.extract_image(xref)
            
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            
            image_count += 1
            image_name = f"page{page_num+1}_img{img_index+1}.{image_ext}"
            
            output_path = os.path.join(output_dir, image_name)
            with open(output_path, "wb") as f:
                f.write(image_bytes)
                
    return {'extracted': image_count}
```

---

## Part 7: Full Pipeline

### 7.1 Complete Paper Analysis

```python
class PaperAnalyzer:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.text = extract_text_fast(pdf_path)
        
    def analyze(self) -> Dict:
        """Complete paper analysis"""
        return {
            'metadata': {
                'title': extract_title(self.text),
                'authors': extract_authors(self.text),
                'doi': extract_doi(self.text),
                'year': extract_year(self.text)
            },
            'abstract': extract_abstract(self.text),
            'sections': extract_sections(self.text),
            'references': extract_references(self.text),
            'citations': extract_citations(self.text),
            'tables': extract_tables(self.pdf_path),
            'stats': {
                'pages': len(self.text) // 2000,
                'words': len(self.text.split()),
                'references': len(extract_references(self.text))
            }
        }
        
    def to_json(self, output_path: str):
        """Export analysis to JSON"""
        import json
        analysis = self.analyze()
        
        with open(output_path, 'w') as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
```

---

## Part 8: Example Usage

### Example: Batch Process PDFs

```python
import os
from pathlib import Path

def batch_process_pdfs(pdf_dir: str, output_dir: str):
    """
    Process multiple PDFs
    
    Args:
        pdf_dir: Directory containing PDFs
        output_dir: Directory for outputs
    """
    pdf_files = list(Path(pdf_dir).glob('*.pdf'))
    
    results = []
    
    for pdf_file in pdf_files:
        print(f"Processing: {pdf_file.name}")
        
        try:
            analyzer = PaperAnalyzer(str(pdf_file))
            analysis = analyzer.analyze()
            
            # Save individual result
            output_file = Path(output_dir) / f"{pdf_file.stem}.json"
            analyzer.to_json(str(output_file))
            
            results.append({
                'file': pdf_file.name,
                'status': 'success',
                'title': analysis['metadata']['title']
            })
            
        except Exception as e:
            results.append({
                'file': pdf_file.name,
                'status': 'error',
                'error': str(e)
            })
            
    return results
```

---

## Part 9: Integration

### Integration with Literature Workflow

This skill integrates with:
- **literature-search-loop**: Download PDFs from search results
- **literature-screening**: Full-text screening
- **results-export**: Include extracted data in exports

---

## Invocation Examples

This skill should be invoked when:
- "Extract text from PDF"
- "Parse paper metadata"
- "Extract references from bibliography"
- "Extract tables from papers"
- "Batch process academic PDFs"

*Detailed implementations, examples, and journal specs live in `references/`.*
