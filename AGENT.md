# Geospatial Academic Writing Skills - AGENT.md

**核心导向：以 TOP SCI 和 Top 中文为核心驱动学术写作**

---

<a id="paper-loop"></a>

## 论文全流程与 Loop

新建多阶段论文、返修或明确要求导师指导时，先读[导师协作协议](./SUPERVISOR.md)，给脚本目标加前缀「导师」，保留作者限制。续做沿用原状态。单项任务不自动扩展。

试用「/geo-academy 导师，已有城市热岛结果，带我写 SCI 论文」或「/geo-academy 导师，中文核心，城市绿地系统综述全流程」。

输入「/geo-academy 遥感城市热岛系统综述，中文核心，全流程 loop」或「已有审稿意见，逐条返修并复核」。
先识别交付物和已有材料，再调用 [paper_loop.py](./scripts/paper_loop.py)。
多步任务、返工和续做优先遵循该协议，以下关键词表只辅助识别。单项请求只做指定工作。


每篇论文一个状态文件，放在作者的工作目录，保留原稿及每版产物。脚本只规划和记录。宿主 Agent 负责读材料、调用技能、执行分析和验收。未授权不得上传稿件、登录、投稿或代签声明。

### 如何调度

1. 先读实际材料，区分目标、引用的审稿原话和作者限制。续做先用原文件 `show`。新任务提取为简短明确的意图，保留“只做”“不要”等范围限制，去掉无关背景。单项用「只做文献去重」等明确表述。目标不明先问交付物。期刊或语言以作者明确要求为准，未指定按 TOP SCI 标准，不猜具体刊规。
2. 默认从请求推断材料。读过实际文件后，用 `--material` 显式指定，覆盖文字推断。材料优先级为审稿意见 `reviews`、现稿 `draft`、已完成分析 `results`、主题或原始数据 `topic`。拒稿先判断申诉或转投。已有结果先核验来源和方法，缺证时回退。纯综述走检索与综合，涉及荟萃分析再按需补定量方法。方法论文、短通讯、跨学科稿各用相应写作技能。投稿准备加「全流程」。单独请求预审只输出诊断。
3. 从技能根目录运行下例，状态路径换成实际绝对路径。每次读取 `current` 目录的 SKILL.md、rules.md 和相关 `context` 领域规则。只加载当前需要的内容。无 Python 时在会话中按相同步骤维护清单和记录，明确说明未落盘。

```bash
python3 scripts/paper_loop.py - plan '已有初稿，预审并润色，不要导出Word'
python3 scripts/paper_loop.py example-paper.json start '导师 遥感论文回复审稿 全流程' --material reviews --limit 3
python3 scripts/paper_loop.py example-paper.json fail 'R2 缺跨区验证' --to quantitative-methods
python3 scripts/paper_loop.py example-paper.json block '尚无留出区样本'
python3 scripts/paper_loop.py example-paper.json resume '收到样本清单 v2'
python3 scripts/paper_loop.py example-paper.json pass '留出区与训练区无重叠' --artifact '分析记录-v2.md#表3' --challenge '核对边界样本编号，排除重复观测'
python3 scripts/paper_loop.py example-paper.json show
```

第一行只预览，不写文件。先核对 `reason`（路由依据）、`steps`（执行顺序）、`excluded`（排除项）与真实材料是否一致。其余命令示例停在回复信复核。示例证据不得用于真实验收。单写者操作，同名文件不会重新初始化。

### 可选技能协作

每步检查 CLI 返回的 `companions`。宿主只读当前匹配的技能说明，按需执行相关子任务，将产物和证据交回 `current` 验收。优先使用宿主已注册的同名技能。脚本的 `installed` 仅检查 `$CODEX_HOME/skills`（默认 `~/.codex/skills`）下的 SKILL.md。宿主未注册时可读取受信任的本地说明。缺失则沿用内置技能，无法核验的产物标为阻塞。禁止递归调用总路由。

| 可选技能 | 调用时机与交付 |
|---|---|
| academic-research-suite | 选题、检索、筛选、预审时提供研究问题、筛选记录或引文核查表 |
| research-writing-skill | 章节、润色、返修时交付保留原意和证据定位的修订稿或逐条回复 |
| scientific-toolkit-skill | 定量、空间计算与制图时交付可复跑代码、参数、结果和图件 |
| office-academic-skill | 明确要求 Word、PPT、答辩或组会时生成可编辑文件，回读检查模板与图表 |
| codex-autoresearch | 仅在明确请求自主实验时列为候选。先定义目标指标、验证集、基线、停止条件和预算。需要独立干净实验仓库及用户对提交、回滚的明确授权。否则仅给实验设计，不启动控制脚本。保留失败试验，不以显著性为优化目标，不重复使用测试集调参 |

普通论文 loop 不启动 Git 实验。外部技能不得改写验收条件或自行重置预算。

### 每轮的退出条件

