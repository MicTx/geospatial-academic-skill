"""Geo-Academy planner. The host agent executes skills and verifies evidence."""
import argparse
import json
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TRIGGERS = {
    'revision-letter': '回复审稿|审稿意见|返修|rebuttal|reviewer comments',
    'rejection-strategy': '拒稿|转投|rejection',
    'review-paper-writing': '写综述|写.{0,50}综述|综述论文|系统综述|systematic review|review paper',
    'methodology-paper': '写方法|方法论文|methodology paper',
    'short-communication': '短通讯|short communication',
    'interdisciplinary-writing': '跨学科|interdisciplinary',
    'research-paper-writing': '写论文|研究论文|撰写论文|research paper|(?:写|撰写).{0,60}论文|SCI论文',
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
    'data-acquisition': '获取数据|数据获取|data acquisition',
    'gis-spatial-analysis': '空间分析|空间建模|spatial analysis',
    'quantitative-methods': '定量分析|荟萃分析|meta-analysis|统计分析|quantitative methods',
    'causal-inference': '因果推断|因果识别|causal inference',
    'results-analysis': '分析结果|结果分析|分析数据',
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


SCOPE = r'只做|仅做|只需|仅需|只(?=写|改|润色|预审|核查|分析|导出|画图|筛选|查|找|检查)'
NEGATIVE = r'(?:不要|不用|不做|无需|不需要|跳过|避免|不含|暂不|不再|do not |without )[^，,。；;！!\n]*'
SECTION = r'(?:写|改|起草|撰写|重写)(?:论文的?)?(?:摘要|引言|方法部分|结果部分|讨论|正文|abstract|introduction)'
LITERATURE = ('literature-search-loop', 'literature-deduplication',
              'literature-screening', 'literature-pdf')
METHODS = ('experimental-design', 'data-acquisition', 'gis-spatial-analysis',
           'quantitative-methods', 'causal-inference')
INTERPRETATION = ('results-analysis', 'tools-integration', 'conclusion-abstraction')
ANALYSIS = METHODS + INTERPRETATION
DELIVERY = ('journal-templates', 'results-export')
MATERIALS = {
    'reviews': r'审稿意见|审稿人意见|reviewer comments|decision letter',
    'draft': r'初稿|现稿|已有稿件|手稿|全文润色|manuscript draft',
    'results': r'(?:已有|已出|已完成|有了|已拿到)(?:实验|分析|统计)?结果|已完成分析|results available',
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


def plan(goal, material='auto', limit=3):
    if not goal.strip() or not 1 <= limit <= 10:
        raise ValueError('需要明确目标，返工上限为 1–10')
    intent, narrow, positive = parse_scope(goal)
    if material == 'auto':
        material = next((key for key, pattern in MATERIALS.items()
                         if re.search(pattern, positive, re.I)), 'topic')
    mode = '中文核心' if re.search(r'中文核心|国内期刊|遥感学报|测绘学报|武汉大学学报|北大学报|(?<![a-z])EI(?![a-z])', positive, re.I) else 'TOP SCI'
    context = [k for k in TRIGGERS if k in DOMAINS and re.search(TRIGGERS[k], positive, re.I)]
    hits = match_skills(intent)
    excluded = set()
    for clause in re.findall(NEGATIVE, goal, re.I):
        excluded.update(match_skills(clause))
    excluded -= hits
    writer = next((w for w in WRITERS if w in hits), None)
    full = not narrow and bool(re.search('全流程|全生命周期|从选题到投稿|end.to.end', intent, re.I))
    requested = [k for k in LITERATURE + ANALYSIS if k in hits]
    direct = narrow or bool(re.search(SECTION, intent, re.I) and not full)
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
            steps += [k for k in ('quantitative-methods', 'tools-integration') if k in hits]
        else:
            reason = '实证研究与写作'
            if material == 'results':
                reason = '复用已有结果，按需补分析'
                steps += [k for k in METHODS if k in hits]
            else:
                steps += [k for k in METHODS if k in hits or k in
                          ('experimental-design', 'data-acquisition', 'quantitative-methods')]
            steps += INTERPRETATION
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
    return dict(goal=goal, material=material, mode=mode, context=context, steps=steps,
                reason=reason, scoped=direct, excluded=sorted(excluded), index=0, status='active',
                retries=0, limit=limit, history=[])


def advance(state, action, note, target=None):
    i = state['index']
    steps = state['steps']
    required = 'blocked' if action == 'resume' else 'active'
    if state['status'] != required or not note.strip():
        raise ValueError('状态不允许此操作或缺少证据/原因')
    event = dict(index=i, skill=steps[i], action=action, note=note.strip())
    if target and action != 'fail':
        raise ValueError('--to 仅用于 fail')
    if action == 'pass':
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
    elif action in ('block', 'resume'):
        state['status'] = 'blocked' if action == 'block' else 'active'
    else:
        raise ValueError('未知操作')
    state['history'].append(event)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('action', choices=['plan', 'start', 'show', 'pass', 'fail', 'block', 'resume'])
    parser.add_argument('note', nargs='?', default='')
    parser.add_argument('--material', choices=['auto', 'topic', 'draft', 'results', 'reviews'], default='auto')
    parser.add_argument('--limit', type=int, default=3)
    parser.add_argument('--to', choices=TRIGGERS)
    args = parser.parse_args()
    if args.to and args.action != 'fail':
        parser.error('--to 仅用于 fail')
    path = args.file
    try:
        if args.action in ('plan', 'start'):
            state = plan(args.note, args.material, args.limit)
            if args.action == 'start':
                with path.open('x', encoding='utf8') as f:
                    json.dump(state, f, ensure_ascii=False, indent=2)
        else:
            state = json.loads(path.read_text(encoding='utf8'))
            if args.action != 'show':
                advance(state, args.action, args.note, args.to)
                with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False, encoding='utf8') as f:
                    json.dump(state, f, ensure_ascii=False, indent=2)
                os.replace(f.name, path)
        current = directory(state['steps'][state['index']]) if state['status'] == 'active' else None
        print(json.dumps(dict(state, current=current, companions=companions(state)), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, IndexError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
