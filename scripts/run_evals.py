#!/usr/bin/env python3
"""Run repository checks once and replay each Geo-Academy planner contract."""
import argparse
from decimal import Decimal
import unicodedata
import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_RULES = {
    'case-1': [r'\b(study area|study site|region|location)\b', r'\bdata\b', r'method',
               r'\b(pending|proposed|planned|needed|to be|will|would|require\w*)\b'],
    'case-2': [r'检索|search', r'近\s*[五5]\s*年|five years|5 years|20\d\d\s*[-–至]\s*20\d\d',
               r'土地利用|land.use', r'命中|结果|results?|records?'],
    'case-3': [r'R\s*1|审稿人|意见|回复', '预处理', '精度评估|精度评价', '修改|修订|位置|页|行|待补'],
    'case-4': ['留城|跨城', '城内',
               r'M3|季节', '未验证|待核|待证|未检验|未核|不足|缺少', '图', '表', '段落'],
}
EXPECTED_FIELDS = {'steps', 'language', 'context', 'scoped', 'supervised', 'material', 'mode', 'deliverable'}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read_spec(root):
    doc = (root / 'evals/geo-academy.eval.md').read_text(encoding='utf8')
    block = re.search(r'```json\s*\n(.+?)\n```', doc, re.S)
    require(block, 'Missing eval spec')
    spec = json.loads(block[1])
    require(spec['skill'] == 'geo-academy' and set(spec['llm_judge']) == {
        'mode-language-match', 'paper-structure-compliance', 'references-well-formed'
    }, 'Invalid spec')
    names = set()
    for case in spec['golden']:
        key = case['id']
        require(key in OUTPUT_RULES and key not in names, f'Unknown or duplicate case {key}')
        if key == 'case-4':
            expected = case['mae_celsius']
            require(set(expected) == {'留城', '城内'} and all(
                set(pair) == {'model', 'baseline'} for pair in expected.values()), 'Incomplete MAE contract')
        names.add(key)
        require(case['input'] == f'golden/{key}/input.txt', f'Invalid input for {key}')
        case['prompt'] = (root / 'evals' / case['input']).read_text(encoding='utf8').strip()
        target = case['expected']
        require(case['prompt'] and set(target) == EXPECTED_FIELDS and isinstance(target['steps'], list)
                and target['steps'], f'Incomplete case {key}')
    require(names == set(OUTPUT_RULES), 'Missing golden cases')
    return spec


def check_catalog(root):
    import routes
    import evidence
    import check_agent_md
    import paper_loop as planner
    import install_skill

    require(planner.ROOT == root, 'Wrong planner root')
    files = install_skill.inventory()
    install_skill.payload(files)
    doc = (root / 'AGENT.md').read_text(encoding='utf8')
    require(doc.count(routes.table()) == 1, 'Trigger table differs from scripts/routes.py')
    issues = check_agent_md.lint(root / 'AGENT.md')
    require(not issues, str(issues))
    require(set(planner.GUIDANCE) == set(routes.ALIASES) and len(routes.ALIASES) == 34,
            'Mismatch between components and handoff guidance')
    entries = {str(p.relative_to(root)) for p in root.glob('*/SKILL.md')}
    entries.update(str(p.relative_to(root)) for p in root.glob('domain-skills/*/SKILL.md'))
    require(entries == {routes.directory(k) + '/SKILL.md' for k in routes.ALIASES},
            'Unexpected or missing skills')
    for rel in sorted(entries | {'SKILL.md'}):
        text = (root / rel).read_text(encoding='utf8')
        require(len(text.splitlines()) <= 500, f'{rel} exceeds 500 lines')
        require(text.startswith('---\n') and '\nlicense: CC BY-NC-SA 4.0\n' in text.split('---', 2)[1],
                f'Missing or inconsistent skill license {rel}')
    for rel in files:
        if not rel.endswith('.md'):
            continue
        text = (root / rel).read_text(encoding='utf8')
        if rel.startswith('README'):
            require('-research-writing' not in text, f'Unknown invocation in {rel}')
        for href, explicit in evidence.references(root / rel):
            if not explicit:
                continue
            target = ((root / rel).parent / href).resolve()
            require(root in target.parents and target.is_file(), f'Broken link {rel} -> {href}')
    for skill, aliases in routes.ALIASES.items():
        for phrase in aliases:
            plan = planner.plan(phrase)
            require(skill in plan['steps'] + plan['context'], f'Wrong route for {phrase}')
        paths = planner.rule_files(dict(steps=[skill], index=0))
        evidence.checklist(root, paths)
    login = (root / 'literature-login/SKILL.md').read_text(encoding='utf8')
    require(not re.search(r'document\.cookie|capture_session_cookies|save_session|load_credentials|json\.dump', login),
            'Login examples must leave authentication in the host')
    return f'{len(entries)} skills, {sum(map(len, routes.ALIASES.values()))} aliases and runtime files'


