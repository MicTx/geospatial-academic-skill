---
name: review-paper-writing
description: Complete workflow for designing, researching, writing, and reviewing geospatial domain review articles. Invoke when user needs to write a systematic review paper in GIS, remote sensing, or spatial analysis fields.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Geospatial Domain Review Article Writing Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides a complete atomic workflow for designing, researching, writing, and reviewing systematic review articles in the geospatial domain (GIS, remote sensing, spatial analysis, urban planning).

## When to Invoke This Skill

- User asks to write a systematic review in geospatial domain
- User needs to design a review article structure
- User wants to understand review article writing patterns
- User asks to create a review article framework for GIS/RS topics

---

## Part 1: Article Structure Model

### 1.1 Standard Structure (Following Sample Article)

```
1. Title
   - Topic + Method + "systematic review" or "comprehensive review"
   - Example: "Mapping urban functional zones with remote sensing and geospatial big data: a systematic review"

2. Abstract (250-400 words)
   - Background: Research significance and problem context
   - Methods: What was reviewed and from what sources
   - Results: Key findings organized by themes
   - Conclusions: Main contributions and future directions

3. Keywords (5-8)
   - Include domain terms + methodological terms

4. Introduction (2-4 pages)
   - Section 1.1: Background & Significance
     - Global trends, policy context
     - Why this topic matters now
   - Section 1.2: Research Gap
     - What existing methods cannot solve
     - Why traditional approaches are insufficient
   - Section 1.3: Review Objectives
     - "This review systematically scrutinizes..."
     - List 3-5 specific review focuses

5. Conceptual Framework / Theoretical Background (2-3 pages)
   - Define key concepts
   - Present classification systems
   - Explain key characteristics/properties
   - Use figures to illustrate frameworks

6. Method Review / Systematic Analysis (Core, 8-15 pages)
   - Section X.1: Overview/Paradigm
     - Present the general framework/flowchart
     - Explain the three key processes
   - Section X.2: Data Sources
     - Table 1: Summary of data types, sources, resolutions
   - Section X.3: [Theme 1] - Organized by analytical dimensions
   - Section X.4: [Theme 2]
   - Section X.5: [Theme 3]
   - Each theme includes:
     - What methods exist
     - How they work (brief)
     - Advantages and limitations
     - Representative references

7. Discussion (3-5 pages)
   - Section X.1: Challenges & Limitations
     - Current problems in the field
   - Section X.2: Future Opportunities
     - Emerging directions
     - 2D to 3D expansion, etc.

8. Conclusion (1 page)
   - Summary of contributions
   - Key recommendations

9. References (80-200+)
   - Organized alphabetically or by appearance

```

### 1.2 Structural Patterns

**Pattern A: Data-Method-Application Framework**
```
- Data sources review
- Processing methods review
- Application domains review
```

**Pattern B: Problem-Solution Framework**
```
- Current challenges
- Existing solutions
- Comparative analysis
- Future directions
```

**Pattern C: Evolution Timeline Framework**
```
- Historical development
- Current state
- Emerging trends
```

---

## Part 2: Content Logic Model



### 2.1 Introduction Logic Flow



```

[Global Context] → [Domain Problem] → [Method Limitation] → [Research Gap] → [Review Objectives]

```



**Example from sample article:**

1. Urbanization trend (68% by 2050) → Need for urban functional zones

2. Traditional RS methods capture physical not social attributes → Gap

3. Geospatial big data emergence → New opportunity

4. This review: spatial units, features, classification methods



### 2.2 Core Section Logic (Method Review)



Each sub-section should follow:



```

[What] → [How it works] → [Advantages] → [Limitations] → [References]

```



**Example:**

- Kernel Density Estimation (What)

- Calculates point density to identify activity hotspots (How)

- Captures temporal dynamics, intuitive visualization (Advantages)

- Sensitive to bandwidth selection, scale-dependent (Limitations)



### 2.3 Discussion Logic



```

[Identify Problems] → [Analyze Root Causes] → [Propose Solutions] → [Suggest Future Directions]

```



---



> **DIAMOND Framework & Meta-Analysis Model** (212 lines) — see [`references/diamond-framework.md`](references/diamond-framework.md). Detailed depth/innovation methodology (DIAMOND, philosophical dimensions, questioning techniques, insight templates, sample analysis).

> **Paragraph-Level Design Templates** (210 lines) — see [`references/paragraph-templates.md`](references/paragraph-templates.md). Paragraph-by-paragraph writing templates for Introduction, Conceptual Framework, Method Review, and Discussion sections.

> **Sentence-Level & Style Templates** (141 lines) — see [`references/sentence-templates.md`](references/sentence-templates.md). Opening, transition, closing, citation-integration sentence templates plus academic phrase and section-transition guidance.

