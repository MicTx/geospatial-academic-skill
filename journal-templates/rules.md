# journal-templates Rules

## 质量标准

### 模板完整性标准

| 模板要素 | 要求 | 优先级 |
|----------|------|--------|
| 标题 | 包含中英文双语（中文期刊） | 必须 |
| 摘要 | 符合字数限制，结构完整 | 必须 |
| 关键词 | 数量符合期刊要求 | 必须 |
| 正文部分 | 包含所有必需章节 | 必须 |
| 参考文献 | 格式完全符合期刊要求 | 必须 |
| 图表 | 清晰标注，在文中引用 | 必须 |
| 作者信息 | 完整且格式正确 | 必须 |
| 基金信息 | 列出所有资助项目 | 建议 |
| 数据声明 | 包含数据可用性声明 | 建议 |

### 格式符合性标准

| 格式要素 | 要求 | 优先级 |
|----------|------|--------|
| 语言类型 | 英文期刊用相应英语变体 | 必须 |
| 字数限制 | 严格控制在期刊限制内 | 必须 |
| 页面设置 | 符合期刊排版要求 | 必须 |
| 字体字号 | 按期刊指南设置 | 必须 |
| 行间距 | 通常双倍行距 | 必须 |
| 页边距 | 符合期刊要求 | 必须 |
| 行号 | 需要时添加行号 | 必须 |

### 参考文献标准

| 检查项 | 要求 | 优先级 |
|--------|------|--------|
| 引用格式 | 完全符合期刊引用规范 | 必须 |
| 完整性 | 所有引用文献均在参考文献中 | 必须 |
| 一致性 | 文中引用与参考文献对应 | 必须 |
| 时效性 | 包含足够近期文献 | 建议 |
| 数量 | 符合期刊要求（部分期刊限制） | 建议 |

---

## 禁止行为

### 绝对禁止

- 使用错误的期刊模板（投稿期刊与模板不匹配）
- 超过期刊规定的字数限制
- 缺少必需的章节（如Introduction、Methodology等）
- 参考文献格式错误或不完整
- 图表质量不符合要求（低于300 dpi）
- 忽略期刊的特殊要求（如图形摘要、Highlights等）
- 混用不同语言的模板格式
- 缺少作者声明或利益冲突声明

### 不推荐行为

- 使用过时的期刊模板（未更新到最新要求）
- 模板中包含占位符未替换
- 图表未在正文中引用
- 关键词数量超出或不足期刊要求
- 摘要字数超出限制范围
- 忽略语言变体要求（如美式英语vs英式英语）
- 缺少数据可用性声明或代码可用性声明

---

## 必做检查

### 选择模板前检查

- [ ] 确认目标期刊的准确名称和缩写
- [ ] 查阅期刊最新的投稿指南（Author Guidelines）
- [ ] 确认期刊的影响因子和主题范围是否匹配
- [ ] 检查期刊的开放获取政策和费用
- [ ] 确认期刊的字数限制和特殊要求
- [ ] 验证期刊的参考文献格式要求
- [ ] 确认是否需要图形摘要、Highlights等特殊材料
- [ ] 检查期刊的审稿周期和出版速度

### 填写模板中检查

- [ ] 替换所有占位符为实际内容
- [ ] 检查标题格式是否符合期刊要求
- [ ] 验证摘要字数在规定范围内
- [ ] 确认关键词数量符合期刊要求
- [ ] 检查所有必需章节是否完整
- [ ] 验证正文内容字数不超过限制
- [ ] 检查图表分辨率是否达到300 dpi
- [ ] 确认所有图表在正文中均有引用
- [ ] 验证作者信息完整且格式正确
- [ ] 检查参考文献格式完全符合期刊规范
- [ ] 确认语言变体（美式/英式英语）正确
- [ ] 检查行号、页边距等排版要求
- [ ] 确认包含所有必需的声明文件

### 提交前检查

- [ ] 最终检查字数是否在限制内
- [ ] 逐一验证参考文献格式准确性
- [ ] 检查所有图表清晰度和标注
- [ ] 确认作者排序和贡献声明
- [ ] 验证基金信息完整
- [ ] 检查数据可用性声明是否包含
- [ ] 确认代码可用性声明（如适用）
- [ ] 检查利益冲突声明
- [ ] 验证Cover Letter是否包含必要信息
- [ ] 确认推荐审稿人信息（如需要）
- [ ] 检查文件命名和格式要求
- [ ] 最终全文拼写和语法检查

