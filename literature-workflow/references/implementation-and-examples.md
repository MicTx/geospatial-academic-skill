# 可复跑的文献流程

从技能根目录执行。复制[配置](./example.json)到作者目录，按研究方案调整关键词、年份、字段与纳排条件。先在正反例上检查判据。使用新输出目录，保留旧版本。可运行的[实现](../../scripts/literature.py)仅依赖 Python 标准库。

## 本地导入

输入为 UTF-8 JSON 数组。每条记录有 title，可附 authors（字符串数组）、year、doi、url、journal、abstract、version、type、database 与原始标识。保留来源和原始题录。摘要须为字符串、`null` 或缺省。数组或对象须先从数据源提取可见正文，不能直接转成字符串筛选。配置与题录 JSON 的同一对象内不得重复使用同名键。下面两条是模拟数据，仅供检查。

```json
[
  {"title":"Urban heat island mapping by satellite","year":2021,"authors":["Li, A."],"abstract":"Landsat remote sensing"},
  {"title":"Coffee prices: an editorial","year":2022,"authors":["Wu, B."],"abstract":"Coffee markets"}
]
```

将样例保存为作者目录里的 `records.json`。把命令中的 `/work` 替换为该目录。

```sh
python3 -B scripts/literature.py --config literature-workflow/references/example.json --records /work/records.json --output /work/search-v1
```

预期初筛 1 条纳入、1 条排除。识别不全的记录单列为待核。网络检索仅在获准发送公开关键词时把 `--records /work/records.json` 换为 `--crossref`。默认每个检索式仅取首批，最多 50 条。不得据此宣称检索穷尽。其他数据库通过宿主授权导出或[提供检索函数](../../literature-search-loop/references/implementation.md)。

## 配置与核对

- `keywords.primary` 逐个查询，另与 `secondary` 各项组合。`search.databases` 指明来源，`delay` 控制间隔，`max_results` 控制每批上限。检索错误时停止，用新目录重试。
- `deduplication.title_threshold` 用于生成复核对。参见[去重](../../literature-deduplication/references/implementation-and-matching.md)和[筛选](../../literature-screening/references/implementation-and-scoring.md)。
- `report.json` 保存配置、检索记录、合并映射、待核对及筛选判定。回读并核对三组数量。原始数等于保留数加重复数，保留数等于纳入、排除、待核之和，导出数等于初筛纳入数。下标从 0 开始。
- `export.formats` 可选 json、csv、bibtex、ris。`included.*` 仅含初筛纳入项。CSV 以 `type` 标明出版类型，`container_title` 记录所在期刊、图书或会议录。BibTeX 和 RIS 按类型映射，书籍章节为 `incollection / CHAP`，会议论文为 `inproceedings / CPAPER`，期刊论文为 `article / JOUR`。未知类型使用 `misc / GEN` 并保留原类型。旧题录完全缺少类型但有 `journal` 时沿用期刊格式。检查题录与全文、版本和同一研究的多篇报告。未核实的 DOI、作者或结论不得直接写入论文。
- 验收时将配置、输入题录、脚本、报告与引用的输出注册为证据。重跑使用独立文件，说明检索时间窗口和局限。