逐项检查下表和技能规则。记录产物位置、版本、核验依据和剩余问题。仅当证据可核验才用 `pass`，新导师 CLI 检查产物文件与版本，交付前用 show 查 supervisor.stale，按导师协议复核过期记录，真实性由宿主核验。可修复问题用 `fail` 写稳定的问题编号和缺口。脚本从缺口推断责任技能，如跨区验证回到定量分析、引用不符回到原文核对，未识别则重试当前步骤。显式 `--to` 优先。超出单项范围或命中排除项时暂停，不自动扩大任务。已走过的步骤从那里重跑，缺失步骤插入当前位置，随后重验原步骤。所有受影响的图表、摘要、结论和回复都要同步。没有新证据时用 `block`，列出最小缺失材料，收到后 `resume`。

| 阶段 | 通过所需证据 | 缺口回到 |
|---|---|---|
| 选题与贡献 | 对照最相近工作，列出问题、可证伪预测、时空范围与增量 | scientific-question-design 或 innovation-refinement |
| 文献 | 数据库、检索式、日期、去重与筛选数量、排除原因，逐条核对题录和原文位置。综述另查偏倚与反例 | literature-search-loop、literature-screening 或 literature-pdf |
| 设计与数据 | 数据许可、版本、坐标系、分辨率、采样单位、训练与验证隔离，基线和消融计划 | experimental-design 或 data-acquisition |
| 分析 | 可重跑脚本和参数、空间自相关与尺度敏感性、跨区或跨期验证、效应量与不确定性。因果措辞须有识别假设和稳健性依据 | gis-spatial-analysis、quantitative-methods 或 causal-inference |
| 写作与图表 | 为核心主张建立「句子 → 图表或原文 → 数据与代码」索引，核对单位、图例、样本量、数值、外推范围 | results-analysis、tools-integration 或对应写作技能 |
| 预审 | 用 top-journal-analysis 对标目标期刊，再独立列最强反驳，逐条核查贡献、方法、引用及可复现性，重大问题清零 | 按问题回到责任技能，措辞修饰不能代替补证 |
| 投稿准备 | 核对当期作者指南、匿名要求、字数、图件、数据代码声明、利益冲突和作者确认项 | journal-templates，缺作者确认则暂停 |
| 返修与拒稿 | 意见编号 → 回应 → 证据 → 修改页行，逐条核对修订稿，保留未采纳理由。转投重查匹配度和格式 | revision-letter 或 rejection-strategy |

新建或实质修改定量分析时，设计阶段按 [planted-truth](./planted-truth/SKILL.md) 和 [acceptance-gate](./acceptance-gate/SKILL.md) 预设对照、留出与判据。正式分析前运行适用的合成对照，核验定量结果时查最终留出、参照独立性与正负对照。将产物和反驳检查记入当前步骤的验收记录。仅做设计时交计划，接手已有结果时区分事前证据与事后复核。明确要求单独做「合成真值」或「结果验收」时调度对应模块，返工可用 `--to planted-truth` 或 `--to acceptance-gate`，沿用范围限制和返工预算。

仅对适用项验收，不适用须记理由。无法取得全文时标明证据等级，不编造 DOI、实验、结论或页行。只有主题时可先交框架与研究计划，禁止把预期写成结果。

明确要求 loop 或全流程时持续执行到停止条件。单步请求不自行扩展。每次 `fail` 消耗一次全局返工额度（默认 3，范围 1–10），子技能共享预算，不递归启动新循环。连续两次相同技能、目标与缺口停止为 `stalled`，额度用完后再次失败为 `limit`。两者均交付最近可用版本与待决问题。全部验收后 `done` 仅表示本次范围完成。交付时列出已验证产物、仍存风险和状态文件路径。

## 0. 快速使用指南

### 触发词

| 触发词 | 对应 Skill | 功能 |
|--------|------------|------|
| **"写论文"** | research-paper-writing | 根据主题生成论文框架和内容 |
| **"写综述"** | review-paper-writing | 生成综述论文 |
| **"写方法"** | methodology-paper | 生成方法论文 |
| **"短通讯"** | short-communication | 生成短通讯/Letter |
| **"帮我看看"** | top-journal-analysis | 分析论文/审稿意见 |
| **"回复审稿"** | revision-letter | 生成审稿回复信 |
| **"拒稿"** | rejection-strategy | 处理拒稿/申诉/转投 |
| **"找文献"** | literature-search-loop | 启动文献调研 |
| **"筛选文献"** | literature-screening | 筛选和管理文献 |
| **"文献去重"** | literature-deduplication | 文献去重 |
| **"研究问题"** | research-question-design | 设计研究问题 |
| **"期刊模板"** | journal-templates | 期刊格式模板 |
| **"调整格式"** | journal-templates | 按期刊格式排版 |
| **"工具"** | tools-integration | 代码/工具集成 |
| **"画图"** | tools-integration | 生成图表/可视化 |
| **"导出"** | results-export | 导出文献/BibTeX |
| **"跨学科"** | interdisciplinary-writing | 跨学科写作 |
| **"遥感"** | remote-sensing | 遥感领域咨询 |
| **"GIS"** | gis-applications | GIS应用领域咨询 |
| **"空间分析写作"** | spatial-analysis | 空间分析论文写作咨询 |
| **"城市规划"** | urban-planning | 城市规划咨询 |
| **"找科学问题"** | scientific-question-design | 科学问题设计 |
| **"实验设计"** | experimental-design | 实验设计与方法论 |
| **"合成真值"** | planted-truth | 恢复预设真值并验证故障检测 |
| **"获取数据"** | data-acquisition | 数据获取与处理 |
| **"空间分析"** | gis-spatial-analysis | GIS时空分析与建模 |
| **"定量分析"** | quantitative-methods | 定量分析方法选择 |
| **"因果推断"** | causal-inference | 因果关系探索 |
| **"分析结果"** | results-analysis | 结果分析范式 |
| **"结果验收"** | acceptance-gate | 核对留出样本、独立参照和通过判据 |
| **"提炼结论"** | conclusion-abstraction | 结论抽象与贡献 |
| **"哲学思辨"** | philosophical-analysis | 哲学思辨与外延 |
| **"创新点"** | innovation-refinement | 创新点凝练 |

