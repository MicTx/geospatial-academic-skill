---
name: causal-inference
description: Establish and demonstrate causal relationships from observational data. Covers quasi-experimental methods (DID, PSM, instrumental variables), mediation/moderation analysis, and endogeneity handling for TOP SCI studies.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Causal Inference

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill helps researchers establish and demonstrate causal relationships from observational data.

---

## Part 1: Causal Inference Framework

### 1.1 Causal Identification

```
Correlation ≠ Causation
Causation requires:
1. Temporal precedence (X before Y)
2. Association (X → Y)
3. No alternative explanation (control for confounders)
```

### 1.2 Causal Frameworks

| Framework | Description |
|-----------|-------------|
| Rubin Causal Model | Potential outcomes |
| DAG | Directed Acyclic Graphs |
| Counterfactual | What if X had not occurred |

---

## Part 2: Quasi-Experimental Methods

### 2.1 Difference-in-Differences (DID)

| Element | Description |
|---------|-------------|
| Treatment | Policy/intervention |
| Control | Comparison group |
| Pre-treatment | Before intervention |
| Post-treatment | After intervention |

**Formula:**
```
DID = (Y_treatment,post - Y_treatment,pre) - (Y_control,post - Y_control,pre)
```

**Assumptions:**
- Parallel trends
- No spillover
- No anticipation effects

### 2.2 Propensity Score Matching (PSM)

| Step | Description |
|------|-------------|
| Estimate PS | P(Treatment | X) |
| Match | Treatment to control with similar PS |
| Check balance | Covariates balanced |
| Estimate effect | Compare matched groups |

### 2.3 Instrumental Variables (IV)

| Element | Description |
|---------|-------------|
| Instrument (Z) | Affects X, not Y directly |
| Relevance | Correlated with X |
| Exogeneity | No confounders with Y |
| Exclusion | Affects Y only through X |

---

## Part 3: Mechanism Analysis

### 3.1 Mediation Analysis

```
X → M → Y
```

| Path | Effect |
|-------|--------|
| a | X → M |
| b | M → Y |
| c' | Direct effect (X → Y controlling for M) |
| ab | Indirect effect (through M) |
| c | Total effect |

**Methods:**
- Baron & Kenny
- Sobel test
- Bootstrap confidence intervals

### 3.2 Moderation Analysis

```
X × W → Y
```

| Element | Description |
|---------|-------------|
| Moderator (W) | Affects strength of X→Y |
| Interaction term | X × W |
| Simple slopes | Effect at different W levels |

---

## Part 4: Endogeneity Handling

### 4.1 Sources of Endogeneity

| Source | Description | Solution |
|--------|-------------|----------|
| Omitted variable | Missing confounders | IV, PSM |
| Measurement error | Imprecise X | IV |
| Simultaneity | X and Y jointly determined | IV |
| Selection bias | Non-random selection | Heckman, PSM |

### 4.2 Diagnostics

| Test | Purpose |
|------|---------|
| Hausman | OLS vs IV consistency |
| Sargan | Overidentification test |
| Weak instrument | IV relevance |
| Durbin-Wu-Hausman | Endogeneity test |

---

## Part 5: TOP SCI Standards

### 5.1 Method Justification

| Requirement | Explanation |
|-------------|-------------|
| Why causal | Justify causal claim |
| Why this method | Explain method choice |
| Assumptions | Test and report |
| Sensitivity | Robustness checks |

### 5.2 Reporting Standards

| Element | Required |
|---------|----------|
| Identification strategy | How causal identified |
| Assumptions | Tested and discussed |
| Sensitivity | Robustness to violations |
| Limitations | Threats to validity |

### 5.3 Common Issues

| Issue | Solution |
|-------|----------|
| No causal claim supported | Use causal language |
| Ignored endogeneity | Use IV, PSM, DID |
| Weak instruments | Report first-stage F |
| No sensitivity analysis | Conduct and report |

---

## Invocation Examples

This skill should be invoked when:
- "Establish causal relationship"
- "Causal inference from observational data"
- "Difference-in-differences analysis"
- "Propensity score matching"
- "Mediation analysis"
- "因果推断"
- "如何证明因果关系"
- "中介效应分析"
