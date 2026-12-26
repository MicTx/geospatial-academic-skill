"""Geo-Academy planner. The host agent executes skills and verifies evidence."""
import argparse
import hashlib
import stat
import json
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TRIGGERS = {
    'revision-letter': '回复审稿|审稿意见|返修|rebuttal|reviewer comments',
    'rejection-strategy': '拒稿|转投|rejection',
    'review-paper-writing': '中文综述|写综述|写.{0,50}综述|综述论文|系统综述|systematic review|review paper',
    'methodology-paper': '写方法|方法论文|methodology paper',
    'short-communication': '短通讯|short communication',
    'interdisciplinary-writing': '跨学科|interdisciplinary',
    'research-paper-writing': r'写论文|研究论文|撰写论文|research paper|(?:写|撰写).{0,60}论文|SCI\s*论文',
    'top-journal-analysis': '帮我看看|预审|顶刊分析|审稿模拟|润色|改稿',
    'literature-workflow': '文献工作流|文献全流程',
    'literature-login': '文献登录|数据库登录',
    'literature-pdf': '下载全文|文献PDF|获取全文',
    'literature-search-loop': '找文献|找[^，。；]{1,36}文献|文献检索|搜索文献|literature search|核查引用',
    'literature-screening': '筛选文献|文献筛选|screening',
    'literature-deduplication': '文献去重|去重|deduplication',
    'research-question-design': '研究问题|research question',
    'scientific-question-design': '找科学问题|科学问题|选题',
    'experimental-design': '实验设计|设计[^，。；]{0,36}实验|experimental design',
    'planted-truth': '合成真值|预埋真值|planted[ -]truth',
    'data-acquisition': '获取数据|数据获取|data acquisition',
    'gis-spatial-analysis': '空间分析|空间建模|spatial analysis',
    'quantitative-methods': '定量分析|荟萃分析|meta-analysis|统计分析|quantitative methods',
    'causal-inference': '因果推断|因果识别|causal inference',
    'results-analysis': '分析结果|结果分析|分析数据',
    'acceptance-gate': '结果验收|验收结果|acceptance[ -]gate',
    'conclusion-abstraction': '提炼结论|写结论',
    'philosophical-analysis': '哲学思辨',
    'innovation-refinement': '创新点|创新性',
    'tools-integration': '画图|工具|制图|可视化',
    'journal-templates': '期刊模板|调整格式|排版|投稿准备',
    'results-export': '导出|bibtex|export',
    'remote-sensing': '遥感|remote sensing',
    'gis-applications': 'GIS',
    'spatial-analysis': '空间分析写作',
    'urban-planning': '城市规划|urban planning',
}
DOMAINS = {'remote-sensing', 'gis-applications', 'spatial-analysis', 'urban-planning'}
WRITERS = ('review-paper-writing', 'methodology-paper', 'short-communication',
           'interdisciplinary-writing', 'research-paper-writing')
AUDIT = 'top-journal-analysis'
OFFICE = r'(?<![a-z])(?:docx?|pptx?|word)(?![a-z])|答辩|组会|幻灯片|开题报告'
EXPERIMENT = r'自主实验|自动调参|自动优化实验|codex-autoresearch'
POLISH = r'润色|改稿|polish'


def companions(state, root=None):
    """Resolve optional guidance at each handoff, including resumed runs."""
    if state['status'] != 'active':
        return []
    step = state['steps'][state['index']]
    intent = parse_scope(state['goal'])[0]
    names = []
    if step in ('literature-search-loop', 'literature-screening',
                'research-question-design', 'scientific-question-design', AUDIT):
        names.append('academic-research-suite')
    if step in WRITERS or step == 'revision-letter' or (
            step == AUDIT and re.search(POLISH, intent, re.I)):
        names.append('research-writing-skill')
    if step in ('quantitative-methods', 'gis-spatial-analysis', 'tools-integration'):
        names.append('scientific-toolkit-skill')
    if step == 'results-export' and re.search(OFFICE, intent, re.I):
        names.append('office-academic-skill')
    if step == 'quantitative-methods' and re.search(EXPERIMENT, intent, re.I):
        names.append('codex-autoresearch')
    if root is None:
        root = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'skills'
    return [dict(name=name, installed=(root / name / 'SKILL.md').is_file(),
                 requires_git_authorization=name == 'codex-autoresearch') for name in names]


