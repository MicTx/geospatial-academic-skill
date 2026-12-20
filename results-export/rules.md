# results-export Rules

## 质量标准

### 格式正确性标准

| 格式类型 | 验证要求 | 优先级 |
|----------|----------|--------|
| JSON | 符合JSON Schema，UTF-8编码，ensure_ascii=False | 必须 |
| CSV | 标题行完整，特殊字符正确转义，字段分隔符一致 | 必须 |
| BibTeX | 条目类型正确，特殊字符转义，citation key唯一 | 必须 |
| RIS | 类型映射正确，字段映射完整，ER结束符正确 | 必须 |
| Excel | 列标题清晰，数据类型正确，多sheet命名规范 | 必须 |
| Markdown | 链接格式正确，特殊字符转义，层级结构清晰 | 必须 |

### 数据完整性标准

| 检查项 | 要求 | 优先级 |
|--------|------|--------|
| 记录数量 | 导出前后记录数一致 | 必须 |
| 必填字段 | title、authors、year、source不得为空 | 必须 |
| 可选字段 | 允许空值但字段存在 | 建议 |
| 字符编码 | 统一使用UTF-8编码 | 必须 |

### 元数据完整性标准

| 元数据类型 | 必需字段 | 优先级 |
|-----------|----------|--------|
| 基本元数据 | title、authors、year | 必须 |
| 来源元数据 | journal、volume、issue、pages | 必须 |
| 标识符元数据 | doi、url、pmid | 建议 |
| 内容元数据 | abstract、keywords | 建议 |

---

## 禁止行为

### 绝对禁止

- 导出过程中丢失任何文献记录
- 导出格式不符合目标软件规范
- 字符编码错误导致乱码
- 特殊字符未转义导致格式破坏
- 必填字段（title、authors、year）缺失
- 覆盖已存在的导出文件而未备份
- 导出前未验证数据完整性

### 不推荐行为

- 仅导出部分字段（需用户明确要求）
- 跳过格式验证步骤
- 使用非UTF-8编码
- 导出时忽略警告信息
- 不生成导出日志或报告
- 跳过元数据填充

---

## 必做检查

### 导出前检查

- [ ] 验证所有文献记录的基本字段完整性
- [ ] 检查字符编码（统一UTF-8）
- [ ] 确认目标格式规范（JSON Schema、BibTeX语法等）
- [ ] 验证DOI、URL等标识符格式正确性
- [ ] 检查特殊字符（&、%、$、#、_、{、}）列表
- [ ] 备份已存在的导出文件
- [ ] 确认输出目录存在且可写

### 导出中检查

- [ ] 实时监控导出进度
- [ ] 记录每个文献的导出状态（成功/失败/警告）
- [ ] 验证记录数一致性
- [ ] 检查字段映射完整性
- [ ] 处理特殊字符转义
- [ ] 验证citation key唯一性（BibTeX）
- [ ] 生成导出日志

### 导出后检查

- [ ] 打开导出文件验证格式正确性
- [ ] 抽样验证至少3-5条记录的完整性
- [ ] 检查特殊字符显示正常
- [ ] 验证在目标软件中可正确导入（如Zotero、EndNote）
- [ ] 对比导出前后记录数量
- [ ] 生成导出报告
- [ ] 验证文件编码（UTF-8）

---

## 输出格式规范

