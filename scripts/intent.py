"""Interpret the task and authorization boundaries before constructing any plan."""
from dataclasses import dataclass
import re
from typing import Optional

if __package__:
    from .routes import TRIGGERS, DOMAINS
else:
    from routes import TRIGGERS, DOMAINS

WRITERS = ('review-paper-writing', 'methodology-paper', 'short-communication',
           'interdisciplinary-writing', 'research-paper-writing')
AUDIT = 'top-journal-analysis'
OFFICE = r'(?<![a-z])(?:docx?|pptx?|word)(?![a-z])|答辩|组会|幻灯片|开题报告'
EXPERIMENT = r'自主实验|自动调参|自动优化实验|codex-autoresearch'
POLISH = r'润色|改稿|polish|proofread'


SCOPE = (r'(?:只|仅)(?:想要?|需要|要|需|限于?|做|(?=给|列|写|改|修|回|结果验收|润色|预审|核查|核对|分析|导出|画图|筛选|查|找|检查|验收|提炼))'
         r'|\bonly\b(?!\s+(?:if|when|after|once|before|with|upon|on|following)\b)')
NO_PROSE = (r'(?:不|别|勿|无需|禁止)(?:要|再|需要)?(?:直接)?(?:写|生成|扩写|起草|撰写)?(?:正文|全文)'
            r'|(?:without|no|do not (?:write|draft)) (?:prose|(?:the )?full (?:text|paper))')
SECTION_NAME = r'(?:摘要|引言|方法部分|结果部分|讨论|正文|abstract|introduction|methods?|results?|discussion)(?![a-z])'
SECTION = (r'(?:写|改|起草|修订|重构|edit|rewrite|draft|write|revise)\s*(?:一个|一段|中英文|英文|中文|the |an? )?\s*(?:论文的?)?\s*'
           + SECTION_NAME + r'|CARS\s*(?:模型)?\s*(?:引言|introduction)')
FIFTEEN_STEPS = (r'(?:15|十五)\s*步\s*(?:法|(?:SCI\s*)?(?:论文)?写作|写论文|提纲|框架)'
                 r'|(?:15|fifteen)[ -]steps?\s+(?:paper|writing|scientific|to write)')
WHOLE_PAPER = (r'(?:写(?!作)|完成一篇)[^，,。；;]{0,24}论文(?=$|[\s，,。；;（(])'
               r'|(?:写|修改|修订)全文|补充正文|(?:draft|write)\b[^,.\n]{0,32}research paper(?! outline)')
OUTLINE = (r'(?:^|写作|论文|论证|段落|15\s*步|十五步)\s*(?:提纲|大纲|骨架|框架)'
           r'|(?:列|给我?|生成|^|[，,。])\s*(?:一份|一个|个|份)?(?:中文|英文)?(?:提纲|大纲)'
           r'|\boutline\b|综述提纲|综述大纲')
WRITING_PART = r'核心发现|段落任务|段落逻辑|图表顺序|主题句|结论句'
METHOD_RESULTS = r'(?:methods?|方法)\s*(?:与|和|及|/|、|and|&|[-–—])\s*(?:results?|结果)'
STRUCTURE_CHECK = (r'论文逻辑|(?:论文|段落)?(?:结构|逻辑)检查|^查逻辑|(?:检查|核对|核查|check|review)\s*(?:the |my )?' + SECTION_NAME
                   + rf'|(?:检查|核对|核查)\s*{METHOD_RESULTS}'
                   rf'|{METHOD_RESULTS}\s*(?:是否|的)?\s*(?:对应|匹配|一致|对照|alignment)'
                   r'|(?:讨论|discussion)\s*(?:中|里)?\s*(?:是否|的)?\s*过度推断')
LITERATURE = ('literature-search-loop', 'literature-deduplication',
              'literature-screening', 'literature-pdf')
MATERIALS = {
    'reviews': r'审稿意见|审稿人意见|reviewer comments|decision letter',
    'draft': r'初稿|现稿|已有稿件|手稿|全文润色|manuscript draft',
    'results': (r'(?:已有|已出|已完成|有了|已拿到)[^，,。；;！!\n无没未缺不]{0,16}结果(?!验收|分析|部分)'
                r'|已完成分析|results available'),
}

