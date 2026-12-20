# Spatial Analysis Rules

## 质量标准

### 空间自相关检验

| 检验方法 | 要求 | 优先级 |
|----------|------|--------|
| Global Moran's I | 报告 I值、期望值、Z值、p值 | 必须 |
| Local Moran's I (LISA) | 报告聚类类型和显著性 | 必须 |
| Geary's C | 作为补充检验 | 建议 |
| Getis-Ord Gi* | 识别热点区域 | 必须 |

### 尺度效应考虑

| 尺度类型 | 要求 | 优先级 |
|----------|------|--------|
| 空间尺度 | 报告分析单元选择依据 | 必须 |
| 时间尺度 | 报告时间粒度和时滞效应 | 必须 |
| 多尺度分析 | 进行不同尺度敏感性测试 | 建议 |
| MAUP检验 | 可变面积单元问题检验 | 必须 |

### 统计显著性检验

| 检验类型 | 要求 | 优先级 |
|----------|------|--------|
| 置信水平 | p < 0.05 或 p < 0.01 | 必须 |
| 稳健性检验 | 蒙特卡洛模拟≥99次 | 必须 |
| LM检验 | Lagrange Multiplier检验 | 必须 |
| Hausman检验 | 固定/随机效应选择 | 必须 |

### 空间权重矩阵规范

| 矩阵类型 | 构建要求 | 优先级 |
|----------|----------|--------|
| 邻接矩阵 | Queen/Rook邻接规则明确 | 必须 |
| 距离矩阵 | 距离阈值或k值设定依据 | 必须 |
| 标准化 | 行标准化处理 | 必须 |
| 稳健性 | 多种权重矩阵敏感性测试 | 建议 |

---

## 禁止行为

### 绝对禁止

- 忽略空间自相关直接使用OLS回归
- 未进行空间权重矩阵敏感性测试
- 忽略MAUP（可变面积单元问题）
- 报告空间效应但未进行显著性检验
- 使用空间模型但未报告模型诊断指标
- 混淆空间相关性与空间因果关系

### 不推荐行为

- 仅使用单一权重矩阵
- 忽略时空交互效应
- 样本量过小（<30）仍使用空间模型
- 未检验残差空间自相关
- 混合使用不同坐标系

---

## 必做检查

### 分析前检查

- [ ] 数据投影坐标系统一检查
- [ ] 空间单元边界完整性验证
- [ ] 缺失值和异常值处理
- [ ] 探索性空间数据分析（ESDA）
- [ ] 全局和局部空间自相关检验
- [ ] 权重矩阵构建合理性论证

### 分析中检查

- [ ] 模型选择的LM检验（LM-lag/LM-error）
- [ ] 稳健性LM检验
- [ ] 似然比检验或Wald检验
- [ ] Hausman检验（面板数据）
- [ ] 最大似然估计收敛性检查
- [ ] 多重共线性诊断（VIF）

### 分析后检查

- [ ] 残差Moran's I检验
- [ ] 模型拟合优度报告（R²、AIC、BIC）
- [ ] 空间效应系数显著性检验
- [ ] 不同权重矩阵结果对比
- [ ] 异方差检验
- [ ] 模型预测能力验证

---

## 输出格式规范

### 空间自相关结果

```json
{
  "spatial_autocorrelation": {
    "global_moran": {
      "statistic": 0.356,
      "expected": -0.010,
      "variance": 0.002,
      "z_score": 7.85,
      "p_value": 0.000,
      "interpretation": "significant positive clustering"
    },
    "local_moran": {
      "hh_clusters": 45,
      "ll_clusters": 38,
      "hl_outliers": 12,
      "lh_outliers": 8,
      "significance_level": 0.05,
      "permutations": 999
    }
  }
}
```

### 空间回归模型结果

```json
{
  "spatial_regression": {
    "model_type": "Spatial Lag Model (SAR)",
    "estimation_method": "Maximum Likelihood",
    "dependent_variable": "y",
    "spatial_coefficient": {
      "rho": 0.423,
      "std_error": 0.056,
      "z_value": 7.55,
      "p_value": 0.000
    },
    "model_fit": {
      "log_likelihood": -234.5,
      "aic": 479.0,
      "bic": 502.3,
      "pseudo_r2": 0.687
    },
    "diagnostics": {
      "lm_lag": 15.23,
      "lm_lag_p": 0.000,
      "lm_error": 8.45,
      "lm_error_p": 0.004,
      "robust_lm_lag": 8.76,
      "robust_lm_lag_p": 0.003,
      "residual_moran_i": 0.023,
      "residual_moran_p": 0.312
    }
  }
}
```

### 地理加权回归结果

```json
{
  "gwr_results": {
    "bandwidth": 15.5,
    "bandwidth_type": "fixed",
    "bandwidth_selection": "AIC",
    "model_fit": {
      "global_r2": 0.723,
      "local_r2_min": 0.512,
      "local_r2_max": 0.894,
      "local_r2_mean": 0.723
    },
    "coefficient_variation": {
      "variable_1": {
        "min": -0.234,
        "max": 0.567,
        "mean": 0.178,
        "std_dev": 0.145
      }
    }
  }
}
```

### 地理探测器结果

```json
{
  "geodetector": {
    "factor_detector": {
      "factors": [
        {
          "name": "factor_1",
          "q_statistic": 0.456,
          "p_value": 0.000,
          "interpretation": "strong explanatory power"
        }
      ]
    },
    "interaction_detector": {
      "interactions": [
        {
          "factor_a": "factor_1",
          "factor_b": "factor_2",
          "q_a": 0.456,
          "q_b": 0.321,
          "q_interaction": 0.678,
          "type": "enhancing"
        }
      ]
    }
  }
}
```

---

## 特殊处理

### 边界效应处理

| 边界类型 | 处理策略 |
|----------|----------|
| 研究区边界 | 使用外缓冲区或排除边界单元 |
| 不连续区域 | 分别分析或使用距离矩阵 |
| 岛屿单元 | 使用k-最近邻权重矩阵 |

### 时空数据处理

| 数据类型 | 建议模型 |
|----------|----------|
| 面板数据 | 空间面板模型（固定/随机效应） |
| 时序数据 | 时空滞后模型 |
| 点过程数据 | 时空点过程模型 |

### 稳健性检验规则

以下情况必须进行稳健性检验：
- 改变权重矩阵类型
- 调整距离阈值或k值
- 改变空间单元尺度
- 排除极端值后重新估计
- 使用不同估计方法（ML vs GMM）
