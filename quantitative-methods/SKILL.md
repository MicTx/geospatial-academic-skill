---
name: quantitative-methods
description: Comprehensive library of quantitative analysis methods for empirical research. Covers descriptive and inferential statistics, regression, and machine learning.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Quantitative Methods

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides a comprehensive library of quantitative analysis methods for empirical research.

---

## Part 1: Descriptive Statistics

### 1.1 Measures

| Measure | Formula | Application |
|---------|---------|-------------|
| Mean | Σx/n | Central tendency |
| Median | Middle value | Skewed data |
| Mode | Most frequent | Categorical |
| Std Dev | √(Σ(x-x̄)²/n) | Dispersion |
| CV | SD/Mean × 100 | Relative variability |

### 1.2 Data Distribution

| Test | Purpose |
|------|---------|
| Shapiro-Wilk | Normality test |
| Kolmogorov-Smirnov | Distribution comparison |
| Histogram | Visual inspection |
| Q-Q plot | Quantile comparison |

---

## Part 2: Inferential Statistics

### 2.1 Group Comparisons

| Situation | Test | Alternative |
|-----------|------|-------------|
| Two independent groups | Independent t-test | Mann-Whitney U |
| Two paired groups | Paired t-test | Wilcoxon |
| >2 independent groups | One-way ANOVA | Kruskal-Wallis |
| Repeated measures | Repeated ANOVA | Friedman |

### 2.2 Correlation

| Type | Application |
|------|-------------|
| Pearson | Linear, continuous |
| Spearman | Monotonic, ordinal |
| Kendall | Ordinal, small samples |
| Partial | Controlling for confounder |

### 2.3 Regression

| Type | Application |
|------|-------------|
| Linear | Continuous outcome |
| Logistic | Binary outcome |
| Poisson | Count data |
| Cox | Survival data |

---

## Part 3: Machine Learning Methods

### 3.1 Supervised Learning

| Method | Application | Strength |
|-------|-------------|----------|
| Random Forest | Classification/Regression | Robust to overfitting |
| XGBoost/LightGBM | Large-scale prediction | High accuracy |
| SVM | Complex boundaries | Good for high-dim |
| Neural Networks | Complex patterns | Flexible |
| CNN | Image analysis | Feature learning |
| LSTM | Time series | Temporal patterns |

### 3.2 Unsupervised Learning

| Method | Application |
|--------|-------------|
| K-means | Clustering |
| DBSCAN | Density clustering |
| PCA | Dimensionality reduction |
| t-SNE | Visualization |

### 3.3 Model Selection

| Criterion | Description |
|-----------|-------------|
| Training accuracy | Fit to training data |
| Validation accuracy | Generalization |
| Cross-validation | Robust estimation |
| AIC/BIC | Model complexity penalty |

---

## Part 4: Result Interpretation

### 4.1 Statistical Significance

| Concept | Standard |
|---------|----------|
| α (Type I error) | 0.05 |
| β (Type II error) | 0.20 |
| Power (1-β) | 0.80 |
| Bonferroni correction | α/k for k tests |

### 4.2 Effect Sizes

| Measure | Small | Medium | Large |
|---------|-------|--------|-------|
| Cohen's d | 0.2 | 0.5 | 0.8 |
| r | 0.1 | 0.3 | 0.5 |
| R² | 0.02 | 0.13 | 0.26 |

### 4.3 Confidence Intervals

- Report 95% CI
- Interpret practically
- Consider precision vs width

---

## Part 5: TOP SCI Standards

### 5.1 Reporting Checklist

| Element | Required |
|---------|----------|
| Exact p-values | Not just <0.05 |
| Effect sizes | With CIs |
| Assumptions | Tested and reported |
| Corrections | Multiple testing addressed |
| Software | Version noted |

### 5.2 Method Justification

| Requirement | Explanation |
|-------------|-------------|
| Test choice | Why this test |
| Parameters | How determined |
| Validation | How assessed |

---

## Invocation Examples

This skill should be invoked when:
- "Choose statistical method"
- "Help with data analysis"
- "Interpret regression results"
- "Machine learning for my data"
- "统计方法选择"
- "如何解读分析结果"
- "机器学习方法"
