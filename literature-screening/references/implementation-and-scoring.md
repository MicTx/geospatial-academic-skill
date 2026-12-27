# 题录初筛

使用[统一实现](../../scripts/literature.py)和[完整配置](../../literature-workflow/references/example.json)。标准字段为 `inclusion`、`exclusion`，兼容旧字段 `inclusion_criteria`、`exclusion_criteria`。配置和题录中的重复 JSON 键、重复的条件分组、未知条件或空标准均会中止流程。每类规则只接受对应字段，`range` 不能混入关键词。

包含条件需全部满足。`fields` 默认 title 和 abstract，`logic` 默认为 OR，可选 AND。关键词忽略大小写，英文按词匹配。`range` 为含端点整数区间。`keyword_preferred` 只记录偏好。排除条件、`exclude_values` 或 `exclude_keywords` 任一命中即有排除依据。

本地和 Crossref 题录均按标题与摘要的可见文本初筛。MathML 元素名、链接属性、隐藏注释与内部比较字符串不提供关键词。脚本、样式、模板、`hidden` 元素与显式内联隐藏样式中的内容不提供筛选词。MathML `maction` 仅取当前选择的分支。可见数学文本可以命中。脚本不加载外部样式表。原始结构另供去重比较。用 `fields: ["type"]` 区分 `posted-content` 和 `journal-article`，语言和版本分别指定 `language`、`version`。关键词匹配会折叠标点和大小写，只用于检索词项。涉及方向、阈值或单位的定量判据须核对原文。去重时另行比较科学文本，冲突记录不会进入纳入项导出。

Crossref 缺标题时保存空字符串和 `incomplete_title=true`，DOI 单独保存在 `doi`。旧记录若带此标记，标题栏里的占位文本也不参与匹配。无明确排除依据时，证据不全的记录进入 `pending`，`screening_decision.missing` 指明缺失项和无法判定的条件。真实年份超出范围等独立依据仍可排除。

[去重](../../literature-deduplication/references/implementation-and-matching.md)标出的版本或元数据冲突优先进入 `pending`。`screening_decision.conflicts` 列出冲突，已命中的排除依据仍记入 `reasons`。仅列在 `review_pairs` 中的相似标题照常初筛。工作流中用 `kept_indices[screening_decision.index]` 回查 `search.records` 的原始代表及其合并组。复核待核项并完成全文审核后再生成最终纳排与研究数。

```python
from scripts.literature import LiteratureScreener

criteria = {'inclusion': [{'name': 'topic', 'keywords': ['UHI'], 'fields': ['title']}]}
report = LiteratureScreener(criteria).screen([{'title': 'UHI'}, {'title': 'Coffee'}])
assert (report['included'], report['excluded'], report['pending']) == (1, 1, 0)
missing = {'title': '', 'incomplete_title': True, 'doi': '10.1234/UHI'}
assert LiteratureScreener(criteria).screen([missing])['pending'] == 1
```