def check_plan(plan, case):
    require(isinstance(plan, dict), 'Expected a JSON object')
    require(plan.get('goal', '').strip() == case['prompt'], 'Planner output is for a different input')
    for key, value in case['expected'].items():
        require(key in plan and type(plan[key]) is type(value) and plan[key] == value,
                f'{key} expected {value!r}, got {plan.get(key)!r}')
    require(plan.get('status') == 'active' and plan.get('index') == 0
            and plan.get('current') == case['expected']['steps'][0]
            and plan.get('rules') and plan['rules'][0] == plan['current'] + '/rules.md',
            'Invalid handoff or absent rules')
    if case['id'] == 'case-4':
        task = plan['supervisor']['task']
        require('1–12' in task and '不写正文' in task, 'Outline boundary was lost')


# These are narrow contradiction checks for the two-city fixture. A human
# reviewer still decides whether the full interpretation is warranted.
OVERCLAIM = re.compile(
    r'显著(?:地)?(?:降低|减小|下降|改善|优于|提高|提升|减少)|'
    r'(?:降低|下降|改善)(?:幅度)?显著|'
    r'(?:适用|推广|泛化|迁移)(?:于|至|到)?(?:任何|任意|全部|所有|各个)(?:的)?(?:新)?城市|'
    r'(?:所有|任何|任意)城市(?:中)?(?:都|均)?(?:适用|有效)|'
    r'\bsignificantly (?:lower|reduc\w*|decreas\w*|improv\w*)\b|'
    r'\b(?:applicable|generali[sz]es?|transfers?) (?:to|across) (?:all|any) cit(?:y|ies)\b', re.I)
DISCLAIM = re.compile(
    r'(?:无法|不能|未能|不可|不应|不得|尚未|并未|没有|并无|缺乏|不足以?|未|不)'
    r'(?:直接|据此|充分|由此|再|得出|得到|被)?(?:下结论|断言|证明|证实|说明|表明|支持|意味着|声称|认为|宣称|写成|推断|认定|判断|确定|显示|解释为|保证|检验|验证)?'
    r'(?:其|该|此|新模型|该模型|模型|的|平均|预测|误差|MAE|会|有|能|可|在|已|为|\s|[：:]){0,10}$|'
    r'(?:删除|撤回|删去|反驳|避免)(?:原句|表述|主张|结论)?[：:]?$|'
    r'\b(?:not|cannot|no evidence (?:that|of)|cannot conclude that)(?: \w+){0,4}\s*$', re.I)
WITHDRAWN = re.compile(r'^(?:的)?(?:说法|表述|结论|主张)?(?:并|仍|尚)?(?:不成立|无依据|缺乏依据|证据不足|未经检验|无法证实|未证实|待验证|不受支持|应删除)')


def check_transfer_claims(text):
    def handle_quote(match):
        # A rejected quotation can span multiple clauses. Do not exempt ordinary quotes.
        if DISCLAIM.search(text[:match.start()]) or WITHDRAWN.match(text[match.end():]):
            return '。'
        return match.group()

    clean = re.sub(r'“[^”\n]+”|「[^」\n]+」|"[^"\n]+"', handle_quote, text)
    for clause in re.split(r'[,，;；。！？!?\n]|(?<!\d)\.(?!\d)|但是|但|然而|却|而且|因此|所以|\bbut\b', clean):
        clause = clause.strip().replace('**', '')
        last = 0
        for claim in OVERCLAIM.finditer(clause):
            prefix = clause[last:claim.start()].rstrip('“「"')
            suffix = clause[claim.end():].lstrip('”」"')
            require(DISCLAIM.search(prefix) or WITHDRAWN.match(suffix),
                    f'Unsupported significance or universal transfer: {claim.group()}')
            last = claim.end()