def directory(skill):
    return ('domain-skills/' if skill in DOMAINS else '') + skill


SCOPE = r'(?:只|仅)(?:做|需|(?=给|列|写|改|润色|预审|核查|核对|分析|导出|画图|筛选|查|找|检查))'
NEGATIVE = (r'(?:不要|不用|不做|无需|不需要|跳过|避免|不含|暂不|不再|[不别](?=(?:直接)?(?:写|润色|改正文))|do not |without )'
            r'[^，,。；;！!\n]*')
SECTION = (r'(?:写|改|起草|修订|重构)\s*(?:中英文|英文|中文)?\s*(?:论文的?)?\s*'
           r'(?:摘要|引言|方法部分|结果部分|讨论|正文|abstract|introduction|methods?|results?|discussion)(?![a-z])'
           r'|CARS\s*(?:模型)?\s*(?:引言|introduction)')
FIFTEEN_STEPS = (r'(?:15|十五)\s*步\s*(?:法|(?:SCI\s*)?(?:论文)?写作|写论文|提纲|框架)'
                 r'|(?:15|fifteen)[ -]steps?\s+(?:paper|writing|scientific|to write)')
WHOLE_PAPER = (r'(?:写(?!作)|完成一篇)[^，,。；;]{0,24}论文(?=$|[\s，,。；;（(])'
               r'|(?:写|修改|修订)全文|补充正文|(?:draft|write)\b[^,.\n]{0,32}research paper(?! outline)')
OUTLINE = (r'(?:^|写作|论文|论证|段落|15\s*步|十五步)\s*(?:提纲|大纲|骨架|框架)'
           r'|(?:列|给我?|生成)\s*(?:一份|一个)?(?:提纲|大纲)'
           r'|(?:paper|manuscript|writing) outline')
WRITING_PART = r'核心发现|段落任务|段落逻辑|图表顺序|主题句|结论句'
METHOD_RESULTS = r'(?:methods?|方法)\s*(?:与|和|及|/|、|and|&|[-–—])\s*(?:results?|结果)'
STRUCTURE_CHECK = (r'论文逻辑|(?:论文|段落)结构检查|^查逻辑'
                   rf'|(?:检查|核对|核查)\s*{METHOD_RESULTS}'
                   rf'|{METHOD_RESULTS}\s*(?:是否|的)?\s*(?:对应|匹配|一致|对照|alignment)'
                   r'|(?:讨论|discussion)\s*(?:中|里)?\s*(?:是否|的)?\s*过度推断')
LITERATURE = ('literature-search-loop', 'literature-deduplication',
              'literature-screening', 'literature-pdf')
METHODS = ('experimental-design', 'planted-truth', 'data-acquisition', 'gis-spatial-analysis',
           'quantitative-methods', 'causal-inference')
INTERPRETATION = ('results-analysis', 'acceptance-gate', 'tools-integration', 'conclusion-abstraction')
ANALYSIS = METHODS + INTERPRETATION
DELIVERY = ('journal-templates', 'results-export')
MATERIALS = {
    'reviews': r'审稿意见|审稿人意见|reviewer comments|decision letter',
    'draft': r'初稿|现稿|已有稿件|手稿|全文润色|manuscript draft',
    'results': (r'(?:已有|已出|已完成|有了|已拿到)[^，,。；;！!\n无没未缺不]{0,16}结果(?!验收|分析|部分)'
                r'|已完成分析|results available'),
}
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


