# methodology-paper Rules

## 质量标准

### 方法创新性标准

| 质量维度 | 具体要求 | 优先级 |
|---------|---------|--------|
| 问题定义 | 明确识别现有方法的具体局限性和未解决的关键问题 | 必须 |
| 创新点清晰 | 用具体技术术语描述创新点，避免模糊表述 | 必须 |
| 理论基础 | 提供充分的理论依据或实验证据支撑方法设计 | 必须 |
| 差异化分析 | 明确说明与现有SOTA方法的核心区别 | 必须 |
| 贡献量化 | 用可量化的指标（精度提升、效率提升等）说明贡献 | 建议 |

### 对比验证标准

| 验证类型 | 具体要求 | 优先级 |
|---------|---------|--------|
| 基准方法 | 至少包含3个代表性基准方法（经典+SOTA） | 必须 |
| 数据集多样性 | 至少使用2个以上不同场景的数据集 | 必须 |
| 评估指标 | 针对任务类型选择合适的评估指标（≥3个） | 必须 |
| 统计显著性 | 提供统计检验结果（p值、置信区间） | 必须 |
| 消融实验 | 分析各组件的贡献度，说明每个创新点的作用 | 必须 |
| 参数敏感性 | 分析关键参数对性能的影响，给出参数选择依据 | 建议 |

### 可复现性标准

| 复现性要素 | 具体要求 | 优先级 |
|-----------|---------|--------|
| 算法描述 | 提供完整的伪代码或详细步骤描述 | 必须 |
| 参数设置 | 列出所有关键参数及其数值和设置依据 | 必须 |
| 实现环境 | 明确编程语言、版本、依赖库及版本号 | 必须 |
| 数据描述 | 详细说明数据来源、预处理步骤、划分方式 | 必须 |
| 代码可用性 | 提供代码链接或补充材料 | 建议 |
| 计算资源 | 说明硬件配置和计算时间 | 建议 |

---

## 禁止行为

### 绝对禁止

- 方法描述含糊不清，缺少具体算法步骤或数学公式
- 缺少与现有方法的对比实验，仅展示自身结果
- 不提供任何复现信息（参数、数据、代码）
- 在对比中刻意弱化基准方法性能
- 使用选择性展示（仅展示有利结果，隐藏失败案例）
- 夸大方法优势，不讨论局限性
- 引用文献但不分析其局限性和未解决问题
- 在方法部分直接引用实验结果，缺乏理论推导

### 不推荐行为

- 仅使用单一数据集验证方法
- 仅与简单基线方法对比，不包含SOTA
- 不提供统计显著性检验
- 缺少消融实验或参数敏感性分析
- 使用自建数据集而不提供详细说明
- 代码依赖过多私有库或未说明版本
- 评估指标选择不当或不够全面

---

## 必做检查

### 设计前检查

- [ ] 明确识别现有方法的具体局限性（至少3点）
- [ ] 确定方法的核心创新点（技术层面，非应用层面）
- [ ] 验证创新点的理论可行性
- [ ] 检查创新点是否已有类似工作（避免重复造轮）
- [ ] 明确方法的适用范围和假设条件
- [ ] 制定与SOTA方法的对比计划

### 实现中检查

- [ ] 提供完整的方法框架图
- [ ] 编写详细的伪代码或算法步骤
- [ ] 给出所有关键数学公式及其含义说明
- [ ] 记录所有参数设置及其选择依据
- [ ] 说明计算复杂度（时间和空间）
- [ ] 与至少3个基准方法实现公平对比
- [ ] 在相同数据和评估指标下进行测试

### 完成后检查

- [ ] 验证方法在多个数据集上的性能一致性
- [ ] 进行消融实验，量化每个组件的贡献
- [ ] 进行参数敏感性分析
- [ ] 提供统计显著性检验结果
- [ ] 明确说明方法的局限性（至少2点）
- [ ] 提供充分的复现信息（代码/数据/参数）
- [ ] 讨论方法失败的场景或边界条件
- [ ] 评估计算效率，说明实际可行性

---

## 输出格式规范

### 方法论论文结构标准

```json
{
  "methodology_paper": {
    "structure": {
      "title": {
        "pattern": "方法名称 + 应用领域 + A novel approach/method/framework",
        "example": "A novel spatiotemporal fusion method for generating high-resolution land surface temperature images"
      },
      "abstract": {
        "length": "250-350 words",
        "components": [
          "Background: Problem context",
          "Methods: Proposed method overview (key innovations)",
          "Results: Comparative performance",
          "Conclusions: Main contributions"
        ]
      },
      "keywords": {
        "count": "5-7",
        "content": ["Method/Algorithm name", "Application domain", "Key technical terms"]
      },
      "introduction": {
        "sections": [
          "1.1 Problem Background",
          "1.2 Existing Methods and Limitations",
          "1.3 Proposed Method Overview",
          "1.4 Contributions Statement (3-5 bullet points)"
        ]
      },
      "related_work": {
        "organization": "By category (Traditional/Advanced/Hybrid)",
        "requirements": [
          "Identify gaps",
          "Position proposed method",
          "Cite recent works (last 5 years)"
        ]
      },
      "methodology": {
        "sections": [
          "3.1 Theoretical Framework",
          "3.2 Algorithm Description (with pseudo-code)",
          "3.3 Implementation Details (environment, parameters)",
          "3.4 Complexity Analysis"
        ],
        "required_elements": [
          "Framework diagram",
          "Mathematical formulations",
          "Step-by-step algorithm",
          "Parameter table"
        ]
      },
      "experiments": {
        "sections": [
          "4.1 Study Areas and Data (≥2 datasets)",
          "4.2 Experimental Design",
          "4.3 Comparison Methods (≥3 baselines)",
          "4.4 Evaluation Metrics (≥3 metrics)"
        ]
      },
      "results": {
        "sections": [
          "5.1 Performance Comparison (quantitative)",
          "5.2 Parameter Sensitivity",
          "5.3 Ablation Study",
          "5.4 Limitations (≥2 limitations)"
        ],
        "requirements": [
          "Statistical significance tests",
          "Visual comparisons",
          "Error analysis"
        ]
      },
      "conclusion": {
        "components": [
          "Summary of contributions",
          "Quantitative improvements",
          "Future work directions"
        ]
      }
    }
  }
}
```