# A mention is not a request to do something. Split the author's directives,
# inventory and restrictions before expanding the dependency graph.
QUOTED = re.compile(
    r'“[^”]*”|「[^」]*」|‘[^’]*’|"[^"]*"|(?<!\w)\'[^\'\n]+\'(?!\w)|\x60[^\x60\n]*\x60')
SENTENCE = re.compile(r'[。！!]+|(?<=[？?])|(?<!\d)\.(?!\d)|但是|而是|改为|但要|\bbut\b', re.I)
BOUNDARY = re.compile(r'[，,；;\n]+|' + SENTENCE.pattern, re.I)
BACKGROUND = re.compile(
    r'^(?:以下(?:是|为)?|下面(?:是|为)?)?(?:论文)?(?:原文|审稿人(?:原话|问|说|建议|要求)|背景|'
    r'仅供参考|示例|引文)(?:是|为|[：:])|^(?:quoted|reviewer(?: comments?)?|examples?)\s*[:：]', re.I)
TOPIC = re.compile(r'^(?:论文)?(?:题目|标题|主题)(?:是|为|[：:])|^(?:title|topic)\s*[:：]', re.I)
LIST_ITEM = re.compile(r'^[ \t]*(?:[-+*•]\s+|\d+[.)、]\s*|[(（][\d一二三四五六七八九十]+[）)]\s*|'
                       r'[一二三四五六七八九十]+、)', re.M)
HEADER = re.compile(r'^(?P<label>[^:：]+)[:：]\s*(?P<body>.*)$')
AUTHOR = re.compile(r'^(?:我的(?:请求|要求|指令|任务)|本次(?:任务|要求)|(?:请)?执行(?:以下操作)?|'
                    r'导师|任务|要求|任务要求|请做以下操作|my (?:task|request|instructions?)|'
                    r'supervisor|tasks?|(?:please )?do the following)$', re.I)
# Inventory and response-language hints are metadata, not commands. Classify
# the material noun and its availability within the same clause.
MATERIAL_NOUN = r'(?:审稿人?意见|评审意见|初稿|现稿|手稿|分析结果|结果|完成分析)'
MISSING = r'(?:没有?|未(?:收到|拿到|完成|取得|提供|获得)|暂无|尚无|并无|缺少|无(?=审稿|评审|初稿|现稿|手稿|分析结果|结果))'
ABSENT = re.compile(
    rf'{MISSING}(?:(?!但|且|已经|已有|有了|拿到了|收到过|预审|润色).){{0,24}}?{MATERIAL_NOUN}'
    rf'|{MATERIAL_NOUN}(?:目前|现在|仍|尚|暂|还|一直|都|并)*{MISSING}(?:有|收到|拿到|提供|出炉)?'
    r'|\b(?:no|without|missing)\s+(?:any\s+)?(?:reviewer comments|decision letter|manuscript draft|results(?: available)?)\b'
    r'|\b(?:reviewer comments|manuscript draft|results)\s+(?:are |were )?not (?:received|available)\b', re.I)
# Postposed restrictions apply to all coordinated objects in the clause.
VETO = (r'(?:未(?:经|获|得到|被)?|没(?:有)?|暂未|尚未|不曾|无)(?:明确|任何|我|本人|作者|用户|的)*'
        r'(?:授权|许可|同意|允许|批准|权限|必要|获准|准)|(?:不在|超出)(?:本次|任务|允许的?)?范围(?:之?内)?'
        r'|(?:不予|未经|缺少)(?:授权|同意|许可)|排除|除外'
        r'|\b(?:forbidden|prohibited|unauthori[sz]ed|not (?:allowed|authori[sz]ed|permitted)|out of scope|no permission|no consent)\b')
DENIAL = (r'不要|不用|无需|无须|毋须|不需(?:要)?|跳过|避免|不含|禁止|不得|不允许|不许|'
          r'不(?:想|希望|再|能|必|可|应|准|打算|涉及|同意|授权)|'
          r'(?<![识类分区特鉴辨性个差级])别|勿|'
          r'不(?=直接|对|再|自动|自行|开展|进行|继续|执行|使用|用|做|写|改|修|润色|启动|运行|预审|'
          r'分析|投稿|扩写|登|联网|下载|访问|筛选|检索|搜索|收集|去重|导出|生成|安排|调用|排版|获取|重写|起草|回复|返修|修回|画图|核查|补)|'
          r"\b(?:do\s+not|don['’]t|without|never|no|skip|avoid|not(?!\s+only))\b")
