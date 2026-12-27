---
name: revision-letter
description: Skill for writing effective revision letters and responses to reviewers. Includes templates, strategies, and common phrases for responding to peer review comments.
license: CC BY-NC-SA 4.0
metadata:
  version: 3.0.0
  created: 2026-03-05
  last_reviewed: 2026-06-14
---

# Revision Letter Writing Skill

> 开始前读取[本项规则](./rules.md)，交付前逐项核对并记录依据。缺证暂停，单项不扩展。论文、返修或续做遵循[总流程](../AGENT.md#paper-loop)。

This skill provides comprehensive guidance for writing effective response letters to reviewers and handling manuscript revisions.

---

## Part 1: Overview

### 1.1 Response Letter Purpose

- Address all reviewer comments systematically
- Demonstrate constructive engagement
- Improve manuscript quality
- Increase acceptance chances

### 1.2 Types of Decisions

| Decision | Action Required |
|----------|----------------|
| Accept | Minor corrections |
| Minor Revision | Address most comments |
| Major Revision | Significant work required |
| Reject & Resubmit | Major concerns addressed |
| Reject | Appeal or move on |

---

## Part 2: Response Letter Structure

### 2.1 Standard Format

```
[Date]

Dear Editor [Name],

We thank the editor and reviewers for the constructive comments.
Please find our point-by-point responses below.

================================================================
**General Response:**
[A brief summary of main changes]
================================================================

**Reviewer 1:**

*Comment 1:* [Original comment text]
*Response:* [Detailed response]
*Changes:* [Specific changes made, with location]

*Comment 2:* ...

**Reviewer 2:**

...

================================================================
We hope these revisions satisfy the reviewers.
We look forward to hearing from you.

Sincerely,
[Author Names]
```

---

## Part 3: Response Strategies

### 3.1 Accept and Modify

**When:** Reviewer is correct, and changes are feasible

**Template:**
```
*Comment:* "The sample size is too small for statistical analysis."

*Response:* We appreciate this comment. We agree that a larger sample
would strengthen the analysis. We have added [X] additional samples
from [source], increasing the total from [old] to [new] samples.

*Changes:* 
- Added new data collection in Section 2.1 (Page X)
- Updated Table 1 with new samples
- Re-ran analysis in Section 4.1
```

### 3.2 Agree with Explanation

**When:** Reviewer raises concern, but situation is nuanced

**Template:**
```
*Comment:* "The method description is insufficient for replication."

*Response:* We thank the reviewer for this comment. The method was
described in our original submission, but we acknowledge that some
details were buried in the supplementary materials. We have
streamlined the description in the main text for clarity.

*Changes:* Section 3.2 now includes (Page X):
- Parameter settings: [values]
- Software version: [version]
- Implementation details: [added information]
```

### 3.3 Partially Agree

**When:** Some aspects valid, others not feasible

**Template:**
```
*Comment:* "The authors should compare with [Method X]."

*Response:* We appreciate this suggestion. We attempted to implement
[Method X] as requested. However, [Method X] requires [specific
requirement] which is not available for our dataset.

Instead, we have added comparison with [Alternative Method Y],
which is conceptually similar and widely used in the field.

*Changes:* Added Section 4.3 with comparison to Method Y (Page X)
```

### 3.4 Politely Disagree

**When:** Reviewer misunderstanding or incorrect

**Template:**
```
*Comment:* "The authors claim novelty, but similar methods exist."

*Response:* We thank the reviewer for this comment. We would like to
clarify the distinction between our method and existing ones:

Our method differs in: [Key differences]

Reference [X] uses [approach], while ours uses [different approach]
which addresses [specific issue].

We have revised the text to clarify this distinction (Page X).
```

---

## Part 4: Common Reviewer Comments

### 4.1 Novelty Comments

| Comment | Strategy |
|---------|----------|
| "Lacks novelty" | Emphasize unique contributions |
| "Similar to [Paper X]" | Distinguish from existing work |
| "Incremental work" | Frame as solid incremental contribution |

**Response Template:**
```
We appreciate the reviewer's perspective. While our work builds on
previous research, we believe it makes the following novel
contributions:

1. [Novel contribution 1]
2. [Novel contribution 2]
3. [Novel contribution 3]

We have revised Section 1.3 to clarify these contributions.
```

### 4.2 Methods Comments

| Comment | Strategy |
|---------|----------|
| "Method unclear" | Add step-by-step details |
| "Missing parameter values" | Provide all parameters |
| "Need comparison methods" | Add baselines if feasible |

### 4.3 Validation Comments

| Comment | Strategy |
|---------|----------|
| "Validation insufficient" | Add validation or explain limitation |
| "No statistical test" | Add appropriate tests |
| "Sample size small" | Add more or explain constraints |

### 4.4 Writing Comments

| Comment | Strategy |
|---------|----------|
| "Language needs improvement" | Use professional editing |
| "Difficult to follow" | Restructure and clarify |
| "Figures unclear" | Improve figure quality |

---

## Part 5: Phrase Bank

### 5.1 Thanking Reviewer

- "We thank the reviewer for this constructive comment."
- "We appreciate the reviewer's careful reading."
- "We thank the reviewer for bringing this to our attention."
- "The reviewer makes an excellent point."

### 5.2 Accepting Comments

- "We agree with this assessment."
- "We appreciate this suggestion."
- "We acknowledge this limitation."
- "This is a valid concern."

### 5.3 Disagreeing Politely

- "We would like to respectfully clarify..."
- "We appreciate this comment; however..."
- "We understand the reviewer's concern, but..."
- "We would like to explain our reasoning..."

### 5.4 Describing Changes

- "We have revised..."
- "We have added..."
- "We have modified..."
- "We have rewritten..."
- "As shown in Figure/Table X (Page Y)..."

### 5.5 Explaining Limitations

- "Due to data availability..."
- "Limited by..."
- "We acknowledge this constraint..."
- "This is a known limitation..."

---

## Part 6: Response Format Examples

### 6.1 Detailed Response

```
*Comment 3:* "The authors should explain why they chose random
forest over other classifiers." (Page 6)

*Response:* We thank the reviewer for this comment. Random forest
was selected for the following reasons:

1. **Robustness**: Random forest is less prone to overfitting
   compared to single decision trees (Breiman, 2001).

2. **Performance**: Empirical studies show RF achieves excellent
   performance on remote sensing classification tasks
   (Rodriguez-Galiano et al., 2012).

3. **Feature importance**: RF provides built-in feature importance
   measures, which is valuable for our analysis.

4. **Comparison basis**: RF is widely used as baseline for
   remote sensing classification, enabling fair comparison.

We have added this explanation in Section 3.3 (Page 6).
```

### 6.2 Adding New Analysis

```
*Comment 5:* "The authors should include sensitivity analysis."

*Response:* We appreciate this suggestion. We have added a
sensitivity analysis examining the effect of key parameters.

[Added new Section 4.4: Sensitivity Analysis]

Results show that:
- Optimal bandwidth: [X] m (Figure 8)
- Performance stable within ±[Y]% variation
- Conclusions robust to parameter changes

The new analysis is included in Page X-Y.
```

---

## Part 7: Editor Communication

### 7.1 Major Revision Response

```
Dear Editor,

We thank you for the opportunity to revise our manuscript.
We have carefully addressed all reviewer comments and made
substantial improvements to the paper.

Major changes include:
1. [Major change 1]
2. [Major change 2]
3. [Major change 3]

We believe these changes significantly strengthen the paper
and address the reviewers' concerns.

We look forward to your favorable consideration.

Sincerely,
[Authors]
```

### 7.2 Resubmission Letter

```
Dear Editor,

We are resubmitting our manuscript "[Title]" following the
reviewers' comments.

We have made the following major revisions:

1. Added new validation data (Section 3.3)
2. Included comparison with state-of-the-art methods (Section 4.2)
3. Conducted additional statistical analysis (Section 4.4)

We believe the paper is substantially improved and addresses
all major concerns.

Thank you for your consideration.

Sincerely,
[Authors]
```

---

## Part 8: Quality Checklist

### 8.1 Response Letter

- [ ] All comments addressed
- [ ] Tone professional and respectful
- [ ] Changes clearly indicated
- [ ] Page/figure references accurate
- [ ] No defensive tone

### 8.2 Manuscript Changes

- [ ] All promised changes made
- [ ] Changes consistent throughout
- [ ] No new issues introduced
- [ ] Formatting correct

---

## Part 9: Common Mistakes

### 9.1 Avoid

| Mistake | Problem |
|---------|---------|
| Ignoring comments | Reviewers notice |
| Defensive tone | Creates antagonism |
| Vague responses | "We improved the text" |
| Arguing extensively | May seem uncooperative |

### 9.2 Best Practices

- Address every comment
- Be specific about changes
- Show genuine engagement
- Maintain professional tone

---

## Invocation Examples

This skill should be invoked when:
- "Writing response to reviewers"
- "Preparing revision letter"
- "Handling peer review"
- "Responding to reviewer comments"
- "帮我回复审稿意见"
- "写回复信"
- "SCI 审稿意见怎么回复"

---

## Part 9: TOP SCI vs Top Chinese Revision Letter Writing

### 9.1 TOP SCI Revision Letter Writing

**Activated when:**
- Responding to ISPRS, RSE, IEEE TGARS reviewers
- Target: SCI journals

**Response Structure:**
```
We thank the reviewer for this valuable comment.

Comment: [Quote original comment]

Response: [Explain what was done]

Changes: [Specifically describe changes made with section/page reference]
```

**Key Principles:**
- Address ALL comments
- Be specific, not vague
- Show genuine engagement
- Maintain professional tone
- Provide evidence when disagreeing

### 9.2 Top Chinese Revision Letter Writing

**Activated when:**
- Responding to 遥感学报, 测绘学报 reviewers
- Target: Chinese core journals

**Response Structure:**
```
感谢审稿老师的宝贵意见。

意见 X：[引用原意见]

回复：[说明已做修改]

修改：[具体描述修改内容，包括章节/页码]
```

**关键原则:**
- 回应所有意见
- 具体明确，避免模糊
- 态度诚恳专业
- 不同意见需提供依据
- 符合中文学术规范

### 9.3 Common Response Patterns

**TOP SCI Patterns:**
| Situation | Response |
|-----------|----------|
| Agree | "We thank the reviewer and have revised..." |
| Partially agree | "We partially agree, but..." |
| Disagree politely | "We appreciate the concern, however..." |
| Need more work | "We have added new experiments..." |

**Top Chinese Patterns:**
| Situation | Response |
|-----------|----------|
| 同意修改 | "感谢意见，已按要求修改..." |
| 部分同意 | "部分同意，已修改..." |
| 不同意 | "感谢意见，但考虑到...未做修改" |
| 需要补充 | "已补充相关实验..." |