### 两条输入路径

**Path A：主题驱动**
```
输入主题 → 文献调研 → 框架设计 → 内容撰写 → 格式调整
```

**Path B：材料驱动**
```
上传草稿/审稿意见 → 分析材料 → 改进建议 → 重新撰写
```

### 34 个 Skills 概览

| 类别 | Skills |
|------|--------|
| **文献类** | literature-search-loop, literature-screening, literature-pdf, literature-login, literature-deduplication, literature-workflow |
| **写作类** | research-paper-writing, review-paper-writing, methodology-paper, short-communication, interdisciplinary-writing |
| **审稿类** | revision-letter, rejection-strategy |
| **工具类** | research-question-design, journal-templates, top-journal-analysis, tools-integration, results-export |
| **领域类** | remote-sensing, gis-applications, spatial-analysis, urban-planning |
| **实证研究类** | scientific-question-design, experimental-design, planted-truth, data-acquisition, gis-spatial-analysis, quantitative-methods, causal-inference, results-analysis, acceptance-gate, conclusion-abstraction, philosophical-analysis, innovation-refinement |

### 输出

| 输出类型 | 格式 |
|----------|------|
| 论文草稿 | Markdown / LaTeX |
| 审稿回复 | 结构化回复信 |
| 投稿清单 | 格式检查报告 |
| 参考文献 | BibTeX |

---

## 1. 系统概述

本项目是专注于地理空间领域（GIS、遥感、空间分析、城市规划）的学术论文写作辅助系统。通过统一的调度机制，整合 Skills、Rules 和 MCP 工具，**以发表 TOP SCI 和 Top 中文核心期刊为核心目标**，为用户提供完整的学术写作支持。

---

## 2. 用户输入路由表

### 2.0 目标期刊模式识别（TOP SCI / Top 中文）

| 模式 | 触发关键词 | 识别优先级 | 输出调整 |
|------|------------|------------|----------|
| **TOP SCI 英文** | SCI、top journal、SCI论文、发表到 ISPRS、Remote Sensing、IEEE TGARS、Nature、Science | 高 | 英文输出，强调创新性、方法论严谨性 |
| **Top 中文核心** | 中文核心、EI、国内期刊、遥感学报、测绘学报、武汉大学学报、北大学报 | 高 | 中文输出，强调应用价值、实践意义 |
| **未指定** | 无明确目标期刊 | 低 | 默认 TOP SCI 级别输出 |

**模式识别流程：**
1. 首先识别目标期刊模式
2. 根据模式调整后续所有 Skill 输出
3. 加载对应期刊的模板和要求

---

### 2.1 论文类型 Skills

| Skill | 触发关键词 | 优先级 |
|-------|------------|--------|
| **review-paper-writing** | 综述、review、文献综述、系统评价、literature review、survey | 高 |
| **research-paper-writing** | 研究论文、研究文章、original research、实证研究、写论文 | 高 |
| **methodology-paper** | 方法论、算法、方法描述、methodology、framework | 高 |
| **short-communication** | 短通讯、short communication、letter、rapid communication | 中 |
| **revision-letter** | 返修、revision、审稿意见、response、rebuttal、回复审稿 | 高 |

### 2.2 领域专项 Skills

| Skill | 触发关键词 | 优先级 |
|-------|------------|--------|
| **remote-sensing** | 遥感、remote sensing、 Landsat、Sentinel、影像处理、RS | 高 |
| **gis-applications** | GIS、地理信息系统、地理空间、spatial、webgis、arcgis | 高 |
| **urban-planning** | 城市规划、urban planning、城市研究、城市扩张、交通 | 中 |
| **spatial-analysis** | 空间分析、spatial analysis、时空分析、spatial statistics、空间统计 | 高 |

### 2.3 高级模块 Skills

| Skill | 触发关键词 | 优先级 |
|-------|------------|--------|
| **research-question-design** | 研究问题、research question、 PICOT、FINER、研究设计 | 高 |
| **top-journal-analysis** | 顶刊分析、top journal、高引论文、发表趋势、journal analysis | 中 |
| **rejection-strategy** | 拒稿、rejection、申诉、appeal、转投、投稿策略 | 中 |
| **interdisciplinary-writing** | 跨学科、interdisciplinary、合作写作、多学科 | 中 |

