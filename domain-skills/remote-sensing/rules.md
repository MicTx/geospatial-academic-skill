# Remote Sensing Rules

## 质量标准

### 辐射校正质量标准

| 质量指标 | 要求 | 优先级 |
|---------|------|--------|
| 辐射定标系数 | 使用传感器最新定标系数 | 必须 |
| 辐射定标精度 | 误差<5% | 必须 |
| DN值范围 | 转换后数值在合理范围内 | 必须 |
| 定标方法 | 记录具体公式和参数 | 必须 |

### 大气校正质量标准

| 质量指标 | 要求 | 优先级 |
|---------|------|--------|
| 校正方法 | 使用经过验证的大气校正模型 | 必须 |
| 气象数据 | 使用与影像同步的气象数据 | 必须 |
| 气溶胶光学厚度 | AOD<0.5时精度最佳 | 建议 |
| 反射率范围 | 地表反射率0-1之间 | 必须 |
| 校正软件 | 记录软件名称和版本 | 必须 |

### 几何校正质量标准

| 质量指标 | 要求 | 优先级 |
|---------|------|--------|
| 控制点数量 | ≥10个均匀分布的控制点 | 必须 |
| RMSE | <0.5个像素 | 必须 |
| 重采样方法 | 使用双线性或三次卷积 | 必须 |
| 投影系统 | 使用标准投影坐标系 | 必须 |
| 配准精度 | 多时相影像配准<0.5像素 | 必须 |

### 图像质量评估指标

| 质量指标 | 要求 | 优先级 |
|---------|------|--------|
| 云覆盖率 | <10%或明确标注 | 必须 |
| 信噪比 | SNR>20dB | 建议 |
| 空间一致性 | 无明显条带或噪点 | 必须 |
| 光谱一致性 | 波段间无异常偏移 | 必须 |
| 边缘保持度 | 边缘清晰度>0.8 | 建议 |

### 分类精度标准

| 分类类型 | 精度要求 | 优先级 |
|---------|---------|--------|
| 总体精度 | OA>85% | 必须 |
| Kappa系数 | κ>0.80 | 必须 |
| 用户精度 | UA>80% | 必须 |
| 生产者精度 | PA>80% | 必须 |
| 样本数量 | 每类≥30个样本 | 必须 |

---

## 禁止行为

### 绝对禁止

- 跳过辐射定标直接使用DN值分析
- 不进行大气校正直接使用TOA反射率
- 使用默认参数进行大气校正
- 忽略云和云阴影的影响
- 未验证RMSE就进行几何校正
- 使用训练集评估分类精度
- 删除质量控制信息
- 混淆不同时相的影像
- 使用错误的传感器定标系数
- 不记录处理参数和步骤

### 不推荐行为

- 仅使用单一时相影像进行变化检测
- 使用最近邻法重采样（除非特定需求）
- 在高云覆盖率条件下继续处理
- 使用不匹配的气象数据
- 忽略地形校正（山区）
- 使用过时的大气校正算法
- 缺少独立的验证数据集
- 不进行后处理（滤波、小斑块去除）

---

## 必做检查

### 预处理前检查

- [ ] 检查影像元数据完整性
- [ ] 验证传感器类型和数据级别
- [ ] 确认获取日期和位置
- [ ] 评估云覆盖率和可用性
- [ ] 准备同步气象数据
- [ ] 准备数字高程模型（如需地形校正）
- [ ] 备份原始数据
- [ ] 检查存储空间是否充足

### 处理中检查

- [ ] 验证辐射定标系数正确性
- [ ] 检查定标后数值范围合理性
- [ ] 确认大气校正参数设置
- [ ] 验证大气校正后反射率范围
- [ ] 检查几何校正控制点分布
- [ ] 验证RMSE在可接受范围内
- [ ] 检查云掩膜效果
- [ ] 验证重采样方法适用性
- [ ] 监控处理进度和日志

### 处理后检查

- [ ] 评估辐射校正效果（直方图对比）
- [ ] 验证大气校正质量（植被指数检查）
- [ ] 检查几何校正精度（特征点比对）
- [ ] 评估图像质量（目视检查）
- [ ] 计算信噪比和边缘保持度
- [ ] 验证特征提取完整性
- [ ] 进行分类精度评估（混淆矩阵）
- [ ] 检查分类结果合理性
- [ ] 生成质量控制报告
- [ ] 记录所有处理参数和步骤

---

## 输出格式规范

### 遥感数据处理报告格式