NEGATOR = re.compile(VETO + '|' + DENIAL, re.I)
SUFFIX = re.compile(
    rf'(?:{VETO}|{DENIAL})(?:再)?(?:做|执行|进行|使用|运行|开启|安排|处理|启动|考虑|允许|需要)?[了啦啊呀哈吧哦呢噢嘛]*\s*$', re.I)
REVIEW_REQUEST = re.compile(
    r'(?:回复|答复|回应|答辩)(?:所有|每条|各条|这[些条份]|该|期刊的?)?(?:审稿|评审|编辑|意见)|'
    r'(?:审稿|评审)(?:人?意见)?(?:回复|答复|回应)|回复信|返修|修回|'
    r'\b(?:rebuttal|(?:revision|response) letter|(?:response|respond|reply) to (?:the )?'
    r'(?:reviewers?|editors?|referees?)|(?:prepare|write|draft) (?:a |the )?(?:reviewer|editor) response)\b|'
    r'^(?:(?:(?:reviewer|editor) )?response|revision)$', re.I)
PERMISSION_GATE = re.compile(
    rf'(?:{VETO})|(?:须|需|得|征|获|经|等|待|只有|先|稍后|之后|另行).{{0,14}}(?:授权|同意|批准|确认|许可|允许)|'
    r'先(?:向|跟|来)?(?:询问|问|请示|征询)过?(?:我|作者|用户)|\bask (?:me|the author)(?: first)?\b|'
    r'假如|如果|一旦|除非|^若|(?:许可|授权|批准|同意|确认|允许).{0,5}(?:才|前|后)|'
    r'\b(?:permission|approval|consent|authori[sz]ation|until|unless|if|once|when|before|after|'
    r'only (?:upon|with|on|following)|subject to|provided that)\b', re.I)
COLLECTIVE = re.compile(r'以上|上述|前述|都|均|全部|统统|一律|一概|\ball\b', re.I)
GRANTED = re.compile(r'^(?:我|作者|用户)?已(?:经)?(?:明确)?(?:获(?:得)?|得到|取得)?(?:授权|同意|批准|许可)$')
NEW_DIRECTIVE = re.compile(r'^(?:请|允许|明确要求|现在就|please\b)', re.I)
# Requesting a module from the planner never grants permission to log in,
# retrieve files or execute experiments. Require an affirmative directive even
# to suggest one of those operations.
OPERATIONS = {
    'login': r'登录(?:数据库)?|登陆(?:数据库)?|认证|数据库登录|文献登录|database login|authentication|sign in|log in',
    'download': r'下载(?:论文|全文|PDF|文献)|获取全文|download (?:a |the )?(?:pdf|full text)',
    'autoresearch': EXPERIMENT,
}
LEAD = (r'(?:(?:导师|请|麻烦|帮我|给我|希望|我要|我想|允许|同意|授权|明确|需要|可以|先|再|做|运行|开展|'
        r'进行|执行|调用|开启|启动|使用|安排|尝试|直接|please|run|use|start|perform|allow|enable)\s*)*')
DIRECTIVES = {name: re.compile(rf'^{LEAD}(?:{term})(?:一下|吧|即可|就行|[。！])?$', re.I)
              for name, term in OPERATIONS.items()}
OPERATION = re.compile('|'.join(OPERATIONS.values()), re.I)


OPERATION_SKILLS = {'login': 'literature-login', 'download': 'literature-pdf',
                    'autoresearch': 'quantitative-methods'}
LOCAL_PDF = re.compile(r'PDF解析|提取PDF|文献PDF|本地PDF|已有PDF|text extraction|metadata parsing', re.I)


@dataclass(frozen=True)
class InstructionGroup:
    """One heading and its items. Only unguarded author instructions can route."""
    role: str
    heading: str
    items: tuple


