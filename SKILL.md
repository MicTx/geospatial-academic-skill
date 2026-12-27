---
name: geo-academy
description: Geospatial academic paper writing assistant for GIS, remote sensing, spatial analysis, and urban planning. Covers literature research, paper writing, reviewer response, and empirical research methodology. Targets TOP SCI and top Chinese core journals. Triggers include 写论文, 15步写作法, 论文提纲, 论文逻辑检查, 写综述, 找文献, 回复审稿, 因果推断, 空间分析, 创新点, 遥感, GIS, 论文全流程, 论文返修, paper loop, 论文导师, research supervisor, 合成真值, 结果验收.
activation: /geo-academy
license: CC BY-NC-SA 4.0
metadata:
  author: Geospatial Academic Writing Team
  version: 3.5.0
  created: 2026-03-05
  last_reviewed: 2026-12-27
  review_interval_days: 90
provenance:
  maintainer: Geospatial Academic Writing Team
  version: 3.5.0
  created: 2026-03-05
  source_references:
    - https://github.com/MicTx/geospatial-academic-skill
---

# Geo-Academy 地理空间学术写作

> 专注地理空间领域（GIS、遥感、空间分析、城市规划）的学术论文写作辅助系统

---

## 论文全流程与 Loop

新建多阶段论文、返修或明确要求导师指导时，先读[导师协作协议](./SUPERVISOR.md)，给脚本目标加前缀「导师」，保留作者限制。新建跟踪任务用 `--strict`，续做沿用原状态。单项任务用 `--only` 限定技能。

试用「/geo-academy 导师，已有城市热岛结果，带我写 SCI 论文」或「/geo-academy 导师，中文核心，城市绿地系统综述全流程」。

输入「/geo-academy 遥感城市热岛系统综述，中文核心，全流程 loop」或「已有审稿意见，逐条返修并复核」。
按[论文路由与验收](./AGENT.md#paper-loop)先识别交付物和已有材料，再调用 [paper_loop.py](./scripts/paper_loop.py)。
多步任务、返工和续做优先遵循该协议，触发词只辅助识别。单项请求只做指定工作。

## 核心特色

| 特色 | 说明 |
|------|------|
| 34 Skills | 覆盖论文写作全流程 |
| TOP SCI 标准 | 符合国际顶级期刊要求 |
| 实证研究 | 科学问题到创新点完整方法论 |
| 智能调度 | Agent 自动选择合适的 Skill |

---

## 选择任务

使用[统一触发词表](./AGENT.md#route-catalog)。先核对已有材料、交付物与禁止动作。实证论文按[15 步写作法](./research-paper-writing/references/fifteen-steps.md)执行，提纲止于第 12 步。只查逻辑时定位缺口。直接调用子技能也要读本项规则并检查证据。

## 两条输入路径

### Path A：主题驱动

```
输入主题 → 文献调研与设计 → 分析及结果核验 → 论证与图表提纲 → 起草与复核 → 格式调整
```

### Path B：材料驱动

```
读取结果、草稿或审稿意见 → 定位证据与缺口 → 按指定范围起草、诊断或返修
```

---

## Skills 分类

| 类别 | Skills |
|------|--------|
| **文献类** | literature-search-loop, literature-screening, literature-pdf, literature-login, literature-deduplication, literature-workflow |
| **写作类** | research-paper-writing, review-paper-writing, methodology-paper, short-communication, interdisciplinary-writing |
| **审稿类** | revision-letter, rejection-strategy |
| **工具类** | research-question-design, journal-templates, top-journal-analysis, tools-integration, results-export |
| **领域类** | remote-sensing, gis-applications, spatial-analysis, urban-planning |
| **实证研究类** | scientific-question-design, experimental-design, planted-truth, data-acquisition, gis-spatial-analysis, quantitative-methods, causal-inference, results-analysis, acceptance-gate, conclusion-abstraction, philosophical-analysis, innovation-refinement |

---

## 输出

| 输出类型 | 格式 |
|----------|------|
| 论文草稿 | Markdown / LaTeX |
| 审稿回复 | 结构化回复信 |
| 投稿清单 | 格式检查报告 |
| 参考文献 | BibTeX |

---

## 项目结构

```
geospatial-academic-skill/
├── SKILL.md / AGENT.md / AGENTS.md   # 入口 + 调度 + AAIF
├── install.sh / scripts/ / evals/     # 安装 + eval
├── 文献类 (6)   literature-search-loop, literature-screening, literature-pdf,
│                literature-login, literature-deduplication, literature-workflow
├── 写作类 (5)   research-paper-writing, review-paper-writing, methodology-paper,
│                short-communication, interdisciplinary-writing
├── 审稿类 (2)   revision-letter, rejection-strategy
├── 工具类 (5)   research-question-design, journal-templates, top-journal-analysis,
│                tools-integration, results-export
├── 领域类 (4)   domain-skills/: remote-sensing, gis-applications, spatial-analysis, urban-planning
└── 实证研究类 (12) scientific-question-design, experimental-design, planted-truth, data-acquisition,
                  gis-spatial-analysis, quantitative-methods, causal-inference,
                  results-analysis, acceptance-gate, conclusion-abstraction, philosophical-analysis,
                  innovation-refinement
```

---

## 安装

在独立源码目录预览并安装。Codex 用户将下面的 `claude-code` 换成 `codex`。升级和恢复步骤见 [README](./README.md)。

```bash
git clone https://github.com/MicTx/geospatial-academic-skill.git
cd geospatial-academic-skill
sh install.sh --platform claude-code --dry-run
sh install.sh --platform claude-code
```

---

## 使用方式

直接在 Claude Code 中使用触发词即可自动调度合适的 Skill：

```bash
# 写论文
"写一篇关于城市热岛效应的遥感SCI论文"

# 审稿回复
"回复审稿意见：审稿人认为方法部分不够详细"

# 实证研究
"帮我设计一个关于城市绿地的实验"

# 文献调研
"找一些关于土地利用变化的文献"
```

---

## 版本

当前版本：3.5.0

| 版本 | 更新 |
|------|------|
| 1.0 | 基础 Skills |
| 2.0 | Agent 调度系统 |
| 3.0 | 实证研究方法论 + 触发词系统 |
| 3.1 | 材料感知路由、可恢复的证据复核循环与可选协作技能 |
| 3.2 | 导师协作、作者决策与过期证据复核 |
| 3.3 | 合成真值对照、时空留出与定量结果验收 |
| 3.4 | 实证论文 15 步写作法，支持单独列提纲、核查论证或修改指定章节 |
| 3.5 | 严格证据验收与旧任务复核、可重放的文献筛选、保留定制的增量升级 |