### 方法描述模板

```json
{
  "method_description": {
    "theoretical_basis": {
      "theory": "Underlying theory/principle",
      "justification": "Why this theory applies to the problem"
    },
    "algorithm": {
      "input": "Clear description of input data",
      "output": "Clear description of output",
      "steps": [
        {
          "step_number": 1,
          "name": "Step name",
          "description": "Detailed process description",
          "formulation": "Mathematical equation if applicable"
        }
      ],
      "pseudo_code": "Complete pseudo-code with line numbers"
    },
    "implementation": {
      "language": "Programming language and version",
      "libraries": ["Key libraries with versions"],
      "parameters": {
        "parameter_table": [
          {
            "name": "Parameter name",
            "value": "Default value",
            "justification": "Reason for this value"
          }
        ]
      },
      "complexity": {
        "time": "Time complexity (Big O)",
        "space": "Space complexity (Big O)",
        "computation": "Typical runtime on specified hardware"
      }
    }
  }
}
```

### 实验设计标准

```json
{
  "experiment_design": {
    "datasets": {
      "minimum_count": 2,
      "diversity": ["Different spatial scales", "Different temporal periods", "Different environmental conditions"],
      "documentation": {
        "source": "Data source and download link",
        "preprocessing": "All preprocessing steps",
        "splits": "Training/validation/test split ratios"
      }
    },
    "comparison_methods": {
      "minimum_count": 3,
      "categories": ["Classic baseline", "Recent SOTA", "Most similar approach"],
      "implementation": {
        "original_code": "Link to official implementation",
        "parameters": "Default or tuned parameters",
        "fair_comparison": "Same data and metrics"
      }
    },
    "evaluation_metrics": {
      "regression": ["RMSE", "MAE", "R²", "Correlation"],
      "classification": ["OA", "Kappa", "F1-Score"],
      "image": ["PSNR", "SSIM", "SAM"],
      "requirements": [
        "At least 3 metrics",
        "Include both quantitative and qualitative",
        "Explain metric relevance"
      ]
    },
    "statistical_analysis": {
      "test": "Statistical test type (e.g., paired t-test)",
      "significance": "p-value threshold (typically < 0.05)",
      "confidence_interval": "95% CI if applicable"
    },
    "ablation_study": {
      "components": ["List of all key components"],
      "experiments": [
        {
          "name": "Full method",
          "performance": "Metrics results"
        },
        {
          "name": "w/o Component A",
          "performance": "Metrics results",
          "analysis": "Explanation of performance change"
        }
      ]
    },
    "sensitivity_analysis": {
      "parameters": ["Key parameters to analyze"],
      "range": "Parameter value ranges",
      "observations": "Performance trends and optimal values"
    }
  }
}
```

---

## 特殊处理

### 方法创新性评估

| 创新类型 | 评估标准 | 示例 |
|---------|---------|------|
| 理论创新 | 提出新的数学模型、理论框架或证明 | 新的概率分布模型、新的优化算法 |
| 算法创新 | 提出新的计算方法或改进现有算法 | 改进的插值算法、新的时空融合方法 |
| 应用创新 | 将现有方法首次应用于新领域或问题 | 将深度学习首次应用于特定遥感任务 |
| 性能创新 | 显著提升现有方法的性能指标 | 精度提升10%以上、计算效率提升5倍以上 |

### 对比方法选择策略

| 类别 | 选择标准 | 数量 |
|------|---------|------|
| 经典基线 | 该领域的传统方法，被广泛引用 | 1-2个 |
| SOTA方法 | 近5年发表的顶级期刊/会议方法 | 1-2个 |
| 相似方法 | 与本文方法最接近的现有工作 | 1个 |
| 简单基线 | 最简单的可比较方法（如均值、插值） | 1个 |

### 可复现性等级

| 等级 | 要求 | 标准 |
|------|------|------|
| 完全复现 | 提供开源代码和数据集 | 代码+数据+详细文档 |
| 可复现 | 提供详细算法和参数，数据可公开获取 | 伪代码+参数+公开数据 |
| 可重现 | 提供充分的方法描述，使用公开数据 | 详细方法+公开数据 |
| 可验证 | 方法描述清晰，使用标准数据集 | 完整方法+标准数据 |

### 常见问题处理

| 问题类型 | 检测标准 | 处理策略 |
|---------|---------|----------|
| 方法描述不清 | 无法根据描述复现方法 | 补充详细步骤、伪代码、公式 |
| 对比不充分 | 少于3个基准方法或单一数据集 | 增加基准方法和数据集 |
| 缺乏统计检验 | 无显著性分析 | 添加统计检验并报告p值 |
| 无消融实验 | 未分析各组件贡献 | 设计并实施消融实验 |
| 参数未说明 | 关键参数无设置依据 | 补充参数设置依据或敏感性分析 |
| 局限性缺失 | 未讨论方法不足 | 至少明确2个局限性 |
| 夸大宣传 | 使用"最佳"、"首次"等绝对词汇 | 使用"显著的"、"改进的"等客观表述 |
