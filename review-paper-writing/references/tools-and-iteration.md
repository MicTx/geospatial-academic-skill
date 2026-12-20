# MCP Tools Integration & Iteration Mechanism

> Extracted from `../SKILL.md`. Loaded on demand when writing a review paper.

## Part 12: MCP Tools Integration Guide

### 11.1 Tool-Task Mapping

This section maps specific atomic tasks to recommended MCP tools for efficient execution.

| Task | Primary MCP Tool | Secondary Tool | Purpose |
|------|-----------------|---------------|---------|
| Literature Search | `web-search` or `mcp_webresearch_search_google` | `web-reader` | Search academic databases, find papers |
| Paper Retrieval | `web-reader` or `mcp_webresearch_visit_page` | N/A | Extract full text, abstracts |
| PDF Analysis | `pdf` skill | N/A | Extract tables, text from PDFs |
| Data Extraction | `SearchCodebase` | `Grep` | Extract structured data from texts |
| Table Generation | `xlsx` skill | N/A | Create comparison tables |
| Figure Creation | `image-generation` or `canvas-design` skill | N/A | Generate conceptual diagrams |
| Document Writing | Direct LLM generation | N/A | Draft content |
| Quality Check | LLM with checklist | N/A | Verify against standards |

### 11.2 MCP Workflow for Review Writing

#### Phase 1: Literature Collection (Tasks 1-3)
```
Step 1.1: Use web-search to find key papers
→ Query: "[topic] systematic review 2024" + "Nature" + "geospatial"
Step 1.2: Use web-reader to extract abstracts
→ URL: Paper links from search results
Step 1.3: Use pdf skill to analyze full texts
→ Extract: Methods, data, findings
```

#### Phase 2: Analysis & Synthesis (Tasks 4-5)
```
Step 2.1: Create comparison tables with xlsx
→ Template: Part 6.2 Table 2 format
Step 2.2: Use LLM to identify patterns
→ Prompt: "Analyze these methods and identify patterns..."
Step 2.3: Apply DIAMOND framework
→ Use Part 2.5 questions to probe deeper
```

#### Phase 3: Drafting (Task 6)
```
Step 3.1: Generate outline using templates
Step 3.2: Write each section following Part 3-4 guidelines
Step 3.3: Insert figures using prompts from Part 6
Step 3.4: Apply philosophical depth using Part 2.5.6
```

#### Phase 4: Refinement (Task 7)
```
Step 4.1: Run quality checklist (Part 9)
Step 4.2: Use LLM for language polish
Step 4.3: Verify references
Step 4.4: Check format compliance
```

### 11.3 MCP Command Examples

```bash
# Search for papers
z-ai function -n web-research -a '{"query": "urban functional zones remote sensing 2024"}'

# Read paper abstract
z-ai function -n page_reader -a '{"url": "https://doi.org/10.xxxx/xxxx"}'

# Generate conceptual figure
[Use image-generation skill with prompts from Part 6.1]

# Create comparison table
[Use xlsx skill to build tables from extracted data]
```

---

## Part 13: Iteration & Optimization Mechanism

### 12.1 Feedback Loop Structure

Review writing is iterative. This section provides mechanisms for continuous improvement.

#### 12.1.1 Three-Level Feedback

**Level 1: Content Feedback**
- Is the research question clear?
- Are all dimensions covered?
- Is the logical flow smooth?

**Level 2: Quality Feedback**
- Does it meet academic standards?
- Is the philosophical depth sufficient?
- Are insights forward-looking?

**Level 3: Publication Feedback**
- Does it fit target journal?
- Are reviewers likely to find it valuable?
- Is it competitive in the field?

#### 12.1.2 Iteration Protocol

```
[Initial Draft] → [Self-Review (Checklist)] → [Revise] → 
[Peer Feedback] → [Revise] → [Expert Review] → [Final Polish]
```

### 12.2 Common Issues & Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Superficial Summary** | "Just describes what each paper does" | Apply DIAMOND framework; ask WHY questions |
| **Lacks Innovation** | "Nothing new compared to existing reviews" | Add philosophical depth; synthesize novel frameworks |
| **Poor Structure** | "Hard to follow the argument" | Use Part 1 templates; ensure logical flow |
| **Weak Discussion** | "Just lists limitations" | Apply Part 2.5.3 strategies; provide actionable future directions |
| **Missing Figures** | "Too much text, hard to digest" | Add figures from Part 6; use AI generation prompts |
| **Inconsistent Style** | "Different voices in different sections" | Apply Part 4-5 templates consistently |

### 12.3 Quality Assurance Checklist

Before submission, verify:

- [ ] **Clarity**: Can a non-expert understand the main contribution?
- [ ] **Depth**: Have we moved beyond surface description to mechanism explanation?
- [ ] **Innovation**: What new synthesis/framework do we offer?
- [ ] **Philosophy**: Have we questioned assumptions and values?
- [ ] **Future**: Are forward-looking insights actionable?
- [ ] **Visuals**: Are figures clear and informative?
- [ ] **Balance**: Is each theme given appropriate weight?
- [ ] **Flow**: Does each section build on previous?

---


