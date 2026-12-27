# 检索与导入

[统一实现](../../scripts/literature.py)提供 LiteratureSearchLoop。默认无网络提供方。明确授权后可选择 Crossref 公开元数据查询。其他来源使用获准的连接器，将查询串、数据库标记与条数上限作为参数，返回题录数组。禁止隐式切换数据库。

Crossref 的每条原始返回项保存在 `crossref_raw`。题录保留来源提供的 `type`、`subtype`、`language`、`version`、`keywords` 和 `subject`，工作流还会按筛选配置读取其他同名字段。原始项没有的字段保持缺失，不从 DOI 或标题推断版本。把 `report.json` 中的 `search.records` 数组保存为本地输入可离线复核。

标题和摘要解析 JATS/HTML 标签及实体，保留 `p < 0.05, satellite data excluded for bias > 2 K` 等正文。缺标题时记为 `incomplete_title=true`。MathML 的比较、算术运算与操作数结构参与冲突检查。复杂公式、图像及版本关系应回查原始项与全文。

从技能根目录验证适配器接口，下面仅使用模拟记录。

```python
from scripts.literature import LiteratureSearchLoop

def fixture(query, database, limit):
    assert database == 'fixture'
    return [{'title': 'Urban heat island mapping by satellite', 'year': 2021}][:limit]

runner = LiteratureSearchLoop(fixture, delay=5)
rows = runner.search(['urban heat island'], ['fixture'])
assert len(rows) == runner.log[0]['count'] == 1
```

端点未接入、超时、授权失败、非题录响应或超额时停止。仅成功查询返回的空数组可计为零。记录命中上限及未覆盖范围，正式综述须核对分页、时间和来源覆盖。
