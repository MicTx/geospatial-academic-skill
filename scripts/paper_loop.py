"""Geo-Academy planner. The host agent executes skills and verifies evidence."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import tempfile
import uuid

if __package__:
    from . import evidence
    from .intent import (AUDIT, LITERATURE, NO_PROSE, OPERATIONS, OPERATION_SKILLS, WHOLE_PAPER, WRITERS, parse_request,
                         has_sections, inferred_stages, repair_allowed, stored_policy, writing_scope)
    from .routes import ROOT, TRIGGERS, DOMAINS, directory
else:
    import evidence
    from intent import (AUDIT, LITERATURE, NO_PROSE, OPERATIONS, OPERATION_SKILLS, WHOLE_PAPER, WRITERS, parse_request,
                         has_sections, inferred_stages, repair_allowed, stored_policy, writing_scope)
    from routes import ROOT, TRIGGERS, DOMAINS, directory


def scope_conflict(state, reason):
    return dict(state, status='scope_conflict', requested_operations=[],
                scope_conflict=reason + '。保留原记录，按批准范围重新建项')


def reconcile_policy(state):
    """Project a legacy plan without rewriting accepted stages or broadening scope.

    show and review use this same projection. Only a successful state transition
    persists it, including the original IDs of any stages that were removed.
    """
    if state['status'] == 'scope_conflict':
        return state
    try:
        policy = stored_policy(state)
    except ValueError as error:
        return scope_conflict(state, str(error))
    if policy is state:
        return state
    projected = dict(state, **policy)
    steps, index = state['steps'], state['index']
    ids = state.get('stage_ids', list(range(len(steps))))
    if len(ids) != len(steps) or len(set(ids)) != len(ids):
        raise ValueError('阶段编号与计划不符')
    previous_ops = state.get('requested_operations')
    if previous_ops is None:
        previous_ops = {op for op, pattern in OPERATIONS.items()
                        if OPERATION_SKILLS[op] in steps and re.search(pattern, state['goal'], re.I)}
    lost = set(previous_ops) - set(policy['requested_operations'])
    # Compare actual routes. A v3.4.0 state has no intent, and an old
    # quotation could itself be the only source of a narrow ("only") scope.
    changed = policy['intent'] != state.get('intent')
    inferred = (not state.get('only') and (changed or state.get('scoped'))
                and has_sections(state['goal']))
    old_revision = (state.get('material') == 'draft' and not state.get('scoped')
                    and 'revision-letter' in steps)
    if lost or inferred or old_revision or (changed and 'intent' not in state):
        try:
            fresh = plan(state['goal'], state.get('material', 'auto'), only=state.get('only', ()))
        except ValueError as error:
            return scope_conflict(projected, str(error))
        obsolete = {OPERATION_SKILLS[op] for op in lost if op in OPERATION_SKILLS}
        if inferred or ('intent' not in state and fresh['scoped']):
            try:
                obsolete.update(inferred_stages(state))
            except ValueError as error:
                return scope_conflict(projected, str(error))
            for key in ('context', 'deliverable', 'reason'):
                projected[key] = fresh[key]
            if fresh['scoped']:
                projected['scoped'] = True
                projected['allowed_steps'] = list(dict.fromkeys(steps))
        obsolete.difference_update(fresh['steps'])
        projected['excluded'] = sorted(set(projected['excluded']) | obsolete)
        # Rebuild a completely displaced route only if untouched. Never
        # repurpose an old stage ID, erase history or grant a new operation.
        replace = (old_revision and 'revision-letter' not in fresh['steps']) or (
            inferred and obsolete.issuperset(steps))
        if replace:
            if (index or state['history'] or state['status'] != 'active'
                    or set(fresh['requested_operations']) - set(policy['requested_operations'])
                    or set(fresh['steps']) & set(projected['excluded'])):
                return scope_conflict(projected, '旧计划与当前交付范围不符')
            projected['previous_steps'] = steps
            prior = list(state.get('excluded_stages', []))
            projected['excluded_stages'] = prior + [
                dict(skill=name, stage_id=key) for name, key in zip(steps, ids)]
            first = max([*ids, *(e['stage_id'] for e in prior)], default=-1) + 1
            steps = fresh['steps']
            ids = list(range(first, first + len(steps)))
            projected.update(steps=steps, stage_ids=ids, context=fresh['context'],
                             reason=fresh['reason'], deliverable=fresh['deliverable'])
            if projected.get('scoped') or fresh['scoped']:
                projected.update(scoped=True, allowed_steps=list(dict.fromkeys(steps)))
    permitted = [repair_allowed(projected, skill) for skill in steps]
    removed = [dict(skill=name, stage_id=key) for name, key, ok in zip(steps, ids, permitted) if not ok]
    if removed:
        projected['excluded_stages'] = [*state.get('excluded_stages', []), *removed]
        # A successful historical action cannot be silently erased. Do not
        # turn a plan with no authorized work into a completed project either.
        if (not any(permitted) or not all(permitted[:index]) or
                (state['status'] != 'active' and index < len(steps) and not permitted[index])):
            return scope_conflict(projected, '旧计划与授权范围冲突')
    projected['steps'] = [name for name, ok in zip(steps, permitted) if ok]
    projected['stage_ids'] = [key for key, ok in zip(ids, permitted) if ok]
    if projected.get('scoped'):
        projected['allowed_steps'] = list(dict.fromkeys(projected['steps']))
    if index == len(projected['steps']) and state['status'] == 'active':
        projected['status'] = 'done'
    return projected


def companions(state, root=None):
    """Resolve optional guidance at each handoff, including resumed runs."""
    state = reconcile_policy(state)
    if state['status'] != 'active':
        return []
    step = state['steps'][state['index']]
    names = []
    if step in ('literature-search-loop', 'literature-screening',
                'research-question-design', 'scientific-question-design', AUDIT):
        names.append('academic-research-suite')
    if step in WRITERS or step == 'revision-letter' or (
            step == AUDIT and 'polish' in state['features']):
        names.append('research-writing-skill')
    if step in ('quantitative-methods', 'gis-spatial-analysis', 'tools-integration'):
        names.append('scientific-toolkit-skill')
    if step == 'results-export' and 'office' in state['features']:
        names.append('office-academic-skill')
    if step == 'quantitative-methods' and 'autoresearch' in state['requested_operations']:
        names.append('codex-autoresearch')
    if root is None:
        root = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'skills'
    return [dict(name=name, installed=(root / name / 'SKILL.md').is_file(),
                 requires_git_authorization=name == 'codex-autoresearch') for name in names]


def rule_files(state):
    """Return required files for this step, including the requested domain context."""
    names = [state['steps'][state['index']], *state.get('context', [])]
    paths = []
    for name in dict.fromkeys(names):
        folder = directory(name)
        rule = folder + '/rules.md'
        entry = (ROOT / folder / 'SKILL.md').read_text(encoding='utf8')
        if (f'\nname: {name}\n' not in entry or '](./rules.md)' not in entry
                or 'AGENT.md#paper-loop)' not in entry or not (ROOT / rule).read_text(encoding='utf8').strip()):
            raise ValueError('技能入口或规则无效 ' + name)
        paths.append(rule)
    return paths


METHODS = ('experimental-design', 'planted-truth', 'data-acquisition', 'gis-spatial-analysis',
           'quantitative-methods', 'causal-inference')
INTERPRETATION = ('results-analysis', 'acceptance-gate', 'tools-integration', 'conclusion-abstraction')
ANALYSIS = METHODS + INTERPRETATION
DELIVERY = ('journal-templates', 'results-export')
REPAIRS = (
    ('引用不符|引用错误|原文不符|页码错误', 'literature-pdf'),
    ('漏检|缺少文献|检索式', 'literature-search-loop'),
    ('空间泄漏|空间自相关|坐标系', 'gis-spatial-analysis'),
    ('因果识别|混杂因素', 'causal-inference'),
    ('跨区验证|稳健性|缺基线|置信区间|消融实验', 'quantitative-methods'),
    ('图例|比例尺|图表错误', 'tools-integration'),
    ('过度外推|结论过强', 'conclusion-abstraction'),
    ('回复遗漏|漏回', 'revision-letter'),
)


# Deliverable and adversarial question for each handoff.
GUIDANCE = {
    'scientific-question-design': ('列出对象、尺度、预测和否证条件', '什么观测会推翻你的解释？'),
    'research-question-design': ('把缺口映射到变量、比较组和估计目标', '现有观测能区分竞争解释吗？'),
    'literature-search-loop': ('提交可重放检索式、日期与命中表', '换用邻域术语会漏掉哪篇关键工作？'),
    'literature-deduplication': ('保留合并映射与版本依据', '同一数据集的多篇报告算了几次？'),
    'literature-screening': ('逐条记录纳排理由与分歧', '无效应研究是否被系统排除？'),
    'literature-pdf': ('定位原文页表与支持的主张', '原文是否只在更窄条件下成立？'),
    'literature-workflow': ('对账检索、去重、筛选与证据表', '排除记录能还原最终分母吗？'),
    'literature-login': ('核对访问授权与可用馆藏', '能否通过开放版本取得原文？'),
    'experimental-design': ('冻结比较基线、划分与失败判据', '相邻像元跨集合会虚增精度吗？'),
    'planted-truth': ('记录正式流程的真值恢复、故障触发与实跑分母', '刻意错位的栅格能通过同一套检查吗？'),
    'data-acquisition': ('给出来源、许可、时空覆盖与缺失表', '缺测是否集中在某类区域？'),
    'gis-spatial-analysis': ('核验投影、邻接定义和尺度敏感性', '换空间单元后方向会反转吗？'),
    'quantitative-methods': ('复跑基线、效应区间与留出验证', '去掉最有利的区域仍成立吗？'),
    'causal-inference': ('列出识别假设、混杂路径和安慰剂检验', '空间溢出会污染对照组吗？'),
    'results-analysis': ('将估计值和不确定性定位到输出', '异常值是否主导了效应？'),
    'acceptance-gate': ('核对留出边界、参照独立性与逐条主张的验收记录', '留出样本曾用于调参，或与训练共享同源标签吗？'),
    'tools-integration': ('交付图件及绘图脚本、单位和图例', '统一色阶后差异还明显吗？'),
    'conclusion-abstraction': ('逐句标注证据与适用边界', '哪句话超出了采样范围？'),
    'philosophical-analysis': ('区分观测、假设与机制', '相关性被误作了机制吗？'),
    'innovation-refinement': ('与最近邻工作逐项对比新增知识', '换研究区之外新增了什么？'),
    'research-paper-writing': ('先按第 1–12 步核对核心发现、方法与结果、段落任务和图序，再按第 13–15 步写主题句、结句和支撑句，最后写摘要',
                               '逐条反查解释和结果，有没有遗漏反例或超出验证范围的结论？'),
    'review-paper-writing': ('按证据强度综合冲突和空白', '异质性是否使合并结论失效？'),
    'methodology-paper': ('交付算法、复杂度、消融和失败案例', '等算力比较还有优势吗？'),
    'short-communication': ('围绕单一发现保留最小复现信息', '删减是否遮蔽了关键限制？'),
    'interdisciplinary-writing': ('对齐跨学科构念和测量口径', '同名变量是否度量了不同对象？'),
    'top-journal-analysis': ('按严重性列出拒稿理由和补证位置', '最强反例能否推翻中心主张？'),
    'journal-templates': ('对照当期指南检查匿名稿与作者声明', '哪些声明仍需作者本人确认？'),
    'results-export': ('回读导出稿并比对图表与引文', '交叉引用与附件版本一致吗？'),
    'revision-letter': ('按意见编号绑定回应、证据与修订行号', '正文是否兑现了回复中的承诺？'),
    'rejection-strategy': ('区分选刊错配和研究缺陷，比较转投方案', '换刊后仍会被哪条意见否决？'),
    'remote-sensing': ('核验传感器、合成窗口与地面验证', '季节差异能解释变化吗？'),
    'gis-applications': ('核对坐标变换与空间连接', '边界对象被重复统计了吗？'),
    'spatial-analysis': ('报告权重矩阵与残差诊断', '结论依赖邻域定义吗？'),
    'urban-planning': ('区分规划建议和实证支持范围', '受益与受损群体是否被平均值掩盖？'),
}


WRITING_GUIDANCE = {
    'method': ('按作者材料应用 15 步写作法。先核对主张与证据，未要求正文时交论证提纲',
               '现有材料能支持哪一步，哪些论断仍待核实？'),
    'outline': ('只交第 1–12 步的主张、证据表、CARS、质疑与回应、段落任务和图序，不写正文。无结果时交研究计划与待证问题',
                '哪些目的没有对应结果，哪些解释缺证或超出时空范围？'),
    'check': ('按指定范围核对证据表，列原句位置、证据缺口、可写范围与补证动作，不改写正文',
              '从方法到结果、从解释回到原始输出都能逐项追溯吗？'),
    'section': ('只处理指定内容，先查证据与推断边界，按需写主题句、结句和支撑句',
                '指定内容的每个数字和判断都能回到原始材料吗？'),
    'polish': ('保留原有结构和原意，先标出缺证表述，再润色约定内容',
               '修订是否改变了数值、因果语气或适用范围？'),
}


def brief(state):
    if not state.get('supervised'):
        return None
    state = reconcile_policy(state)
    card = dict(status=state['status'],
                standard=('中文核心 · 界定本土问题、机制和应用边界，核对中英文摘要与术语'
                          if state['mode'] == '中文核心' else
                          'TOP SCI · 对照国际前沿、跨区可迁移性和可复现性，校准英文主张'))
    card['prohibitions'] = state.get('prohibitions', [])
    card['accepted'] = [e['artifact'] for e in accepted_events(state)]
    card['decisions'] = [dict(question=e['question'], answer=e['note'])
                         for e in state['history'] if e['action'] == 'answer']
    if state['status'] == 'active':
        skill = state['steps'][state['index']]
        task, challenge = GUIDANCE[skill]
        if skill == 'research-paper-writing':
            card['guide'] = 'research-paper-writing/references/fifteen-steps.md'
            intent = state['intent'] if 'intent' in state else parse_request(state['goal']).text
            if state.get('scoped'):
                scope = state.get('deliverable') or writing_scope(intent, state['goal']) or 'section'
                task, challenge = WRITING_GUIDANCE[scope]
            elif 'polish' in stored_policy(state)['features'] and not re.search(WHOLE_PAPER, intent, re.I):
                task, challenge = WRITING_GUIDANCE['polish']
        elif skill in WRITERS and state.get('scoped') and state.get('deliverable') == 'outline':
            task = '只交本稿型的提纲，不写正文。' + task
        card.update(skill=skill, task=task, challenge=challenge)
    elif state['status'] == 'scope_conflict':
        card.update(pending=state['scope_conflict'], owner='supervisor')
    elif state['status'] != 'done':
        last = state['history'][-1]
        card.update(pending=last['note'], owner='author' if last['action'] == 'ask' else 'supervisor')
    return card


def plan(goal, material='auto', limit=3, *, only=(), language='auto'):
    if not goal.strip() or not 1 <= limit <= 10:
        raise ValueError('需要明确目标，返工上限为 1–10')
    request = parse_request(goal, material, only)
    intent, narrow, positive = request.text, request.narrow, request.positive
    scope, material = request.scope, request.material
    hits, context = set(request.hits), list(request.context)
    excluded = request.excluded
    mode = '中文核心' if re.search(r'中文(?:核心|期刊|[^，。；]{0,24}(?:论文|综述|研究稿))|国内期刊|遥感学报|测绘学报|武汉大学学报|北大学报|(?<![a-z])EI(?![a-z])', positive, re.I) else 'TOP SCI'
    if re.search(r'(?<![a-z])SCI(?:E)?(?![a-z])', positive, re.I):
        mode = 'TOP SCI'
    writer = next((w for w in WRITERS if w in hits), None)
    mentor = bool(re.search('导师|supervisor|教授指导', positive, re.I))
    full = not narrow and bool(re.search('全流程|全生命周期|从选题到投稿|end.to.end', intent, re.I))
    if not hits and (narrow or (mentor and not full and
                                (request.denials or material not in ('draft', 'reviews')))):
        raise ValueError('请明确交付物或提供稿件、审稿意见')
    single_writing_task = bool(writer) and scope is not None and (
        scope != 'polish' or narrow or AUDIT not in hits)
    if single_writing_task and (scope in ('outline', 'check') or re.search(NO_PROSE, goal, re.I)):
        full = False
    if mentor and not narrow and not single_writing_task and scope != 'polish':
        full = (full or bool(writer)
                or bool(hits & {'revision-letter', 'rejection-strategy'}))
    requested = [k for k in ('literature-login',) + LITERATURE + ANALYSIS if k in hits]
    direct = narrow or (not full and (
        single_writing_task or hits - DOMAINS in ({'acceptance-gate'}, {'planted-truth'})))
    steps = requested + [k for k in TRIGGERS if k in hits and k not in requested
                         and k not in DOMAINS and k not in DELIVERY]
    if direct:
        if only:
            # Each occurrence is a separate stage, even if it uses the same skill.
            steps = list(only)
        reason = '限定交付范围'
    elif 'rejection-strategy' in hits:
        reason = '拒稿与转投'
        steps = ['rejection-strategy', *requested, AUDIT, 'journal-templates']
    elif 'revision-letter' in hits or material == 'reviews':
        reason = '先补审稿所需证据，再逐条回复和复核'
        steps = [*requested, 'revision-letter', AUDIT]
    elif material == 'draft' and (full or writer or AUDIT in hits or not hits - DOMAINS):
        reason = '现稿诊断'
        steps = [AUDIT, *requested]
        if full or writer or 'polish' in request.features:
            steps += [writer or WRITERS[-1], AUDIT]
    elif writer or (full and 'literature-workflow' not in hits):
        writer = writer or WRITERS[-1]
        steps = ['scientific-question-design', *LITERATURE, 'research-question-design']
        if writer == 'review-paper-writing':
            reason = '综述检索与证据综合'
            steps += [k for k in ('planted-truth', 'quantitative-methods',
                                  'acceptance-gate', 'tools-integration') if k in hits]
        else:
            reason = '实证研究与写作'
            if material == 'results':
                reason = '复用已有结果，按需补分析'
                steps += [k for k in METHODS if k in hits]
            else:
                steps += [k for k in METHODS if k in hits or k in
                          ('experimental-design', 'data-acquisition', 'quantitative-methods')]
            steps += [k for k in INTERPRETATION if k != 'acceptance-gate' or k in hits]
        steps += ['innovation-refinement', writer, AUDIT]
    else:
        reason = '按所需技能及依赖排序'
    if 'literature-login' in hits and 'literature-login' not in steps:
        position = next((i for i, name in enumerate(steps) if name in LITERATURE), 0)
        steps.insert(position, 'literature-login')
    if full and 'literature-workflow' not in hits:
        hits.add('journal-templates')
    steps += [k for k in DELIVERY if k in hits and k not in steps]
    if not steps:
        steps = [k for k in context if k in hits]
    steps = [k for k in steps if k not in excluded]
    if not steps:
        raise ValueError('请明确交付物或提供稿件、审稿意见')
    if language == 'auto':
        language = 'zh' if (mode == '中文核心' or re.search('中文(?:回复|输出|撰写|沟通)', positive)
                            or (not re.search(r'(?<![a-z])SCI(?:E)?(?![a-z])', positive, re.I)
                                and re.search(r'[\u4e00-\u9fff]', positive)
                                and not any(k in WRITERS for k in steps))) else 'en'
        if re.search(r'英文(?:回复|输出|撰写)|\bin english\b', positive, re.I):
            language = 'en'
    return dict(supervised=mentor, goal=goal, language=language, material=material, mode=mode, context=context, steps=steps,
                intent=intent, only=list(only), deliverable=scope if single_writing_task else None,
                allowed_steps=list(dict.fromkeys(steps)) if direct else None,
                stage_ids=list(range(len(steps))), **request.policy(),
                reason=reason, scoped=direct, index=0, status='active',
                retries=0, limit=limit, history=[])


def advance(state, action, note, target=None, *, artifact="", challenge=""):
    """In-memory planning only. File-backed transitions require their state path."""
    if state.get('file_evidence') or state.get('strict'):
        raise ValueError('文件验收项目须经 record 检查当前文件状态')
    projected = reconcile_policy(state)
    _advance(projected, action, note, target, artifact=artifact, challenge=challenge)
    if projected is not state:
        state.update(projected)


def _advance(state, action, note, target=None, *, artifact="", challenge="", proof=None):
    i = state['index']
    steps = state['steps']
    supervised = state.get('supervised')
    if action in ('ask', 'answer') and not supervised:
        raise ValueError('作者决策仅用于导师模式')
    if (artifact or challenge) and not (supervised and action == 'pass'):
        raise ValueError('产物与反驳仅用于导师验收')
    required = 'blocked' if action in ('resume', 'answer') else 'active'
    if state['status'] != required or not note.strip():
        raise ValueError('状态不允许此操作或缺少证据/原因')
    stage = state['stage_ids'][i]
    event = dict(index=i, stage_id=stage, skill=steps[i], action=action, note=note.strip())
    if target and action != 'fail':
        raise ValueError('--to 仅用于 fail')
    if action == 'pass':
        if state.get('strict') and not (proof and proof.get('review_id') and proof.get('checks')):
            raise ValueError('严格验收必须通过 record 核查文件与清单')
        event['rules'] = rule_files(state)
        evidence.checklist(ROOT, event['rules'])
        if supervised:
            if not artifact.strip() or not challenge.strip():
                raise ValueError('导师验收需要 --artifact 产物定位和 --challenge 反驳核查记录')
            event.update(artifact=artifact.strip(), challenge=challenge.strip())
        if proof:
            event.update(proof)
        state['index'] += 1
        if state['index'] == len(steps):
            state['status'] = 'done'
    elif action == 'fail':
        if target is None:
            target = next((skill for pattern, skill in REPAIRS
                           if re.search(pattern, note, re.I)), steps[i])
        if target not in TRIGGERS:
            raise ValueError('未知返工技能')
        if not repair_allowed(state, target):
            state['status'] = 'blocked'
            event.update(action='block', target=target, reason='返工超出约定范围')
            state['history'].append(event)
            return
        event['target'] = target
        previous = next((e for e in reversed(state['history']) if e['action'] == 'fail'), None)
        if (previous and previous.get('stage_id', previous['index']) == stage
                and all(previous[k] == event[k] for k in ('skill', 'note', 'target'))):
            state['status'] = 'stalled'
        elif state['retries'] >= state['limit']:
            state['status'] = 'limit'
        else:
            state['retries'] += 1
            # Replay affected descendants. Insert a missing prerequisite before rechecking.
            if target in steps[:i+1]:
                state['index'] = i - steps[:i+1][::-1].index(target)
            else:
                ids = state['stage_ids']
                ids.insert(i, max([*ids, *(r['stage_id'] for r in state.get('excluded_stages', ()))]) + 1)
                steps.insert(i, target)
        if supervised:
            event['restart'] = state['index']
    elif action in ('answer', 'resume'):
        last = state['history'][-1]
        if (action == 'answer') != (last['action'] == 'ask'):
            raise ValueError('作者待决用 answer，材料阻塞用 resume')
        if action == 'answer':
            event['question'] = last['note']
        state['status'] = 'active'
    elif action in ('block', 'ask'):
        state['status'] = 'blocked'
    else:
        raise ValueError('未知操作')
    state['history'].append(event)


def accepted_events(state):
    accepted = []
    for event in state['history']:
        if event['action'] == 'pass':
            accepted.append(event)
        elif event['action'] in ('fail', 'recheck'):
            del accepted[event['restart']:]
    return accepted


def stale_files(state, path):
    stale = []
    for event in accepted_events(state):
        changed = evidence.changed_files(path, event, ROOT)
        if state.get('strict') and not event.get('review_id'):
            changed.append('旧版严格清单未绑定证据版本')
        if changed:
            stale.append(dict(index=event['index'], skill=event['skill'], artifact=event['artifact'],
                              changed=changed, claims=event.get('claims', [])))
    return stale


def effective_state(state, path):
    # Only active and completed records can be reopened. A pre-existing
    # author/material block must be resolved before a stale review can start.
    stale = stale_files(state, path) if state.get('file_evidence') else []
    status = state['status']
    if stale and status in ('active', 'done'):
        status = 'needs_review'
    return status, stale


def record(state, path, args):
    projected = reconcile_policy(state)
    if projected['status'] == 'scope_conflict':
        raise ValueError(projected['scope_conflict'])
    if projected is not state:
        state.update(projected)
    status, stale = effective_state(state, path)
    if status == 'needs_review' and args.action != 'recheck':
        raise ValueError('证据已过期，恢复原文件或先运行 recheck，未改变状态和额度')
    proof = {}
    if args.action == 'recheck':
        if status != 'needs_review':
            raise ValueError('当前无可复核的过期产物，若有阻塞请先解除')
        first = stale[0]
        if state['retries'] >= state['limit']:
            raise ValueError('复核额度用尽，保留版本与待决问题')
        state['retries'] += 1
        state.update(index=first['index'], status='active')
        state['history'].append(dict(first, action='recheck', restart=first['index'],
                                     note='产物已变化或不可读'))
        return
    if args.action == 'review' and not state.get('strict'):
        raise ValueError('review 仅用于严格验收项目')
    if state.get('file_evidence') and args.action in ('pass', 'review'):
        if status != 'active':
            raise ValueError('当前状态不允许验收')
        if args.action == 'review':
            return evidence.review_form(state, path, args, ROOT, rule_files(state))
        proof = evidence.prepare(state, path, args, ROOT, rule_files(state))
    elif args.depends_on or args.claim or args.checks or args.self_contained:
        raise ValueError('登记依赖和检查项需要启用文件验收的项目')
    _advance(state, args.action, args.note, args.to, artifact=args.artifact,
             challenge=args.challenge, proof=proof)


def display(state, path):
    state = reconcile_policy(state)
    status, stale = effective_state(state, path)
    card = brief(state)
    if state.get('file_evidence'):
        card['stale'] = stale
        if stale:
            card['accepted'] = card['accepted'][:stale[0]['index']]
            if status == 'needs_review':
                card['status'] = status
                for key in ('task', 'challenge', 'skill', 'guide'):
                    card.pop(key, None)
    current = directory(state['steps'][state['index']]) if status == 'active' else None
    rules = rule_files(state) if current else []
    result = dict(state, supervisor=card, current=current, status=status, rules=rules,
                  companions=companions(state) if current else [])
    if state.get('strict') and current:
        result['checklist'] = evidence.checklist(ROOT, rules)
    if stale:
        result['recorded_status'] = state['status']
    return result


@contextmanager
def publication_lock(path):
    """Serialize the compare-and-replace, independently of the replaced inode."""
    if os.name == 'nt':
        import msvcrt
        # Windows cannot lock the directory itself. Keep one stable lock file
        # across replacements, including when a writer is interrupted.
        with path.with_name('.' + path.name + '.lock').open('a+b') as stream:
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)


def publish_state(path, state, original, output):
    """Validate the state and evidence again after acquiring the publication lock."""
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False, encoding='utf8') as f:
        try:
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
            f.close()
            with publication_lock(path):
                if original is None:
                    os.link(f.name, path)
                else:
                    if path.is_symlink() or path.read_bytes() != original:
                        raise ValueError('任务已被其他操作更新，请用 show 核对后重试')
                    # Waiting for another writer can outlive a review. Check
                    # artifacts, their discovered dependencies, rules and
                    # checklists under the same lock as the final replacement.
                    if (state.get('file_evidence') and
                            stale_files(state, path) != output['supervisor']['stale']):
                        raise ValueError('等待写入时证据发生变化，请用 show 核对后重试')
                    os.replace(f.name, path)
        finally:
            f.close()
            Path(f.name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('action', choices=['plan', 'start', 'show', 'review', 'pass', 'fail', 'block', 'resume', 'ask', 'answer', 'recheck'])
    parser.add_argument('note', nargs='?', default='')
    parser.add_argument('--material', choices=['auto', 'topic', 'draft', 'results', 'reviews'], default='auto')
    parser.add_argument('--only', action='append', choices=TRIGGERS, default=[])
    parser.add_argument('--language', choices=['auto', 'en', 'zh'], default='auto')
    parser.add_argument('--limit', type=int, default=3)
    parser.add_argument('--to', choices=TRIGGERS)
    parser.add_argument('--artifact', default='')
    parser.add_argument('--challenge', default='')
    parser.add_argument('--strict', action='store_true', help='Require itemized checks and source declarations')
    parser.add_argument('--checks', default='', help='JSON of checklist verdicts, relative to state')
    parser.add_argument('--depends-on', action='append', default=[], help='Repeat for data, code and outputs')
    parser.add_argument('--change-reason', default='', help='Explain replaced sources or retaining a reviewed artifact')
    parser.add_argument('--claim', action='append', default=[], help='Repeat for each claim ID')
    parser.add_argument('--self-contained', default='', help='Explain why no external input is needed')
    args = parser.parse_args()
    if any((args.artifact, args.depends_on, args.claim, args.self_contained,
            args.change_reason)) and args.action not in ('review', 'pass'):
        parser.error('仅 review 和 pass 接受证据字段')
    if (args.challenge or args.checks) and args.action != 'pass':
        parser.error('仅 pass 接受反驳和已填清单')
    if args.to and args.action != 'fail':
        parser.error('--to 仅用于 fail')
    if (args.only or args.strict or args.language != 'auto') and args.action not in ('plan', 'start'):
        parser.error('--only、--strict 与 --language 仅用于 plan 或 start')
    path = args.file
    original = None
    try:
        if args.action in ('plan', 'start'):
            state = plan(args.note, args.material, args.limit, only=args.only, language=args.language)
            if args.strict:
                state.update(supervised=True, strict=True)
                if args.action == 'start':
                    state['run_id'] = uuid.uuid4().hex
            if state['supervised']:
                state['file_evidence'] = True
        else:
            if path.is_symlink():
                raise ValueError('状态文件不能是符号链接')
            original = path.read_bytes()
            state = json.loads(original, object_pairs_hook=evidence.unique_keys)
            if not isinstance(state, dict) or (state.get('strict') and not (
                    state.get('file_evidence') and state.get('supervised'))):
                raise ValueError('状态文件缺少验收配置')
            if args.change_reason and not state.get('strict'):
                raise ValueError('--change-reason 仅用于严格验收')
            if args.action != 'show':
                form = record(state, path, args)
                if args.action == 'review':
                    print(json.dumps(form, ensure_ascii=False, indent=2))
                    return
        output = display(state, path)
        if args.action in ('pass', 'fail', 'ask', 'block') and output.get('recorded_status'):
            # Files can still change between the transition check and the write.
            raise ValueError('核查期间文件改变，未保存验收结果')
        if args.action not in ('plan', 'show'):
            publish_state(path, state, original, output)
        print(json.dumps(output, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, IndexError, TypeError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
