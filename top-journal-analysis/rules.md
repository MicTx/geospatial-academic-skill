# Top Journal Analysis Rules

## 质量标准

### 数据来源可靠性

| 数据类型 | 可靠性要求 | 优先级 |
|---------|-----------|--------|
| 期刊影响因子 | 官方JCR数据 | 必须 |
| 引用数据 | Web of Science/Scopus | 必须 |
| 论文全文 | 官方期刊网站 | 必须 |
| 作者信息 | ORCID/官方机构 | 必须 |
| 发表时间 | 官方发表记录 | 必须 |

### 分析方法科学性

| 分析维度 | 要求 | 优先级 |
|---------|------|--------|
| 样本选择 | 随机抽样+代表性验证 | 必须 |
| 统计方法 | 适用性验证+显著性检验 | 必须 |
| 对比基准 | 同期同领域平均水平 | 必须 |
| 趋势分析 | 时间窗口≥5年 | 必须 |
| 归因分析 | 多因素验证+排除法 | 必须 |

### 结论客观性

| 结论类型 | 要求 | 优先级 |
|---------|------|--------|
| 成功因素 | 数据支撑+交叉验证 | 必须 |
| 写作建议 | 样本统计+例外说明 | 必须 |
| 期刊偏好 | 多期验证+编辑声明 | 必须 |
| 趋势预测 | 历史数据+不确定性标注 | 建议 |
| 方法评价 | 定量指标+定性补充 | 必须 |

### 顶刊识别标准

| 期刊层级 | 识别标准 | 优先级 |
|---------|---------|--------|
| 顶级全球期刊 | IF≥40, Nature/Science | 必须 |
| 高影响力期刊 | IF≥15, Nature子刊 | 必须 |
| 精英专业期刊 | IF≥8, 领域前三 | 必须 |
| 主要期刊 | IF≥5, 领域前十 | 必须 |
| 区域性期刊 | IF≥3, 区域影响 | 建议 |

---

## 禁止行为

### 绝对禁止

- 伪造或篡改数据
- 选择性报告成功案例
- 忽略与研究假设相悖的案例
- 主观臆断因果关系
- 使用未经验证的方法
- 夸大研究结论
- 引用不存在的文献
- 歧视性或偏见性分析
- 违反学术道德的行为

### 不推荐行为

- 仅分析单一期刊
- 样本量<30篇
- 忽略时间变化趋势
- 混淆相关性与因果性
- 过度概括特定领域发现
- 未标注研究局限性
- 忽略学科差异
- 使用过时的影响因子

---

## 必做检查

### 分析前检查

- [ ] 验证数据来源的权威性
- [ ] 确认样本选择的代表性
- [ ] 检查数据的完整性和一致性
- [ ] 验证期刊分类标准
- [ ] 准备分析方法论文档
- [ ] 设定分析时间窗口
- [ ] 确认样本量满足统计要求

### 分析中检查

- [ ] 记录每个分析步骤
- [ ] 验证统计方法的适用性
- [ ] 进行交叉验证
- [ ] 检查异常值处理
- [ ] 标注不确定性
- [ ] 对比不同方法的结果
- [ ] 记录发现的例外情况

### 分析后检查

- [ ] 验证结论的数据支撑
- [ ] 评估结论的普适性
- [ ] 识别研究局限性
- [ ] 客观评估分析质量
- [ ] 同行评审分析结果
- [ ] 准备透明度报告
- [ ] 记录未来改进方向

---

## 输出格式规范

### 顶刊分析报告格式