### JSON格式规范

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "object",
    "required": ["title", "authors", "year", "source"],
    "properties": {
      "title": { "type": "string", "minLength": 1 },
      "authors": { "type": "array", "items": { "type": "string" } },
      "year": { "type": "integer", "minimum": 1900 },
      "journal": { "type": "string" },
      "volume": { "type": "string" },
      "issue": { "type": "string" },
      "pages": { "type": "string" },
      "doi": { "type": "string", "pattern": "^10\\..+" },
      "url": { "type": "string", "format": "uri" },
      "abstract": { "type": "string" },
      "keywords": { "type": "array", "items": { "type": "string" } },
      "source": { "type": "string" }
    }
  }
}
```

### CSV格式规范

| 字段 | 格式要求 | 示例 |
|------|----------|------|
| title | 文本，逗号需用双引号包裹 | "Title, with comma" |
| authors | 分号分隔 | "Author1; Author2; Author3" |
| year | 四位数字 | 2024 |
| journal | 文本 | Nature |
| volume | 文本 | 123 |
| issue | 文本 | 4 |
| pages | 文本 | 100-120 |
| doi | 10.xxxx/xxxx | 10.1038/nature12345 |
| url | 完整URL | https://doi.org/... |
| abstract | 文本，换行符需转义 | "Abstract text" |
| keywords | 分号分隔 | "keyword1; keyword2; keyword3" |
| source | 文本 | arXiv |

### BibTeX格式规范

```
@article{author2024titlekey,
  title = {Paper Title},
  author = {Author1 and Author2 and Author3},
  journal = {Journal Name},
  year = {2024},
  volume = {123},
  number = {4},
  pages = {100--120},
  doi = {10.1038/nature12345},
  url = {https://doi.org/10.1038/nature12345},
  abstract = {Abstract text...},
  keywords = {keyword1, keyword2}
}
```

### RIS格式规范

```
TY  - JOUR
TI  - Paper Title
AU  - Author1
AU  - Author2
PY  - 2024
JO  - Journal Name
VL  - 123
IS  - 4
SP  - 100
EP  - 120
DO  - 10.1038/nature12345
AB  - Abstract text...
KW  - keyword1
KW  - keyword2
ER  -
```

### Excel格式规范

| Sheet名称 | 内容 | 列要求 |
|-----------|------|--------|
| Papers | 所有文献数据 | 包含所有字段，列标题清晰 |
| By Year | 按年份统计 | year、count列 |
| By Journal | 按期刊统计 | journal、count列 |
| By Keywords | 按关键词统计 | Keyword、Count列 |

### Markdown格式规范

```markdown
# Literature Database

## 1. Paper Title

**Authors:** Author1, Author2, Author3

**Published:** Journal Name (2024)

**DOI:** [10.1038/nature12345](https://doi.org/10.1038/nature12345)

**Abstract:** Abstract text...

**Keywords:** keyword1, keyword2, keyword3

---
```

---

## 导出报告格式

```json
{
  "export_report": {
    "timestamp": "2024-03-05T10:30:00Z",
    "format": "json",
    "output_file": "/path/to/export.json",
    "source_count": 100,
    "exported_count": 100,
    "failed_count": 0,
    "warnings": 0,
    "validation": {
      "format_valid": true,
      "encoding_valid": true,
      "completeness_check": "passed"
    },
    "fields_exported": [
      "title", "authors", "year", "journal", 
      "volume", "issue", "pages", "doi", 
      "url", "abstract", "keywords", "source"
    ]
  }
}
```

---

## 特殊处理

### 特殊字符转义

| 字符 | BibTeX | JSON | 其他 |
|------|--------|------|------|
| & | `\&` | `&` | `&` |
| % | `\%` | `%` | `%` |
| $ | `\$` | `$` | `$` |
| # | `\#` | `#` | `#` |
| _ | `\_` | `_` | `_` |
| { | `\{` | `{` | `{` |
| } | `\}` | `}` | `}` |

### 空值处理策略

| 字段 | 空值处理 | 格式 |
|------|----------|------|
| title | 不允许空 | N/A |
| authors | 不允许空 | N/A |
| year | 不允许空 | N/A |
| journal | 允许空 | 空字符串 |
| volume | 允许空 | 空字符串 |
| issue | 允许空 | 空字符串 |
| pages | 允许空 | 空字符串 |
| doi | 允许空 | 空字符串 |
| url | 允许空 | 空字符串 |
| abstract | 允许空 | 空字符串 |
| keywords | 允许空 | 空数组 |

### 文件命名规范

| 格式 | 命名规则 | 示例 |
|------|----------|------|
| JSON | `{query}_{date}.json` | `machine_learning_20240305.json` |
| CSV | `{query}_{date}.csv` | `machine_learning_20240305.csv` |
| BibTeX | `{query}_{date}.bib` | `machine_learning_20240305.bib` |
| RIS | `{query}_{date}.ris` | `machine_learning_20240305.ris` |
| Excel | `{query}_{date}.xlsx` | `machine_learning_20240305.xlsx` |
| Markdown | `{query}_{date}.md` | `machine_learning_20240305.md` |