```json
{
  "processing_report": {
    "metadata": {
      "sensor": "Sentinel-2A",
      "processing_level": "L2A",
      "acquisition_date": "2024-01-15",
      "study_area": {
        "name": "Beijing",
        "coordinates": [[116.0, 39.5], [117.0, 40.5]]
      }
    },
    "preprocessing": {
      "radiometric_correction": {
        "method": "Sen2Cor",
        "version": "2.8.0",
        "coefficients": "latest",
        "accuracy": "98%"
      },
      "atmospheric_correction": {
        "method": "Sen2Cor",
        "aod_source": "MODIS",
        "reflectance_range": [0.0, 1.0],
        "validation": "passed"
      },
      "geometric_correction": {
        "method": "ortho-rectification",
        "ground_control_points": 12,
        "rmse_pixels": 0.3,
        "resampling_method": "bilinear",
        "projection": "WGS84/UTM Zone 50N"
      },
      "cloud_masking": {
        "method": "Fmask",
        "cloud_coverage": "8.5%",
        "shadow_masking": true
      }
    },
    "quality_assessment": {
      "image_quality": {
        "snr_db": 25.3,
        "edge_preservation": 0.85,
        "spatial_consistency": "passed",
        "spectral_consistency": "passed"
      },
      "classification": {
        "method": "Random Forest",
        "overall_accuracy": 0.92,
        "kappa_coefficient": 0.89,
        "user_accuracy": [0.88, 0.95, 0.91],
        "producer_accuracy": [0.92, 0.89, 0.94],
        "confusion_matrix": [[120, 8, 2], [5, 150, 10], [3, 12, 140]]
      }
    },
    "output_data": {
      "files": ["BOA_reflectance.tif", "classification_map.tif", "quality_report.pdf"],
      "file_size_mb": 245.6,
      "coordinate_system": "EPSG:32650",
      "data_format": "GeoTIFF"
    }
  }
}
```

### 精度评估报告格式

```json
{
  "accuracy_assessment": {
    "validation_design": {
      "method": "independent_validation",
      "sample_source": "high_resolution_imagery",
      "total_samples": 400,
      "training_samples": 280,
      "validation_samples": 120,
      "spatial_independence": true,
      "min_distance_m": 100
    },
    "class_definitions": {
      "class_1": "Forest",
      "class_2": "Urban",
      "class_3": "Water",
      "class_4": "Agriculture"
    },
    "confusion_matrix": {
      "predicted": ["Forest", "Urban", "Water", "Agriculture"],
      "actual": [
        [45, 3, 1, 1],
        [2, 38, 0, 0],
        [1, 0, 27, 0],
        [2, 1, 0, 29]
      ]
    },
    "metrics": {
      "overall_accuracy": 0.925,
      "kappa_coefficient": 0.90,
      "user_accuracy": {
        "Forest": 0.918,
        "Urban": 0.905,
        "Water": 0.964,
        "Agriculture": 0.906
      },
      "producer_accuracy": {
        "Forest": 0.90,
        "Urban": 0.95,
        "Water": 0.964,
        "Agriculture": 0.906
      },
      "f1_score": {
        "Forest": 0.909,
        "Urban": 0.927,
        "Water": 0.964,
        "Agriculture": 0.906
      }
    },
    "statistical_tests": {
      "test_name": "McNemar",
      "p_value": 0.003,
      "significance": "significant"
    }
  }
}
```

---

## 特殊处理规则

### 多时相影像处理

| 处理类型 | 特殊要求 |
|---------|---------|
| 变化检测 | 配准精度<0.5像素，辐射归一化 |
| 时间序列 | 统一预处理流程，质量控制 |
| 多传感器融合 | 交叉定标，分辨率统一 |
| 季节性分析 | 使用物候一致性检查 |

### 不同传感器特殊处理

| 传感器 | 特殊处理要求 |
|--------|-------------|
| Landsat | 需要热红外波段特殊处理 |
| Sentinel-2 | 红边波段植被分析 |
| MODIS | 云掩膜质量控制 |
| 高分影像 | 几何校正精度要求更高 |

### 地形校正规则

| 地形类型 | 是否需要校正 | 方法 |
|---------|-------------|------|
| 平原 | 否 | - |
| 丘陵 | 建议 | C模型或Minnaert |
| 山区 | 必须 | C模型+局部校正 |
| 极陡峭地区 | 必须 | 综合地形模型 |

### 边界和异常处理

| 异常类型 | 处理方法 |
|---------|---------|
| 坏像素/条带 | 使用插值或邻近值修复 |
| 饱和值 | 标记并在分析时排除 |
| 云阴影 | 使用云阴影掩膜 |
| 大气异常 | 排除该时相或使用替代数据 |
