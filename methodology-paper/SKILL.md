---
name: methodology-paper
description: Specialized skill for writing methodology papers in the geospatial domain. Invoke when user needs to describe new methods, algorithms, or technical approaches in GIS, remote sensing, or spatial analysis fields.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Geospatial Methodology Paper Writing Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides comprehensive guidance for writing methodology papers that describe new methods, algorithms, or technical approaches in geospatial science.

---

## Part 1: Methodology Paper Structure

### 1.1 Standard Structure

```
1. Title
   - Method name + Application domain + "A new approach/method/framework"
   - Example: "A novel spatiotemporal fusion method for generating high-resolution land surface temperature images"

2. Abstract (250-350 words)
   - Background: Problem context
   - Methods: Proposed method overview (key innovations)
   - Results: Comparative performance
   - Conclusions: Main contributions

3. Keywords (5-7)
   - Method/Algorithm name
   - Application domain
   - Key technical terms

4. Introduction
   - Section 1.1: Problem Background
   - Section 1.2: Existing Methods and Limitations
   - Section 1.3: Proposed Method Overview
   - Section 1.4: Contributions Statement

5. Related Work / Literature Review
   - Section 2.1: Category A
   - Section 2.2: Category B
   - Section 2.3: Summary and Gap

6. Methodology (CORE)
   - Section 3.1: Theoretical Framework
   - Section 3.2: Algorithm Description
   - Section 3.3: Implementation Details
   - Section 3.4: Complexity Analysis

7. Experiments
   - Section 4.1: Study Areas and Data
   - Section 4.2: Experimental Design
   - Section 4.3: Comparison Methods
   - Section 4.4: Evaluation Metrics

8. Results and Discussion
   - Section 5.1: Performance Comparison
   - Section 5.2: Parameter Sensitivity
   - Section 5.3: Ablation Study
   - Section 5.4: Limitations

9. Conclusion
   - Summary of contributions
   - Future work

10. Supplementary Materials
```

### 1.2 Key Characteristics

| Aspect | Description |
|--------|-------------|
| Focus | Novel method/algorithm/framework |
| Contribution | Technical innovation |
| Validation | Comprehensive experiments |
| Comparison | Against state-of-the-art |
| Reproducibility | Detailed implementation |

---

## Part 2: Introduction Writing

### 2.1 Problem Background

**Template:**
```
The accurate retrieval of [parameter] is crucial for [application].
However, it remains challenging due to [factor 1], [factor 2], and [factor 3].

For example, in the context of [specific application],
[quantitative statement of the problem].
```

### 2.2 Literature Review

**Organization by Category:**
```
**Category 1: Traditional Methods**
- Method A (Author, Year): Advantage + Limitation
- Method B (Author, Year): Advantage + Limitation

**Category 2: Advanced Methods**
- Method C (Author, Year): Advantage + Limitation
- Method D (Author, Year): Advantage + Limitation
```

### 2.3 Gap Identification

**Template:**
```
Despite significant progress, several challenges remain:
1. [Gap 1]: Existing methods fail to address [issue]
2. [Gap 2]: [Another limitation]
3. [Gap 3]: [Performance/accuracy issue]
```

### 2.4 Contribution Statement

**Template:**
```
The main contributions of this study are threefold:

1. We propose a novel [method name] for [task],
   which addresses the issue of [specific problem] through [innovation].

2. We develop a [technical contribution], enabling [capability]
   that was not possible with existing approaches.

3. We conduct comprehensive experiments on [datasets],
   demonstrating that the proposed method outperforms
   state-of-the-art methods by [quantitative improvement].

The proposed method represents a significant advancement in [field].
```

---

## Part 3: Methodology Writing

### 3.1 Theoretical Framework

**Template:**
```
The proposed method is grounded in [theory/principle].
Given [input], our method aims to [objective].

The overall framework consists of [X] components:
1) [Component 1]: [Purpose]
2) [Component 2]: [Purpose]
3) [Component 3]: [Purpose]

Figure 1 illustrates the framework.
```

### 3.2 Algorithm Description

**Step-by-Step Template:**
```
**Step 1: [Step Name]**

Input: [Description]
Output: [Description]

[Detailed description of the process]

Mathematically:
[Equation 1]

where [variable] represents [meaning],
[parameter] is set to [value] based on [reason].
```

**Pseudo-code Template:**
```
Algorithm 1: Proposed Method

Input: [Input description]
Output: [Output description]

1: Initialize [parameters]
2: for each [iteration/element] do
3:    [Process 1]
4:    [Process 2]
5:    if [condition] then
6:        [Action]
7:    end if
8: end for
9: Return [result]
```

### 3.3 Implementation Details

**Must Include:**
- Software environment (language, version)
- Key libraries/frameworks
- Computational requirements
- Parameter settings with justification

