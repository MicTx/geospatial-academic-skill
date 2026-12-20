# literature-workflow Rules

## 质量标准

### 工作流完整性标准

| 阶段 | 输入要求 | 输出要求 | 优先级 |
|------|----------|----------|--------|
| 搜索配置 | 主题、关键词、数据库列表 | 搜索策略文档 | 必须 |
| 文献搜索 | 搜索策略 | 原始文献列表（含元数据） | 必须 |
| 文献去重 | 原始文献列表 | 去重后的文献列表、去重报告 | 必须 |
| 文献筛选 | 去重后文献、筛选标准 | 符合标准的文献列表、筛选报告 | 必须 |
| 结果导出 | 筛选后文献 | 多格式导出文件、汇总报告 | 必须 |

### 数据质量标准

| 数据项 | 要求 | 优先级 |
|--------|------|--------|
| 文献标题 | 完整、无重复、格式统一 | 必须 |
| 作者信息 | 姓名完整、格式一致 | 必须 |
| 发表年份 | 有效年份范围、数字格式 | 必须 |
| DOI/URL | 可访问链接、格式正确 | 必须 |
| 摘要 | 完整文本、编码正确 | 建议 |
| 关键词 | 标准化、与主题相关 | 建议 |

### 性能标准

| 指标 | 要求 | 优先级 |
|------|------|--------|
| 搜索延迟 | ≥5秒（遵守API限制） | 必须 |
| 去重准确率 | ≥95% | 必须 |
| 筛选召回率 | ≥80% | 必须 |
| 工作流完成时间 | 根据文献量合理 | 建议 |
| 内存使用 | 不超过系统限制 | 建议 |

---

## 禁止行为

### 绝对禁止

- 跳过工作流中的任何阶段
- 不记录每个阶段的执行状态
- 不验证输入参数直接执行
- 在单个提交中完成多个阶段
- 删除中间结果和日志
- 忽略错误继续执行
- 修改原始输入数据
- 不保存检查点直接运行长时间任务

### 不推荐行为

- 使用过于宽泛的关键词
- 同时搜索多个数据库（应按顺序）
- 不设置合理的延迟参数
- 省略人工审查步骤
- 仅导出单一格式
- 不保存中间结果
- 不监控执行进度

---

## 必做检查

### 启动前检查

- [ ] 验证工作流配置参数完整性
- [ ] 确认关键词和数据库选择合理
- [ ] 检查输出目录存在且有写入权限
- [ ] 设置合理的延迟和超时参数
- [ ] 准备检查点文件路径
- [ ] 确认导出格式支持
- [ ] 测试数据库连接性（如适用）

### 执行中检查

- [ ] 监控每个阶段的执行状态
- [ ] 记录每阶段的开始和结束时间
- [ ] 验证每阶段的输入输出数据完整性
- [ ] 检查错误日志和异常信息
- [ ] 定期保存检查点
- [ ] 验证中间结果数量合理性
- [ ] 记录每个决策的依据

### 完成后检查

- [ ] 验证所有阶段成功完成
- [ ] 检查最终结果数量合理性
- [ ] 验证导出文件格式正确
- [ ] 生成完整的工作流报告
- [ ] 检查去重率和筛选率在合理范围
- [ ] 抽查最终结果准确性
- [ ] 归档所有中间结果和日志
- [ ] 清理临时文件

---

## 输出格式规范

### 工作流配置格式

```json
{
  "workflow_config": {
    "research_topic": "string",
    "keywords": {
      "primary": ["string"],
      "secondary": ["string"],
      "exclude": ["string"]
    },
    "search": {
      "databases": ["google_scholar", "wos", "scopus"],
      "delay": 5,
      "max_results": 100,
      "year_range": [2015, 2024]
    },
    "deduplication": {
      "method": "smart",
      "title_threshold": 0.85,
      "combined_threshold": 0.8
    },
    "screening": {
      "inclusion_criteria": [
        {
          "name": "string",
          "keywords": ["string"]
        }
      ],
      "exclusion_criteria": [
        {
          "name": "string",
          "keywords": ["string"]
        }
      ],
      "relevance_threshold": 0.5
    },
    "export": {
      "formats": ["json", "csv", "bibtex", "ris"],
      "include_metadata": true,
      "zotero_upload": false
    }
  }
}
```

### 阶段输出格式

#### 搜索阶段输出

```json
{
  "search_results": {
    "papers": [
      {
        "id": "string",
        "title": "string",
        "authors": ["string"],
        "year": 2024,
        "doi": "string",
        "url": "string",
        "abstract": "string",
        "keywords": ["string"],
        "source": "google_scholar",
        "timestamp": "2024-01-01T00:00:00"
      }
    ],
    "search_metadata": {
      "keywords_used": ["string"],
      "databases_searched": ["string"],
      "total_results": 100,
      "search_duration": 300
    }
  }
}
```

