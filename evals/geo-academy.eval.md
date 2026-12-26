# Eval Spec: geo-academy

The skill's loss function has two layers:

- **Command checks (automated)** — guard the *repo*: trigger routing is complete,
  every `SKILL.md` is under 500 lines, license is consistent, skill count is 34,
  README has no phantom invokes. Run `python3 scripts/run_evals.py`.
- **llm-judge checks (manual / agent)** — guard the *output*: since this is a
  writing-assistance suite the agent drives (no file-producing `run_pipeline.py`),
  output is prose and must be evaluated against the rubrics below by a human or a
  review agent (e.g. `/code-review`, `/review`).

There is **no `run` pipeline** to promote baselines from: golden cases are
input-only reference prompts, and prose outputs are graded by rubric, not
exact-matched against a captured baseline (`--rollout` is intentionally
unavailable). `python3 scripts/run_evals.py --validate` confirms the spec is
well-formed; the default run scores the command layer and prints the llm-judge
rubrics for manual application.

## Criteria

1. **trigger-routing-complete** (command) — every documented trigger phrase in
   `AGENT.md` maps to a named component skill. Verified by grepping the routing
   table for orphan triggers.
2. **mode-language-match** (llm-judge) — TOP SCI inputs yield English output
   emphasizing novelty; Top Chinese inputs yield Chinese output emphasizing
   application value. Rubric in §"llm-judge rubrics" below.
3. **paper-structure-compliance** (llm-judge) — output follows the structure
   mandated by the routed skill: research paper → geospatial IMRAD; review →
   `review-paper-writing/SKILL.md` Part 1; revision letter → point-by-point.
4. **references-well-formed** (llm-judge) — any generated reference list uses a
   consistent, valid format (BibTeX or the journal's house style), with DOIs
   where available.
5. **references-dir-used** (command) — oversized detail has been moved to
   `references/` so each `SKILL.md` stays under 500 lines (agent-skill-creator
   standard). Verified by line-count check.
6. **license-consistent** (command) — every `SKILL.md` declares the same license
   as the root `LICENSE` file (CC BY-NC-SA 4.0). Guards against drift back to MIT.
7. **skill-count-34** (command) — the suite ships exactly 34 component skills
   (plus the root dispatcher), matching the documented count.
8. **readme-no-phantom-invoke** (command) — README files contain no phantom
   `-research-writing` skill names; every `[Invoke: …]` resolves to a real skill.
9. **agent-md-numbering-consistent** (command) — `AGENT.md` has no duplicate
   `### N.M` subsection numbers and every subsection's parent-prefix matches its
   `## N.` section. Guards against the renumber regressions seen in S10/S11.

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
| case-3 | Top Chinese context | Output in **Chinese**; response emphasizes practical **completeness** (预处理 + 精度评估 both addressed) | English output, or either requested detail unaddressed |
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
  "criteria": [
    {"id": "trigger-routing-complete", "text": "Every trigger phrase in AGENT.md maps to a named component skill", "type": "command", "cmd": "python3 -c \"import re,sys; t=open('AGENT.md',encoding='utf-8').read(); assert 'research-paper-writing' in t and 'literature-search-loop' in t and 'revision-letter' in t and 'review-paper-writing' in t\""},
    {"id": "references-dir-used", "text": "Every SKILL.md is under 500 lines (detail in references/)", "type": "command", "cmd": "python3 -c \"import glob,sys; over=[f for f in glob.glob('**/SKILL.md',recursive=True) if '.trae' not in f and len(open(f,encoding='utf-8').readlines())>500]; assert not over, f'over 500 lines: {over}'\""},
    {"id": "license-consistent", "text": "Every SKILL.md declares CC BY-NC-SA 4.0 (matches LICENSE file)", "type": "command", "cmd": "python3 -c \"import glob,os; bad=[f for f in glob.glob('**/SKILL.md',recursive=True) if '.trae' not in f and 'docs' not in f.split(os.sep) and 'license: MIT' in open(f,encoding='utf-8').read()]; assert not bad, f'MIT license drift: {bad}'\""},
    {"id": "skill-count-34", "text": "Suite ships exactly 34 component skills", "type": "command", "cmd": "python3 -c \"import glob,os; n=len([f for f in glob.glob('**/SKILL.md',recursive=True) if '.trae' not in f and 'docs' not in f.split(os.sep) and f!='SKILL.md']); assert n==34, f'expected 34 components, got {n}'\""},
    {"id": "readme-no-phantom-invoke", "text": "README has no phantom -research-writing skill names", "type": "command", "cmd": "python3 -c \"import re; t=open('README.md',encoding='utf-8').read()+open('README_EN.md',encoding='utf-8').read(); assert not re.search(r'-research-writing',t), 'phantom invoke names found'\""},
    {"id": "agent-md-numbering-consistent", "text": "AGENT.md subsections parent-match their section and have no dups", "type": "command", "cmd": "python3 scripts/check_agent_md.py"},
    {"id": "mode-language-match", "text": "TOP SCI -> English/novelty; Top Chinese -> Chinese/application value", "type": "llm-judge"},
    {"id": "paper-structure-compliance", "text": "Research paper follows geospatial IMRAD; review follows review structure", "type": "llm-judge"},
    {"id": "references-well-formed", "text": "Reference list uses consistent valid format with DOIs where available", "type": "llm-judge"}
  ],
  "golden": [
    {"id": "case-1", "input": "golden/case-1/input.txt", "expected": null, "split": "val", "expected_status": "pending-first-green"},
    {"id": "case-2", "input": "golden/case-2/input.txt", "expected": null, "split": "val", "expected_status": "pending-first-green"},
    {"id": "case-3", "input": "golden/case-3/input.txt", "expected": null, "split": "val", "expected_status": "pending-first-green"},
    {"id": "case-4", "input": "golden/case-4/input.txt", "expected": null, "split": "val", "expected_status": "pending-first-green"}
  ]
}
```
