# Paragraph-Level Design Templates

## Part 4: Paragraph-Level Design

Use these examples with the [15-step workflow](fifteen-steps.md). They draw on
the synthetic [two-city exercise](../../SUPERVISOR-CASES.md). Keep planning
notes outside the manuscript. Replace bracketed fields with verified evidence
or flag the missing material. Never reuse these examples as study results.

Before drafting, write one line per paragraph with its purpose, source and
figure or table. Then read the openings in order, pair each with its closing
sentence, and finally insert the supporting material between the two.

### 4.1 Introduction (CARS)

| Paragraph purpose | Opening | Closing | Support to insert |
|---|---|---|---|
| Establish the territory | Predicting [variable] in [setting] requires an estimate of performance at the intended deployment scale. | The available evaluations cover [verified sampling units]. | Closest studies, with their targets, dates and validation designs |
| Identify the niche | Sampling new locations within a city leaves a question about transfer to cities absent from training. | This distinction matters when [specific deployment constraint]. | Where the cited evidence ends and why the difference affects the decision |
| Occupy the niche | We asked whether the two models ranked differently when we held out entire cities. | We compared their errors under both validation designs. | Objectives and comparisons linked to the actual analyses |

### 4.2 Methods

- **Purpose** — Make the comparison reproducible, including the unit of replication.
- **Opening** — We evaluated predictions under two sampling designs.
- **Closing** — We gave each test city equal weight when averaging city-level mean absolute error (MAE).
- **Support** — Describe the city boundaries, period, data versions, training and test assignments, and which observations informed preprocessing and tuning. Flag missing logs. Link to an actual split table or script.

### 4.3 Results

- **Purpose** — Show how the ranking depends on the holdout unit.
- **Opening** — The models ranked differently under the two sampling designs.
- **Closing** — In the held-out-city comparison, the proposed model's mean error exceeded the baseline by 0.1 °C.
- **Support** — With random holdouts within cities, mean MAE was 1.4 °C for the proposed model and 1.9 °C for the baseline. With entire cities held out, the corresponding values were 2.3 °C and 2.2 °C. Report the two city-specific contrasts alongside the means.

### 4.4 Discussion

- **Purpose** — Explain what the reversal implies for choosing a validation design.
- **Opening** — Within-city performance alone gave a misleading indication of the average ranking on these two new cities.
- **Closing** — For deployment in a city without training labels, the held-out-city comparison addresses the intended use more directly.
- **Support** — Compare the opposite city-specific effects. Discuss plausible explanations such as spatial dependence or differences in the training distributions. Identify which checks could distinguish them and what is still unknown. Compare against studies using matching validation units and outcomes. Two cities cannot establish the frequency of improvement elsewhere.