GROUP = re.compile(r'留城|跨城|城内')
METRIC = re.compile(
    r'(?P<mae>(?<![a-z])(?:mae|mean absolute error)(?![a-z])|平均绝对误差|平均绝对偏差)'
    r'|(?<![a-z])(?:[nr]?rmse|mse|rmsle|mape|smape|mpe|rmae|nmae|mdae|medae|bias|mbe|r\^?2|'
    r'root mean square(?:d)? error|mean squared error|median absolute error|'
    r'mean absolute percentage error|mean bias error)(?![a-z])'
    r'|中位绝对误差|绝对误差中位数|均方根误差|均方误差|平均绝对百分比误差|平均偏差|决定系数', re.I)
METRIC_AXIS = re.compile(r'指标|度量|统计量|metric|statistic', re.I)


def metric_of(text):
    """Return None for an unlabeled measure, never infer MAE from its value."""
    labels = {'mae' if token['mae'] else 'other' for token in METRIC.finditer(text)}
    if len(labels) > 1:
        return 'mixed'
    return next(iter(labels), None)


_SCOPE = re.compile(
    rf'(?P<city>(?:{GROUP.pattern}|城市)\s*[AB甲乙](?![a-zA-Z])|[AB甲乙]\s*(?:城(?!内)|市))'
    rf'|{GROUP.pattern}')
ROLE = re.compile(r'(?P<baseline>基线(?:模型)?|基准(?:模型)?|baseline(?: model)?)|新模型|所提模型|本模型|模型|model', re.I)
# Units and parenthesized roles travel with a number. Dropping a number
# because its unit is wrong can accidentally bind the next one in its place.
_CELSIUS = r'(?:°\s*C|℃|摄氏度|Celsius)'
_OTHER_UNIT = (rf'(?:{_CELSIUS}(?:\^?2(?![\d.])|\s*/[a-z]+)|°\s*[FK]|℉|华氏度?|开尔文|[%‰]|'
               r'(?:Fahrenheit|Kelvin|[FK]|mm|cm|km|m|kg)(?![a-z0-9]))')
_UNIT = rf'(?:{_OTHER_UNIT}|{_CELSIUS})'
_BAD_UNIT = re.compile(rf'(?<![a-z]){_OTHER_UNIT}', re.I)
UNIT_AXIS = re.compile(r'单位|\bunits?\b', re.I)
_BAD_DECLARATION = re.compile(
    rf'(?:MAE|平均绝对误差|mean absolute error|{UNIT_AXIS.pattern})\s*(?:为|是)?\s*[:=/(\[]?\s*{_OTHER_UNIT}', re.I)
POSTFIX_ROLE = re.compile(rf'\s*(?:{_UNIT}\s*)?[(\[](?P<label>[^()\[\]\d]+)[)\]]', re.I)
MEASURE = re.compile(
    r'(?<![\d.+\-])([+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:e[+-]?\d+)?)'
    r'(?!\d|\.\d|\s*e[+-]?\d)'
    rf'(?:{POSTFIX_ROLE.pattern})?(?:\s*{_UNIT})?', re.I)
_PAIR = r'(?:对|vs\.?|versus|→|[<>≤≥])'
_RISE = r'(?:上升|升|增大|增加|增|提高|提升)(?:至|到)'
_FALL = r'(?:下降|降|降低|减少|减小|减)(?:至|到)'
_RELATION = re.compile(
    rf'\s*,?\s*(?:(?P<up><=?|≤|低于|小于|{_RISE})|>=?|≥|高于|大于|{_FALL})(?:\s|的|MAE|为)*', re.I)


def roles(text):
    return ['baseline' if m['baseline'] else 'model' for m in ROLE.finditer(text)]


def comparison_order(segment, first, second, header, *, start=0):
    """Reconcile column, prefix and suffix labels before applying a default."""
    left = segment[start:first.start()]
    middle = segment[first.end():second.start()]
    transition = re.search(r'至|到|→', middle) and re.search(r'从|由', left)
    if transition:
        # In “新模型的 MAE 从 A 升至 B” the subject describes the result,
        # not the starting value. Keep explicit labels inside the transition.
        left = left[transition.end():]
    prefix1, prefix2 = roles(left), roles(middle)
    if len(prefix1) >= 2 and not prefix2:
        # A shared subject can come before or after the validation group.
        prefixes = prefix1[-2:]
    else:
        prefixes = [p[-1] if p else None for p in (prefix1, prefix2)]

    order = []
    for i, measure in enumerate((first, second)):
        labels = set(roles(measure['label'] or ''))
        if prefixes[i]:
            labels.add(prefixes[i])
        if header:
            labels.add(header[i])
        require(len(labels) <= 1, 'Conflicting MAE model labels')
        order.append(next(iter(labels), None))

    if any(order):
        if None in order:
            order[order.index(None)] = 'model' if 'baseline' in order else 'baseline'
        require(len(set(order)) == 2, 'Expected both model and baseline MAEs')
        return order
    if transition:
        return ['baseline', 'model']
    return ['model', 'baseline']