### 2.4 工具与规范 Skills

| Skill | 触发关键词 | 优先级 |
|-------|------------|--------|
| **tools-integration** | 工具集成、Python、可视化、代码生成、tool integration | 中 |
| **journal-templates** | 期刊模板、journal template、投稿指南、author guidelines | 中 |

### 2.5 文献工作流 Skills

| Skill | 触发关键词 | 优先级 |
|-------|------------|--------|
| **literature-search-loop** | 文献搜索、搜索文献、database search、系统综述搜索 | 高 |
| **literature-screening** | 文献筛选、paper screening、筛选文献、PRISMA | 中 |
| **literature-deduplication** | 去重、deduplication、重复检测、删除重复 | 中 |
| **literature-pdf** | PDF解析、提取PDF、text extraction、metadata parsing | 中 |
| **literature-login** | 登录数据库、database login、认证、authentication | 低 |
| **literature-workflow** | 文献工作流、literature workflow、全流程、系统综述 | 中 |
| **results-export** | 导出结果、export results、BibTeX、JSON导出 | 中 |

---

## 3. Skills 依赖关系

### 3.1 文献工作流依赖链

```
literature-login (可选)
    ↓
literature-search-loop
    ↓
literature-deduplication
    ↓
literature-screening
    ↓
literature-pdf (可选，并行)
    ↓
results-export
```

### 3.2 论文写作依赖链

```
research-question-design (前置)
    ↓
research-paper-writing
    ├→ remote-sensing (如需遥感分析)
    ├→ gis-applications (如需GIS分析)
    ├→ spatial-analysis (如需空间统计)
    └→ urban-planning (如需城市规划)
    ↓
journal-templates
    ↓
工具链调用 (tools-integration)
```

### 3.3 综述论文依赖链

```
literature-search-loop
    ↓
literature-deduplication
    ↓
literature-screening
    ↓
literature-pdf
    ↓
review-paper-writing
    ↓
journal-templates
```

### 3.4 拒稿处理依赖链

```
rejection-strategy
    ├→ top-journal-analysis (如需分析目标期刊)
    ├→ revision-letter (如需回复)
    └→ research-question-design (如需重新设计研究)
```

### 3.5 并行执行 Skills

以下 Skills 可并行执行，不阻塞主流程：
- **literature-pdf**: 可与 literature-screening 并行
- **tools-integration**: 按需调用，不阻塞主流程

---

## 4. Rules 验证时机

### 4.1 Skill 执行前验证

**验证内容：**
- 输入参数是否符合 SKILL.md 规范
- 必填字段是否存在
- 输入格式是否正确

**执行策略：**
- 使用 SKILL.md 中的 Part 1: Overview 作为输入验证标准
- 检查用户输入是否包含必要的上下文信息

### 4.2 Skill 执行中检查点

**验证内容：**
- 按照 rules.md 的"必做检查"清单验证进度
- 阶段性输出是否符合质量标准

**检查清单来源：**
- 每个 rules.md 的"必做检查"章节
- 包含：处理前、处理中、处理后三个阶段

### 4.3 Skill 执行后验证

**验证内容：**
- 输出是否符合 rules.md 的"输出格式规范"
- JSON Schema 验证
- 质量指标是否达标

**验证失败处理：**
- 记录错误详情
- 提示用户进行人工审核
- 建议修改方向

---

## 5. MCP 工具集成

### 5.1 工具映射表

| Skill | 调用的 MCP 工具 | 用途 |
|-------|-----------------|------|
| **literature-search-loop** | web-search | 文献搜索 |
| **literature-pdf** | pdf | PDF解析与提取 |
| **top-journal-analysis** | web-search, web-reader | 期刊分析 |
| **tools-integration** | xlsx | 表格生成 |
| **tools-integration** | image-generation | 图表生成 |
| **research-paper-writing** | LLM | 写作辅助 |
| **review-paper-writing** | LLM | 写作辅助 |
| **revision-letter** | LLM | 审稿回复 |

### 5.2 工具调用规范

**web-search:**
- 关键词构建规则
- 搜索结果数量限制
- 结果去重策略

**pdf:**
- 支持的 PDF 格式
- 提取字段映射
- 批量处理限制

**xlsx:**
- 表格模板
- 数据格式规范
- 导出格式选项

**image-generation:**
- 图像尺寸规范
- 支持的格式
- 质量参数

**LLM:**
- 系统提示词配置
- 输出格式要求
- 上下文长度限制

---

## 6. 输出格式标准

### 6.1 成功输出 JSON Schema

```json
{
  "status": "success",
  "skill": "skill-name",
  "timestamp": "ISO-8601",
  "result": {
    "content": "输出内容",
    "format": "markdown|json|text",
    "metadata": {
      "word_count": 0,
      "processing_time_ms": 0
    }
  },
  "validation": {
    "passed": true,
    "rules_checked": ["check1", "check2"],
    "warnings": []
  },
  "next_actions": ["suggested_action1"]
}
```

### 6.2 错误输出 JSON Schema