def mask_examples(goal, excerpts):
    """Tokenize literal spans before splitting sentences, leaving their role open."""
    def excerpt(match):
        excerpts.append(match[0][1:-1])
        return f'\ufffc{len(excerpts)-1}\ufffc'

    def parenthesis(match):
        body = match[1]
        if PERMISSION_GATE.search(body) or NEGATOR.search(body):
            return '，' + body + '，'
        if OPERATION.search(body):
            before = BOUNDARY.split(match.string[:match.start()])[-1]
            if not (NEGATOR.search(before) or PERMISSION_GATE.search(before)):
                return ' '
        return match[0]

    visible = []
    fence = ''
    for line in goal.splitlines():
        marker = re.match(r'^\s*(`{3,}|~{3,})', line)
        if fence:
            if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = ''
        elif marker:
            fence = marker[1]
        elif not line.lstrip().startswith('>'):
            visible.append(line)
    goal = '\n'.join(visible).replace('\ufffc', ' ')
    # A full stop on its own list line ends the item, not its enclosing
    # section. Keep the line boundary when removing bullet/number markers.
    text = QUOTED.sub(excerpt, goal)
    text = re.sub(r'^[ \t]*#{1,6}[ \t]+', '', text, flags=re.M)
    text = re.sub(r'[。.!！]+[ \t]*(?=\n)', '', text)
    return re.sub(r'[（(]([^()（）]*)[）)]', parenthesis, text)


@dataclass(frozen=True)
class Clause:
    text: str
    marker: bool
    indent: int
    line_start: bool
    sentence_start: bool

    @property
    def in_list(self):
        return self.marker or self.indent >= 2


def clauses(text):
    """Keep list ownership and line boundaries through punctuation splitting."""
    for line in text.splitlines():
        marker = LIST_ITEM.match(line)
        indent = len(line.expandtabs(4)) - len(line.lstrip(' \t'))
        if marker:
            line = line[marker.end():]
        first = True
        for index, sentence in enumerate(SENTENCE.split(line)):
            boundary = index > 0
            for raw in re.split(r'[，,；;]+', sentence):
                if raw.strip():
                    yield Clause(raw.strip(), bool(marker), indent, first, boundary)
                    first = boundary = False


QUESTION_HEADING = re.compile(
    r'是否|可否|能否|可以.*[?？]|[?？]$|\b(?:can|could|may|should|would)\s+(?:i|we|you)\b', re.I)


def classify_heading(clause, opens_list=False):
    """Resolve all colon-delimited labels before granting author scope.

    An author label can wrap another heading. Only its final unguarded body
    is a directive. A restriction or quotation owns everything below it.
    """
    part = clause.text
    result = None
    while part:
        label = HEADER.match(part)
        name = (label['label'] if label else part).strip().strip('*').strip()
        body = label['body'].strip() if label else ''
        marked = name + ('：' if label or opens_list else '')
        if BACKGROUND.search(marked):
            return 'background', '', ''
        if TOPIC.search(marked):
            return 'topic', '', ''
        if QUESTION_HEADING.search(name) and (label or opens_list):
            return 'background', '', ''
        if NEGATOR.search(name) or PERMISSION_GATE.search(name):
            points_forward = re.search(r'以下|下列|如下|下面|后续|\bfollowing\b', name, re.I)
            if label or (opens_list and not OPERATION.search(name) and not match_skills(name)
                         and (points_forward or not COLLECTIVE.search(name))):
                return 'restricted', name, body
        if AUTHOR.fullmatch(name) and (label or (opens_list and name != '导师')):
            if not result or result[0] == 'author':
                result = ('author', name, body)
        elif label and not OPERATION.search(name) and (not body or OPERATION.search(body)
                or NON_DIRECTIVE.search(name) or re.search(r'以下|如下|示例|参考|请问', name)):
            result = ('background', '', '')
        part = body
    return result


def section_at(parts, i):
    """A question can introduce its objects directly after the question mark."""
    following = parts[i+1] if i + 1 < len(parts) else None
    opens = following and (following.line_start or
                           (parts[i].text.endswith(('?', '？')) and
                            (OPERATION.search(following.text) or
                             re.search(r'以下|下列|这些|操作|following', parts[i].text, re.I))))
    return classify_heading(parts[i], bool(opens))


_NAMED_DELIVERY = re.compile(r'(?:(?:只|仅)(?:做|限于?)|only\s+)\s*(.+)', re.I)
_RESULT_SUMMARY = re.compile(r'请(?:整理|汇总|列出)\s*(.+?)(?:结果|清单|记录)')


def independent_author(owner, clause):
    """A nested task label still belongs to its enclosing quotation or list."""
    if clause.indent > owner.indent or not (clause.line_start or clause.sentence_start):
        return False
    if not clause.marker:
        return True
    return (owner.marker and clause.indent == owner.indent
            and clause.text.startswith(('我的任务', '我的指令', '本次任务')))


