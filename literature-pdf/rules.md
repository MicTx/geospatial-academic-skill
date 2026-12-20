# literature-pdf Rules

## 质量标准

### 提取准确性标准

| 提取项 | 准确率要求 | 优先级 | 说明 |
|--------|------------|--------|------|
| 文本提取完整性 | ≥95% | 必须 | 保留原文内容 |
| 标题提取准确性 | ≥95% | 必须 | 识别论文标题 |
| 作者提取准确性 | ≥90% | 必须 | 识别所有作者 |
| DOI提取准确性 | ≥98% | 必须 | DOI格式验证 |
| 摘要提取准确性 | ≥90% | 必须 | 完整摘要内容 |
| 参考文献提取 | ≥85% | 必须 | 数量和格式 |
| 表格提取准确性 | ≥80% | 建议 | 结构保留 |
| 段落结构保留 | ≥90% | 必须 | 章节层次 |

### 文本质量要求

| 质量指标 | 要求 | 优先级 |
|----------|------|--------|
| 特殊字符处理 | 正确编码UTF-8 | 必须 |
| 换行符规范化 | 统一为\n | 必须 |
| 空格规范化 | 去除多余空格 | 必须 |
| 页眉页脚处理 | 正确过滤 | 必须 |
| 分栏文本处理 | 正确拼接 | 必须 |

---

## 禁止行为

### 绝对禁止

- 不记录提取错误和失败原因
- 跳过文件完整性验证
- 忽略编码错误继续处理
- 删除原始PDF文件
- 修改提取结果以通过验证
- 不验证输出格式就直接提交
- 忽略PDF密码保护文件

### 不推荐行为

- 仅使用单一PDF解析库
- 不处理扫描版PDF（OCR）
- 忽略元数据缺失警告
- 不验证DOI格式有效性
- 跳过参考文献格式验证
- 不处理特殊字符（数学符号、公式）
- 提取后不进行二次验证

---

## 必做检查

### 处理前检查

- [ ] 验证PDF文件完整性（文件大小、格式）
- [ ] 检查文件是否可读（非加密/损坏）
- [ ] 检查PDF版本兼容性
- [ ] 验证输出目录存在且可写
- [ ] 预估处理时间（页数、复杂度）
- [ ] 备份原始PDF文件
- [ ] 检查可用磁盘空间

### 处理中检查

- [ ] 监控内存使用（防止内存溢出）
- [ ] 记录每页处理状态
- [ ] 检测并记录编码问题
- [ ] 验证元数据提取进度
- [ ] 处理中断时保存中间结果
- [ ] 记录异常和错误详情
- [ ] 处理超时保护（单文件限时）

### 处理后检查

- [ ] 验证文本提取完整性（与原页数对比）
- [ ] 验证元数据格式（标题、作者、DOI）
- [ ] 验证JSON输出Schema合规性
- [ ] 检查参考文献数量合理性
- [ ] 验证特殊字符正确显示
- [ ] 生成处理报告（成功/失败统计）
- [ ] 抽查提取结果准确性

---

## 输出格式规范

### JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": [
    "pdf_info",
    "metadata",
    "text_content",
    "references",
    "extraction_stats"
  ],
  "properties": {
    "pdf_info": {
      "type": "object",
      "description": "PDF文件基本信息",
      "required": ["file_name", "page_count", "file_size"],
      "properties": {
        "file_name": {"type": "string"},
        "page_count": {"type": "integer"},
        "file_size": {"type": "integer"},
        "pdf_version": {"type": "string"},
        "is_encrypted": {"type": "boolean"}
      }
    },
    "metadata": {
      "type": "object",
      "description": "论文元数据",
      "required": ["title"],
      "properties": {
        "title": {
          "type": "string",
          "minLength": 10
        },
        "authors": {
          "type": "array",
          "items": {"type": "string"}
        },
        "doi": {
          "type": "string",
          "pattern": "^10\\..+"
        },
        "year": {
          "type": "string",
          "pattern": "^(19|20)\\d{2}$"
        },
        "abstract": {
          "type": "string",
          "maxLength": 5000
        },
        "keywords": {
          "type": "array",
          "items": {"type": "string"}
        }
      }
    },
    "text_content": {
      "type": "object",
      "description": "文本内容",
      "required": ["full_text"],
      "properties": {
        "full_text": {"type": "string"},
        "sections": {
          "type": "object",
          "properties": {
            "abstract": {"type": "string"},
            "introduction": {"type": "string"},
            "methodology": {"type": "string"},
            "results": {"type": "string"},
            "discussion": {"type": "string"},
            "conclusion": {"type": "string"},
            "references": {"type": "string"}
          }
        }
      }
    },
    "references": {
      "type": "array",
      "description": "参考文献列表",
      "items": {
        "type": "object",
        "properties": {
          "number": {"type": "integer"},
          "text": {"type": "string"},
          "authors": {"type": "string"},
          "year": {"type": "string"},
          "title": {"type": "string"},
          "doi": {"type": "string"}
        }
      }
    },
    "extraction_stats": {
      "type": "object",
      "description": "提取统计信息",
      "required": ["extraction_time", "text_length", "word_count"],
      "properties": {
        "extraction_time": {"type": "number"},
        "text_length": {"type": "integer"},
        "word_count": {"type": "integer"},
        "reference_count": {"type": "integer"},
        "table_count": {"type": "integer"},
        "warnings": {
          "type": "array",
          "items": {"type": "string"}
        },
        "errors": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "type": {"type": "string"},
              "message": {"type": "string"},
              "page": {"type": "integer"}
            }
          }
        }
      }
    }
  }
}
```

### 批处理报告格式

```json
{
  "batch_report": {
    "total_files": 100,
    "successful": 95,
    "failed": 5,
    "processing_time": 3600.5,
    "results": [
      {
        "file": "paper1.pdf",
        "status": "success",
        "pages": 15,
        "text_length": 45000,
        "reference_count": 42
      }
    ],
    "errors": [
      {
        "file": "paper6.pdf",
        "error": "Encrypted PDF",
        "action": "skipped"
      }
    ]
  }
}
```

---

## 特殊处理

### 特殊PDF类型处理

| PDF类型 | 处理策略 | 优先级 |
|---------|----------|--------|
| 扫描版PDF | 调用OCR识别 | 建议 |
| 加密PDF | 记录错误跳过 | 必须 |
| 多栏排版 | 智能拼接 | 必须 |
| 包含公式 | 保留LaTeX格式 | 建议 |
| 双面扫描 | 去除空白页 | 建议 |
| 超大文件(>100MB) | 分块处理 | 必须 |

### 元数据特殊规则

| 情况 | 处理规则 |
|------|----------|
| 多个DOI | 优先选择期刊DOI |
| 作者过多 | 保留前10个+et al |
| 标题过长 | 截断至500字符 |
| 年份缺失 | 根据DOI推断 |
| 摘要多语言 | 保留英文摘要 |

### 参考文献特殊处理

| 参考文献特征 | 处理策略 |
|--------------|----------|
| 格式不统一 | 标准化为统一格式 |
| 缺少DOI | 记录缺失警告 |
| 重复引用 | 保留第一次引用 |
| 网络链接 | 验证可访问性 |

### 质量控制指标

| 指标 | 合格标准 | 处理方式 |
|------|----------|----------|
| 文本提取率 | <95% | 标记需人工审核 |
| 元数据缺失 | >3项缺失 | 返回错误 |
| 参考文献数 | <5或>200 | 标记需验证 |
| 特殊字符错误 | >1% | 重新编码处理 |

---

## 错误处理

### 错误分类

| 错误类型 | 严重级别 | 处理方式 |
|----------|----------|----------|
| 文件损坏 | 严重 | 记录错误，跳过 |
| 密码保护 | 严重 | 记录错误，跳过 |
| 内存溢出 | 严重 | 记录错误，重试 |
| 编码错误 | 警告 | 尝试替代编码 |
| 元数据缺失 | 警告 | 继续处理，标记 |
| 格式异常 | 信息 | 记录警告 |

### 恢复策略

| 失败场景 | 恢复方式 |
|----------|----------|
| 单文件处理失败 | 跳过，继续处理其他文件 |
| 批处理中断 | 从断点继续 |
| 内存不足 | 减少并发数 |
| 磁盘空间不足 | 清理临时文件后重试 |
