# Tools Integration Rules

## 质量标准

### 接口兼容性标准

| 集成类型 | 兼容性要求 | 优先级 |
|----------|-----------|--------|
| Python库集成 | 版本兼容性检查 | 必须 |
| 数据格式转换 | 输入输出格式验证 | 必须 |
| API调用 | 参数类型和返回值验证 | 必须 |
| 坐标系统 | CRS统一性检查 | 必须 |
| 可视化库 | 后端兼容性验证 | 建议 |

### 数据传递准确性标准

| 数据类型 | 精度要求 | 优先级 |
|----------|---------|--------|
| 遥感影像 | 像素值无损失 | 必须 |
| 矢量数据 | 拓扑关系保持 | 必须 |
| 统计指标 | 计算精度≥99% | 必须 |
| 元数据 | 完整性100% | 必须 |
| 时间序列 | 时间戳一致性 | 建议 |

### 错误处理标准

| 错误类型 | 处理要求 | 优先级 |
|----------|---------|--------|
| 数据缺失 | 记录并跳过/填充 | 必须 |
| 格式不兼容 | 抛出明确错误信息 | 必须 |
| 计算异常 | 捕获并记录堆栈 | 必须 |
| 内存不足 | 分块处理或提示 | 建议 |
| 网络超时 | 重试机制（3次） | 建议 |

### 工具版本兼容性标准

| 工具类别 | 版本管理 | 优先级 |
|----------|---------|--------|
| Python环境 | requirements.txt/pipenv | 必须 |
| GIS软件 | 版本锁定 | 必须 |
| 可视化库 | 依赖版本范围 | 必须 |
| 数据库 | 驱动版本匹配 | 建议 |
| 云平台API | SDK版本锁定 | 建议 |

---

## 禁止行为

### 绝对禁止

- 不验证接口兼容性直接集成
- 忽略数据坐标系差异直接处理
- 不处理异常直接崩溃
- 硬编码文件路径和配置
- 在生产环境使用调试输出
- 不记录版本变更信息
- 修改原始数据文件
- 使用未经验证的第三方库

### 不推荐行为

- 使用过时的API或函数
- 跳过错误处理直接执行
- 不进行数据备份直接处理
- 混合使用不同版本的工具
- 在循环中频繁读写文件
- 不记录集成日志

---

## 必做检查

### 集成前检查

- [ ] 确认所有工具的版本兼容性
- [ ] 检查依赖库版本是否冲突
- [ ] 验证输入数据格式和坐标系
- [ ] 准备数据备份机制
- [ ] 设置错误处理和日志记录
- [ ] 确认输出路径和命名规范
- [ ] 准备测试用例和验证数据

### 集成中检查

- [ ] 验证接口参数类型和范围
- [ ] 检查数据传递过程中的精度损失
- [ ] 监控内存和CPU使用情况
- [ ] 记录每个处理步骤的日志
- [ ] 验证中间结果的正确性
- [ ] 检查异常捕获和处理
- [ ] 验证坐标系转换准确性

### 集成后检查

- [ ] 验证输出数据的完整性
- [ ] 检查输出格式符合规范
- [ ] 对比输入输出数据精度
- [ ] 验证元数据信息完整
- [ ] 测试可视化结果正确性
- [ ] 检查日志记录完整性
- [ ] 进行稳定性测试（多次运行）
- [ ] 生成集成报告

---

## 输出格式规范

### 集成配置格式

```json
{
  "integration_config": {
    "tool_name": "tool_name",
    "version": "1.0.0",
    "integration_type": "python_library|api|cli|gui",
    "dependencies": {
      "python": ">=3.8",
      "libraries": [
        {
          "name": "geopandas",
          "version": ">=0.10.0"
        },
        {
          "name": "rasterio",
          "version": ">=1.2.0"
        }
      ]
    },
    "input_spec": {
      "data_type": "raster|vector|tabular",
      "formats": ["tif", "shp", "csv"],
      "crs": "EPSG:4326"
    },
    "output_spec": {
      "data_type": "raster|vector|tabular",
      "formats": ["tif", "geojson"],
      "crs": "EPSG:4326"
    },
    "error_handling": {
      "log_level": "INFO",
      "log_file": "integration.log",
      "retry_attempts": 3
    }
  }
}
```

