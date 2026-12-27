---
name: literature-deduplication
description: Literature deduplication workflow. Includes exact matching, fuzzy matching, DOI-based deduplication, and similarity detection for academic papers.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-12-27
---

# Literature Deduplication Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

Use the [tested implementation](references/implementation-and-matching.md). Retain the original records and review uncertain matches. Automatic merging requires a confirmed identifier or corroborating metadata.

---

## Overview

### What is Literature Deduplication?

Deduplication is the process of identifying and removing duplicate papers from search results or literature databases.

### Why Deduplication Matters

- Avoid double counting in systematic reviews
- Save review time
- Ensure accurate meta-analysis
- Clean literature database

---

## Deduplication Strategies

Review candidate pairs from normalized identifiers and titles. Similarity scores only identify potential matches. Check author order, publication type, year and version in the original records.

## Version and count checks

Inspect uncertain matches before merging across sources, including preprints, conference reports and journal articles. Preserve identifiers and compare samples. The number of representatives plus merged duplicates must match the number of original records.

## Quality Assurance

### Validation Checklist

- [ ] Checked DOI normalization
- [ ] Verified title preprocessing
- [ ] Set appropriate thresholds
- [ ] Reviewed duplicate samples
- [ ] Documented decisions

### Common Pitfalls

| Pitfall | Solution |
|---------|-----------|
| Too strict threshold | Review borderline pairs manually |
| Missing variants | Use fuzzy matching |
| Different title formats | Normalize before comparison |
| Ignore year | Include year in matching |

---

## Integration

This skill integrates with:
- **literature-search-loop**: Input from search results
- **literature-screening**: After deduplication
- **results-export**: Export unique papers

---

## Invocation Examples

This skill should be invoked when:
- "Deduplicate search results"
- "Remove duplicate papers"
- "Detect paper versions"
- "Match conference/journal papers"
- "Generate deduplication report"
