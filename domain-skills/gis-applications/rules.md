# GIS Applications Rules

## 质量标准

### 空间数据处理标准

| 数据类型 | 精度要求 | 优先级 |
|----------|----------|--------|
| 矢量数据位置精度 | RMSE < 5m（大比例尺）/ < 15m（中小比例尺） | 必须 |
| 栅格数据分辨率 | 根据分析目的确定，不小于最小分析单元 | 必须 |
| 拓扑一致性 | 无拓扑错误（重叠、间隙） | 必须 |
| 属性完整性 | 必填字段完整率 100% | 必须 |
| 时间精度 | 时间戳误差 < 1秒（如适用） | 建议 |

### 空间分析标准

| 分析类型 | 方法要求 | 优先级 |
|----------|----------|--------|
| 空间插值 | 选择适合数据分布的方法，交叉验证 RMSE < 预设阈值 | 必须 |
| 网络分析 | 网络连通性 100%，阻抗参数合理 | 必须 |
| 缓冲分析 | 缓冲距离基于业务需求或文献支持 | 必须 |
| 空间统计 | 显著性水平 p < 0.05，模型拟合优度合理 | 必须 |
| 叠加分析 | 确保输入图层坐标系一致 | 必须 |

### 可视化标准

| 地图类型 | 元素要求 | 优先级 |
|----------|----------|--------|
| 所有地图 | 标题、图例、比例尺、指北针、数据来源 | 必须 |
| 专题地图 | 适用的色彩方案（顺序、发散、分类） | 必须 |
| 3D可视化 | 视角适中，标注清晰 | 建议 |
| 交互地图 | 响应时间 < 3秒，操作流畅 | 建议 |

### 坐标系统标准

| 应用场景 | 坐标系统要求 | 优先级 |
|----------|--------------|--------|
| 全球范围 | WGS84 (EPSG:4326) | 必须 |
| Web地图 | Web Mercator (EPSG:3857) | 必须 |
| 区域分析 | 国家或地方坐标系（如 CGCS2000） | 必须 |
| 距离/面积计算 | 投影坐标系（等距离/等面积） | 必须 |
| 坐标转换 | 记录转换参数和精度 | 必须 |

---

## 禁止行为

### 绝对禁止

- 使用错误的坐标参考系统（CRS）进行空间分析
- 不同坐标系数据直接叠加分析而不进行坐标转换
- 忽略空间数据拓扑错误直接分析
- 使用不适当的空间分析方法（如用点数据进行区域插值）
- 地图缺少关键元素（图例、比例尺、数据来源）
- 使用不清晰的色彩方案导致可视化误导
- 不验证空间分析结果的准确性
- 未说明数据处理和分析方法直接展示结果
- 使用未授权或未标注来源的空间数据

### 不推荐行为

- 过度依赖单一空间分析方法，缺乏验证
- 缓冲距离设置缺乏依据
- 使用默认参数而不进行敏感性分析
- 忽略空间自相关直接使用传统统计方法
- 地图符号过大或过小，影响可读性
- 使用过多颜色导致视觉混乱
- 不记录数据处理的中间步骤
- 使用低分辨率数据进行精细分析

---

## 必做检查

### 数据处理前检查

- [ ] 验证空间数据格式正确性（Shapefile/GeoJSON/GeoTIFF 等）
- [ ] 检查坐标参考系统（CRS）是否明确且一致
- [ ] 验证数据完整性（无缺失、无损坏）
- [ ] 检查数据拓扑关系（矢量数据）
- [ ] 验证数据时效性（数据采集时间、更新频率）
- [ ] 确认数据来源合法性和版权许可
- [ ] 评估数据精度是否满足分析需求
- [ ] 备份原始数据

### 分析过程中检查

- [ ] 确认所选空间分析方法适用于当前数据类型和分析目标
- [ ] 验证分析参数设置的合理性（如缓冲距离、搜索半径）
- [ ] 检查输入数据是否已投影到适当的坐标系
- [ ] 验证空间权重矩阵的正确性（如适用）
- [ ] 记录所有分析步骤和参数
- [ ] 进行中间结果验证（如叠加结果检查）
- [ ] 对关键分析进行敏感性测试
- [ ] 保存分析过程日志

### 可视化后检查

- [ ] 验证地图包含所有必要元素（标题、图例、比例尺、指北针、数据来源）
- [ ] 确认色彩方案适用于数据类型（顺序/发散/分类）
- [ ] 检查符号大小和标签清晰可读
- [ ] 验证地图比例尺和投影标注正确
- [ ] 检查分类间隔合理性（如适用）
- [ ] 确认图例与地图内容完全对应
- [ ] 验证 3D 可视化视角和标注清晰度（如适用）
- [ ] 测试交互地图功能（如适用）

### 结果验证检查

- [ ] 进行准确性评估（独立验证/交叉验证/地面验证）
- [ ] 计算精度指标（RMSE、准确率、Kappa 等）
- [ ] 与现有研究或理论预期进行对比
- [ ] 识别并说明结果的局限性
- [ ] 进行不确定性分析（如适用）
- [ ] 编写分析方法和结果说明文档

---

## 输出格式规范

### 空间分析结果格式

