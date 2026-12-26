# Geo-Academy

Geo-Academy 是面向地学与地理空间研究的 AI 技能包，协助实验设计、结果核验、论文写作和循证返修。

[English](./README_EN.md) · [最新发布](https://github.com/MicTx/geospatial-academic-skill/releases/latest) · [文档](#文档)

## 快速上手

用 Git 获取项目，再用 Python 3 预览一个只做结果验收的任务。

```bash
git clone https://github.com/MicTx/geospatial-academic-skill.git
cd geospatial-academic-skill
python3 scripts/paper_loop.py - plan '已有结果，只做结果验收'
```

终端会输出 JSON，其中 `current` 为 `acceptance-gate`，`steps` 只有这一项。若已有分析结果，可用这个入口核对验证样本和判据，再判断论文主张应写到什么范围。

## 安装

**Codex CLI**。在刚克隆的仓库中运行 `sh install.sh --platform codex`，新开会话后用 `$geo-academy` 加任务描述。安装器会重建目标目录，已有本地定制时可先用 `--dry-run` 查看路径并备份。

**Claude Code**。首次安装使用以下命令。

```bash
git clone https://github.com/MicTx/geospatial-academic-skill.git ~/.claude/skills/geo-academy
```

新开会话后用 `/geo-academy` 加任务描述。其他宿主可运行 `sh install.sh --help` 查看安装选项，或让 Agent 直接读取 [SKILL.md](./SKILL.md)。

## 任务示例

| 你手上有什么 | 可直接使用的任务描述 | 预期产物 |
| --- | --- | --- |
| 研究问题和待验证的空间分析流程 | DEM 地表变化，只做合成真值对照 | 预设真值、容差、故障用例和对照记录 |
| 已有定量结果 | 已有城市热岛结果，只做结果验收 | 留出区域、参照来源、实际误差和证据支持范围 |
| 核验过的分析和图表 | 已有结果，只做 15 步写作提纲，不写正文 | 一句话发现、目的与方法及结果对应表、引言与讨论提纲、段落任务和图序 |
| 研究论文初稿 | 已有初稿，只检查 Methods 与 Results 是否对应 | 逐项指出缺失的方法、未报告的结果和原稿位置 |
| 综述题目 | 导师，城市绿地遥感系统综述，中文核心，全流程 | 检索与筛选记录、证据表和综述草稿 |
| 审稿意见和论文原稿 | 导师，回复审稿意见，复核跨城验证和修订位置 | 逐条回复、证据定位和修订清单 |

**合成真值对照**用于检查分析流程能否找回已知变化并识别错误输入。**结果验收**用于检查独立参照、时空留出和误差是否支持研究主张。两项规程都可单独使用，也可在多步研究中随实验设计、分析和写作执行。[合成真值](./planted-truth/SKILL.md) · [结果验收](./acceptance-gate/SKILL.md)

多阶段稿件可用「导师」模式记录产物、作者决策和返工原因，续做时沿用原状态文件。宿主 Agent 执行分析和核对证据，作者确认研究意图、署名与投稿决定。

## 从结果到初稿

从 v3.4.0 起，实证论文默认采用 [Drake 与 Han（2025）的 15 步写作法](https://doi.org/10.1371/journal.pcbi.1013505)。第 1–12 步先核对论证和图表，再写主题句、结句和支撑句。只有选题时先列待验证的问题。[两城温度预测示例](./research-paper-writing/references/fifteen-steps.md)展示怎样处理城内与跨城验证结果相反的情形。

> /geo-academy 导师，已有城市热岛结果，按 15 步写 SCI 论文。用一句话概括核心发现，核对目的、方法与结果。按 CARS 组织引言，逐条回应讨论中的竞争解释。先排段落和图表，再起草正文。证据不足时指出缺口，保留相反结果，不编造数据、检验或文献。

## 文档

- [技能入口](./SKILL.md)列出可用任务和领域模块，适用于 GIS、遥感、空间分析和城市规划。
- [论文流程](./AGENT.md#paper-loop)说明如何按现有材料安排步骤、记录证据和恢复中断任务。
- [导师协作](./SUPERVISOR.md)与[组会演练](./SUPERVISOR-CASES.md)展示如何核查跨城验证、综述纳排和返修证据。

## 贡献

阅读[贡献指南](./CONTRIBUTING.md)。可在 [Issues](https://github.com/MicTx/geospatial-academic-skill/issues) 提交可复现的路由问题或技能改进建议。修改后，在仓库根目录运行以下检查。

```bash
python3 -B -m unittest discover -s scripts -p 'test_*.py'
python3 -B scripts/run_evals.py
```

## 使用许可

技能说明和文档采用 [CC BY-NC-SA 4.0](./LICENSE)，代码采用 [PolyForm Noncommercial 1.0.0](./LICENSE-CODE)。商业使用须另行取得书面授权。来自 agent-skill-creator 的原始模板部分保留 [MIT 声明](./NOTICE-MIT)。

## 引用与致谢

```bibtex
@software{geospatial-academic-skill,
  title = {Geospatial Academic Writing Skills},
  author = {Geospatial Academic Writing Team},
  version = {3.4.0},
  year = {2026},
  url = {https://github.com/MicTx/geospatial-academic-skill},
  license = {CC BY-NC-SA 4.0}
}
```

感谢泰坦协议规范体系、Du et al. (2024) 论文分析样本及地理空间领域的研究者。