```json
{
  "journal_analysis_report": {
    "metadata": {
      "report_id": "TJA-2024-001",
      "analysis_date": "2024-03-15",
      "analyst": "AI System",
      "version": "1.0"
    },
    "journal_profile": {
      "journal_name": "Remote Sensing of Environment",
      "issn": "0034-4257",
      "publisher": "Elsevier",
      "impact_factor": 13.5,
      "jcr_quartile": "Q1",
      "acceptance_rate": 0.18,
      "time_to_publication": "6-12 months"
    },
    "sample_info": {
      "total_papers_analyzed": 150,
      "time_range": "2019-2023",
      "selection_criteria": "top-cited papers",
      "citation_threshold": 50
    },
    "structural_patterns": {
      "typical_word_count": 8000,
      "section_distribution": {
        "introduction": 0.15,
        "methods": 0.35,
        "results": 0.30,
        "discussion": 0.15,
        "conclusion": 0.05
      },
      "figure_count_range": [6, 10],
      "reference_count_range": [60, 100]
    },
    "success_factors": {
      "factor_1": {
        "name": "methodological_rigor",
        "frequency": 0.95,
        "confidence": "high",
        "examples": ["comprehensive validation", "multi-source data"]
      },
      "factor_2": {
        "name": "novelty",
        "frequency": 0.80,
        "confidence": "high",
        "examples": ["new algorithms", "innovative framework"]
      }
    },
    "writing_patterns": {
      "title_templates": [
        "[Method] for [Application]: A [Approach] approach",
        "Improved [Method] using [Data] for [Target]"
      ],
      "abstract_structure": {
        "context": "1-2 sentences",
        "problem": "1-2 sentences",
        "methods": "2-3 sentences",
        "results": "3-4 sentences",
        "significance": "1-2 sentences"
      },
      "introduction_flow": [
        "broad_context",
        "specific_problem",
        "literature_gap",
        "objectives"
      ]
    },
    "statistical_insights": {
      "common_topics": {
        "climate_change": 0.35,
        "urban_analysis": 0.28,
        "agriculture": 0.20,
        "ecosystem": 0.17
      },
      "data_sources": {
        "landsat": 0.40,
        "sentinel": 0.30,
        "modis": 0.20,
        "other": 0.10
      },
      "methods_distribution": {
        "machine_learning": 0.45,
        "time_series": 0.25,
        "classification": 0.20,
        "other": 0.10
      }
    },
    "limitations": [
      "Sample limited to top-cited papers",
      "Time range may not capture recent trends",
      "English-only papers analyzed"
    ],
    "recommendations": {
      "for_authors": [
        "Emphasize methodological rigor",
        "Include comprehensive validation",
        "Use multi-source data when possible"
      ],
      "for_researchers": [
        "Focus on climate-related topics",
        "Apply machine learning methods",
        "Validate with multiple datasets"
      ]
    },
    "quality_assessment": {
      "data_reliability": "high",
      "method_rigor": "high",
      "objectivity": "high",
      "reproducibility": "high",
      "overall_quality": "high"
    }
  }
}
```

---

## 特殊处理

### 不同期刊层级的分析重点

| 期刊层级 | 分析重点 | 特殊要求 |
|---------|---------|---------|
| Nature/Science | 故事性、影响力 | 限制样本至前50篇 |
| Nature子刊 | 深度分析、特定领域 | 跨领域对比 |
| RSE/ISPRS | 方法严谨性 | 技术细节分析 |
| IEEE TGARS | 算法创新 | 代码可用性检查 |
| 区域期刊 | 实际应用 | 地域相关性分析 |

### 多期刊对比分析

| 对比维度 | 要求 |
|---------|------|
| 结构差异 | 定量比较各部分占比 |
| 写作风格 | 语言复杂度分析 |
| 审稿偏好 | 历史数据统计 |
| 成功因素 | 交叉验证共性 |
| 引用模式 | 领域差异识别 |

### 异常情况处理

| 异常类型 | 处理策略 |
|---------|---------|
| 突发影响因子变化 | 查明原因，标注说明 |
| 期刊更名 | 合并数据，记录变更 |
| 新期刊 | 标记"数据不足" |
| 停刊期刊 | 保留历史数据，标注状态 |
| 期刊转投平台 | 验证数据连续性 |

---

## 质量保证

### 分析质量评估

| 评估维度 | 评分标准 |
|---------|---------|
| 数据可靠性 | 高/中/低 |
| 方法科学性 | 高/中/低 |
| 结论客观性 | 高/中/低 |
| 报告完整性 | 高/中/低 |
| 实用价值 | 高/中/低 |

### 持续改进

| 改进方向 | 行动计划 |
|---------|---------|
| 数据源扩展 | 定期更新期刊列表 |
| 方法优化 | 引入新的统计方法 |
| 样本扩充 | 增加样本量和时间跨度 |
| 用户反馈 | 收集并整合建议 |
| 技术升级 | 采用最新的分析工具 |
