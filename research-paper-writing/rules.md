# research-paper-writing Rules

## 质量标准

### 坐标系统规范

| 要求 | 规范标准 | 优先级 |
|------|----------|--------|
| 坐标参考系统（CRS） | 必须明确指定 CRS（如 WGS84 EPSG:4326） | 必须 |
| 数据投影 | 说明使用投影坐标系或地理坐标系 | 必须 |
| 坐标精度 | 经纬度保留至少4位小数 | 必须 |
| 坐标范围 | 研究区边界坐标必须完整标注 | 必须 |
| 投影变换 | 如有坐标转换，需说明转换方法 | 建议 |

### 空间分辨率标注

| 数据类型 | 标注要求 | 优先级 |
|----------|----------|--------|
| 遥感影像 | 必须标注空间分辨率（如 30m） | 必须 |
| DEM数据 | 必须标注垂直和水平分辨率 | 必须 |
| 矢量数据 | 必须说明数据精度等级 | 必须 |
| 气象站点 | 必须标注站点密度和覆盖范围 | 必须 |
| 网格数据 | 必须说明网格大小和单元数量 | 必须 |

### 精度评估完整性

| 评估类型 | 必需指标 | 优先级 |
|----------|----------|--------|
| 分类精度 | 总体精度、Kappa系数 | 必须 |
| 分类精度 | 生产者精度、用户精度 | 必须 |
| 分类精度 | F1-Score | 建议 |
| 回归精度 | RMSE、MAE、R² | 必须 |
| 空间精度 | 位置误差（米） | 必须 |
| 统计显著性 | p值、置信区间 | 必须 |

### 地学专用术语规范

| 类别 | 规范要求 | 优先级 |
|------|----------|--------|
| 遥感术语 | 使用标准遥感术语（如 LST、NDVI） | 必须 |
| 地图投影 | 使用标准投影名称（如 UTM Zone 50N） | 必须 |
| 统计指标 | 使用标准统计术语（如 p<0.05） | 必须 |
| 单位制 | 统一使用 SI 单位制 | 必须 |
| 时间表达 | 使用 ISO 8601 标准格式 | 建议 |

### 空间可视化标准

| 地图元素 | 要求 | 优先级 |
|----------|------|--------|
| 图例 | 完整包含所有符号和分类 | 必须 |
| 比例尺 | 清晰标注比例关系 | 必须 |
| 北方向 | 标准北方向箭头 | 必须 |
| 坐标网格 | 包含经纬度或投影坐标 | 必须 |
| 地图标题 | 描述性标题 | 必须 |
| 色彩方案 | 符合数据类型（连续/离散） | 必须 |

---

## 禁止行为

### 绝对禁止

- 缺失坐标参考系统（CRS）信息
- 空间数据未标注分辨率
- 精度评估不完整（缺少关键指标）
- 地图缺失基本要素（图例、比例尺、北方向）
- 使用非标准单位制
- 缺失数据来源说明
- 精度评估未包含验证数据集
- 时间序列未标注时间基准

### 不推荐行为

- 使用 3D 地图展示平面数据
- 使用彩虹色阶展示连续数据
- 地图投影与分析类型不匹配
- 缺少统计显著性检验
- 精度评估仅使用单一指标
- 未进行不确定性分析
- 空间插值未说明方法参数

---

## 必做检查

### 设计前检查

- [ ] 明确研究问题和研究假设
- [ ] 确定研究区域坐标系统和投影
- [ ] 规划数据源（遥感、GIS、气象等）
- [ ] 设计验证方法和精度评估策略
- [ ] 准备可视化方案和地图模板
- [ ] 检查目标期刊的具体格式要求

### 写作中检查

- [ ] Introduction 包含明确的 research gap
- [ ] Study Area 包含完整的坐标范围
- [ ] Data Sources 表格包含分辨率和时相信息
- [ ] Methods 包含详细的参数设置
- [ ] Accuracy Assessment 包含所有必需指标
- [ ] Results 每个发现都有定量支撑
- [ ] Discussion 包含与文献的对比
- [ ] Figures 包含完整的地图要素
- [ ] Tables 包含必要的统计信息

### 写成后检查

- [ ] 验证所有空间数据都有 CRS 说明
- [ ] 检查所有地图包含图例、比例尺、北方向
- [ ] 确认精度评估指标完整且合理
- [ ] 验证统计显著性检验结果正确
- [ ] 检查所有引用文献格式一致
- [ ] 验证单位制统一为 SI
- [ ] 检查时间表达格式一致
- [ ] 确认图表编号和引用对应
- [ ] 验证结论与结果一致
- [ ] 检查 Acknowledgments 和 Funding 信息

---

## 输出格式规范

### 地学研究论文结构标准

```json
{
  "paper_structure": {
    "title": {
      "format": "[研究对象] + [方法/技术] + 'A case study of...' 或 'An approach for...'",
      "example": "Spatiotemporal evolution of urban heat islands in Beijing: A remote sensing and meteorological analysis"
    },
    "abstract": {
      "word_count": "250-350",
      "structure": ["Background (1-2句)", "Methods (1-2句)", "Results (2-3句)", "Conclusions (1-2句)"]
    },
    "keywords": {
      "count": "5-7",
      "types": ["领域术语", "方法术语", "研究区域"]
    },
    "introduction": {
      "length": "2-4页",
      "sections": ["1.1 General Background", "1.2 Literature Review", "1.3 Research Gap", "1.4 Research Objectives"]
    },
    "study_area": {
      "length": "0.5-1页",
      "required_elements": ["Location map", "Coordinates (min/max)", "Physical characteristics", "Socioeconomic context"]
    },
    "data_and_methods": {
      "length": "4-8页",
      "critical_section": true,
      "required_tables": ["Table 1: Data Summary", "Table 2: Accuracy Assessment"],
      "required_figures": ["Figure 2: Framework/Flowchart"]
    },
    "results": {
      "length": "4-8页",
      "structure": ["4.1 [Finding 1]", "4.2 [Finding 2]", "4.3 [Finding 3]"]
    },
    "discussion": {
      "length": "3-5页",
      "sections": ["5.1 Interpretation", "5.2 Comparison with Literature", "5.3 Limitations"]
    },
    "conclusion": {
      "length": "1页",
      "elements": ["Summary", "Scientific contributions", "Policy implications", "Future directions"]
    }
  }
}
```

