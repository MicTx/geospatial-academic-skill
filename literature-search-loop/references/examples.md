# Search Examples

> Extracted from `../SKILL.md`. Loaded on demand.

## Part 9: Examples

### Example 1: Urban Heat Island Systematic Search

```python
# Configuration
keywords = [
    "urban heat island",
    "UHI intensity", 
    "urban thermal environment",
    "land surface temperature",
    "thermal remote sensing"
]

# Execute search
searcher = LiteratureSearchLoop(delay=5)
results = searcher.search(keywords, databases=['google_scholar'])

# Results
print(f"Total results: {len(results)}")
print(f"Sample: {results[0]}")
```

### Example 2: Multi-Database Search

```python
# Search across multiple databases
databases = ['google_scholar', 'wos', 'scopus', 'semantic_scholar']

keywords = [
    "deep learning remote sensing",
    "CNN satellite imagery",
    "semantic segmentation aerial"
]

all_results = []
for db in databases:
    results = search_database(keywords, db)
    all_results.extend(results)
    time.sleep(3)  # delay between databases
    
# Deduplicate
unique_results = deduplicate_by_doi(all_results)
```

---

## Part 10: Quality Checklist

### Before Search

- [ ] Keywords defined clearly
- [ ] Databases selected appropriately
- [ ] Delay settings configured
- [ ] Rate limits understood

### During Search

- [ ] Progress monitored
- [ ] Errors handled gracefully
- [ ] Results saved periodically
- [ ] Delays respected

### After Search

- [ ] Results deduplicated
- [ ] Output format verified
- [ ] Metadata complete
- [ ] Files backed up

---

## Invocation Examples

This skill should be invoked when:
- "Search for literature on multiple keywords"
- "Automate systematic review search"
- "Search across multiple databases"
- "Batch collect academic papers"
- "Build literature database"

