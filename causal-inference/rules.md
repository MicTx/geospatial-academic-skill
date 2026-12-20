# Causal Inference Rules

## Method Selection Rules

### When to Use Each Method

| Situation | Method |
|-----------|--------|
| Policy evaluation, panel data | DID |
| No random assignment, have covariates | PSM |
| Endogenous X, have IV | IV |
| Seeking mechanism | Mediation |
| Effect varies by group | Moderation |

## Assumption Rules

### DID Assumptions

- [ ] Parallel trends (test and report)
- [ ] No spillover effects
- [ ] No anticipation effects
- [ ] Common support

### PSM Assumptions

- [ ] Overlap (common support)
- [ ] Balance on covariates
- [ ] No unmeasured confounders

### IV Assumptions

- [ ] Relevance (first-stage F > 10)
- [ ] Exogeneity (Sargan test)
- [ ] Exclusion restriction

## Reporting Rules

### Required Elements

| Element | Content |
|---------|----------|
| Identification strategy | How causal identified |
| Assumptions | Tested and discussed |
| Diagnostics | Tests and results |
| Sensitivity | Robustness checks |
| Limitations | Threats acknowledged |

## Quality Checks

### Methodological

- [ ] Clear causal claim
- [ ] Appropriate method
- [ ] Assumptions tested
- [ ] Sensitivity analyzed
- [ ] Limitations discussed

## TOP SCI Requirements

### Rigor

- Strong identification strategy
- Thorough assumption testing
- Comprehensive sensitivity analysis
- Honest limitations discussion
