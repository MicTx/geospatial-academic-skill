# rejection-strategy Rules

## 质量标准

### 拒稿原因分类准确性

| 分类维度 | 要求标准 | 优先级 |
|---------|---------|--------|
| 拒稿类型识别 | 准确区分desk rejection/评审后拒稿/大修 | 必须 |
| 原因归类 | 准确归类为创新性/方法/验证/讨论/语言/范围问题 | 必须 |
| 严重程度评估 | 正确评估问题严重性（致命/严重/一般/轻微） | 必须 |
| 可解决性判断 | 准确判断问题是否可通过修改解决 | 必须 |

### 修改方案质量

| 方案要素 | 要求标准 | 优先级 |
|---------|---------|--------|
| 针对性 | 每个问题必须有对应的修改措施 | 必须 |
| 可行性 | 修改方案在时间和资源上可执行 | 必须 |
| 具体性 | 明确修改位置和具体内容 | 必须 |
| 证据支持 | 提供实验、数据或文献支持 | 建议 |

### 审稿意见响应质量

| 响应要素 | 要求标准 | 优先级 |
|---------|---------|--------|
| 完整性 | 回应每一条审稿意见 | 必须 |
| 专业性 | 使用礼貌、客观、专业的语言 | 必须 |
| 清晰性 | 明确说明修改内容和位置 | 必须 |
| 逻辑性 | 提供充分的理由和证据 | 必须 |

---

## 禁止行为

### 绝对禁止

- 忽视审稿意见，选择性回应
- 情绪化回应审稿人或编辑
- 拒绝承认合理的问题
- 提交虚假修改或伪造数据
- 在未充分修改的情况下声称已完成修改
- 攻击审稿人的专业能力
- 抄袭或引用不存在的文献
- 同时向多个期刊投稿同一稿件

### 不推荐行为

- 对所有意见都拒绝接受，缺乏灵活性
- 修改方案过于模糊，缺乏具体措施
- 在没有充分理由的情况下提出申诉
- 忽略格式和语言要求
- 未仔细审阅修改后的稿件就提交
- 盲目向高影响因子期刊投稿而不考虑匹配度

---

## 必做检查

### 收到拒稿后检查

- [ ] 冷静等待24-48小时，避免情绪化决策
- [ ] 仔细阅读拒稿信和审稿意见
- [ ] 分类整理审稿意见（主要问题/次要问题）
- [ ] 识别拒稿的根本原因
- [ ] 评估拒稿的严重程度和可解决性
- [ ] 判断是否值得申诉或修改

### 修改计划制定检查

- [ ] 为每个主要问题制定修改策略
- [ ] 确定修改的优先级和顺序
- [ ] 评估所需时间和资源
- [ ] 制定详细的修改时间表
- [ ] 准备必要的补充实验或数据
- [ ] 确定目标期刊（如需转投）

### 修改执行检查

- [ ] 逐一回应每条审稿意见
- [ ] 在稿件中明确标注修改位置
- [ ] 提供充分的修改说明和理由
- [ ] 确保语言和格式符合要求
- [ ] 检查是否引入新的问题
- [ ] 修改后进行同行评审

### 提交前验证检查

- [ ] 核对所有审稿意见已回应
- [ ] 验证修改内容已正确实施
- [ ] 检查响应信格式和内容
- [ ] 确认稿件语言质量
- [ ] 核对期刊格式要求
- [ ] 准备cover letter或申诉信

---

## 输出格式规范

### 拒稿分析报告格式

```json
{
  "rejection_analysis": {
    "manuscript_id": "string",
    "journal_name": "string",
    "rejection_type": "desk_rejection|review_rejection|major_revision",
    "rejection_date": "ISO8601",
    "reasons": [
      {
        "category": "novelty|methodology|validation|discussion|language|scope",
        "severity": "critical|major|moderate|minor",
        "description": "string",
        "reviewer_id": "string"
      }
    ],
    "root_cause": "string",
    "action_recommendation": "appeal|revision|transfer|new_journal",
    "target_journal": "string|null"
  }
}
```