def _measurements(sentence):
    """Use the same numeric roles to distinguish captions and comparisons."""
    cursor = 0
    for measure in MEASURE.finditer(sentence):
        prefix = sentence[cursor:measure.start()]
        if re.search(r'(?:\bn|样本量|样本数|sample size)\s*[:=]?\s*$', prefix, re.I):
            continue
        # Ignore figure numbers, method IDs and counts. An integer directly
        # compared or marked with a unit is still a measurement to verify.
        if measure[1].lstrip('+-').isdigit():
            if re.search(r'[Mm表图第]\s*$', prefix):
                continue
            if (not ROLE.search(measure['label'] or '')
                    and not re.search(rf'{_PAIR}\s*$', prefix, re.I)
                    and not re.match(rf'\s*(?:{_PAIR}|{_UNIT})', sentence[measure.end(1):], re.I)):
                continue
        yield measure
        cursor = measure.end()


def _comparisons(sentence, default_metric=None):
    """Bind each measurement to its local group before forming a pair."""
    group = first = None
    metric = default_metric
    cursor = 0
    for measure in _measurements(sentence):
        # A semicolon starts a separate comparison under the same shared
        # subject. Never pair one number from each side of that boundary.
        boundary = sentence.rfind(';', cursor, measure.start())
        if boundary >= 0:
            group = first = None
            cursor = boundary + 1
        prefix = sentence[cursor:measure.start()]
        start = cursor
        cursor = measure.end()
        for marker in _SCOPE.finditer(prefix):
            # A single city is not a pooled validation group.
            name = None if marker['city'] else ('留城' if marker[0] == '跨城' else marker[0])
            if name != group:
                group, first = name, None
        declared = metric_of(prefix + ' ' + (measure['label'] or ''))
        if declared and metric != declared:
            first, metric = None, declared
        if group is None or metric in ('other', 'mixed'):
            continue
        if first is None:
            first, begin = measure, start
            continue
        # Check repeated comparisons too, without treating trailing deltas
        # or confidence limits as another pair of pooled measurements.
        context = sentence[begin:measure.end()]
        if (GROUP.search(context) or ROLE.search(context) or
                re.search(rf'{_PAIR}|MAE', prefix, re.I)):
            yield group, begin, first, measure
            first = None
        else:
            first, begin = measure, start


def _check_direction(middle, first, second):
    # Limit this to a direct, unqualified relation between the two numbers.
    relation = _RELATION.fullmatch(ROLE.sub('', middle))
    if relation:
        require((Decimal(first[1]) < Decimal(second[1])) == bool(relation['up']),
                'Contradictory MAE comparison')


def _cells(line):
    """Split an ordinary Markdown table row, preserving empty data columns."""
    line = line.strip().removeprefix('|').removesuffix('|')
    return [cell.strip() for cell in re.split(r'(?<!\\)\|', line)]