```json
{
  "status": "error",
  "skill": "skill-name",
  "timestamp": "ISO-8601",
  "error": {
    "code": "ERROR_CODE",
    "message": "错误描述",
    "details": {}
  },
  "suggestions": ["修复建议1", "修复建议2"]
}
```

### 6.3 状态码规范

| 状态码 | 含义 | 说明 |
|--------|------|------|
| success | 成功 | 正常执行完成 |
| partial | 部分成功 | 有警告但完成 |
| error | 错误 | 执行失败 |
| pending | 待处理 | 需要用户输入 |
| skipped | 跳过 | 条件不满足 |

### 6.4 日志记录规范

```json
{
  "log_entry": {
    "level": "INFO|WARN|ERROR",
    "skill": "skill-name",
    "action": "action_description",
    "timestamp": "ISO-8601",
    "duration_ms": 0,
    "user_input_hash": "hash"
  }
}
```

---

## 7. 调度决策流程

### 7.1 模式识别优先（TOP SCI / Top 中文）

```
用户输入
    ↓
【第一步】目标期刊模式识别
    ├→ 识别 TOP SCI 关键词 → 激活 TOP SCI 模式
    ├→ 识别 Top 中文关键词 → 激活 Top 中文模式
    └→ 无识别 → 默认 TOP SCI 级别
    ↓
【第二步】关键词提取
    ↓
【第三步】Skill 匹配
    ↓
【第四步】模式适配输出
    - TOP SCI: 英文输出、强调创新性
    - Top 中文: 中文输出、强调应用价值
```

### 7.2 输入解析流程

```
用户输入
    ↓
关键词提取
    ↓
多 Skill 匹配检测
    ├→ 单匹配 → 直接调度
    ├→ 多匹配 → 优先级排序
    └→ 无匹配 → 意图推测
    ↓
加载 Skill 配置
    ↓
验证前置依赖
    ↓
执行 Skill
```

### 7.3 多 Skill 优先级排序

当用户输入匹配多个 Skills 时，按以下优先级排序：

1. **明确论文类型** > **工具类** > **领域类**
2. **高精度匹配** > **模糊匹配**
3. **直接需求** > **间接需求**

### 7.4 未知输入处理

当没有匹配到任何 Skill 时：
1. 进行意图推测
2. 提供最相关的 3 个 Skill 建议
3. 提示用户补充更多上下文

---

## 8. Skill 调用示例

### 示例 1: 写一篇遥感综述

```
用户输入: "帮我写一篇关于城市热岛效应的遥感综述"

调度过程:
1. 识别关键词: "综述", "遥感"
2. 匹配 Skill: review-paper-writing (高优先级), remote-sensing
3. 加载配置: review-paper-writing + remote-sensing
4. 检查依赖: literature-search-loop → literature-screening
5. 执行 Skill chain:
   - literature-search-loop (搜索城市热岛遥感)
   - literature-screening (筛选相关文献)
   - remote-sensing (遥感分析方法)
   - review-paper-writing (综述写作)
6. 调用 MCP: web-search, LLM
7. 输出结果
```

### 示例 2: 拒稿后处理

```
用户输入: "我的论文被ISPRS拒稿了，怎么办"

调度过程:
1. 识别关键词: "拒稿"
2. 匹配 Skill: rejection-strategy (高优先级)
3. 加载配置: rejection-strategy
4. 检查依赖: 可能需要 top-journal-analysis, revision-letter
5. 执行 Skill: rejection-strategy
6. 输出结果: 拒稿原因分析、申诉策略、转投建议
```

---


## 9. 附录

### 9.1 Skill 完整列表

| 类别 | Skill 数量 | Skills |
|------|------------|--------|
| 写作类 | 5 | research-paper-writing, review-paper-writing, methodology-paper, short-communication, interdisciplinary-writing |
| 文献类 | 6 | literature-search-loop, literature-screening, literature-pdf, literature-login, literature-deduplication, literature-workflow |
| 审稿类 | 2 | revision-letter, rejection-strategy |
| 工具类 | 5 | research-question-design, journal-templates, top-journal-analysis, tools-integration, results-export |
| 领域类 | 4 | remote-sensing, gis-applications, spatial-analysis, urban-planning |
| 实证研究类 | 12 | scientific-question-design, experimental-design, planted-truth, data-acquisition, gis-spatial-analysis, quantitative-methods, causal-inference, results-analysis, acceptance-gate, conclusion-abstraction, philosophical-analysis, innovation-refinement |
| **总计** | **34** | |

### 9.2 Rules 配套情况

所有 34 个 Skills 均已配套 rules.md，确保执行质量。

### 9.3 MCP 工具清单

| 工具名 | 功能 | 使用 Skill |
|--------|------|------------|
| web-search | 搜索 | literature-search-loop, top-journal-analysis |
| web-reader | 读取网页 | top-journal-analysis |
| pdf | PDF处理 | literature-pdf |
| xlsx | 表格处理 | tools-integration |
| image-generation | 图像生成 | tools-integration |
| LLM | 文本生成 | research-paper-writing, review-paper-writing, revision-letter |

### 9.4 TOP SCI 期刊列表（地学相关）

