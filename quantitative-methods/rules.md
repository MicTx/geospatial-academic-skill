# Quantitative Methods Rules

## Verification

- [ ] Check sampling units, assumptions, spatial and temporal dependence.
- [ ] Verify the model, baseline, diagnostics and holdout against reproducible inputs.
- [ ] Trace effect sizes, uncertainty and any corrections to actual output.
- [ ] Record limits on interpretation, including the supported scope of transfer.

## Test Selection Rules

### Must Check Before Analysis

| Check | Action |
|-------|--------|
| Data type | Continuous vs categorical |
| Distribution | Normal vs non-normal |
| Independence | Independent vs paired |
| Variance | Homogeneous vs heterogeneous |
| Sample size | Adequate for test |

## Reporting Rules

### Required Statistics

| Test | Must Report |
|------|-------------|
| t-test | t, df, p, d |
| ANOVA | F, df, p, η² |
| Regression | β, SE, p, R² |
| Chi-square | χ², df, p, φ/V |

### Effect Size

| Test | Effect Size |
|------|-------------|
| t-test | Cohen's d |
| ANOVA | η², ω² |
| Correlation | r |
| Regression | R², f² |
| Chi-square | Cramér's V |

## Common Errors

### Prohibited

- Reporting p without effect size
- Ignoring assumptions
- Multiple comparisons without correction
- Post-hoc power analysis

### Required Corrections

| Error | Fix |
|-------|-----|
| Non-normal data | Non-parametric test |
| Unequal variances | Welch's t-test |
| Multiple comparisons | Bonferroni, FDR |
| Outliers | Robust methods |

## TOP SCI Requirements

### Comprehensive Reporting

- Exact p-values (p = 0.032)
- Effect sizes with CIs
- Assumption checks
- Sensitivity analyses
- Effect size interpretation

### Methodological Transparency

- Why this method
- How parameters chosen
- How validated
- Limitations acknowledged