def parse_scope(goal):
    positive = re.sub(NEGATIVE, '', goal, flags=re.I)
    parts = re.split(SCOPE, positive)
    return parts[-1].strip(), len(parts) > 1, positive


def writing_scope(intent, goal):
    """Recognize a writing deliverable that does not require a full paper run."""
    if re.search(WHOLE_PAPER, intent, re.I):
        return None
    for pattern, scope in ((OUTLINE, 'outline'), (SECTION, 'section'),
                           (STRUCTURE_CHECK, 'check'), (WRITING_PART, 'section')):
        if re.search(pattern, intent, re.I):
            return scope
    if re.search(FIFTEEN_STEPS, goal, re.I) and re.search(r'前\s*(?:12|十二)\s*步', intent):
        return 'outline'
    if re.search(FIFTEEN_STEPS, intent, re.I):
        if re.search(r'检查|审查|诊断', intent):
            return 'check'
        if re.search(r'[不别](?:要)?(?:直接)?写正文', goal):
            return 'outline'
        if not re.search(TRIGGERS['research-paper-writing'], intent, re.I):
            return 'method'
    return None


def match_skills(intent):
    hits = {k for k, pattern in TRIGGERS.items() if re.search(pattern, intent, re.I)}
    for pattern, skill in ((OFFICE, 'results-export'), (EXPERIMENT, 'quantitative-methods'),
                           (r'MATLAB|Python分析|科研计算', 'quantitative-methods')):
        if re.search(pattern, intent, re.I):
            hits.add(skill)
    if '空间分析写作' in intent:
        hits.discard('gis-spatial-analysis')
    if re.search(SECTION, intent, re.I):
        hits.discard('methodology-paper')
        hits.add('research-paper-writing')
    return hits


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
    card = dict(status=state['status'],
                standard=('中文核心 · 界定本土问题、机制和应用边界，核对中英文摘要与术语'
                          if state['mode'] == '中文核心' else
                          'TOP SCI · 对照国际前沿、跨区可迁移性和可复现性，校准英文主张'))
    card['accepted'] = [e['artifact'] for e in accepted_events(state)]
    card['decisions'] = [dict(question=e['question'], answer=e['note'])
                         for e in state['history'] if e['action'] == 'answer']
    if state['status'] == 'active':
        skill = state['steps'][state['index']]
        task, challenge = GUIDANCE[skill]
        if skill == 'research-paper-writing':
            card['guide'] = 'research-paper-writing/references/fifteen-steps.md'
            intent = parse_scope(state['goal'])[0]
            if state.get('scoped'):
                scope = writing_scope(intent, state['goal']) or 'section'
                task, challenge = WRITING_GUIDANCE[scope]
            elif re.search(POLISH, intent, re.I) and not re.search(WHOLE_PAPER, intent, re.I):
                task, challenge = WRITING_GUIDANCE['polish']
        card.update(skill=skill, task=task, challenge=challenge)
    elif state['status'] != 'done':
        last = state['history'][-1]
        card.update(pending=last['note'], owner='author' if last['action'] == 'ask' else 'supervisor')
    return card