### 数据源描述格式

```json
{
  "data_description": {
    "remote_sensing": {
      "template": "[传感器名称] imagery was acquired from [数据源/平台] with a spatial resolution of [空间分辨率], spectral resolution of [波段数], temporal coverage from [起始日期] to [结束日期]. The data were preprocessed including [辐射定标、大气校正、几何校正] using [软件/方法].",
      "required_fields": ["传感器名称", "数据源", "空间分辨率", "时间覆盖", "预处理方法"]
    },
    "geospatial_big_data": {
      "template": "[数据类型, e.g., POI] data were collected from [数据源, e.g., 高德API] covering the period from [起始日期] to [结束日期]. The dataset contains [数量] [数据单元] categorized into [类别数] functional types.",
      "required_fields": ["数据类型", "数据源", "时间覆盖", "数据量", "分类"]
    },
    "meteorological": {
      "template": "Meteorological data including [变量列表] were obtained from [数据源] for the period [时间段] at [时间分辨率].",
      "required_fields": ["变量列表", "数据源", "时间范围", "时间分辨率"]
    }
  }
}
```

### 精度评估报告格式

```json
{
  "accuracy_assessment": {
    "classification": {
      "overall_accuracy": {
        "format": "百分比",
        "example": "87.5%"
      },
      "kappa_coefficient": {
        "format": "数值范围 0-1",
        "example": "0.82"
      },
      "producers_accuracy": {
        "required": true,
        "unit": "百分比"
      },
      "users_accuracy": {
        "required": true,
        "unit": "百分比"
      }
    },
    "regression": {
      "rmse": {
        "full_name": "Root Mean Square Error",
        "unit": "根据数据类型",
        "example": "1.2 K"
      },
      "mae": {
        "full_name": "Mean Absolute Error",
        "unit": "根据数据类型"
      },
      "r_squared": {
        "format": "数值范围 0-1",
        "example": "0.85"
      }
    },
    "spatial": {
      "position_error": {
        "unit": "米",
        "required": true
      }
    }
  }
}
```

### 地图规范格式

```json
{
  "map_specifications": {
    "required_elements": [
      {
        "element": "图例 (Legend)",
        "description": "包含所有符号和分类的完整说明"
      },
      {
        "element": "比例尺 (Scale Bar)",
        "description": "清晰标注比例关系"
      },
      {
        "element": "北方向 (North Arrow)",
        "description": "标准北方向箭头"
      },
      {
        "element": "坐标网格 (Coordinate Grid)",
        "description": "经纬度或投影坐标网格"
      },
      {
        "element": "地图标题 (Title)",
        "description": "描述性标题"
      }
    ],
    "color_schemes": {
      "sequential": {
        "for": "连续数据 (温度、密度)",
        "examples": ["Blue-White-Red", "Yellow-Orange-Red"]
      },
      "diverging": {
        "for": "有临界中点的数据",
        "examples": ["Blue-White-Red", "Purple-Green"]
      },
      "categorical": {
        "for": "离散分类",
        "examples": ["Distinct color palette"]
      }
    },
    "projection_guidelines": {
      "density_analysis": "使用等面积投影",
      "distance_analysis": "使用等距投影",
      "directional_analysis": "使用保角投影"
    }
  }
}
```

---

## 特殊处理

### 坐标系统选择指南

| 研究区域 | 推荐坐标系 | EPSG代码 |
|----------|------------|----------|
| 全球研究 | WGS84 | 4326 |
| 中国大陆 | CGCS2000 / 高斯克吕格 | 4490 |
| 欧洲区域 | ETRS89 | 4258 |
| 美国区域 | NAD83 | 4269 |
| 区域尺度研究 | 当地UTM分区 | 32601-32660 |

### 精度评估阈值

| 评估类型 | 最低要求 | 优秀标准 |
|----------|----------|----------|
| 总体精度（分类） | ≥80% | ≥90% |
| Kappa系数 | ≥0.70 | ≥0.85 |
| RMSE（温度） | ≤2.0 K | ≤1.0 K |
| RMSE（位置） | ≤50 m | ≤20 m |
| R²（回归） | ≥0.70 | ≥0.85 |

### 地图质量检查点

以下情况需要人工检查：
- 色彩方案不符合数据类型
- 地图投影与分析类型不匹配
- 地图缺失基本要素
- 图例不完整或不清晰
- 比例尺不适合研究尺度

### 术语一致性检查

| 术语类型 | 检查项 |
|----------|--------|
| 遥感指标 | NDVI、LST、EVI 等首字母缩写首次出现需定义 |
| 统计指标 | p值、置信区间等格式一致 |
| 时间表达 | 日期格式统一（YYYY-MM-DD 或 Month Day, Year） |
| 空间单位 | km²、m、° 等使用正确 |
| 百分比 | % 或 percent 格式统一 |
