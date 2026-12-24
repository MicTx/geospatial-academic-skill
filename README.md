# Geospatial Academic Writing Skills

## 论文全流程与 Loop

新建多阶段论文、返修或明确要求导师指导时，先读[导师协作协议](./SUPERVISOR.md)，给脚本目标加前缀「导师」，保留作者限制。续做沿用原状态。单项任务不自动扩展。

参见[中英文组会演练](./SUPERVISOR-CASES.md)，了解如何核查跨城验证和综述纳排。

试用「/geo-academy 导师，已有城市热岛结果，带我写 SCI 论文」或「/geo-academy 导师，中文核心，城市绿地系统综述全流程」。

输入「/geo-academy 遥感城市热岛系统综述，中文核心，全流程 loop」或「已有审稿意见，逐条返修并复核」。
按[论文路由与验收](./AGENT.md#paper-loop)先识别交付物和已有材料，再调用 [paper_loop.py](./scripts/paper_loop.py)。
34 个内置技能按材料和目标调度，另有 5 个可选协作技能。查看[验收示例](./docs/paper-loop.md)。以下命令预览路线，不修改文件。

```bash
python3 scripts/paper_loop.py - plan '已有结果，写遥感论文，不做因果推断，导出Word'
```

<div align="center">

[![License](https://img.shields.io/badge/license-CC%20BY--NC--SA%204.0-green.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![GitHub stars](https://img.shields.io/github/stars/MicTx/geospatial-academic-skill?style=social)](https://github.com/MicTx/geospatial-academic-skill)
[![Version](https://img.shields.io/badge/version-3.3.0-blue.svg)](https://github.com/MicTx/geospatial-academic-skill)

**针对地理空间领域的顶级 SCI 学术写作 Skills 与 Rules 体系**

[English](./README_EN.md) | [中文](./README.md)

</div>

---

## 项目简介

Geospatial Academic Writing Skills 是一个专注于地理空间科学（GIS、遥感、空间分析、城市规划等）领域的学术论文写作辅助系统。本项目通过系统化的 Skills 设计，帮助研究者：

- 掌握地理空间领域论文的结构与逻辑
- 提升写作深度与创新性
- 集成现代化 AI 工具提升写作效率
- 遵循顶级期刊发表规范

## 核心特色

| 特色 | 说明 |
|------|------|
| 哲学深度 | 独特的 DIAMOND 框架和哲学思辨融入 |
| 领域定制 | 针对遥感、GIS、城市规划等子领域的专项指导 |
| 工具集成 | 完整的工作流工具链，从文献检索到图表生成 |
| 规范保障 | 配套 Rules 体系确保学术规范 |
| 顶级期刊导向 | 案例分析与拒稿应对策略 |

---

## 功能概览

### 论文类型 Skills（5）

| 模块 | 路径 | 特色内容 |
|------|------|----------|
| 综述论文 | [review-paper-writing/](review-paper-writing/) | DIAMOND 框架、哲学维度 |
| 研究论文 | [research-paper-writing/](research-paper-writing/) | IMRAD 优化版 |
| 方法论论文 | [methodology-paper/](methodology-paper/) | 算法描述、消融实验 |
| 短通讯 | [short-communication/](short-communication/) | 快速发表 |
| 返修回复 | [revision-letter/](revision-letter/) | 审稿回复策略 |

### 领域专项 Skills（4）

| 模块 | 路径 | 特色内容 |
|------|------|----------|
| 遥感 | [domain-skills/remote-sensing/](domain-skills/remote-sensing/) | 传感器选择、预处理 |
| GIS | [domain-skills/gis-applications/](domain-skills/gis-applications/) | 空间分析、WebGIS |
| 城市规划 | [domain-skills/urban-planning/](domain-skills/urban-planning/) | 城市扩张、交通 |
| 时空分析 | [domain-skills/spatial-analysis/](domain-skills/spatial-analysis/) | 空间统计、回归 |

### 高级模块（4）

| 模块 | 路径 | 特色内容 |
|------|------|----------|
| 研究问题设计 | [research-question-design/](research-question-design/) | PICOT/FINER 框架 |
| 顶级期刊分析 | [top-journal-analysis/](top-journal-analysis/) | ISPRS/RSE/Nature 案例 |
| 拒稿应对 | [rejection-strategy/](rejection-strategy/) | 申诉、转投策略 |
| 跨学科合作 | [interdisciplinary-writing/](interdisciplinary-writing/) | CS/社科/环境合作 |

### 工具与规范

| 模块 | 路径 | 特色内容 |
|------|------|----------|
| 工具集成 | [tools-integration/](tools-integration/) | Python 可视化、代码模板 |
| 期刊模板 | [journal-templates/](journal-templates/) | 英文 + 中文期刊指南 |

### 文献工作流（6）

| 模块 | 路径 | 配套 Rules |
|------|------|-----------|
| 搜索循环 | [literature-search-loop/](literature-search-loop/) | [rules](literature-search-loop/rules.md) |
| 文献筛选 | [literature-screening/](literature-screening/) | [rules](literature-screening/rules.md) |
| 文献去重 | [literature-deduplication/](literature-deduplication/) | [rules](literature-deduplication/rules.md) |
| 登录模拟 | [literature-login/](literature-login/) | [rules](literature-login/rules.md) |
| PDF 解析 | [literature-pdf/](literature-pdf/) | [rules](literature-pdf/rules.md) |
| 综合工作流 | [literature-workflow/](literature-workflow/) | [rules](literature-workflow/rules.md) |

---

## Rules 体系

每个关键 Skills 配套 Rules，确保 LLM 稳定高质量推理。

| Rules 文件 | 功能 |
|-----------|------|
| [literature-search-loop/rules.md](literature-search-loop/rules.md) | 搜索延迟、结果处理、禁止行为 |
| [literature-screening/rules.md](literature-screening/rules.md) | 筛选标准、PRISMA 合规、质量检查 |
| [literature-deduplication/rules.md](literature-deduplication/rules.md) | 匹配阈值、去重策略、人工确认 |
| [literature-login/rules.md](literature-login/rules.md) | 认证安全、ToS 遵守、会话管理 |
| [research-question-design/rules.md](research-question-design/rules.md) | PICOT/FINER 框架、质量评估 |
| [revision-letter/rules.md](revision-letter/rules.md) | 回复格式、用语规范、质量检查 |

---

## 快速开始

### 触发词使用

| 触发词 | 功能 |
|--------|------|
| "写论文" | 生成研究论文 |
| "写综述" | 生成综述论文 |
| "写方法" | 生成方法论文 |
| "短通讯" | 生成短通讯/Letter |
| "帮我看看" | 分析论文/审稿意见 |
| "回复审稿" | 生成审稿回复 |
| "拒稿" | 处理拒稿/申诉 |
| "找文献" | 启动文献调研 |
| "筛选文献" | 筛选和管理文献 |
| "研究问题" | 设计研究问题 |
| "期刊模板" | 期刊格式模板 |
| "调整格式" | 按期刊格式排版 |
| "工具" | 代码/工具集成 |
| "画图" | 生成图表/可视化 |
| "导出" | 导出文献/BibTeX |
| "跨学科" | 跨学科写作 |
| "遥感" | 遥感领域咨询 |
| "GIS" | GIS 应用咨询 |
| "空间分析" | 空间分析咨询 |
| "城市规划" | 城市规划咨询 |

### 两条输入路径

**Path A：主题驱动**
```
输入主题 → 文献调研 → 框架设计 → 内容撰写 → 格式调整
```

**Path B：材料驱动**
```
上传草稿/审稿意见 → 分析材料 → 改进建议 → 重新撰写
```

### 使用方式

根据需求选择相应的触发词，系统会自动调度对应的 Skill：

```bash
# 核心写作
[Invoke: review-paper-writing]     # 综述论文
[Invoke: research-paper-writing]   # 研究论文

# 高级模块
[Invoke: research-question-design]      # 研究问题设计
[Invoke: top-journal-analysis]          # 期刊分析
[Invoke: rejection-strategy]            # 拒稿应对

# 领域专项
[Invoke: remote-sensing]
[Invoke: gis-applications]
[Invoke: urban-planning]
[Invoke: spatial-analysis]
```

实证任务可用「只做合成真值对照」或「只做结果验收」直接调用相应模块。

### 本地使用

```bash
# 克隆项目
git clone https://github.com/MicTx/geospatial-academic-skill.git

# 查看目录结构
cd geospatial-academic-skill
./install.sh --platform codex
```

---

## 项目结构

```
geospatial-academic-skill/
├── SKILL.md                       # 入口（触发词表、分类、输出）
├── AGENT.md                       # 调度中心（路由表、依赖链、MCP、期刊模式）
├── AGENTS.md                      # AAIF 跨平台入口文件
├── README.md / README_EN.md       # 项目介绍
├── CONTRIBUTING.md                # 贡献指南
├── LICENSE                        # CC BY-NC-SA 4.0
├── install.sh                     # 跨平台安装脚本（17 平台）
├── scripts/                       # eval 运行器
├── evals/                         # 评测规范 + golden cases
│
├── 文献类 (6)
│   ├── literature-search-loop/    # 搜索循环
│   ├── literature-screening/      # 文献筛选
│   ├── literature-pdf/            # PDF 解析
│   ├── literature-login/          # 数据库登录
│   ├── literature-deduplication/  # 文献去重
│   └── literature-workflow/       # 综合工作流
├── 写作类 (5)
│   ├── research-paper-writing/    # 研究论文
│   ├── review-paper-writing/      # 综述论文
│   ├── methodology-paper/         # 方法论论文
│   ├── short-communication/       # 短通讯
│   └── interdisciplinary-writing/ # 跨学科写作
├── 审稿类 (2)
│   ├── revision-letter/           # 审稿回复
│   └── rejection-strategy/        # 拒稿应对
├── 工具类 (5)
│   ├── research-question-design/  # 研究问题设计
│   ├── journal-templates/         # 期刊模板
│   ├── top-journal-analysis/      # 顶刊分析
│   ├── tools-integration/         # 工具集成
│   └── results-export/            # 结果导出
├── 领域类 (4) → domain-skills/
│   ├── remote-sensing/            # 遥感
│   ├── gis-applications/          # GIS 应用
│   ├── spatial-analysis/          # 空间分析
│   └── urban-planning/            # 城市规划
└── 实证研究类 (12)
    ├── scientific-question-design/    # 科学问题设计
    ├── experimental-design/           # 实验设计
    ├── planted-truth/                 # 合成真值对照
    ├── data-acquisition/             # 数据获取
    ├── gis-spatial-analysis/         # GIS 时空分析
    ├── quantitative-methods/         # 定量方法
    ├── causal-inference/             # 因果推断
    ├── results-analysis/             # 结果分析
    ├── acceptance-gate/              # 定量结果验收
    ├── conclusion-abstraction/       # 结论抽象
    ├── philosophical-analysis/       # 哲学思辨
    └── innovation-refinement/        # 创新点凝练
```

---

## 统计数据

| 指标 | 数值 |
|------|------|
| 总 Skill 数 | 34 个 |
| 写作类 | 5 个 |
| 文献类 | 6 个 |
| 工具类 | 5 个 |
| 领域类 | 4 个 |
| 实证研究类 | 12 个 |
| 审稿类 | 2 个 |
| Rules 文档 | 34 个（全部配套） |
| 覆盖论文类型 | 5 种 |
| 期刊指南 | 10+ 个 |

---

## 贡献指南

欢迎贡献！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解如何参与项目。

### 贡献方式

- 报告 Bug
- 提出新功能建议
- 完善现有文档
- 提交代码/模板改进
- 添加新的 Skills

### 开发规范

1. Fork 项目
2. 创建功能分支（`git checkout -b feature/amazing-feature`）
3. 提交更改（`git commit -m 'Add some amazing feature'`）
4. 推送分支（`git push origin feature/amazing-feature`）
5. 创建 Pull Request

---

## 使用许可

本项目的技能说明和文档采用 **CC BY-NC-SA 4.0** 许可证。

<div align="center">

[![License: CC BY-NC-SA 4.0](https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

</div>

**允许：**
- 自由分享和使用
- 创作衍生作品

**要求：**
- 注明作者和来源
- 非商业用途
- 相同方式分享

**禁止：**
- 商业用途

### 代码许可

项目软件采用 [PolyForm Noncommercial 1.0.0](./LICENSE-CODE)，商业使用须另行取得书面授权。`install.sh` 和 `scripts/run_evals.py` 中来自 [agent-skill-creator](https://github.com/FrancyJGLisboa/agent-skill-creator) 的原始模板部分保留 [MIT 声明](./NOTICE-MIT)。

---

## 联系方式

- GitHub：[geospatial-academic-skill](https://github.com/MicTx/geospatial-academic-skill)
- 讨论区：[Issues](https://github.com/MicTx/geospatial-academic-skill/issues)

---

## 致谢

感谢以下资源和人员：

- 泰坦协议（Titan Protocol）规范体系
- Du et al. (2024) 论文分析样本
- 地理空间领域各位研究者

---

## 引用

如果在你的研究中使用本项目，请引用：

```bibtex
@software{geospatial-academic-skill,
  title = {Geospatial Academic Writing Skills},
  author = {Geospatial Academic Writing Team},
  year = {2026},
  url = {https://github.com/MicTx/geospatial-academic-skill},
  license = {CC BY-NC-SA 4.0}
}
```

---

<div align="center">

**[回到顶部](#)**

*本项目遵循泰坦协议（Titan Protocol）规范构建*

</div>