> **Figure and Table Design Specifications** (312 lines) — see [`references/figure-table-design.md`](references/figure-table-design.md). Detailed figure types, table design specs, and text-figure integration guidelines for review papers.

> **Review Framework Templates & Worked Example** (106 lines) — see [`references/framework-templates.md`](references/framework-templates.md). UFZ mapping framework, generic geospatial review framework, and a step-by-step example execution.

> **TOP SCI vs Top Chinese Review Writing** (94 lines) — see [`references/mode-specific-writing.md`](references/mode-specific-writing.md). Mode-specific structure, language, citation, and quality-checklist differences between TOP SCI (English) and top Chinese core journals.

> **MCP Tools Integration & Iteration Mechanism** (129 lines) — see [`references/tools-and-iteration.md`](references/tools-and-iteration.md). MCP tool-task mapping, workflow phases, and the iteration/optimization mechanism for review refinement.


## Part 8: Research Workflow (Atomic Tasks)

### Task 1: Topic Definition & Scope
- [ ] Define research topic
- [ ] Identify target domain (RS, GIS, urban planning, etc.)
- [ ] Set time range (last 5-10 years)
- [ ] Determine target journals

### Task 2: Literature Search Strategy
- [ ] Identify core databases (Web of Science, Scopus, Google Scholar)
- [ ] Develop keyword combinations
- [ ] Define inclusion/exclusion criteria
- [ ] Search and catalog initial papers (50-200)

### Task 3: Literature Screening
- [ ] Title/abstract screening
- [ ] Full-text assessment
- [ ] Quality evaluation
- [ ] Final selection (30-100 papers)

### Task 4: Content Analysis
- [ ] Extract key information from each paper
- [ ] Identify themes and categories
- [ ] Compare methodologies
- [ ] Summarize findings

### Task 5: Structure Design
- [ ] Determine review framework
- [ ] Outline sections
- [ ] Design tables/figures
- [ ] Create logical flow

### Task 6: Draft Writing
- [ ] Write Introduction
- [ ] Write Conceptual Framework
- [ ] Write Method Review (by themes)
- [ ] Write Discussion
- [ ] Write Conclusion

### Task 7: Refinement
- [ ] Check logical consistency
- [ ] Verify references
- [ ] Polish language
- [ ] Format according to target journal

---


## Part 10: Quality Checklist

### Before Submission
- [ ] Abstract reflects all key contributions
- [ ] Introduction clearly states gap and objectives
- [ ] Each method/theme has clear advantages/limitations
- [ ] Tables summarize key information effectively
- [ ] Figures illustrate frameworks clearly
- [ ] Discussion addresses challenges and future directions
- [ ] References are comprehensive and recent
- [ ] Format follows target journal guidelines

### Content Quality
- [ ] Logical flow between sections
- [ ] Consistent terminology
- [ ] Balanced coverage of themes
- [ ] Appropriate depth (not too shallow, not too detailed)
- [ ] Novel perspective/contribution clear

---


## Key Principles

1. **Clear Problem Statement**: Start with why this topic matters now
2. **Logical Organization**: Each section should flow naturally to the next
3. **Balanced Coverage**: Give appropriate weight to each theme
4. **Critical Analysis**: Not just summarize, but evaluate strengths/weaknesses
5. **Visual Elements**: Use tables and figures to organize information
6. **Future Orientation**: Always discuss limitations and future directions

---

## Invocation Examples

This skill should be invoked when:
- "Write a systematic review on [geospatial topic]"
- "Design a review article framework for [RS/GIS topic]"
- "Analyze the structure of [sample review article]"
- "Create a workflow for writing geospatial review paper"
- "What are the key components of a geospatial review article?"
- "写一篇遥感综述"
- "帮我写 SCI 综述"
- "中文核心综述怎么写"

---


## Quick Reference Index

| Need | Go To |
|------|-------|
| Structure template | Part 1.1 |
| Logic flow | Part 2.1-2.3 |
| Depth & innovation (DIAMOND) | `references/diamond-framework.md` |
| Philosophical dimensions | `references/diamond-framework.md` |
| Paragraph templates | `references/paragraph-templates.md` |
| Sentence & phrase templates | `references/sentence-templates.md` |
| Figure / table design | `references/figure-table-design.md` |
| Framework template & worked example | `references/framework-templates.md` |
| TOP SCI vs Chinese mode | `references/mode-specific-writing.md` |
| Workflow tasks | Part 8 |
| Quality checklist | Part 10 |
| MCP tools & iteration | `references/tools-and-iteration.md` |

---


*Detailed methodology, templates, and mode-specific guidance live in `references/`. Load them on demand when writing or revising a review paper.*