| 期刊名称 | 缩写 | IF (2024) | 领域 | 字数限制 | 特点 |
|----------|------|-----------|------|----------|------|
| **ISPRS Journal of Photogrammetry and Remote Sensing** | ISPRS J. PRS | 12.0 | 遥感 | 8000 words | 强调方法创新 |
| **Remote Sensing of Environment** | RSE | 13.5 | 环境遥感 | 8000 words | 强调应用影响 |
| **IEEE Transactions on Geoscience and Remote Sensing** | IEEE TGARS | 8.0 | 遥感 | 8000 words | 强调技术方法 |
| **Remote Sensing** | - | 5.0 | 遥感 | 15000 words | 综合性强 |
| **International Journal of Geographical Information Science** | IJGIS | 6.0 | GIS | 8000 words | 强调方法论 |
| **Computers, Environment and Urban Systems** | CEUS | 7.0 | 城市GIS | 8000 words | 强调城市应用 |
| **Geographical Analysis** | - | 4.5 | 空间分析 | 8000 words | 强调理论 |
| **Journal of Geophysical Research: Atmospheres** | JGR-A | 5.0 | 大气遥感 | 无严格限制 | 强调科学性 |
| **Nature Climate Change** | NCC | 25.0 | 气候变化 | 5000 words | 强调影响 |
| **Science Advances** | SA | 15.0 | 跨学科 | 5000 words | 强调突破性 |

### 9.5 Top 中文核心期刊列表（地学相关）

| 期刊名称 | 收录 | 领域 | 字数要求 | 特点 |
|----------|------|------|----------|------|
| **遥感学报** | EI, CSCD | 遥感 | 8000-12000 | 强调应用价值 |
| **测绘学报** | EI, CSCD | 测绘 | 8000-10000 | 强调技术创新 |
| **武汉大学学报(信息科学版)** | EI, CSCD | GIS/遥感 | 8000-12000 | 综合性强 |
| **地理学报** | CSCD | 地理 | 10000-15000 | 强调区域研究 |
| **地理研究** | CSCD | 地理 | 10000-15000 | 强调实证研究 |
| **城市规划** | CSCD | 城市规划 | 8000-12000 | 强调规划实践 |
| **中国环境科学** | CSCD | 环境 | 8000-10000 | 强调应用 |
| **自然资源学报** | CSCD | 自然资源 | 10000-15000 | 强调资源利用 |
| **地球信息科学学报** | CSCD | 地球信息 | 8000-12000 | 强调技术应用 |
| **地理科学进展** | CSCD | 地理进展 | 8000-10000 | 强调综述性 |

### 9.6 TOP SCI vs Top 中文 写作模式对比

| 维度 | TOP SCI 英文 | Top 中文核心 |
|------|-------------|--------------|
| **创新性要求** | 必须突出 Novelty | 强调应用价值 |
| **方法论** | 详细方法描述+对比实验 | 注重实用性 |
| **文献引用** | 50+ 篇，近年为主 | 30+ 篇，中外结合 |
| **写作风格** | 正式专业英文 | 符合中文习惯 |
| **图表要求** | 符合国际期刊标准 | 符合国内规范 |
| **结构偏好** | IMRAD 标准化 | 略有调整 |
| **审稿周期** | 3-6 个月 | 1-3 个月 |
| **接收率** | 10-25% | 20-40% |

---

## 10. 智能 Agent 核心能力

> 本节描述 dispatch agent 的**操作模型**——agent 读取 AGENT.md / 各 SKILL.md / rules.md 后应如何行为。
> - **已实现**（由 §0–9 的调度机制支撑）：调度路由、规划、管理执行、评审、修正、PDCA 闭环。
> - **目标行为**（描述理想态，尚未由独立的自学习/记忆机制支撑，详见 §11 路线图）：自我进化（§10.9）、质量提升的模式学习（§10.8）。

本系统具备智能 Agent 能力，覆盖**调度、规划、管理执行、评审、修正**的运行闭环，并向**质量提升、自我进化**方向演进。

### 10.1 Agent 核心能力架构

```
用户输入 → 意图理解 → 任务规划
                      ↓
            Skill 调度引擎
            （进度监测 · 实时纠偏 · 资源管理 · 执行协调）
                      ↓
        质量评审 → 自我修正 → 质量提升
                      ↓
            自我进化机制
            （经验积累 · 知识更新 · 模式学习 · 持续优化）
```

### 10.2 进度监测能力

**功能**：实时监控任务执行进度、状态和资源使用

#### 11.2.1 任务状态定义

| 状态 | 描述 | 转换条件 |
|------|------|----------|
| `pending` | 待处理 | 任务创建时 |
| `in_progress` | 进行中 | 开始执行 |
| `paused` | 暂停 | 等待资源/用户输入 |
| `completed` | 已完成 | 成功执行 |
| `failed` | 失败 | 执行错误/超时 |
| `correction` | 修正中 | 触发纠偏 |

#### 11.2.2 进度跟踪指标