def implicit_delivery(parts, i, role, items, owner_index):
    """Recognize a closed excerpt or a bounded request after a plain action list."""
    clause = parts[i]
    part = clause.text
    if clause.in_list or OPERATION.search(part):
        return False
    owner = parts[owner_index]
    label = HEADER.match(owner.text)
    if role == 'topic':
        # A detached heading owns the title below it. The first line is
        # material even if it looks like a well-formed request.
        if label and not label['body'].strip():
            return False
        # Ordinary topic descriptions can precede a list of local deliverables.
        # They never authorize a later unguarded operation.
        for j in range(i + 1, len(parts)):
            later = parts[j]
            change = section_at(parts, j)
            if change and change[0] == 'author' and not independent_author(owner, later):
                return False
            if change:
                break
            if OPERATION.search(later.text) and not (NEGATOR.search(later.text)
                                                     or PERMISSION_GATE.search(later.text)):
                return False
        return bool(re.match(SCOPE, part, re.I) or match_skills(part))
    if i != len(parts) - 1:
        return False
    if role == 'restricted':
        # Legacy requests can end a list of bare operations with a separate
        # named task or a summary of its results. A verb such as "请修改"
        # in the final item is no more authoritative than in the first.
        if not clause.line_start or not items or not all(OPERATION.fullmatch(item) for item in items):
            return False
        delivery = _NAMED_DELIVERY.fullmatch(part) or _RESULT_SUMMARY.fullmatch(part)
        return bool(delivery and any(re.fullmatch(pattern, delivery[1], re.I)
                                     for pattern in TRIGGERS.values()))
    if not re.match(SCOPE, part, re.I) or clause.line_start:
        return False
    # A quoted noun inside a reviewer instruction does not close the excerpt.
    closed_quote = (i == owner_index + 1 and label and
                    re.fullmatch(r'\ufffc\d+\ufffc', label['body'].strip()))
    previous = parts[i-1]
    return bool(closed_quote or (previous.sentence_start and previous.text == '导师'))


def instruction_groups(goal):
    """A child label may restrict its parent, never promote a quote to authority."""
    excerpts = []
    parts = list(clauses(mask_examples(goal, excerpts)))
    has_task = False
    owner_index = None
    role, heading, items = 'author', '', []
    for i, clause in enumerate(parts):
        part = clause.text
        change = section_at(parts, i)
        if role != 'author':
            owner = parts[owner_index]
            if not (change and change[0] == 'author' and independent_author(owner, clause)):
                change = None
                if (not has_task and not owner.in_list
                        and implicit_delivery(parts, i, role, items, owner_index)):
                    change = ('author', '', part)
        if change:
            owner_index = i
        if change or (role == 'author' and clause.sentence_start):
            if items:
                yield InstructionGroup(role, heading, tuple(items))
            items = []
            role, heading, part = change or ('author', '', part)
        if role in ('background', 'topic') or not part:
            continue

        keep = role == 'restricted' or NEGATOR.search(part)
        part = re.sub(r'\ufffc(\d+)\ufffc', lambda m: excerpts[int(m[1])] if keep else ' ', part)
        part = ABSENT.sub(' ', part).strip()
        if not part:
            continue
        if role == 'author' and not has_task:
            has_task = bool(re.search(SCOPE, part, re.I) or match_skills(part) - DOMAINS)
        guard = PERMISSION_GATE.search(part) or NEGATOR.search(part)
        if guard and guard.start() and OPERATION.search(part, guard.start()):
            prefix = part[:guard.start()]
            if not OPERATION.search(prefix) and match_skills(prefix):
                items.append(prefix)
                part = part[guard.start():]
        items.append(part)
    if items:
        yield InstructionGroup(role, heading, tuple(items))