def plan(goal, material='auto', limit=3):
    if not goal.strip() or not 1 <= limit <= 10:
        raise ValueError('需要明确目标，返工上限为 1–10')
    intent, narrow, positive = parse_scope(goal)
    if material == 'auto':
        material = next((key for key, pattern in MATERIALS.items()
                         if re.search(pattern, positive, re.I)), 'topic')
    mode = '中文核心' if re.search(r'中文(?:核心|期刊|[^，。；]{0,24}(?:论文|综述|研究稿))|国内期刊|遥感学报|测绘学报|武汉大学学报|北大学报|(?<![a-z])EI(?![a-z])', positive, re.I) else 'TOP SCI'
    if re.search(r'(?<![a-z])SCI(?:E)?(?![a-z])', positive, re.I):
        mode = 'TOP SCI'
    context = [k for k in TRIGGERS if k in DOMAINS and re.search(TRIGGERS[k], positive, re.I)]
    scope = writing_scope(intent, goal)
    hits = match_skills(intent)
    # A writing technique is secondary to an explicit genre or review request.
    if (scope or re.search(FIFTEEN_STEPS, intent, re.I)) and not hits.intersection(
            (*WRITERS, AUDIT, 'revision-letter', 'rejection-strategy')):
        hits.add('research-paper-writing')
    excluded = set()
    for clause in re.findall(NEGATIVE, goal, re.I):
        excluded.update(match_skills(clause))
    excluded -= hits
    if not narrow and re.search(r'综述(?:[，, ]*全流程|论文|$)', intent) and 'review-paper-writing' not in excluded:
        hits.add('review-paper-writing')
    writer = next((w for w in WRITERS if w in hits), None)
    mentor = bool(re.search('导师|supervisor|教授指导', positive, re.I))
    full = not narrow and bool(re.search('全流程|全生命周期|从选题到投稿|end.to.end', intent, re.I))
    single_writing_task = writer == 'research-paper-writing' and scope is not None
    if mentor and not narrow and not single_writing_task:
        full = (full or not hits - DOMAINS or bool(writer)
                or bool(hits & {'revision-letter', 'rejection-strategy'}))
    requested = [k for k in LITERATURE + ANALYSIS if k in hits]
    direct = narrow or bool(single_writing_task and not full)
    steps = requested + [k for k in TRIGGERS if k in hits and k not in requested
                         and k not in DOMAINS and k not in DELIVERY]
    if direct:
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
        if full or writer or re.search(POLISH, intent, re.I):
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
    if full and 'literature-workflow' not in hits:
        hits.add('journal-templates')
    steps += [k for k in DELIVERY if k in hits and k not in steps]
    if not steps:
        steps = [k for k in context if k in hits]
    steps = [k for k in steps if k not in excluded]
    if not steps:
        raise ValueError('请明确交付物或提供稿件、审稿意见')
    return dict(supervised=mentor, goal=goal, material=material, mode=mode, context=context, steps=steps,
                reason=reason, scoped=direct, excluded=sorted(excluded), index=0, status='active',
                retries=0, limit=limit, history=[])


def advance(state, action, note, target=None, *, artifact="", challenge=""):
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
    event = dict(index=i, skill=steps[i], action=action, note=note.strip())
    if target and action != 'fail':
        raise ValueError('--to 仅用于 fail')
    if action == 'pass':
        if supervised:
            if not artifact.strip() or not challenge.strip():
                raise ValueError('导师验收需要 --artifact 产物定位和 --challenge 反驳核查记录')
            event.update(artifact=artifact.strip(), challenge=challenge.strip())
        state['index'] += 1
        if state['index'] == len(steps):
            state['status'] = 'done'
    elif action == 'fail':
        if target is None:
            target = next((skill for pattern, skill in REPAIRS
                           if re.search(pattern, note, re.I)), steps[i])
        if target not in TRIGGERS:
            raise ValueError('未知返工技能')
        if target in state.get('excluded', []) or (state.get('scoped') and target not in steps):
            state['status'] = 'blocked'
            event.update(action='block', target=target, reason='返工超出约定范围')
            state['history'].append(event)
            return
        event['target'] = target
        previous = next((e for e in reversed(state['history']) if e['action'] == 'fail'), None)
        if previous and all(previous[k] == event[k] for k in ('skill', 'note', 'target')):
            state['status'] = 'stalled'
        elif state['retries'] >= state['limit']:
            state['status'] = 'limit'
        else:
            state['retries'] += 1
            # Replay affected descendants. Insert a missing prerequisite before rechecking.
            if target in steps[:i+1]:
                state['index'] = i - steps[:i+1][::-1].index(target)
            else:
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


