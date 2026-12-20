# Figure and Table Design Specifications

> Extracted from `../SKILL.md`. Loaded on demand when writing a review paper.

## Part 7: Figure and Table Design Specifications

### 6.1 Figure Types and Design Guidelines

#### Figure 1: Conceptual Framework Diagram

**Purpose**: Illustrate the overall research framework or conceptual model

**Data Requirements**:
- Theoretical concepts and their relationships
- Hierarchical structure of the framework
- Input-output relationships

**Design Approach**:
- Use boxes for concepts/nodes
- Use arrows for relationships/directions
- Use different shapes/colors for different element types
- Include legend if multiple element types exist

**Text Integration**:
- "Figure 1 illustrates the conceptual framework of this review, which comprises three key components: A, B, and C."
- "As shown in Figure 1, the framework establishes the relationship between..."

**Prompt Template for AI Image Generation (Gemini-style)**:
```
Create a professional scientific diagram showing a conceptual framework for [TOPIC]. The diagram should include:

1. MAIN STRUCTURE:
   - Three main horizontal layers labeled from top to bottom as: [Layer 1], [Layer 2], [Layer 3]
   - Each layer contains 2-4 rectangular nodes with rounded corners
   - Nodes are connected by directional arrows showing data/knowledge flow

2. VISUAL SPECIFICATIONS:
   - Background: Clean white (#FFFFFF)
   - Primary elements: Light blue boxes (#E3F2FD) with dark blue borders (#1565C0)
   - Secondary elements: Light green boxes (#E8F5E9) with green borders (#2E7D32)
   - Arrows: Dark gray (#424242) with arrow heads
   - Text: Black (#212121), Arial or Helvetica font, 14-16pt for labels, 12pt for descriptions

3. DETAILED ELEMENTS:
   - Layer 1 (Input): [Element A], [Element B], [Element C]
   - Layer 2 (Process): [Element D], [Element E]
   - Layer 3 (Output): [Element F], [Element G], [Element H]

4. ANNOTATIONS:
   - Add text labels inside each box describing the element
   - Add brief descriptions below each layer (2-3 words)
   - Include a small legend in bottom-right corner

5. STYLE:
   - Professional academic journal quality
   - Vector-based, high resolution (300 DPI equivalent)
   - Minimalist design with clear visual hierarchy
   - Suitable for publication in scientific journals
```

#### Figure 2: Taxonomy/Classification Diagram

**Purpose**: Show hierarchical classification system or method categories

**Data Requirements**:
- Parent categories and subcategories
- Classification criteria
- Relationships between categories

**Design Approach**:
- Tree structure (horizontal or vertical)
- Different colors for different levels
- Connecting lines between related elements

**Text Integration**:
- "Figure 2 presents the classification system for [topic], which encompasses [number] main categories..."
- "As illustrated in Figure 2, the methods can be divided into three tiers:..."

**Prompt Template for AI Image Generation**:
```
Create a professional hierarchical classification diagram for [TOPIC] classification methods. The diagram should:

1. STRUCTURE:
   - Top-level: Single main category box at center-top
   - Second-level: 3-4 branch boxes extending horizontally
   - Third-level: 2-3 sub-branch boxes under each second-level node

2. MAIN CATEGORIES:
   - [Category 1] with subcategories: [1a], [1b], [1c]
   - [Category 2] with subcategories: [2a], [2b], [2c]
   - [Category 3] with subcategories: [3a], [3b]

3. VISUAL STYLE:
   - Top-level box: Large, #1565C0 (dark blue), white text
   - Second-level boxes: Medium, #42A5F5 (medium blue), white text
   - Third-level boxes: Small, #90CAF9 (light blue), dark text
   - Connecting lines: #78909C (blue-gray), 2px solid
   - White background with subtle grid pattern

4. TEXT:
   - All text in Arial font
   - Main category: 18pt bold
   - Second-level: 14pt bold
   - Third-level: 11pt regular

5. PUBLICATION QUALITY:
   - High contrast for readability
   - Clean lines, no shadows or gradients
   - Suitable for black-and-white printing
```

#### Figure 3: Workflow/Flowchart

**Purpose**: Depict methodological processes or data processing pipelines

**Data Requirements**:
- Sequential steps in a process
- Decision points and branches
- Input-output relationships

**Design Approach**:
- Left-to-right or top-to-bottom flow
- Different shapes for different step types:
  - Rectangle: Process step
  - Diamond: Decision point
  - Parallelogram: Input/Output
  - Rounded rectangle: Start/End

**Text Integration**:
- "Figure 3 shows the workflow of [method], which consists of four main stages..."
- "The processing pipeline illustrated in Figure 3 includes: (1) data preprocessing, (2) feature extraction..."

**Prompt Template for AI Image Generation**:
```
Create a professional technical flowchart for [TOPIC] methodology. The diagram should:

1. LAYOUT:
   - Horizontal flow (left to right)
   - 5-7 connected process boxes
   - Include start and end ovals
   - 1-2 decision diamonds

2. PROCESS STEPS:
   - Step 1: [Input/Preprocessing] - parallelogram
   - Step 2: [Step 2 name] - rectangle
   - Step 3: [Step 3 name] - rectangle
   - Step 4 (Decision): [Yes/No question] - diamond shape
   - Step 5a: [If Yes path] - rectangle
   - Step 5b: [If No path] - rectangle
   - Step 6: [Final output] - parallelogram
   - End: [End] - oval

3. COLORS:
   - Process boxes: #FFFFFF with #1976D2 border
   - Decision diamonds: #FFF3E0 with #E65100 border
   - Start/End: #E8F5E9 with #2E7D32 border
   - Input/Output: #E3F2FD with #0D47A1 border
   - Arrows: #424242, with arrowheads

4. TEXT:
   - Inside each shape: 10-12pt Arial
   - Direction labels on arrows where needed (e.g., "Yes", "No")

5. STYLE:
   - Clean, minimalist design
   - Equal spacing between elements
   - Professional academic appearance
```

