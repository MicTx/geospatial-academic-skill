# AGENTS.md — Geo-Academy

> Cross-platform agent instruction file (AAIF format). This file makes the skill
> discoverable by tools that read AGENTS.md (Codex CLI, Cursor, Roo Code, Kilo
> Code, Kiro, Goose, and 10+ others). For the full dispatch logic, see
> [AGENT.md](./AGENT.md); for the entry point, see [SKILL.md](./SKILL.md).

## Routing and loop

For new multi-stage papers and revisions, read [the supervisor protocol](./SUPERVISOR.md)
and prefix the normalized goal with `导师`. Preserve narrow scope and existing run files.

For a manuscript, revision or resumed run, follow [the paper loop](./AGENT.md#paper-loop)
before keyword dispatch. Inspect materials, run the current skill and its rules,
and record evidence before advancing. Respect a narrow task request.
The installer excludes `docs/`. Keep runtime routing rules in `AGENT.md` and
verify installed behavior with `python3 -B scripts/test_paper_loop.py`.
For an isolated Codex installation test, run `sh install.sh --platform codex --path <temp-dir>`.
With auto-detection or a different platform, even `--path` can recreate
`~/.agents/skills/geo-academy` as a secondary install. Apply targeted updates to a
customized installation, since the installer recreates its target directory.

## What This Skill Does

Geo-Academy is an academic paper writing assistance system for the geospatial
domain (GIS, remote sensing, spatial analysis, urban planning). It targets
publication in TOP SCI journals and top Chinese core journals. The system
integrates 34 component skills covering literature research, paper writing,
reviewer response, and empirical research methodology.

## Activation

Invoke with `/geo-academy` or by using any of the trigger phrases below — the
dispatcher matches the input and routes to the appropriate component skill.

### Trigger Phrases

| Category | Triggers |
|----------|----------|
| Paper writing | 写论文, 15 步写作法, 论文提纲, 论文逻辑检查, 写综述, 写方法, 短通讯, 跨学科 |
| Review & submission | 帮我看看, 回复审稿, 拒稿, 期刊模板, 调整格式 |
| Literature workflow | 找文献, 筛选文献, 文献去重 |
| Empirical research | 找科学问题, 实验设计, 合成真值, 获取数据, 定量分析, 因果推断, 分析结果, 结果验收, 提炼结论, 哲学思辨, 创新点 |
| Tools & analysis | 空间分析, 工具, 画图, 导出, 研究问题 |
| Domain consultation | 遥感, GIS, 城市规划, 空间分析写作 |

## Two Input Paths

- **Path A (topic-driven)** — Topic → Literature and design → Analysis and evidence checks → Outline → Draft and review → Formatting
- **Path B (material-driven)** — Inspect results, draft or reviews → Trace claims and gaps → Draft, diagnose or revise within scope

The [15-step workflow](./research-paper-writing/references/fifteen-steps.md)
runs inside `research-paper-writing`. Outline requests end at step 12. A
structure check returns evidence gaps and locations without rewriting the draft.

## Component Skills (34)

| Category | Skills |
|----------|--------|
| Literature | literature-search-loop, literature-screening, literature-pdf, literature-login, literature-deduplication, literature-workflow |
| Writing | research-paper-writing, review-paper-writing, methodology-paper, short-communication, interdisciplinary-writing |
| Review | revision-letter, rejection-strategy |
| Tools | research-question-design, journal-templates, top-journal-analysis, tools-integration, results-export |
| Domain | remote-sensing, gis-applications, spatial-analysis, urban-planning |
| Empirical research | scientific-question-design, experimental-design, planted-truth, data-acquisition, gis-spatial-analysis, quantitative-methods, causal-inference, results-analysis, acceptance-gate, conclusion-abstraction, philosophical-analysis, innovation-refinement |

## Journal Mode Detection

The dispatcher first detects the target journal mode, which shapes all
downstream output:

| Mode | Trigger keywords | Output style |
|------|-----------------|--------------|
| TOP SCI (English) | SCI, top journal, ISPRS, RSE, IEEE TGARS, Nature, Science | English, novelty + methodological rigor |
| Top Chinese core | 中文核心, EI, 遥感学报, 测绘学报, 武汉大学学报 | Chinese, application value + practice |

## Usage

```
# Write a paper
"写一篇关于城市热岛效应的遥感SCI论文"

# Reviewer response
"回复审稿意见：审稿人认为方法部分不够详细"

# Empirical research
"帮我设计一个关于城市绿地的实验"

# Literature research
"找一些关于土地利用变化的文献"
```

## Details

- **Dispatch center:** [AGENT.md](./AGENT.md) — full routing table, dependency
  chains, MCP tool mapping, quality gates, and the Agent capability model.
- **Entry point:** [SKILL.md](./SKILL.md) — trigger word tables, skill
  classification, and output formats.
- **Each component skill** lives in its own directory with a `SKILL.md`
  (workflow) and `rules.md` (quality checks).

## Installation

```bash
git clone https://github.com/MicTx/geospatial-academic-skill.git ~/.claude/skills/geo-academy
```

For other platforms (Copilot, Cursor, Codex CLI, etc.), run `./install.sh` or
see [README.md](./README.md).