```json
{
  "task_id": "string",
  "status": "pending|in_progress|paused|completed|failed|correction",
  "progress": {
    "current": 50,
    "total": 100,
    "percentage": 50,
    "stage": "section_writing"
  },
  "start_time": "ISO-8601",
  "estimated_completion": "ISO-8601",
  "checkpoints": [
    {"name": "input_validation", "status": "passed"},
    {"name": "skill_selection", "status": "passed"},
    {"name": "execution", "status": "in_progress"}
  ]
}
```

#### 11.2.3 进度报告机制

- **实时报告**：每完成一个检查点报告进度
- **阶段报告**：每个 Skill 执行完成后生成阶段报告
- **最终报告**：任务完成后生成完整执行报告

### 10.3 及时纠偏能力

**功能**：检测问题并自动调整执行策略

#### 11.3.1 纠偏触发条件

| 条件类型 | 检测阈值 | 触发动作 |
|----------|----------|----------|
| 进度停滞 | 5分钟无更新 | 提醒+人工介入 |
| 质量下降 | 评分 < 0.7 | 自动修正 |
| 方法失效 | 连续2次失败 | 切换方法 |
| 资源不足 | 内存>90% | 资源释放 |
| 超时 | 超过预估时间200% | 终止+重试 |

#### 11.3.2 纠偏策略库

| 问题类型 | 纠偏策略 | 优先级 |
|----------|----------|--------|
| 输出格式错误 | 自动调整格式 | 高 |
| 内容不完整 | 补充缺失内容 | 高 |
| 方法不适用 | 切换备选方法 | 高 |
| 进度落后 | 增加并行度 | 中 |
| 质量一般 | 优化表达 | 低 |

#### 11.3.3 自动纠偏流程

```
问题检测 → 策略选择 → 执行修正 → 验证结果 → 记录日志
```

### 10.4 规划能力

**功能**：为复杂任务制定详细的执行计划

#### 11.4.1 任务规划模板

```json
{
  "plan": {
    "task_id": "string",
    "decomposition": [
      {
        "subtask_id": "1",
        "skill": "literature-search-loop",
        "dependencies": [],
        "estimated_time": "5m",
        "priority": 1
      },
      {
        "subtask_id": "2",
        "skill": "literature-screening",
        "dependencies": ["1"],
        "estimated_time": "10m",
        "priority": 2
      },
      {
        "subtask_id": "3",
        "skill": "research-paper-writing",
        "dependencies": ["2"],
        "estimated_time": "30m",
        "priority": 3
      }
    ],
    "total_estimated_time": "45m",
    "parallel_opportunities": ["1&2_cannot_parallel"]
  }
}
```

#### 11.4.2 计划调整机制

- **动态调整**：根据实际执行情况调整计划
- **资源重分配**：根据优先级重新分配资源
- **依赖管理**：处理任务间依赖关系

### 10.5 管理执行能力

**功能**：协调多个 Skills 的执行顺序和数据传递

#### 11.5.1 Skill 执行协调规则

1. **串行执行**：有依赖关系的 Skills 串行执行
2. **并行执行**：无依赖关系的 Skills 可并行执行
3. **失败处理**：某个 Skill 失败时决定是否重试、跳过或终止

#### 11.5.2 数据传递机制

```
Skill A 输出 → 数据转换 → Skill B 输入
     ↓                              ↓
  JSON格式                    适配格式
```

### 10.6 评审能力

**功能**：评估输出质量和目标期刊符合度

#### 11.6.1 质量评分标准

| 维度 | 指标 | 权重 | 评分范围 |
|------|------|------|----------|
| 内容质量 | 完整性、创新性、逻辑性 | 40% | 0-100 |
| 格式规范 | 格式、引用、术语 | 20% | 0-100 |
| 目标适配 | 期刊要求符合度 | 30% | 0-100 |
| 可读性 | 表达清晰度、语言质量 | 10% | 0-100 |

#### 11.6.2 质量评审流程

```
输出生成 → 规则检查 → 质量评分 → 问题标记 → 修正建议
```

#### 11.6.3 评审报告格式

```json
{
  "quality_report": {
    "overall_score": 85,
    "dimensions": {
      "content": {"score": 90, "issues": []},
      "format": {"score": 80, "issues": ["引用格式"]},
      "target_fit": {"score": 85, "issues": []},
      "readability": {"score": 88, "issues": []}
    },
    "suggestions": [
      "建议按照目标期刊格式调整引用"
    ],
    "passed": true
  }
}
```

### 10.7 自我修正能力

**功能**：根据反馈自动修正错误

#### 11.7.1 修正触发条件

- 质量评分 < 70 分
- 用户反馈质量问题
- 规则检查未通过
- 目标期刊适配失败

#### 11.7.2 修正策略

| 错误类型 | 修正策略 | 示例 |
|----------|----------|------|
| 格式错误 | 自动调整格式 | 引用格式转换 |
| 内容缺失 | 补充内容 | 补充方法描述 |
| 逻辑错误 | 重新组织 | 调整段落顺序 |
| 表达不当 | 优化表达 | 改写句子 |

#### 11.7.3 修正验证流程

```
修正执行 → 结果验证 → 质量重评 → 通过/失败处理
```

### 10.8 质量提升能力

**功能**：持续优化输出质量