#### Figure 4: Study Area Map

**Purpose**: Show geographic location and spatial context of study area

**Data Requirements**:
- Location coordinates or boundary
- Contextual geographic information (roads, water bodies, landmarks)
- Scale bar and north arrow

**Design Approach**:
- Location inset map (country/region level)
- Detailed study area map
- Clear legend

**Text Integration**:
- "Figure 4 shows the location of the study area in [City/Region], China."
- "The study area covers approximately [X] km², as illustrated in Figure 4."

#### Figure 5: Method Comparison Chart

**Purpose**: Compare advantages and limitations of different methods

**Data Requirements**:
- Method names
- Evaluation criteria
- Comparative scores or ratings
- Qualitative assessments

**Design Approach**:
- Radar chart for multi-dimensional comparison
- Bar chart for single-dimension comparison
- Table with symbols (✓/✗, ●/○)

**Text Integration**:
- "Figure 5 compares the five methods in terms of accuracy, computational efficiency, and applicability."
- "As shown in Figure 5, Method A outperforms other methods in [criterion]..."

#### Figure 6: Temporal Evolution Timeline

**Purpose**: Show historical development and evolution of the field

**Data Requirements**:
- Key milestones with years
- Development phases
- Important publications or breakthroughs

**Design Approach**:
- Horizontal timeline
- Milestone markers
- Phase groupings

**Text Integration**:
- "Figure 6 illustrates the evolution of [topic] research from 2010 to 2024."
- "As shown in Figure 6, the field has undergone three distinct phases..."

---

### 6.2 Table Design Specifications

#### Table 1: Data Source Summary Table

**Purpose**: Summarize all data sources used in reviewed studies

**Data Collection Rules**:
- Extract from each reviewed paper: data type, source, resolution/spatial extent, temporal coverage
- Group by primary data category
- Include representative references

**Column Design**:
| Column | Content | Example |
|--------|---------|---------|
| Data Type | Name of data category | High-resolution imagery, POI data, GPS trajectory |
| Spatial Resolution | Resolution or scale | 0.5m, 10m, city-level |
| Temporal Coverage | Time range | 2018-2023, Monthly |
| Data Source | Provider/platform | Landsat-8, Gaode Maps, DiDi |
| Key Application | How it's used | Land cover classification, Activity pattern analysis |
| Reference | Key paper | Du et al., 2021 |

**Text Integration**:
- "Table 1 summarizes the remote sensing data employed in UFZ mapping studies."
- "As shown in Table 1, high-resolution images are the most frequently used data source."

#### Table 2: Method Comparison Table

**Purpose**: Compare different methodological approaches

**Data Collection Rules**:
- List all methods within a category
- Evaluate against standardized criteria: Accuracy, Computational cost, Data requirement, Scalability
- Use symbols or scores for quantitative comparison

**Column Design**:
| Method | Principle | Accuracy | Computation Time | Data Requirement | Best For |
|--------|-----------|----------|------------------|------------------|----------|
| KDE | Density estimation | High | Medium | Low | Point patterns |
| Cluster analysis | Similarity grouping | Medium-High | Low-Medium | Medium | Zone delineation |
| Random Forest | Supervised classification | Very High | Medium | High | Classification |

**Text Integration**:
- "Table 2 compares the major classification methods in terms of their accuracy, computational efficiency, and data requirements."
- "As presented in Table 2, deep learning methods achieve the highest accuracy but require substantial training data."

#### Table 3: Literature Summary Table

**Purpose**: Provide systematic overview of reviewed studies

**Data Collection Rules**:
- Include: Author/year, Study area, Data used, Method, Key finding
- Sort by publication year or thematic area
- Limit to most representative studies (30-50)

**Column Design**:
| Study | Year | Study Area | Data Source | Method | Key Finding |
|-------|------|------------|-------------|--------|-------------|
| Zhang et al. | 2018 | Beijing | VHR + POI | CNN | 89% accuracy |
| Li et al. | 2020 | Shanghai | Landsat + Taxi GPS | LDA | Effective for commercial zones |

**Text Integration**:
- "Table 3 summarizes the representative studies on UFZ mapping published between 2015 and 2024."

---

### 6.3 Text-Figure Integration Guidelines

#### Citation Patterns

**Before Figure** (Introduction):
- "Figure 1 presents the conceptual framework of this review."
- "To address these challenges, we propose a framework as illustrated in Figure 1."

**During Figure Discussion**:
- "As shown in Figure 2, the methods can be categorized into three groups."
- "Figure 3 demonstrates the processing pipeline, which consists of four stages."

**After Figure** (Key Takeaway):
- "This framework (Figure 1) integrates three key components:..."
- "The comparison in Figure 5 reveals that Method A outperforms..."

#### Figure Placement Rules

1. **First mention** should be within the same paragraph or one paragraph before
2. **Related figures** should not be separated by more than one section
3. **Large figures** (full page) should appear in appendix or at section end
4. **Figures requiring comparison** should be placed on same or facing pages

---