### 修改方案格式

```json
{
  "revision_plan": {
    "manuscript_id": "string",
    "revision_type": "major|minor|resubmission",
    "timeline_days": "integer",
    "actions": [
      {
        "comment_id": "string",
        "issue_description": "string",
        "revision_action": "string",
        "location": "string",
        "evidence_required": "boolean",
        "estimated_hours": "integer",
        "priority": "high|medium|low"
      }
    ],
    "additional_experiments": [
      {
        "description": "string",
        "purpose": "string",
        "estimated_time": "string"
      }
    ]
  }
}
```

### 审稿意见响应格式

```json
{
  "response_letter": {
    "manuscript_id": "string",
    "journal_name": "string",
    "response_date": "ISO8601",
    "responses": [
      {
        "comment_id": "string",
        "reviewer_comment": "string",
        "response": "string",
        "changes_made": "string",
        "location": "string",
        "supporting_evidence": "string[]"
      }
    ],
    "summary_of_changes": "string",
    "additional_highlights": "string[]"
  }
}
```

### 申诉信格式

```json
{
  "appeal_letter": {
    "manuscript_id": "string",
    "journal_name": "string",
    "editor_name": "string",
    "appeal_date": "ISO8601",
    "appeal_reasons": [
      {
        "point": "string",
        "evidence": "string"
      }
    ],
    "additional_information": "string",
    "closing_statement": "string"
  }
}
```

---

## 特殊处理

### 不同拒稿类型的处理策略

| 拒稿类型 | 处理策略 | 成功率 |
|---------|---------|--------|
| Desk Rejection（范围不符） | 转投合适期刊 | 中等 |
| Desk Rejection（创新性不足） | 加强创新性阐述后转投 | 中等 |
| Desk Rejection（质量问题） | 大修后转投或申诉 | 低 |
| 评审后拒稿（可修改问题） | 大修后重新投稿 | 中等 |
| 评审后拒稿（根本性缺陷） | 重新设计研究或转投低层次期刊 | 低 |

### 申诉成功率评估

| 申诉理由 | 成功率 | 建议 |
|---------|--------|------|
| 事实性错误 | 中等 | 可尝试 |
| 范围误判 | 中等 | 可尝试 |
| 程序问题 | 中等 | 可尝试 |
| 不同意审稿意见 | 低 | 不推荐 |
| 情绪不满 | 极低 | 不推荐 |

### 转投期刊选择原则

| 当前拒稿原因 | 推荐期刊类型 | 示例 |
|-------------|-------------|------|
| 创新性不足（ISPRS） | 中等影响因子遥感期刊 | Remote Sensing, GIScience |
| 方法深度不够（IEEE） | 应用型遥感期刊 | IEEE J-STARS, MDPI Remote Sensing |
| 范围不符（Nature） | 高水平子刊 | Nature Communications, Science Advances |
| 语言问题 | 提供编辑服务的期刊 | PLOS ONE, Springer OA期刊 |

### 时间管理建议

| 修改类型 | 建议时间 | 注意事项 |
|---------|---------|---------|
| 小修 | 1-2周 | 重点关注细节问题 |
| 大修 | 1-3个月 | 可能需要补充实验 |
| 重新投稿 | 2-4周 | 需要适应新期刊风格 |
| 申诉准备 | 3-7天 | 收集证据，保持专业 |

---

## 持续改进

### 拒稿经验记录

每次拒稿后应记录：
- 拒稿原因和模式
- 修改措施的效果
- 申诉或转投的结果
- 吸取的教训

### 下次投稿改进清单

- [ ] 根据拒稿反馈优化选题
- [ ] 加强方法学描述
- [ ] 增加验证实验
- [ ] 深化讨论部分
- [ ] 改进语言表达
- [ ] 选择更匹配的期刊