### 集成日志格式

```json
{
  "integration_log": {
    "session_id": "session_uuid",
    "timestamp": "2024-01-01T00:00:00Z",
    "tool_name": "tool_name",
    "version": "1.0.0",
    "steps": [
      {
        "step_id": 1,
        "step_name": "data_loading",
        "status": "success|warning|error",
        "start_time": "2024-01-01T00:00:00Z",
        "end_time": "2024-01-01T00:00:05Z",
        "duration_ms": 5000,
        "input": {
          "path": "/path/to/input.tif",
          "size_bytes": 1048576
        },
        "output": {
          "path": "/path/to/output.tif",
          "size_bytes": 1048576
        },
        "metrics": {
          "memory_mb": 256,
          "cpu_percent": 45.2
        },
        "errors": [],
        "warnings": []
      }
    ],
    "summary": {
      "total_steps": 5,
      "successful_steps": 4,
      "failed_steps": 1,
      "total_duration_ms": 25000,
      "status": "partial_success"
    }
  }
}
```

### 集成报告格式

```json
{
  "integration_report": {
    "tool_name": "tool_name",
    "version": "1.0.0",
    "integration_date": "2024-01-01",
    "test_cases": [
      {
        "case_id": "TC001",
        "description": "测试描述",
        "input": "输入数据描述",
        "expected_output": "预期输出",
        "actual_output": "实际输出",
        "status": "pass|fail",
        "execution_time_ms": 1000,
        "notes": "备注信息"
      }
    ],
    "metrics": {
      "total_test_cases": 10,
      "passed": 9,
      "failed": 1,
      "success_rate": 0.9,
      "avg_execution_time_ms": 1500
    },
    "compatibility": {
      "python_version": "3.9.7",
      "os": "macOS",
      "dependencies_compatible": true,
      "conflicts": []
    },
    "issues": [
      {
        "issue_id": "ISS001",
        "severity": "high|medium|low",
        "description": "问题描述",
        "resolution": "解决方案"
      }
    ]
  }
}
```

---

## 特殊处理

### 坐标系统转换

| 转换类型 | 处理策略 |
|----------|----------|
| 地理坐标系 → 投影坐标系 | 验证投影参数准确性 |
| 不同投影坐标系转换 | 使用专业转换库 |
| 高程基准转换 | 确认基准面一致 |
| 时间坐标系 | 统一时间格式和时区 |

### 数据精度处理

| 数据类型 | 精度保持策略 |
|----------|-------------|
| 影像数据 | 使用无损压缩 |
| 浮点型数据 | 保持原始精度 |
| 分类数据 | 保持类别完整性 |
| 时间数据 | 使用ISO 8601格式 |

### 性能优化

| 场景 | 优化策略 |
|------|---------|
| 大文件处理 | 分块读取和写入 |
| 批量处理 | 并行处理（多进程） |
| 内存受限 | 使用流式处理 |
| 网络传输 | 压缩和断点续传 |

---

## 安全规范

### 数据安全

| 安全项 | 要求 |
|--------|------|
| 敏感数据 | 加密存储 |
| API密钥 | 环境变量存储 |
| 日志文件 | 不记录敏感信息 |
| 临时文件 | 使用后及时清理 |

### 代码安全

| 安全项 | 要求 |
|--------|------|
| 用户输入 | 验证和过滤 |
| 文件路径 | 防止路径遍历 |
| 命令执行 | 避免shell注入 |
| 第三方库 | 定期更新漏洞