def guarded_items(group):
    """Attach detached conditions and closing vetoes to their objects."""
    parts = group.items
    if group.role == 'restricted':
        for item in parts:
            yield item, group.heading
        return
    actions = [OPERATION.search(part) for part in parts]
    guards = [''] * len(parts)
    last_action = max((i for i, action in enumerate(actions) if action), default=-1)
    condition = negative = ''
    for i, (part, action) in enumerate(zip(parts, actions)):
        if GRANTED.fullmatch(part):
            condition = negative = ''
            continue
        gate = PERMISSION_GATE.search(part)
        if not action and not SUFFIX.search(part) and (not gate or gate[0] in ('排除', '除外')):
            negative = ''
            continue
        if action:
            if NEW_DIRECTIVE.match(part):
                negative = ''
            guards[i] = condition or negative
        restriction = gate or NEGATOR.search(part) or re.search(r'[?？]', part)
        if not restriction:
            continue
        if action:
            forward = restriction.start() < action.start()
            if not forward and not (COLLECTIVE.search(part) or re.search(r'[?？]', part)):
                continue
        else:
            prior = i > 0 and actions[i - 1]
            closing = COLLECTIVE.search(part) or SUFFIX.search(part)
            forward = not prior or (i < last_action and not closing)
        if forward:
            if gate:
                condition = part[gate.start():]
            else:
                negative = part[restriction.start():]
        else:
            j = i - 1
            while j >= 0 and actions[j] and not guards[j]:
                guards[j] = part
                j -= 1
    yield from zip(parts, guards)


def request_parts(goal):
    """Derive routing text and restrictions from the same classified spans."""
    positive, denied = [], []
    for group in instruction_groups(goal):
        for part, guard in guarded_items(group):
            if guard:
                denied.append(guard + '：' + part)
                continue
            if PERMISSION_GATE.search(part) and OPERATION.search(part):
                denied.append(part)
                continue
            for clause in re.split(rf'(?={SCOPE})', part, flags=re.I):
                if not clause.strip():
                    continue
                marker = NEGATOR.search(clause)
                if not marker:
                    positive.append(clause)
                    continue
                prefix = clause[:marker.start()].strip()
                if not prefix or SUFFIX.search(clause) or re.search(r'(?:都|均|一律|统统|全部|一概)$', prefix):
                    denied.append(clause.strip())
                else:
                    positive.append(prefix)
                    denied.append(clause[marker.start():].strip())
    return '，'.join(positive), denied


def scope_of(positive):
    pieces = re.split(SCOPE, positive, flags=re.I)
    clauses = [p.strip(' ，,。;；') for p in pieces[1:] if p.strip(' ，,。;；')]
    return ('，'.join(clauses) if clauses else pieces[0].strip()), len(pieces) > 1


NON_DIRECTIVE = re.compile(
    r'[?？]|是否|能否|可否|如何|怎么|何时|讨论|评估|考虑|建议|风险|可能性|提到|计划书|题目|审稿人|'
    r'假如|如果|除非|征得|待确认|需确认|尚未|没有|不|未授权|\b(?:should|whether|discuss|if|pending|consider)\b', re.I)
JOIN = re.compile(r'、|以及|并且|同时|然后|并|和|及|\band\b', re.I)


def requested_operations(text, denials):
    """Require a directive for the group before expanding coordinated actions."""
    actions = set()
    for group in text.split('，'):
        if NON_DIRECTIVE.search(group) or PERMISSION_GATE.search(group):
            continue
        for clause in JOIN.split(group):
            for key, directive in DIRECTIVES.items():
                if directive.fullmatch(clause.strip()):
                    actions.add(key)
    return actions - {key for key, term in OPERATIONS.items()
                      if any(re.search(term, clause, re.I) for clause in denials)}


def writing_scope(intent, goal):
    """Recognize a writing deliverable that does not require a full paper run."""
    if re.search(NO_PROSE, goal, re.I) and (re.search(WHOLE_PAPER, intent, re.I)
                                            or '全流程论文' in intent):
        return 'outline'
    if re.search(WHOLE_PAPER, intent, re.I):
        return None
    for pattern, scope in ((OUTLINE, 'outline'), (STRUCTURE_CHECK, 'check'),
                           (SECTION, 'section'), (WRITING_PART, 'section')):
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
    for pattern, skill in ((OFFICE, 'results-export'),
                           (r'MATLAB|Python分析|科研计算', 'quantitative-methods')):
        if re.search(pattern, intent, re.I):
            hits.add(skill)
    if hits.intersection(WRITERS[:-1]) and not re.search(SECTION, intent, re.I):
        hits.discard('research-paper-writing')
    if '系统综述搜索' in intent:
        hits.discard('review-paper-writing')
    if '空间分析写作' in intent or '时空分析' in intent:
        hits.discard('gis-spatial-analysis')
    if re.search(SECTION, intent, re.I) and '方法论文' not in intent:
        hits.discard('methodology-paper')
        hits.add('research-paper-writing')
    return hits


