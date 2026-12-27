# Geo-Academy

Geo-Academy 是面向地学与地理空间研究的 AI 技能包，协助实验设计、结果核验、论文写作和循证返修。

[English](./README_EN.md) · [最新发布](https://github.com/MicTx/geospatial-academic-skill/releases/latest) · [文档](#文档)

**v3.5.0** 支持逐项验收、证据过期复核和本地文献初筛。旧任务先用 `show` 核对范围，升级前用 `--dry-run` 检查本机定制。

## 快速上手

用 Git 获取项目，再用 Python 3.9+ 预览一个只做结果验收的任务。

```bash
git clone https://github.com/MicTx/geospatial-academic-skill.git
cd geospatial-academic-skill
python3 scripts/paper_loop.py - plan '已有结果，只做结果验收'
```

终端会输出 JSON，其中 `current` 为 `acceptance-gate`，`steps` 只有这一项。若已有分析结果，可用这个入口核对验证样本和判据，再判断论文主张应写到什么范围。

## 安装

在独立源码目录先运行 `sh install.sh --platform codex --dry-run`，去掉 `--dry-run` 后执行更新。Claude Code 使用 `--platform claude-code`。新开会话后，Codex 用 `$geo-academy`，Claude Code 用 `/geo-academy`。

`--project` 仅安装到当前项目，与用户级安装目录重合时拒绝写入，包括同一目录的大小写别名。`--all` 只会跳过已指向同批主安装的旧版通用软链接。`--path` 指向确切的空目录或已有安装。首次使用自定义目录时指定 `--platform`，升级时只传 `--path` 即可沿用回执中的平台和规则文件。首次用 `--path` 升级标准项目目录时会识别项目范围，之后可继续用 `--project`。若旧回执无法区分共用规则格式的平台，首次升级须指定原平台。改用其他平台请使用另一个目录。

安装器在目标旁备份将被替换的文件，写入失败自动回滚。非托管文件和能识别的 Markdown 末尾增补会保留，本地与上游修改冲突时在写入前停止。无安装回执的 v3.4.0 平台规则按原版文件签名识别。安装器在写入前静态核对保留的定制模块与新版调用是否兼容，即使没有文件需要替换也检查类方法、构造函数和同名包遮蔽。目标旁的 ZIP 保存升级前快照，同名 `.previous` 目录保留原文件。如果编辑器在升级后才写回旧文件，请在该目录查找对应的 `*.previous`。若发生回滚，安装器会列出保留的 `*.interrupted` 文件，可找回写入临时版本的内容。目标卷需支持硬链接。升级进程中断时，保留 `.geo-academy.pending`、`.geo-update-*`、`.previous` 目录与 ZIP 备份，用同一份源码重跑原命令。安装器会核对中断记录、备份与当前文件再续装。若文件发生冲突，会停止并报告路径。源码仓库与安装目录分开。其他平台见 `sh install.sh --help`。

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

## 可追溯任务

新建跟踪任务使用 `--strict`，单项可用 `--only acceptance-gate` 等显式限定。[导师协议](./SUPERVISOR.md)说明逐项检查、主张编号、依赖文件登记和 `recheck`。先用 `review` 生成本轮清单，再将填写好的清单交给 `pass`。`needs_review` 期间只允许 `show` 和 `recheck`，其他操作不会消耗额度。输入或轮次变化会使旧表失效。旧任务的 `show` 只读核对原有范围。明确排除的步骤不会继续执行。遇到 `scope_conflict` 时保留历史，按确认范围重新建项。

[文献流程](./literature-workflow/references/implementation-and-examples.md)支持本地 JSON 题录。联网检索须显式使用 `--crossref`，失败会停止。综合证据前须核查待核项与检索覆盖范围。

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

评估会检查一次目录并回放四个真实输入。追加 `--case case-4 --output /path/to/answer.md` 可检验指定产物的结构。学术含义和引文真实性仍须按[评审表](./evals/geo-academy.eval.md)复核。

## 使用许可

技能说明和文档采用 [CC BY-NC-SA 4.0](./LICENSE)，代码采用 [PolyForm Noncommercial 1.0.0](./LICENSE-CODE)。商业使用须另行取得书面授权。来自 agent-skill-creator 的原始模板部分保留 [MIT 声明](./NOTICE-MIT)。离线随包提供的 commonmark 0.9.2 解析器核心保留 [BSD 三条款许可证](./scripts/_commonmark/LICENSE)。

## 引用与致谢

```bibtex
@software{geospatial-academic-skill,
  title = {Geospatial Academic Writing Skills},
  author = {Geospatial Academic Writing Team},
  version = {3.5.0},
  year = {2026},
  url = {https://github.com/MicTx/geospatial-academic-skill},
  license = {CC BY-NC-SA 4.0}
}
```

感谢泰坦协议规范体系、Du et al. (2024) 论文分析样本及地理空间领域的研究者。