def _mae_rows(text):
    """Identify headers by Markdown alignment rows, independent of their wording."""
    lines = text.splitlines()
    caption = ''
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip():
            continue
        if '|' in line and i < len(lines) and '|' in lines[i]:
            divider = _cells(lines[i])
            if all(re.fullmatch(r':?-+:?', cell) for cell in divider):
                header = _cells(line)
                require(len(divider) == len(header), 'Inconsistent Markdown column count')
                i += 1
                while i < len(lines) and '|' in lines[i]:
                    if i + 1 < len(lines) and all(re.fullmatch(r':?-+:?', cell)
                                                  for cell in _cells(lines[i + 1])):
                        break
                    yield lines[i], header, caption
                    i += 1
                caption = ''
                continue
        # Resolve a shared trailing declaration before yielding either pair.
        # A new, independently numbered comparison keeps its own metric.
        values = list(_measurements(line)) if GROUP.search(line) else []
        trailing = line[values[-1].end():].lstrip(' ,;。') if len(values) >= 2 else ''
        shared = trailing if re.match(r'以上|上述|两组均|均为|单位|\bunits?\b', trailing, re.I) else ''
        for sentence in re.split(r'[。!?]', line):
            if not sentence.strip():
                continue
            # Keep complementary metadata together through the whole caption.
            # Table IDs and sample counts are not observations. A comparison
            # with its own numbers never supplies the next table's title.
            if not (GROUP.search(sentence) and len(list(_measurements(sentence))) >= 2):
                if METRIC.search(sentence):
                    caption = sentence
                elif UNIT_AXIS.search(sentence) or re.fullmatch(r'\s*\(?\s*(?:n|样本量|样本数)\s*[:=]?\s*\d+\s*\)?\s*', sentence, re.I):
                    caption += ' ' + sentence
                elif sentence.lstrip().startswith('#'):
                    caption = ''
            yield sentence, None, caption + ' ' + shared


def _check_table_row(header, line, expected, caption):
    """Bind a named MAE cell to one role. Never reorder or borrow adjacent numbers."""
    cells = _cells(line)
    if not GROUP.search(line):
        return None
    named = [(i, role) for i, label in enumerate(header) for role in roles(label)]
    metrics = [metric_of(label) for label in header]
    # A metric can name the entire table, a row (long form) or individual
    # model columns (wide form). Filter before binding the two model roles.
    for label, cell in zip(header, cells):
        if GROUP.search(cell):
            if metric_of(label + ' ' + cell) in ('other', 'mixed'):
                return ''
        elif METRIC_AXIS.search(label) and not roles(label):
            if metric_of(cell) != 'mae':
                return ''
    columns = [(i, role) for i, role in named if metrics[i] == 'mae']
    if not columns:
        # In long form the metric name can live in a generic 'type'
        # column. Prefer the local row/header over a less specific title.
        metric = metric_of(' '.join(header + cells)) or metric_of(caption)
        if metric in ('other', 'mixed'):
            return ''
        if not named:
            return None  # An unlabeled prose comparison can occur inside a cell.
        columns = named
    require(len(columns) == 2 and {role for _, role in columns} == {'model', 'baseline'}
            and columns[0][0] != columns[1][0], 'Ambiguous MAE columns')
    require(len(cells) == len(header), 'Missing or extra MAE table cell')
    group_cells = [cell for i, cell in enumerate(cells)
                   if i not in (columns[0][0], columns[1][0]) and GROUP.search(cell)]
    require(len(group_cells) == 1, 'Ambiguous validation group in MAE table')
    markers = list(_SCOPE.finditer(group_cells[0]))
    if any(m['city'] for m in markers):
        return ''  # City observations do not satisfy the aggregate comparison.
    groups = {'留城' if marker[0] == '跨城' else marker[0] for marker in markers}
    require(len(groups) == 1, 'Expected one validation group per row')
    group = groups.pop()
    require(not _BAD_DECLARATION.search(caption), 'Expected a Celsius MAE caption')
    for label, cell, metric in zip(header, cells, metrics):
        if metric == 'other':
            continue
        require(not _BAD_DECLARATION.search(label), 'Expected a Celsius MAE column')
        if UNIT_AXIS.search(label) and not roles(label) and not METRIC_AXIS.search(label):
            require(not _BAD_UNIT.search(label) and (not cell or re.fullmatch(_CELSIUS, cell, re.I)),
                    'Expected a Celsius unit column')
        if metric_of(cell) == 'mae' or METRIC_AXIS.search(label):
            require(not _BAD_UNIT.search(cell), 'Expected a Celsius MAE row')
    for index, role in columns:
        cell = cells[index]
        require(metric_of(cell) in (None, 'mae'), 'Conflicting metric in MAE cell')
        require(not _BAD_UNIT.search(header[index]) and not _BAD_UNIT.search(cell),
                'Expected a Celsius MAE column')
        require(set(roles(cell)) <= {role}, 'Conflicting MAE model labels')
        numbers = list(MEASURE.finditer(cell))
        require(len(numbers) == 1, 'Expected one MAE per cell')
        require(Decimal(numbers[0][1]) == expected[group][role], f'Incorrect {group} {role} MAE')
    return group