---

## 输出格式规范

### 英文期刊模板标准结构

```json
{
  "journal_template": {
    "journal_name": "期刊全名",
    "journal_abbreviation": "期刊缩写",
    "language_variant": "American/British",
    "word_limits": {
      "main_text": 8000,
      "abstract_min": 250,
      "abstract_max": 400
    },
    "required_sections": [
      "Introduction",
      "Study Area",
      "Methodology",
      "Results",
      "Discussion",
      "Conclusion"
    ],
    "special_requirements": {
      "graphical_abstract": true,
      "highlights": true,
      "author_declaration": true,
      "data_availability": true,
      "cover_letter": false,
      "reviewers_suggested": 3
    },
    "formatting": {
      "line_spacing": "double",
      "line_numbers": true,
      "figure_resolution": "300 dpi",
      "table_placement": "embedded"
    },
    "reference_style": "Elsevier"
  }
}
```

### 中文期刊模板标准结构

```json
{
  "journal_template": {
    "journal_name": "期刊全名",
    "journal_type": "核心期刊/EI/CSSCI",
    "language": "中文",
    "bilingual": true,
    "word_limits": {
      "main_text_min": 8000,
      "main_text_max": 10000,
      "abstract_chinese": "300-500",
      "abstract_english": 250
    },
    "required_sections": [
      "引言",
      "研究区与数据",
      "方法",
      "结果与分析",
      "讨论",
      "结论"
    ],
    "special_requirements": {
      "bilingual_abstract": true,
      "fund_projects": true,
      "doi_required": true,
      "graphical_abstract": false
    },
    "reference_style": "GB/T 7714"
  }
}
```

### 常见期刊格式对照表

| 期刊类型 | 语言 | 字数限制 | 摘要字数 | 关键词数 | 参考文献格式 |
|----------|------|----------|----------|----------|--------------|
| ISPRS | 英式英语 | 8000 | 250-400 | 5-7 | Elsevier |
| RSE | 美式英语 | 8000 | 250-350 | 5-7 | Elsevier |
| IEEE TGARS | 美式英语 | 8000 | 150-200 | IEEE标准 | IEEE |
| IJGIS | 美式英语 | 8000 | 200-300 | 5-7 | Harvard |
| Remote Sensing | 美式英语 | 15000 | 200-300 | 5-10 | MDPI |
| 遥感学报 | 中文 | 8000-10000 | 300-500 | 5-8 | GB/T 7714 |
| 地理学报 | 中文 | 10000-15000 | 300-500 | 5-8 | GB/T 7714 |

---

## 特殊要求说明

### 图形摘要规范

| 期刊 | 要求 | 尺寸 | 格式 |
|------|------|------|------|
| ISPRS | 必须包含 | 5.5x5.5 cm | TIFF/PNG |
| RSE | 可选 | 5.5x5.5 cm | TIFF/PNG |
| Remote Sensing | 必须包含 | 5.5x5.5 cm | TIFF/PNG |
| IEEE TGARS | 不需要 | - | - |
| IJGIS | 不需要 | - | - |

### Highlights规范

| 期刊 | 数量 | 字数 | 格式 |
|------|------|------|------|
| ISPRS | 3-5条 | 每条≤85字符 | 无需标点 |
| RSE | 3-5条 | 每条≤85字符 | 无需标点 |
| Remote Sensing | 3-5条 | 每条≤85字符 | 无需标点 |
| IEEE TGARS | 不需要 | - | - |
| IJGIS | 不需要 | - | - |

### 作者贡献声明格式

```
Author A: Conceptualization, Methodology, Writing - Original Draft
Author B: Data curation, Formal analysis, Investigation
Author C: Supervision, Project administration, Funding acquisition
Author D: Writing - Review & Editing, Visualization
```

### 数据可用性声明格式

```
"The data used in this study are available from the corresponding author upon reasonable request."

或

"The data are publicly available from [source] at [URL], accessed in [year]."

或

"The datasets generated and/or analysed during the current study are available in the [repository name] repository, [persistent identifier]."
```
