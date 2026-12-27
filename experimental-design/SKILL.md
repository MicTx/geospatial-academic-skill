---
name: experimental-design
description: Design rigorous experiments following TOP SCI standards. Covers design classification, sampling, randomization, controls, sample-size calculation, and statistical-test selection.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Experimental Design

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

设计新的定量分析管线时，按 [合成真值对照](../planted-truth/SKILL.md) 预设真值和故障用例。按 [定量结果验收](../acceptance-gate/SKILL.md) 在拟合前写明研究主张、留出方案、参照来源、指标和阈值。仅做设计时记录待执行的检查。

This skill helps researchers design rigorous experiments following TOP SCI standards.

---

## Part 1: Experimental Design Types

### 1.1 Design Classification

| Type | Description | Application |
|------|-------------|-------------|
| **Randomized Controlled Trial** | Random assignment to groups | Causal inference |
| **Quasi-experimental** | Non-random assignment | Natural experiments |
| **Observational** | No intervention | Correlational studies |
| **Factorial** | Multiple factors | Interaction effects |
| **Repeated Measures** | Same subjects over time | Within-subject changes |

### 1.2 Design Elements

```
Experimental Design =
  (Units) + (Treatments) + (Assignment) + (Measurement)
```

| Element | Definition |
|---------|------------|
| Units | Subjects/observations |
| Treatments | Conditions applied |
| Assignment | How groups formed |
| Measurement | Outcome variables |

---

## Part 2: Variable Control

### 2.1 Variable Types

| Type | Description | Example |
|------|-------------|---------|
| Independent | Treatment variable | Urban green space |
| Dependent | Outcome variable | Heat island intensity |
| Confounding | Must control | Temperature, humidity |
| Mediator | Mechanism | Vegetation coverage |
| Moderator | Effect modifier | Income level |

### 2.2 Control Strategies

| Strategy | Method |
|----------|--------|
| Randomization | Random assignment |
| Blocking | Group similar units |
| Matching | Pair similar units |
| Statistical control | Regression adjustment |
| Stratification | Separate analysis by groups |

### 2.3 Control Checklist

- [ ] All relevant confounders identified
- [ ] Control methods appropriate
- [ ] Control measured and reported
- [ ] Residual confounding acknowledged

---

## Part 3: Sample Size and Power

### 3.1 Sample Size Determination

```
n = (Z_α/2 + Z_β)² × σ² / δ²
```

| Parameter | Typical Values |
|-----------|----------------|
| α (Type I error) | 0.05 |
| β (Type II error) | 0.20 |
| Power (1-β) | 0.80 |
| Effect size | Small: 0.2, Medium: 0.5, Large: 0.8 |

### 3.2 Power Analysis

| Analysis Type | Minimum Requirements |
|---------------|-------------------|
| t-test | 30 per group |
| ANOVA | 20 per group |
| Regression | 10-20 per predictor |
| Spatial analysis | Depends on autocorrelation |

### 3.3 Sample Size Guidelines

| Study Type | Minimum Sample |
|------------|---------------|
| Survey | 100-200 |
| Experiment | 30 per condition |
| Spatial | 100+ points |
| Time series | 50+ time points |

---

## Part 4: Statistical Testing Selection

### 4.1 Test Selection Flowchart

```
Data Type → Distribution → Design → Test
```

| Data Type | Normal | Non-normal |
|-----------|--------|------------|
| Two groups | t-test | Mann-Whitney |
| >2 groups | ANOVA | Kruskal-Wallis |
| Paired | Paired t-test | Wilcoxon |
| Categorical | Chi-square | Fisher's exact |
| Correlated | Pearson | Spearman |

### 4.2 Advanced Methods

| Method | Application |
|--------|-------------|
| Mixed effects | Hierarchical data |
| ANCOVA | Control for covariates |
| MANOVA | Multiple outcomes |
| Survival analysis | Time-to-event |

### 4.3 Reporting Standards

- Report exact p-values (p = 0.032, not p < 0.05)
- Report effect sizes with confidence intervals
- Report statistical power
- Report assumption checks

---

## Part 5: TOP SCI Quality Standards

### 5.1 Design Quality Checklist

| Criterion | Requirement |
|-----------|-------------|
| Validity | Internal and external validity |
| Reliability | Consistent measurements |
| Replicability | Detailed methods reported |
| Ethics | IRB approval, consent |

### 5.2 Required Reporting

| Section | Content |
|---------|---------|
| Methods | Complete design description |
| Participants | Eligibility, recruitment |
| Variables | Operational definitions |
| Analysis | Statistical methods with justification |

### 5.3 Common Weaknesses

| Weakness | Solution |
|----------|----------|
| No control group | Add comparison or justify |
| Small sample | Power analysis, acknowledge |
| No randomization | Use matching or statistical control |
| Multiple comparisons | Adjust alpha (Bonferroni) |

---

## Part 6: TOP SCI vs Top Chinese Standards

### 6.1 TOP SCI Standards

- Rigorous experimental design
- Appropriate controls
- Adequate sample size with power analysis
- Comprehensive statistical methods

### 6.2 Top Chinese Standards

- Practical significance emphasized
- Innovation in method application
- Integration with national priorities

---

## Invocation Examples

This skill should be invoked when:
- "Design an experiment for my study"
- "Help design research methodology"
- "Calculate sample size for my study"
- "Choose appropriate statistical test"
- "Design a controlled experiment"
- "实验设计怎么写"
- "如何确定样本量"
- "统计方法怎么选择"