```json
{
  "spatial_analysis_result": {
    "analysis_id": "SA-001",
    "analysis_type": "buffer_analysis",
    "timestamp": "2026-03-05T10:00:00Z",
    "input_data": {
      "layer_name": "facilities",
      "feature_count": 150,
      "crs": "EPSG:4326"
    },
    "parameters": {
      "buffer_distance": 500,
      "distance_unit": "meters",
      "buffer_type": "round",
      "dissolve": true
    },
    "output_data": {
      "layer_name": "buffer_zones",
      "feature_count": 150,
      "total_area": 12.5,
      "area_unit": "square_kilometers",
      "crs": "EPSG:3857"
    },
    "results": {
      "summary": "Buffer zones created for 150 facilities",
      "statistics": {
        "min_buffer_area": 0.05,
        "max_buffer_area": 0.09,
        "mean_buffer_area": 0.083
      }
    },
    "validation": {
      "method": "visual_inspection",
      "status": "passed",
      "notes": "All buffers correctly generated"
    },
    "software": {
      "name": "QGIS",
      "version": "3.28.0",
      "plugins": ["Buffer by Percentage"]
    }
  }
}
```

### 空间统计结果格式

```json
{
  "spatial_statistics_result": {
    "analysis_id": "SS-001",
    "analysis_type": "spatial_autocorrelation",
    "timestamp": "2026-03-05T11:00:00Z",
    "input_data": {
      "variable": "population_density",
      "feature_count": 500,
      "crs": "EPSG:4326"
    },
    "parameters": {
      "spatial_weights": "queen_contiguity",
      "permutations": 999,
      "significance_level": 0.05
    },
    "results": {
      "morans_i": {
        "value": 0.325,
        "expected": -0.002,
        "variance": 0.001,
        "z_score": 10.23,
        "p_value": 0.0001,
        "interpretation": "significant_positive_clustering"
      },
      "getis_ord_gi": {
        "hot_spots": 75,
        "cold_spots": 63,
        "not_significant": 362
      }
    },
    "validation": {
      "method": "monte_carlo",
      "status": "passed"
    }
  }
}
```

### 空间插值结果格式

```json
{
  "interpolation_result": {
    "analysis_id": "INT-001",
    "method": "idw",
    "timestamp": "2026-03-05T12:00:00Z",
    "input_data": {
      "point_count": 250,
      "variable": "elevation",
      "crs": "EPSG:4326"
    },
    "parameters": {
      "power": 2,
      "search_radius": "variable",
      "max_points": 12,
      "min_points": 5,
      "output_resolution": 30,
      "resolution_unit": "meters"
    },
    "output_data": {
      "raster_path": "/data/output/elevation_idw.tif",
      "rows": 1000,
      "columns": 1200,
      "cell_size": 30,
      "nodata_value": -9999,
      "crs": "EPSG:32650"
    },
    "validation": {
      "method": "cross_validation",
      "rmse": 2.5,
      "mae": 1.8,
      "r_squared": 0.87,
      "status": "acceptable"
    }
  }
}
```

### 地图输出格式

```json
{
  "map_output": {
    "map_id": "MAP-001",
    "map_type": "choropleth",
    "title": "Population Density Distribution",
    "timestamp": "2026-03-05T13:00:00Z",
    "layers": [
      {
        "name": "population_density",
        "type": "polygon",
        "symbology": {
          "scheme": "sequential",
          "color_ramp": ["#ffffcc", "#a1dab4", "#41b6c4", "#2c7fb8", "#253494"],
          "classification_method": "quantiles",
          "class_count": 5,
          "breaks": [10, 25, 50, 100, 200]
        }
      },
      {
        "name": "basemap",
        "type": "raster",
        "source": "OpenStreetMap"
      }
    ],
    "elements": {
      "legend": {
        "included": true,
        "position": "bottom_right"
      },
      "scale_bar": {
        "included": true,
        "units": "kilometers",
        "position": "bottom_left"
      },
      "north_arrow": {
        "included": true,
        "position": "top_right"
      },
      "data_sources": [
        "Census Bureau, 2020",
        "OpenStreetMap contributors"
      ]
    },
    "projection": "EPSG:3857",
    "output_format": "PNG",
    "dpi": 300
  }
}
```

---

## 特殊处理

### 坐标转换规则

| 源坐标系 | 目标坐标系 | 转换方法 | 精度要求 |
|----------|------------|----------|----------|
| WGS84 | UTM | 标准投影转换 | < 1m |
| CGCS2000 | WGS84 | 七参数转换 | < 5m |
| 地方坐标系 | 国家坐标系 | 四参数/七参数 | < 10m |
| 投影坐标系 | 经纬度 | 逆投影 | < 1m |

### 数据冲突处理

| 冲突类型 | 处理策略 |
|----------|----------|
| 多个版本数据 | 使用最新版本，记录版本差异 |
| 不同精度数据 | 使用高精度数据，记录融合方法 |
| 不同时间数据 | 根据分析目的选择或使用时间序列 |
| 属性冲突 | 根据数据源权威性决定优先级 |

### 敏感性分析要求

以下分析必须进行敏感性测试：
- 缓冲分析（±20%距离变化）
- 空间插值（不同插值方法和参数）
- 多准则决策（权重变化±10%）
- 空间回归（不同空间权重矩阵）
- 聚类分析（不同聚类算法和距离度量）
