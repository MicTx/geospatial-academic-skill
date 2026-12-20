# 导师组会演练

以下数据、意见和作者答复均为合成练习，不能用于真实论文。按当前困难选一例，复用提问和核对方法，不复制研究事实。先让执行者尝试，再看修订。

## SCI 实证稿 · 同一数据，两种验证结论

作者原句 “Our model consistently outperforms the baseline in unseen cities.” 已知两城、同一温度目标、固定模型。表中为测试集 MAE（°C），越低越好。

| 划分 | 测试城 | 基线 | 新模型 |
|---|---|---:|---:|
| 各城内随机留点 | A | 1.8 | 1.2 |
| 各城内随机留点 | B | 2.0 | 1.6 |
| 训练 B，测试 A | A | 2.1 | 2.5 |
| 训练 A，测试 B | B | 2.3 | 2.1 |

**导师先做**。按城市等权而非合并像元。随机留点的平均误差由 1.9 降至 1.4，留城则由 2.2 升至 2.3。去掉 A 城会改变后一个结论。向作者解释“泛化”要对应实际部署对象，再问“部署时能否获得目标城市的训练样本？”这决定主分析，不能按哪个结果更好来选。

**作者答复**。面向无标注的新城市。导师将留城结果提升为主结果，要求执行者核对标准化、特征选择和调参是否仅用训练城。若无训练日志，标为待核验，暂缓通过。下列英文只演示表中可支持的表述。

- **Abstract** — Across two held-out cities, mean absolute error averaged 2.3 °C for the proposed model and 2.2 °C for the baseline. The apparent advantage under random splitting did not persist on average.
- **Introduction** — We ask whether the ranking of two temperature predictors changes when the evaluation unit shifts from a location to an entire city. 对照最近工作后再定创新性，不能凭此表宣称首创。
- **Methods** — We evaluated each city once using the other city for training. We report the unweighted mean of the two city-level errors and compare it with random holdouts within each city.
- **Results** — Holding out city A increased error relative to the baseline by 0.4 °C, whereas holding out city B reduced it by 0.2 °C.
- **Discussion** — The two cities showed opposite patterns. These comparisons cannot establish how often the model would improve predictions elsewhere.

**R1** “Why do you claim a consistent advantage?”  
**Response** “We removed that claim from the Abstract and Discussion. The Results now report both city-specific differences and the equally weighted mean. The Methods distinguish the two validation schemes.”  
核对稿件后填实际页行。若回复称删除但图题仍写 universally superior，退回改图再复查。禁止把两个城市当作大量独立重复。

## 中文核心综述 · 遥感降温与人体热舒适

作者原句“所有研究都证明增绿能够改善居民热舒适”。导师先查结局定义，再让作者裁决“是否允许将地表温度作为独立的次要结局？”作者同意分层，人体热舒适仍为主要结局。若这是检索后修订，保留原方案、修改理由与时间，复筛受影响条目。

| 报告 | 实际测量 | 决定 |
|---|---|---|
| A | 夏季白天地表温度较低 | 纳入次要结局 |
| B | A 的同一观测批次，不同模型 | 关联 A，不重复计数 |
| C | 步行者热感觉问卷，方向不明确 | 纳入主要结局 |
| D | 规划愿景，未报告观测 | 全文排除，缺结局 |

**执行者对账**。检索 8 条，去除 2 条重复记录，题摘排除 2 条，剩余 4 份全文均获取。排除 D 后纳入 3 份报告，对应 2 项研究。A、B 为不同报告，不能在题录去重时直接删除。检查偏倚、检索覆盖及测量可比性后再综合。

**导师修订**。“纳入的两项研究分别测量地表温度和行人热感觉。前者观察到夏季白天地表温度较低，后者尚未显示明确的热感觉改善。现有证据不足以据此推算居民热舒适收益。” 英文摘要也须限定为 daytime land surface temperature，不能改写成 reduced personal heat exposure。

**审稿意见 1** “建议将三份报告合并计算平均降温幅度。”  
**回复** “感谢建议。A、B 共享观测样本，C 测量热感觉，三份报告缺少统一且独立的效应量。我们保留分层叙述，并在纳入表中列明报告与研究的对应关系。” 对照修订稿查分母、图表、摘要及适用范围。缺全文或纳排记录时停止在证据表，不补造检索式或题录。

## 导师如何撤去帮助

首轮给一条完整示范。第二轮把一个有争议的结论交给作者解释，请其指出最可能推翻判断的证据。若作者倾向直接委托，则由 Agent 给出解释和可检验预测，继续执行。下一轮只回访尚未解决的误解，把已纠正的表述写入项目简报，避免重复教学。

## 开源设计依据

[PRISMA2020](https://github.com/prisma-flowdiagram/PRISMA2020) 启发筛选对账和流程图核查。[The Turing Way](https://github.com/the-turing-way/the-turing-way) 的协作与可复现实践用于区分执行、核验和作者决策。[targets](https://github.com/ropensci/targets) 的依赖更新思路用于过期检测。本项目按步骤顺序保守重审，未自动分析文件内部依赖。