def fingerprint(path, artifact):
    name = artifact.split('#', 1)[0].strip()
    source = path.parent / name
    if not stat.S_ISREG(source.stat().st_mode) or source.resolve() == path.resolve():
        raise ValueError('请指定独立的普通产物文件')
    digest = hashlib.sha256()
    nonempty = False
    with source.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            nonempty = nonempty or bool(chunk.strip())
            digest.update(chunk)
    if not nonempty:
        raise ValueError('产物为空')
    return digest.hexdigest()


def accepted_events(state):
    accepted = []
    for event in state['history']:
        if event['action'] == 'pass':
            accepted.append(event)
        elif event['action'] in ('fail', 'recheck'):
            del accepted[event['restart']:]
    return accepted


def stale_files(state, path):
    accepted = accepted_events(state)
    stale = []
    for event in accepted:
        try:
            if fingerprint(path, event['artifact']) == event['sha256']:
                continue
        except (OSError, ValueError):
            pass
        stale.append({key: event[key] for key in ('index', 'skill', 'artifact')})
    return stale


def record(state, path, args):
    digest = None
    if args.action == 'recheck':
        if not state.get('file_evidence') or state['status'] not in ('active', 'done'):
            raise ValueError('仅可复核活跃或已完成的文件验收项目')
        stale = stale_files(state, path)
        if not stale:
            raise ValueError('没有过期产物')
        first = stale[0]
        if state['retries'] >= state['limit']:
            raise ValueError('复核额度用尽，保留版本与待决问题')
        state['retries'] += 1
        state.update(index=first['index'], status='active')
        state['history'].append(dict(first, action='recheck', restart=first['index'],
                                     note='产物已变化或不可读'))
        return
    if state.get('file_evidence') and args.action == 'pass':
        if stale_files(state, path):
            raise ValueError('上游产物已过期，先运行 recheck')
        if not args.artifact.strip():
            raise ValueError('请用 --artifact 指定产物')
        digest = fingerprint(path, args.artifact)
    advance(state, args.action, args.note, args.to, artifact=args.artifact, challenge=args.challenge)
    if digest:
        state['history'][-1]['sha256'] = digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('action', choices=['plan', 'start', 'show', 'pass', 'fail', 'block', 'resume', 'ask', 'answer', 'recheck'])
    parser.add_argument('note', nargs='?', default='')
    parser.add_argument('--material', choices=['auto', 'topic', 'draft', 'results', 'reviews'], default='auto')
    parser.add_argument('--limit', type=int, default=3)
    parser.add_argument('--to', choices=TRIGGERS)
    parser.add_argument('--artifact', default='')
    parser.add_argument('--challenge', default='')
    args = parser.parse_args()
    if (args.artifact or args.challenge) and args.action != 'pass':
        parser.error('仅 pass 接受验收字段')
    if args.to and args.action != 'fail':
        parser.error('--to 仅用于 fail')
    path = args.file
    try:
        if args.action in ('plan', 'start'):
            state = plan(args.note, args.material, args.limit)
            if state['supervised']:
                state['file_evidence'] = True
            if args.action == 'start':
                with path.open('x', encoding='utf8') as f:
                    json.dump(state, f, ensure_ascii=False, indent=2)
        else:
            state = json.loads(path.read_text(encoding='utf8'))
            if args.action != 'show':
                record(state, path, args)
                with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False, encoding='utf8') as f:
                    json.dump(state, f, ensure_ascii=False, indent=2)
                os.replace(f.name, path)
        current = directory(state['steps'][state['index']]) if state['status'] == 'active' else None
        card = brief(state)
        if state.get('file_evidence'):
            card['stale'] = stale_files(state, path)
            if card['stale']:
                card['status'] = 'needs_review'
                card['accepted'] = card['accepted'][:card['stale'][0]['index']]
        print(json.dumps(dict(state, supervisor=card, current=current,
                              companions=companions(state)), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, IndexError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