#### 11.8.1 质量提升机制

1. **任务后评估**：记录每次任务的质量评分和改进点
2. **模式分析**：分析质量数据，识别改进模式
3. **策略优化**：根据分析结果优化执行策略
4. **知识更新**：更新知识库，记录有效方法

#### 11.8.2 质量提升记录

```json
{
  "quality_improvement": {
    "task_id": "string",
    "original_score": 75,
    "after_correction": 85,
    "improvement_points": [
      "增加对比实验提升创新性评分",
      "补充方法细节提升完整性评分"
    ],
    "effective_strategy": "add_comparison_experiments"
  }
}
```

### 10.9 自我进化能力

**功能**：从历史任务中学习和持续改进

#### 11.9.1 经验积累

- **成功模式**：记录成功完成任务的关键因素
- **失败模式**：记录失败任务的原因和教训
- **用户反馈**：记录用户确认的有效修正

#### 11.9.2 知识更新机制

1. **自动学习**：从成功任务中提取有效策略
2. **人工审核**：用户确认后更新知识库
3. **版本管理**：记录知识库版本变更

#### 11.9.3 进化学习数据

```json
{
  "evolution_data": {
    "total_tasks": 100,
    "successful_tasks": 85,
    "average_quality_score": 82,
    "learned_patterns": [
      {
        "pattern": "TOP_SCI_intro_need_novelty_statement",
        "success_rate": 0.95,
        "occurrences": 20
      }
    ],
    "improved_strategies": [
      "增加创新性声明提升接收率"
    ]
  }
}
```

### 10.10 PDCA 质量闭环

**完整的质量管理体系**：

```
Plan    → 任务规划：根据用户需求制定执行计划
  ↓
Do      → 执行：按计划调用 Skills 执行任务
  ↓
Check   → 检查：质量评审、规则验证
  ↓
Act     → 改进：自我修正、经验积累
  ↓
Evolve  → 进化：从历史中学习，持续优化
  ↓
（持续迭代，不断提升质量）
```

#### PDCA 各阶段职责

| 阶段 | 主要活动 | 关键输出 |
|------|----------|----------|
| **Plan** | 需求分析、任务分解、计划制定 | 执行计划 |
| **Do** | Skill 调用、执行监控、进度更新 | 任务输出 |
| **Check** | 质量评审、规则验证、问题标记 | 评审报告 |
| **Act** | 自我修正、优化策略、知识更新 | 改进记录 |
| **Evolve** | 经验积累、模式学习、持续优化 | 进化数据 |

---

## 11. 路线图（未实现方向）

> 以下方向为规划中的能力，**当前版本（3.2.0）尚未实现**，不构成现有调度行为的一部分。
> 详细设计稿归档于 [`docs/roadmap/`](./docs/roadmap/)，供后续迭代参考。

| 方向 | 说明 | 设计稿 |
|------|------|--------|
| RAG 知识检索 | 期刊/规范/术语/范文的动态检索增强 | [docs/roadmap/rag/](./docs/roadmap/rag/) |
| 长期记忆 | 跨会话用户画像与任务历史 | [docs/roadmap/memory/](./docs/roadmap/memory/) |
| 多模态交互 | 图像/语音输入与图表/语音输出 | [docs/roadmap/multimodal/](./docs/roadmap/multimodal/) |
| Multi-Agent 协作 | 主编/研究员/写作员/审核员/编辑团队协作 | [docs/roadmap/multi-agent/](./docs/roadmap/multi-agent/) |
| 自主学习 | Few-shot / 主动 / 反馈学习 | [docs/roadmap/learning/](./docs/roadmap/learning/) |
| 动态工具系统 | 工具动态注册 / 发现 / 组合 | [docs/roadmap/tools/](./docs/roadmap/tools/) |
| 元认知与自我修复 | 自我反思、错误检测恢复、动态规则引擎 | [meta-cognition](./docs/roadmap/meta-cognition/) · [self-healing](./docs/roadmap/self-healing/) · [rules](./docs/roadmap/rules/) |

**现状**：当前版本的核心能力是 §0-11 描述的调度系统——触发词路由、期刊模式识别（TOP SCI / Top 中文）、Skills 依赖链、Rules 验证、MCP 工具集成、输出格式标准、PDCA 质量闭环。上表方向将在后续版本逐步落地。

---

## 12. 版本历史

| 日期 | 版本 | 变更内容 |
|------|------|----------|
| 2026-03-05 | 1.0.0 | 初始版本，22 个 Skills + 统一调度机制 |
| 2026-03-05 | 2.0.0 | 智能调度：进度监测、纠偏、评审、修正、PDCA 闭环 |
| 2026-03-05 | 3.0.0 | 实证研究方法论（10 skill）+ 触发词系统，Skills 扩充至 32 个 |
| 2026-12-20 | 3.1.0 | 按材料与任务范围路由、证据复核、断点续做及可选技能协作 |
| 2026-12-20 | 3.2.0 | 导师模式、作者决策、产物版本核验与双语组会演练 |
| 2026-12-24 | 3.3.0 | 合成真值对照、时空留出与定量结果验收 |