def check_mae(text, expected):
    """Check every complete local comparison against the group and role contract."""
    expected = {group: {k: Decimal(v) for k, v in pair.items()} for group, pair in expected.items()}
    seen = set()
    text = unicodedata.normalize('NFKC', text).replace('−', '-').replace('**', '')
    for sentence, header, caption in _mae_rows(text):
        if header:
            group = _check_table_row(header, sentence, expected, caption)
            if group is not None:
                if group:
                    seen.add(group)
                continue
        shared = []
        for group, start, first, second in _comparisons(sentence, metric_of(caption)):
            require(not _BAD_DECLARATION.search(caption), 'Expected a Celsius MAE comparison')
            left = sentence[start:first.start()]
            middle = sentence[first.end():second.start()]
            # A shared “分别” subject applies to parallel groups in this
            # sentence, until another comparison supplies its own labels.
            if (ROLE.search(left) or ROLE.search(middle) or first['label'] or second['label']
                    or re.search(r'从|由', left)):
                shared = []
            order = comparison_order(sentence, first, second, shared, start=start)
            if len(roles(left)) >= 2 and ('分别' in left or ':' in left):
                shared = order
            _check_direction(middle, first, second)
            for role, measure, prefix in zip(order, (first, second), (left, middle)):
                require(not _BAD_UNIT.search(measure[0]) and not _BAD_DECLARATION.search(prefix),
                        f'Expected Celsius for {group} MAE')
                require(Decimal(measure[1]) == expected[group][role], f'Incorrect {group} {role} MAE')
            seen.add(group)
    require(seen == set(expected), 'Missing a complete held-out or within-city MAE comparison')


def check_output(path, case):
    text = path.read_text(encoding='utf8').strip()
    require(text, 'Empty output')
    if text.startswith(('{', '[')) or path.suffix.lower() == '.json':
        check_plan(json.loads(text), case)
        return 'plan'
    require(text != case['prompt'], 'Candidate only echoes the prompt')
    if case['id'] == 'case-4':
        check_transfer_claims(text)
        check_mae(text, case['mae_celsius'])
    for pattern in OUTPUT_RULES[case['id']]:
        require(re.search(pattern, text, re.I), f'Missing expected content {pattern}')
    return 'prose structure only, manual rubric pending'


def run(root, args):
    spec = read_spec(root)
    cases = [c for c in spec['golden'] if not args.case or args.case == c['id']]
    require(cases, 'Unknown case')
    require(not args.output or args.case, '--output requires --case')
    result = dict(checks=[], cases=[case['id'] for case in cases], passed=0, failed=0,
                  llm_judge=spec['llm_judge'])
    if args.validate:
        return dict(result, valid=True)

    def check(name, job):
        try:
            message = job()
        except Exception as error:
            result['failed'] += 1
            result['checks'].append(dict(criterion=name, status='fail', reason=str(error)))
        else:
            result['passed'] += 1
            result['checks'].append(dict(criterion=name, status='pass', detail=message))

    def replay(case):
        proc = subprocess.run([sys.executable, '-B', str(root / 'scripts/paper_loop.py'),
                               '-', 'plan', case['prompt']], cwd=root, timeout=args.timeout,
                              capture_output=True, text=True)
        require(proc.returncode == 0, proc.stderr.strip())
        check_plan(json.loads(proc.stdout), case)
        return 'CLI plan and handoff'

    sys.path.insert(0, str(root / 'scripts'))
    check('catalog', lambda: check_catalog(root))
    for case in cases:
        check(case['id'], lambda: replay(case))
        if args.output:
            check('candidate', lambda: check_output(args.output, case))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('skill_dir', nargs='?', type=Path, default=ROOT)
    parser.add_argument('--case')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--timeout', type=int, default=30)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--validate', action='store_true')
    mode.add_argument('--rollout', action='store_true')
    mode.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        result = run(args.skill_dir.resolve(), args)
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as error:
        result = dict(failed=1, error=str(error), valid=False)
    if args.json or 'error' in result:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.validate:
        print('Valid spec and inputs')
    else:
        for row in result['checks']:
            print(row['status'], row['criterion'], row.get('reason', row.get('detail')))
        print(result['passed'], 'passed,', result['failed'], 'failed')
        print('Manual review pending:', ', '.join(result['llm_judge']))
    return int(result['failed'] > 0)


if __name__ == '__main__':
    sys.exit(main())