# Negative objects often elide their repeated nouns, e.g. 文献检索、去重和筛选.
DENIED_TASKS = {
    'literature-login': OPERATIONS['login'],
    'literature-pdf': OPERATIONS['download'],
    'literature-search-loop': r'检索|搜(?:索)?文献|literature search',
    'literature-screening': r'筛选|screen(?:ing)?\b',
    'literature-deduplication': r'去重|deduplicat',
    'quantitative-methods': r'定量(?:和|或|及|、)|统计分析',
    'research-paper-writing': r'(?:修[订改]|改写|重写|润色|写)(?:我的|现有的?)?(?:原文|稿件|文章|正文|全文|摘要|论文)|\b(?:rewrite|edit|polish)\b',
}


def exclusions(clauses, intent, scope, writing):
    denied = set()
    for clause in clauses:
        negative = match_skills(clause)
        negative.update(name for name, pattern in DENIED_TASKS.items()
                        if re.search(pattern, clause, re.I))
        if (LOCAL_PDF.search(intent) and re.search(OPERATIONS['download'], clause, re.I)
                and not LOCAL_PDF.search(clause)):
            negative.discard('literature-pdf')  # permission to download is independent of local reading
        if re.search(r'(?:使用|涉及|需要|做)(?:任何)?文献(?:工作|调研)?$', clause):
            negative.update(LITERATURE)
        # The same component handles different deliverables. An outline is
        # compatible with a prose ban, but two opposite orders for one section conflict.
        if writing and 'research-paper-writing' in negative:
            sections = {x.casefold() for x in re.findall(SECTION_NAME, intent, re.I)}
            forbidden = {x.casefold() for x in re.findall(SECTION_NAME, clause, re.I)}
            if scope in ('polish', 'section') and sections & forbidden:
                raise ValueError('同一章节同时要求修改和禁止修改')
            if (scope in ('outline', 'check') or (scope in ('section', 'polish') and
                    (forbidden or re.search(WHOLE_PAPER, clause, re.I)))
                    or (re.search(POLISH, clause, re.I) and scope != 'polish'
                        and re.search(r'写论文|研究论文|全流程|research paper', intent, re.I)
                        and not re.search(WHOLE_PAPER, clause, re.I))):
                negative.discard('research-paper-writing')
        denied.update(negative)
    return denied


@dataclass(frozen=True)
class Request:
    text: str
    positive: str
    material: str
    narrow: bool
    scope: Optional[str]
    hits: frozenset
    excluded: frozenset
    denials: tuple
    operations: frozenset
    context: tuple
    features: frozenset

    def policy(self):
        return dict(policy_version=POLICY_VERSION, requested_operations=sorted(self.operations),
                    features=sorted(self.features),
                    prohibitions=list(self.denials), excluded=sorted(self.excluded))


