---
name: literature-workflow
description: Comprehensive literature research workflow combining search, screening, deduplication, and export. End-to-end workflow for systematic reviews and academic research.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-12-27
---

# Literature Research Workflow Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides a comprehensive end-to-end workflow for literature research, integrating search, screening, deduplication, and export capabilities.

---

## Overview

### Complete Workflow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    LITERATURE RESEARCH WORKFLOW                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐ │
│  │  Define  │───▶│  Search  │───▶│ Dedupe   │───▶│ Screening│ │
│  │ Keywords │    │   Loop   │    │          │    │          │ │
│  └──────────┘    └──────────┘    └──────────┘    └──────────┘ │
│       │                                                  │       │
│       │                   ┌──────────┐                  │       │
│       └─────────────────▶│  Export  │◀─────────────────┘       │
│                          │          │                          │
│                          └──────────┘                          │
└─────────────────────────────────────────────────────────────────────┘
```

### When to Use This Skill

- Systematic literature review
- Building literature database
- Research paper preparation
- Meta-analysis preparation
- Literature survey

---

## 运行流程

先读[执行说明和样例](references/implementation-and-examples.md)。使用[统一的配置](references/example.json)与[可执行脚本](../scripts/literature.py)。根据任务只执行需要的阶段。

1. 明确检索范围与纳排判据。先在已知正反例上试筛。保存配置及其版本。
2. 读入获准使用的题录，或明确选择公开检索提供方。记录时间、来源、检索式、上限及命中数。访问失败时报告缺口，不能记作零命中。
3. 对照原始下标检查合并映射和待确认版本。初筛记录纳入、排除及待核原因，区分报告数和研究数。
4. 回读导出文件。完整报告与原始题录、代码、配置分别列入验收依赖。未经全文核对不得将初筛数作为最终纳入数。

## Best Practices

### Workflow Tips

1. **Start Small**: Test with fewer keywords first
2. **Save Checkpoints**: Save each completed batch in its own folder
3. **Monitor Progress**: Inspect the per-query counts and limits
4. **Handle Errors**: Implement robust error handling
5. **Review Results**: Always manually verify final papers

### Quality Checklist

- [ ] Keywords carefully selected
- [ ] Appropriate databases chosen
- [ ] Delay settings respected
- [ ] Deduplication threshold appropriate
- [ ] Screening criteria clear
- [ ] Results manually verified
- [ ] Exported to multiple formats

---

## 交付

交付检索记录、去重映射、筛选依据、待核项与导出结果。说明记录缺失、截断、未访问来源和可能偏倚。

## Integration Summary

This workflow integrates all literature skills:
- **literature-search-loop**: Search
- **literature-deduplication**: Deduplicate  
- **literature-screening**: Screen
- **results-export**: Export

---

## Invocation Examples

This skill should be invoked when:
- "Run complete literature workflow"
- "Systematic review from start to finish"
- "Build literature database"
- "Quick literature search"
- "End-to-end research pipeline"