**Template:**
```
The proposed method was implemented in Python 3.9 using [library].
Key parameters and their values are summarized in Table 1.

The computational complexity is O([complexity]),
with memory requirement of approximately [memory].
All experiments were conducted on a workstation with [specifications].
```

### 3.4 Complexity Analysis

**Template:**
```
**Time Complexity:**
The proposed method has a time complexity of O([n^2/n^3/etc.]),
compared to O([baseline]) for method [X].

**Space Complexity:**
The space complexity is O([n]) for storing [data structures].

**Computational Cost:**
On average, processing one image of size [X×Y] takes approximately [time]
on [hardware], which is [faster/slower] than [baseline method].
```

---


> **Experiments Design** — see [`references/experiments-design.md`](references/experiments-design.md).

## Part 5: Results and Discussion

### 5.1 Performance Comparison

**Quantitative Comparison Template:**
```
Table X presents the quantitative comparison results.
The proposed method achieves the best performance on all metrics:

- RMSE: [Value], improved by [X%] over the second-best
- MAE: [Value], improved by [X%]
- R²: [Value], highest among all methods

Statistically, the improvement is significant (p < 0.05)
according to the paired t-test.
```

**Visual Comparison Template:**
```
Figure X shows the visual comparison of [task].
Compared to [Method A], the proposed method produces
[more accurate/smoother/more detailed] results in [region].

Specifically, [specific observation].
```

### 5.2 Parameter Sensitivity

**Template:**
```
We analyzed the sensitivity of the proposed method to key parameters.
Figure X shows the performance variation with [parameter] ranging from [A] to [B].

The results indicate that:
1. Performance is relatively stable when [parameter] > [threshold]
2. Below this threshold, accuracy decreases significantly
3. The optimal value is [X], which is used in all subsequent experiments

This behavior can be explained by [reason].
```

### 5.3 Ablation Study

**Template:**
```
To understand the contribution of each component,
we conducted ablation experiments (Table X).

**Baseline (full method without modifications):**
RMSE = [X], MAE = [Y]

**w/o Component A:**
RMSE = [X+Δ], [increase/decrease] of [X]%
[Explanation of Component A's role]

**w/o Component B:**
RMSE = [X+Δ], [increase/decrease] of [X]%
[Explanation of Component B's role]

**Full method:**
RMSE = [X], MAE = [Y]

The ablation results confirm that all components contribute positively,
with Component B having the largest impact.
```

### 5.4 Limitations

**Template:**
```
Despite the promising results, the proposed method has several limitations:

1. **Computational complexity**: The method requires [high computation],
   which may limit its application to [scenario].

2. **Parameter sensitivity**: Performance depends on [parameter],
   which needs careful tuning for different datasets.

3. **Assumption constraints**: The method assumes [assumption],
   which may not hold in [special cases].

4. **Generalization**: Experiments were conducted on [X] datasets;
   more validation is needed for [other conditions].
```

---

## Part 6: Quality Checklist

### 6.1 Methodological Rigor

- [ ] Clear problem definition
- [ ] Sound theoretical basis
- [ ] Novel technical contribution
- [ ] Comprehensive literature review
- [ ] Rigorous experimental design

### 6.2 Reproducibility

- [ ] Detailed algorithm description
- [ ] Parameter values specified
- [ ] Data sources documented
- [ ] Code availability (if applicable)
- [ ] Computational requirements stated

### 6.3 Validation

- [ ] Multiple datasets
- [ ] State-of-the-art comparisons
- [ ] Statistical significance tests
- [ ] Ablation study
- [ ] Sensitivity analysis

### 6.4 Presentation

- [ ] Clear framework diagram
- [ ] Algorithm pseudo-code
- [ ] Quantitative results in tables
- [ ] Visual comparisons
- [ ] Limitations acknowledged

---

## Part 7: Common Issues and Solutions

### 7.1 Method Justification Issues

| Problem | Solution |
|---------|----------|
| Novelty unclear | Emphasize differences from existing methods |
| No theoretical basis | Connect to established principles |
| Limited scope | Define clear applicability domain |

### 7.2 Validation Issues

| Problem | Solution |
|---------|----------|
| Few comparison methods | Include more baselines |
| No statistical tests | Add significance tests |
| Limited datasets | Use more diverse data |
| No ablation | Analyze component contributions |

### 7.3 Reproducibility Issues

| Problem | Solution |
|---------|----------|
| Vague description | Provide step-by-step algorithm |
| Missing parameters | Specify all key parameters |
| No code | Describe implementation details |

---


> **Journal Guidelines, Common Issues & Mode-Specific Writing** — see [`references/mode-specific-and-issues.md`](references/mode-specific-and-issues.md).


*Detailed implementations, examples, and journal specs live in `references/`.*
