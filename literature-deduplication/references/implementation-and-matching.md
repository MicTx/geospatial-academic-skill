# 去重与版本处理

使用[统一实现](../../scripts/literature.py)。`LiteratureDeduplicator(threshold=0.85).deduplicate(records)` 先核对整批题录，再合并相互兼容且可匹配对象完全一致的记录。优先保留有真实标题、字段较全的代表，完整度相同时按题录内容确定代表。原始记录不改写。

- 仅一方有 DOI 或 DOI 不同，保留双方。相同的有效规范化 DOI 可确认候选关系。缺少 DOI 时，双方须有相同的标题词序，另有相同的非空 URL 或相同的作者和四位年份。只有标题相似时仅提示复核。
- 找到候选后，另行比较题名、作者顺序、年份、期刊、版本、类型与子类型、语言、摘要、关键词、主题及工作流指定的筛选字段。忽略多余空白，识别 `&lt;` 与 `<`、`−` 与 `-`、`≤` 与 `<=` 等等价写法。保留科学文本中的大小写、正负号、小数点、比较符和单位。MathML 分数、嵌套运算和参数列表保留运算与操作数边界。例如分数 1/125 与 11/25 必须分别待核。相同 DOI 下的 `p < 0.05` 与 `p > 0.05`、`+2.5 K` 与 `-2.5 K`、`mm` 与 `Mm` 均须分别保留待核。
- 残缺记录同时匹配互相矛盾的版本时不得任选其一。会议、预印本与期刊版本需核对研究单位、样本与分析。
- `review_pairs` 给出需人工复核的代表对，包括仅标题相同或近似的记录。模糊相似度取两个方向的较大值，仅供找候选。符合合并条件但存在冲突时，`deduplication_conflicts` 列出冲突字段或无法确定的归属（`identity`），进入[待核](../../literature-screening/references/implementation-and-scoring.md)。

`kept_indices[i]` 是 `unique_papers[i]` 的代表在原始数组中的下标。每组 `duplicate_groups` 的 `representative` 和 `duplicates` 也用原始下标，`matches` 与合并项逐一对应。仅用同组记录补齐缺失字段，`field_sources` 记录每个补入字段的原始下标。所有下标从 0 开始。

```python
from scripts.literature import LiteratureDeduplicator

row = {'title': 'Example', 'authors': ['Li'], 'year': 2021}
report = LiteratureDeduplicator().deduplicate([row, dict(row)])
assert report['unique_papers'] == [row]
assert report['duplicate_groups'][0]['duplicates'] == [1]
rows = [dict(row, year=None), dict(row, year=2020), row]
assert LiteratureDeduplicator().deduplicate(rows)['kept_indices'] == [0, 1, 2]
rows = [dict(row, doi='10.1234/example', abstract=t) for t in ('p < 0.05', 'p > 0.05')]
report = LiteratureDeduplicator().deduplicate(rows)
assert report['review_pairs'] == [[0, 1]]
assert all(p['deduplication_conflicts'] == ['abstract'] for p in report['unique_papers'])
```
