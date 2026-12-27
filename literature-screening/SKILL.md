---
name: literature-screening
description: Automated literature screening workflow. Includes title and abstract filtering, inclusion and exclusion criteria, pending decisions, and systematic review support.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-12-27
---

# Literature Screening Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides automated literature screening capabilities for systematic reviews and literature surveys. It enables title/abstract filtering, pending decisions, and systematic review workflows.

---

## Overview

### What is Literature Screening?

Literature screening is the process of:
- Applying inclusion and exclusion criteria
- Flagging missing evidence
- Managing systematic review workflow
- Tracking screening decisions

### When to Use This Skill

- Conducting systematic review
- Building literature database
- Filtering search results
- Identifying relevant papers

---

## Screening Criteria

### Inclusion Criteria

**Common Inclusion Criteria:**

| Criterion | Description | Example |
|-----------|-------------|---------|
| Language | Paper language | English, Chinese |
| Year | Publication year range | 2015-2024 |
| Document Type | Type of publication | Article, Conference |
| Topic | Related to topic | Urban heat island |
| Method | Specific methods | Remote sensing |

**Template:**
```
Inclusion Criteria:
1. Published in English
2. Published between 2015-2024
3. Peer-reviewed journal or conference
4. Focuses on urban heat island
5. Uses remote sensing methods
```

### Exclusion Criteria

**Common Exclusion Criteria:**

| Criterion | Description | Example |
|-----------|-------------|---------|
| Language | Non-English | Non-English |
| Type | Not research | Editorial, Opinion |
| Topic | Off-topic | Not related |
| Quality | Low quality | No validation |
| Duplicate | Duplicate | Same study |

**Template:**
```
Exclusion Criteria:
1. Not in English or Chinese
2. Published before 2010
3. Editorials, opinions, letters
4. Not related to urban heat island
5. No remote sensing data used
```

### Criteria

Use the [canonical configuration](../literature-workflow/references/example.json) and [screening implementation](references/implementation-and-scoring.md). Test known positive, negative and incomplete records first.

## PRISMA Flow Diagram

### Screening Workflow (PRISMA-Compliant)

```
┌─────────────────────────────────────────┐
│         Identification                │
│    (through database searching)       │
│         N = X papers                 │
└─────────────────┬───────────────────┘
                    │
┌─────────────────▼───────────────────┐
│         Screening                    │
│      (title and abstract)            │
│    Excluded: N = Y papers            │
│    - Not relevant                    │
│    - Wrong language                  │
│    - Wrong type                      │
└─────────────────┬───────────────────┘
                    │
┌─────────────────▼───────────────────┐
│         Eligibility                  │
│     (full text assessed)            │
│    Excluded: N = Z papers            │
│    - No full text                    │
│    - Wrong methodology               │
└─────────────────┬───────────────────┘
                    │
┌─────────────────▼───────────────────┐
│           Included                   │
│      N = final papers               │
└─────────────────────────────────────┘
```

### Screening audit

Preserve initial counts, retained representatives, exclusions with reasons, unresolved records, full texts retrieved and assessed, and included studies. Reconcile records across batches. Resolve disagreements by returning to the original text. Report independent screening only when separate reviewers actually assessed the papers.

### Quality Checklist

- [ ] Screening criteria clearly defined
- [ ] At least two independent reviewers
- [ ] Inter-rater reliability calculated
- [ ] Conflicts resolved properly
- [ ] PRISMA flowchart generated
- [ ] Excluded studies documented

---

## Output

Use [the workflow report](../literature-workflow/references/implementation-and-examples.md) to trace each initial decision to a source record. Add full-text decisions and study identifiers separately.

## Integration

This skill integrates with:
- **literature-search-loop**: Input from search
- **literature-deduplication**: Pre-screen deduplication
- **results-export**: Export screening results

---

## Invocation Examples

This skill should be invoked when:
- "Screen literature for systematic review"
- "Filter papers by criteria"
- "Calculate relevance scores"
- "Generate PRISMA flowchart"
- "Perform double screening"
