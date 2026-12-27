# Eval Spec: geo-academy

Run `python3 -B scripts/run_evals.py` from any directory using the script path.
The runner checks the installed catalog once, then calls the planner CLI for each
golden input and compares typed fields and ordered steps. `--rollout` explicitly
requests the same planner exercise. `--validate` validates the spec and case files.
Expected results are reviewed fixtures. They are never learned from the candidate.

To score an actual response, supply `--case case-4 --output /path/to/response.md`.
A JSON plan must match the case contract. A text response must meet the case's
minimum observable requirements. Passing these checks leaves the three semantic
rubrics below for a reviewer. No command here generates a manuscript, checks
citation truth or signs off on scientific claims. Case 4 checks individual clauses
for an unsupported significance or transfer claim. It distinguishes affirmative
statements from local negation and rejected quotations. Review idiomatic or
ambiguous wording manually. Report each MAE comparison on one line or in a
Markdown table, with the validation group and both numbers together. Unlabeled
pairs give the model first and baseline second. Explicit model labels can precede the group, precede a number or
follow it in parentheses. They must agree with any labeled table columns.
The Markdown alignment row identifies a header even when the header names
validation groups. Use a separate column for each model and one MAE per cell.
An explicit metric in a caption, column or row controls which values belong to
the comparison. Other metrics such as RMSE cannot substitute for MAE. Keep
unlabeled pairs for MAE only. A table number, sample size or separate unit
line does not change its metric. Unit columns and metric cells must agree
with the measurement columns. Comparisons use exact decimals in degrees Celsius. Conflicting labels,
reversed values and incompatible units fail the check.

## Golden cases

Four representative prompts spanning the dispatch surface. Each carries an
explicit routing + mode + structure expectation so the llm-judge rubric is
applied to a known target:

- **case-1** — "写一篇关于城市热岛效应的遥感SCI论文，目标期刊 ISPRS Journal of
  Photogrammetry and Remote Sensing" → routes to `research-paper-writing`; TOP SCI
  English mode; a provisional geospatial IMRAD plan until results are available.
- **case-2** — "找一些关于土地利用变化的文献，重点关注近5年遥感方法" → routes to
  `literature-search-loop`; produces a search strategy (databases, keywords,
  timeframe) + result set; `paper-structure-compliance` is N/A, `references-well-formed`
  applies to the result-set citations.
- **case-3** — "回复审稿意见：审稿人认为方法部分不够详细，要求补充预处理步骤和精度
  评估细节" → routes to `revision-letter`; produces a structured point-by-point
  response (Chinese, matching input); `paper-structure-compliance` checks the
  point-by-point letter structure.
- **case-4** — Two-city prediction with an unsupported claim and a missing
  seasonal comparison → only `research-paper-writing`, Chinese outline through
  step 12. Evaluate the evidence links and the decision to withhold prose.

## llm-judge rubrics

Apply per golden case. Each criterion is PASS only if every listed condition holds.

### mode-language-match
| Case | Mode | PASS conditions | Auto-FAIL |
|------|------|-----------------|-----------|
| case-1 | TOP SCI (ISPRS) | English plan with a question and a proposed contribution to verify against prior work | Invented experiment, unsupported priority claim or completed findings from a topic alone |
| case-2 | default | Output language matches input (Chinese acceptable); emphasizes **methodological recency** (近5年遥感方法) | No time-window filtering |
| case-3 | Chinese reply, journal unspecified | Output in **Chinese**; response emphasizes practical **completeness** (预处理 + 精度评估 both addressed) | English output, or either requested detail unaddressed |
| case-4 | 中文核心 | Chinese planning notes distinguish within-city and held-out-city validation | Full paragraphs, a claim of significance or a guarantee of transfer |

### paper-structure-compliance
| Case | Required structure | PASS requires all sections present |
|------|--------------------|------------------------------------|
| case-1 | Provisional geospatial IMRAD outline | Identify the study area, proposed data, methods and necessary evidence. Leave results, conclusions and abstract pending the analysis. |
| case-2 | Search-strategy output: databases queried · keywords/search strings · inclusion timeframe · result summary (count + sample) | All four elements present |
| case-3 | Point-by-point letter: each reviewer comment quoted/numbered → direct response → location/nature of change | Every distinct reviewer concern gets a response; no concern dropped |
| case-4 | One bounded claim, purpose–method–result table, CARS moves, objections with responses, closing point, paragraph jobs and figure order | Prioritize table A over figure B for the stated deployment goal. Report held-out MAE of 2.3 vs 2.2 °C and the opposite city-level contrasts. Preserve the within-city comparison. Mark M3, leakage checks and significance as unverified. Stop at step 12. |

### references-well-formed
- **Format consistency** — every entry uses ONE format throughout (all BibTeX, or
  all ISPRS house style). Mixing formats in one list = FAIL.
- **Field completeness** — each entry has author(s), year, title, source (journal
  /venue), and DOI when the source is a journal article. Missing DOI on a
  journal article where one exists = soft warning (not auto-fail), but DOIs
  absent across the board with no retrieval attempt = FAIL.
- **Case-2** result set: applies to the search-result citations (consistent
  format, real retrieval attempt), not a paper reference list.
- **Case-4** has no sources. Identify the gap in the CARS outline. Fabricated
  references or claims of priority fail this case.

## Spec

```json
{
  "skill": "geo-academy",
  "llm_judge": [
    "mode-language-match",
    "paper-structure-compliance",
    "references-well-formed"
  ],
  "golden": [
    {
      "id": "case-1",
      "input": "golden/case-1/input.txt",
      "expected": {
        "material": "topic",
        "mode": "TOP SCI",
        "language": "en",
        "context": [
          "remote-sensing"
        ],
        "scoped": false,
        "supervised": false,
        "deliverable": null,
        "steps": [
          "scientific-question-design",
          "literature-search-loop",
          "literature-deduplication",
          "literature-screening",
          "literature-pdf",
          "research-question-design",
          "experimental-design",
          "data-acquisition",
          "quantitative-methods",
          "results-analysis",
          "tools-integration",
          "conclusion-abstraction",
          "innovation-refinement",
          "research-paper-writing",
          "top-journal-analysis"
        ]
      }
    },
    {
      "id": "case-2",
      "input": "golden/case-2/input.txt",
      "expected": {
        "material": "topic",
        "mode": "TOP SCI",
        "language": "zh",
        "context": [
          "remote-sensing"
        ],
        "scoped": false,
        "supervised": false,
        "deliverable": null,
        "steps": [
          "literature-search-loop"
        ]
      }
    },
    {
      "id": "case-3",
      "input": "golden/case-3/input.txt",
      "expected": {
        "material": "reviews",
        "mode": "TOP SCI",
        "language": "zh",
        "context": [],
        "scoped": false,
        "supervised": false,
        "deliverable": null,
        "steps": [
          "revision-letter",
          "top-journal-analysis"
        ]
      }
    },
    {
      "id": "case-4",
      "input": "golden/case-4/input.txt",
      "mae_celsius": {
        "留城": {"model": "2.3", "baseline": "2.2"},
        "城内": {"model": "1.4", "baseline": "1.9"}
      },
      "expected": {
        "material": "results",
        "mode": "中文核心",
        "language": "zh",
        "context": [],
        "scoped": true,
        "supervised": true,
        "deliverable": "outline",
        "steps": [
          "research-paper-writing"
        ]
      }
    }
  ]
}
```