def parse_request(goal, material='auto', only=()):
    positive, denied = request_parts(goal)
    intent, narrow = scope_of(positive)
    narrow = narrow or bool(only)
    if material == 'auto':
        material = next((key for key, pattern in MATERIALS.items()
                         if re.search(pattern, positive, re.I)), 'topic')
    context = [k for k in TRIGGERS if k in DOMAINS and re.search(TRIGGERS[k], positive, re.I)]
    operations = requested_operations(intent, denied)
    hits = match_skills(intent)
    # An inventory label cannot force a revision when the caller inspected a draft.
    if REVIEW_REQUEST.search(intent):
        hits.add('revision-letter')
    elif material != 'reviews':
        hits.discard('revision-letter')
    if 'login' in operations:
        hits.add('literature-login')
    else:
        hits.discard('literature-login')
    if 'download' in operations:
        hits.add('literature-pdf')
    elif re.search(OPERATIONS['download'], intent, re.I):
        if not LOCAL_PDF.search(intent):
            hits.discard('literature-pdf')
    if 'autoresearch' in operations:
        hits.add('quantitative-methods')
    if only:
        if not set(only) <= TRIGGERS.keys():
            raise ValueError('未知单项技能')
        if 'literature-login' in only and 'login' not in operations:
            raise ValueError('限定范围不能代替明确的数据库访问请求')
        hits = set(only)
        operations = {op for op in operations if OPERATION_SKILLS[op] in hits}
        context = list(dict.fromkeys([*context, *(k for k in only if k in DOMAINS)]))
    scope = writing_scope(intent, positive + '，' + '，'.join(denied))
    if not only and narrow and material == 'results' and re.match(r'^验收(?:$|[，,])', intent):
        hits.add('acceptance-gate')
    if not only and narrow and re.fullmatch(r'(?:改|修改|写)?(?:方法|结果)', intent):
        scope = 'section'
        hits.discard('methodology-paper')
    if narrow and not scope and re.fullmatch(SECTION_NAME + r'(?:修改)?', intent, re.I):
        scope = 'section'
    features = {key for key, pattern in [('office', OFFICE), ('polish', POLISH)]
                if re.search(pattern, intent, re.I)}
    if 'polish' in features and not scope and not re.search(WHOLE_PAPER, intent, re.I):
        scope = 'polish'
    if not only and (scope or re.search(FIFTEEN_STEPS, intent, re.I)) and not hits.intersection(
            (*WRITERS, AUDIT, 'revision-letter', 'rejection-strategy')):
        hits.add('research-paper-writing')
    writing = 'research-paper-writing' in hits or bool(
        re.search('全流程|从选题到投稿|end.to.end', intent, re.I) and not narrow)
    excluded = exclusions(denied, intent, scope, writing)
    if excluded & hits:
        raise ValueError('交付项与排除项冲突，请明确范围')
    if not narrow and re.search(r'综述(?:[，, ]*全流程|论文|$)', intent) and 'review-paper-writing' not in excluded:
        hits.add('review-paper-writing')
    return Request(intent, positive, material, narrow, scope, frozenset(hits), frozenset(excluded),
                   tuple(denied), frozenset(operations), tuple(context), frozenset(features))


POLICY_VERSION = 6


def has_sections(goal):
    parts = list(clauses(mask_examples(goal, [])))
    for i in range(len(parts)):
        label = section_at(parts, i)
        if label and label[0] != 'author':
            return True
    return False


def inferred_stages(state):
    """Recover possible inferred stages for removal, never for authorization."""
    steps = set(state['steps'])
    if state.get('only'):
        return set()
    if state.get('policy_version') in (4, 5) and 'only' in state:
        return steps  # The invocation explicitly recorded no override.
    if not (state.get('scoped') and state.get('intent') and state.get('allowed_steps')):
        return steps
    # Older allowlists can include deliberate stages absent from the prompt.
    # An earlier migration may have replaced intent without fixing the route.
    # Replay the scoped phrases in the original goal as well as the saved
    # intent, including implicit tasks such as "只写结果" and "只写方法".
    goal = state['goal']
    possible = match_skills(goal)
    phrases = set()
    if state.get('deliverable') or state['intent'] in goal:
        phrases.add('只做' + state['intent'])
    for clause in clauses(goal):
        match = re.search(SCOPE, clause.text, re.I)
        if match:
            phrases.add(clause.text[match.start():].rstrip('”」’"\x27'))
    for phrase in phrases:
        possible.update(parse_request(phrase, state.get('material', 'auto')).hits)
    return steps & possible


def stored_policy(state):
    """Re-evaluate outdated policies. Never widen saved permissions."""
    version = state.get('policy_version')
    if version == POLICY_VERSION:
        return state
    if version not in (None, 1, 2, 3, 4, 5):
        raise ValueError('无法识别任务策略版本，请使用相应版本的规划器')
    request = parse_request(state['goal'], state.get('material', 'auto'), only=state.get('only', ()))
    policy = request.policy()
    for key in ('requested_operations', 'features'):
        if key in state:
            policy[key] = sorted(set(policy[key]).intersection(state[key]))
    policy['prohibitions'] = list(dict.fromkeys([*state.get('prohibitions', []), *request.denials]))
    if state.get('scoped'):
        allowed = state.get('allowed_steps') or state['steps']
        policy['requested_operations'] = [op for op in policy['requested_operations']
                                          if OPERATION_SKILLS[op] in allowed]
    policy['excluded'] = sorted(request.excluded.union(state.get('excluded', [])))
    policy['intent'] = request.text
    return policy


def repair_allowed(state, target):
    policy = stored_policy(state)
    if target in state.get('excluded', []) or target in policy['excluded']:
        return False
    if state.get('scoped') and target not in (state.get('allowed_steps') or state['steps']):
        return False
    # An independent evidence gap cannot grant permission to start a login.
    return target != 'literature-login' or 'login' in policy['requested_operations']