#### 去重阶段输出

```json
{
  "deduplication_results": {
    "unique_papers": [
      {
        "id": "string",
        "title": "string",
        "authors": ["string"],
        "year": 2024,
        "doi": "string",
        "url": "string"
      }
    ],
    "deduplication_report": {
      "original_count": 500,
      "unique_count": 420,
      "duplicate_count": 80,
      "deduplication_rate": 0.16,
      "method_used": "smart",
      "duplicate_groups": [
        {
          "group_id": 1,
          "representative": "paper_id_1",
          "duplicates": ["paper_id_2", "paper_id_3"],
          "match_type": "doi"
        }
      ]
    }
  }
}
```

#### 筛选阶段输出

```json
{
  "screening_results": {
    "included_papers": [
      {
        "id": "string",
        "title": "string",
        "authors": ["string"],
        "year": 2024,
        "relevance_score": 0.85,
        "screening_notes": "string"
      }
    ],
    "screening_report": {
      "total_screened": 420,
      "included_count": 150,
      "excluded_count": 270,
      "inclusion_rate": 0.357,
      "criteria_applied": [
        {
          "name": "topic",
          "matched_count": 200,
          "excluded_count": 220
        }
      ]
    }
  }
}
```

#### 导出阶段输出

```json
{
  "export_results": {
    "files_exported": [
      {
        "format": "json",
        "filepath": "/path/to/literature_results.json",
        "record_count": 150,
        "file_size": 102400
      },
      {
        "format": "csv",
        "filepath": "/path/to/literature_results.csv",
        "record_count": 150,
        "file_size": 51200
      }
    ],
    "export_metadata": {
      "timestamp": "2024-01-01T00:00:00",
      "formats": ["json", "csv", "bibtex", "ris"],
      "total_files": 4
    }
  }
}
```

### 最终工作流报告格式

```json
{
  "workflow_report": {
    "metadata": {
      "topic": "string",
      "start_time": "2024-01-01T00:00:00",
      "end_time": "2024-01-01T01:00:00",
      "total_duration": 3600,
      "steps_completed": ["search", "deduplication", "screening", "export"]
    },
    "statistics": {
      "search_results": 500,
      "unique_after_dedup": 420,
      "final_screened": 150,
      "deduplication_rate": 0.16,
      "inclusion_rate": 0.357
    },
    "configuration": {
      "databases_used": ["google_scholar", "wos"],
      "keywords_count": 10,
      "export_formats": ["json", "csv", "bibtex"]
    },
    "quality_metrics": {
      "data_completeness": 0.95,
      "deduplication_accuracy": 0.97,
      "screening_recall": 0.82
    },
    "output_files": [
      "/path/to/literature_results.json",
      "/path/to/literature_results.csv",
      "/path/to/literature.bib",
      "/path/to/literature.ris"
    ],
    "checkpoint_file": "/path/to/workflow_checkpoint.json"
  }
}
```

---

## 中间结果追溯

### 检查点格式

```json
{
  "checkpoint": {
    "timestamp": "2024-01-01T00:30:00",
    "last_completed_step": "screening",
    "progress_percentage": 75,
    "saved_data": {
      "search_results": "/path/to/search_results.json",
      "deduplication_results": "/path/to/deduplication_results.json",
      "screening_results": "/path/to/screening_results.json"
    },
    "configuration": {
      "research_topic": "string",
      "current_state": "screening"
    }
  }
}
```

### 日志记录格式

```json
{
  "workflow_log": {
    "entries": [
      {
        "timestamp": "2024-01-01T00:00:00",
        "level": "INFO",
        "step": "search",
        "message": "Started literature search",
        "details": {
          "keywords": ["string"],
          "databases": ["string"]
        }
      },
      {
        "timestamp": "2024-01-01T00:05:00",
        "level": "INFO",
        "step": "search",
        "message": "Search completed",
        "details": {
          "results_count": 500,
          "duration": 300
        }
      }
    ]
  }
}
```

---

## 错误处理规范

### 错误分类

| 错误类型 | 处理策略 | 是否继续 |
|----------|----------|----------|
| 网络连接错误 | 重试3次，间隔递增 | 否 |
| API限流 | 等待延迟时间后继续 | 是 |
| 数据解析错误 | 记录日志，跳过该条目 | 是 |
| 磁盘空间不足 | 清理临时文件后重试 | 否 |
| 配置参数错误 | 提示用户修正后重试 | 否 |

### 错误恢复

```json
{
  "error_recovery": {
    "error_type": "network_timeout",
    "occurred_at": "2024-01-01T00:10:00",
    "step": "search",
    "attempt": 2,
    "max_attempts": 3,
    "recovery_action": "retry_with_backoff",
    "backoff_delay": 10,
    "checkpoint_saved": true,
    "can_continue": true
  }
}
```
