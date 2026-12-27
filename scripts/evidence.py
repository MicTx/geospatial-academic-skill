"""Bind review evidence to named files, independent of display fragments."""
from dataclasses import dataclass
import hashlib
from html.entities import html5
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import stat
from urllib.parse import unquote, urlsplit

if __package__:
    from ._commonmark import InlineParser, Parser
else:
    from _commonmark import InlineParser, Parser


@dataclass(frozen=True)
class Artifact:
    filename: str
    anchor: str = ''

    @classmethod
    def parse(cls, workspace, location):
        """Resolve --artifact once. A literal file takes precedence over an anchor."""
        name = location
        while '#' in name and not os.path.lexists(workspace / name):
            name = name.rpartition('#')[0]
        return cls(name, location[len(name):].lstrip('#'))


def digest(path):
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError('需要普通文件')
    has_content = False
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            has_content = has_content or bool(chunk.strip())
            sha.update(chunk)
    if not has_content:
        raise ValueError(f'文件为空 {path.name}')
    return sha.hexdigest()


REPORT_SUFFIXES = {'.txt', '.md', '.markdown', '.mdown', '.mkdn', '.mkd', '.mdwn', '.mdx', '.qmd', '.rmd'}
REPORT_TYPES = '|'.join(sorted(ext[1:] for ext in REPORT_SUFFIXES))
PLAIN = re.compile(r'(?<![\w./#-])([\w.#-]+(?:/[\w.#-]+)*\.(?:csv|tsv|xlsx|py|r|ipynb|parquet|tiff?|geojson|nc|json|pdf|png|docx?|' + REPORT_TYPES + '))'
                   r'(?=$|[^\w/]|[\u3400-\u9fff])', re.I)

MATH_OPEN = re.compile(r'\$\$? | \\\( | \\\[', re.X)
MATH_END = {'$': '$', '$$': '$$', r'\(': r'\)', r'\[': r'\]'}
FILE_DESTINATION = re.compile(r'<file:|\]\([ \t]*<?(?:file:|[^)\n]*(?:/|%[\da-f]{2}|\.[a-z]))', re.I)
# Only detect the opener here. The CommonMark parser handles quoted attributes,
# which may themselves contain <, > or a dollar sign.
HTML_TAG = re.compile(r'<[a-z][a-z0-9-]*\s', re.I)


class ReportInlines(InlineParser):
    """Add academic notation at inline parse time, after container resolution."""

    def parseReference(self, s, refmap):
        # A footnote body is prose. Its links still participate in the review.
        if s.startswith('[^'):
            return 0
        return super().parseReference(s, refmap)

    def parseInline(self, block):
        opening = MATH_OPEN.match(self.subject, self.pos)
        if opening:
            token = opening[0]
            close = MATH_END[token]
            end = self.subject.find(close, opening.end())
            if end > opening.end() and self.is_math(token, opening.end(), end):
                self.pos = end + len(close)
                # Avoid concatenating words on opposite sides of an equation.
                if block.last_child and block.last_child.t == 'text':
                    block.last_child.literal += ' '
                return True
        return super().parseInline(block)

    def is_math(self, delimiter, start, end):
        if delimiter != '$':
            return True
        # A price and the opening dollar of a later formula do not make a
        # math span. Do not swallow an intervening file reference.
        body = self.subject[start:end]
        return not ('\n' in body or body[0].isspace() or body[-1].isspace()
                    or self.subject[end+1:end+2].isdigit() or FILE_DESTINATION.search(body)
                    or (body[0].isdigit() and ('](' in body or PLAIN.search(body) or HTML_TAG.search(body))))


def local_name(destination):
    """CommonMark has resolved escapes and entities. Split before decoding once."""
    uri = urlsplit(destination)
    if uri.scheme == 'file':
        if uri.netloc.lower() not in ('', 'localhost') or not uri.path.startswith('/'):
            raise ValueError('file 链接须使用本地绝对路径')
    elif uri.scheme or uri.netloc:
        return ''
    name = unquote(uri.path, errors='strict')
    if uri.scheme == 'file' and name.startswith('//'):
        raise ValueError('不支持远程文件共享路径')
    return name


def bare_names(prose):
    # Prose mentions are optional. Only explicit Markdown targets are required.
    words = re.sub(r'https?://\S+', '', prose)
    bare = PLAIN.findall(words) + PLAIN.findall(re.sub(r'[\u3400-\u9fff]', ' ', words))
    names = set(bare)
    for name in bare:
        cue = re.search(r'(?:参见|见|根据|使用|读取|查看|参考)(?=.)', name)
        if cue:
            names.add(name[cue.end():])
    return sorted(names)


def srcset_urls(value):
    """Read each candidate URL, retaining commas within data URLs."""
    pos = 0
    while pos < len(value):
        if value[pos].isspace() or value[pos] == ',':
            pos += 1
            continue
        begin = pos
        while pos < len(value) and not value[pos].isspace():
            pos += 1
        url = value[begin:pos]
        yield url.rstrip(',')
        if not url.endswith(','):
            # Width and pixel density descriptors run to the next comma.
            delimiter = value.find(',', pos)
            if delimiter < 0:
                return
            pos = delimiter + 1


class ReportHTML(HTMLParser):
    """Read static resource attributes from raw HTML nodes, without rendering."""

    def __init__(self, destinations):
        super().__init__()
        self.destinations = destinations

    def feed(self, data):
        # HTMLParser expands historical entity prefixes even in attribute
        # values. Protect the ampersand of an unknown or incomplete name
        # before its single decoding pass, exactly as for Markdown targets.
        def protect(match):
            name = match[1]
            return match[0] if name.endswith(';') and name in html5 else '&amp;' + name

        super().feed(re.sub(r'&([a-zA-Z][a-zA-Z0-9]*;?)', protect, data))

    def handle_starttag(self, tag, attrs):
        # HTMLParser already unescapes attribute values, just as CommonMark
        # does for link destinations. Both go through local_name exactly once.
        for key, value in attrs:
            if not value:
                continue
            value = value.strip()
            if (tag == 'base' and key == 'href') or key == 'srcdoc':
                raise ValueError('无法确定嵌入文档的引用范围，请改用直接文件链接')
            if key in ('srcset', 'imagesrcset'):
                for url in srcset_urls(value):
                    self.destinations[url] = None
            elif key in ('src', 'href', 'xlink:href', 'poster', 'cite', 'background') or (
                    tag == 'object' and key == 'data'):
                self.destinations[value] = None


def references(source):
    """Resolve link/image nodes and declared references before bare file mentions."""
    parser = Parser({'footnotes': True})
    parser.inline_parser = ReportInlines()
    document = parser.parse(source.read_text(encoding='utf8'))
    destinations = dict.fromkeys(ref['destination'] for ref in parser.refmap.values())
    html = ReportHTML(destinations)
    prose = []
    label_depth = 0
    for node, entering in document.walker():
        if entering and node.t in ('html_inline', 'html_block'):
            html.feed(node.literal)
            prose.append(' ')
        elif node.t in ('link', 'image'):
            if entering:
                destinations[node.destination] = None
            label_depth += 1 if entering else -1
            prose.append(' ')
        elif label_depth:
            # An autolink repeats its encoded destination as the label.
            # Labels and image descriptions do not name extra source files.
            continue
        elif entering and node.t == 'text':
            prose.append(node.literal)
        elif entering and node.t == 'code' and PLAIN.fullmatch(node.literal.strip()):
            prose.extend((' ', node.literal.strip(), ' '))
        else:
            prose.append(' ')
    html.close()
    for name in dict.fromkeys(local_name(value) for value in destinations):
        if name:
            yield name, True
    for name in bare_names(''.join(prose)):
        yield name, False


class EvidenceFiles:
    """Keep lexical path, resolved destination and content as distinct identities."""

    def __init__(self, state_path):
        self.state = state_path
        self.workspace = state_path.parent.resolve()
        self.versions = {}
        self.links = {}

    def path(self, name):
        if not name.strip():
            raise ValueError('文件路径不能为空')
        path = self.workspace / name
        if not stat.S_ISREG(path.stat().st_mode) or path.samefile(self.state):
            raise ValueError('请指定独立的普通产物文件')
        return path

    def capture(self, name, *, read=False):
        """A name is already a filesystem path here. Never split or decode it."""
        path = self.path(name)
        target = path.resolve(strict=True)
        before = path.stat()
        raw = path.read_bytes() if read else None
        version = hashlib.sha256(raw).hexdigest() if read else digest(path)
        after = path.stat()
        if (target != path.resolve(strict=True) or not os.path.samestat(before, after)
                or (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns)):
            raise ValueError(f'读取期间文件变化 {name}')
        # abspath is only a comparison here. Resolving '..' before a symlink
        # would inspect a different file, so never use it as a lookup key.
        binding = None
        if target != Path(os.path.abspath(path)):
            relative = os.path.relpath(target, self.workspace)
            binding = hashlib.sha256(os.fsencode(relative)).hexdigest()
        self.versions[name] = version
        self.links[name] = binding
        return raw

    def discover(self, main, inputs):
        """Bind aliases before eliminating cycles in document traversal."""
        registered, expanded = set(), set()
        pending = []
        for name in [main, *inputs]:
            path = self.path(name)
            if name != main and path.samefile(self.path(main)):
                raise ValueError('依赖文件不能是产物本身')
            registered.add(path)
            pending.append(path)
        while pending:
            path = pending.pop()
            resolved = path.resolve(strict=True)
            if (path.suffix.lower() not in REPORT_SUFFIXES or path.stat().st_size > 2_000_000
                    or self.workspace not in resolved.parents):
                continue
            key = resolved, path.parent.resolve(strict=True)
            if key in expanded:
                continue
            expanded.add(key)
            for ref, explicit_link in references(path):
                candidate = path.parent / ref
                if candidate in registered:
                    continue
                if self.workspace not in candidate.resolve().parents:
                    if explicit_link:
                        raise ValueError('请用 --depends-on 显式登记工作目录外的文件')
                    continue
                if not explicit_link and not candidate.is_file():
                    continue
                if len(registered) >= 513:
                    raise ValueError('引用文件过多，请拆分证据')
                # relative_to is lexical and, unlike relpath, retains '..'.
                # An absolute file URI can use a different lexical spelling
                # of the workspace (such as /tmp vs /private/tmp on macOS).
                name = str(candidate.relative_to(self.workspace) if self.workspace in candidate.parents
                           else candidate)
                registered.add(candidate)
                pending.append(candidate)
                yield name

    def collect(self, main, inputs):
        if len(inputs) > 512 or main in inputs:
            raise ValueError('依赖文件重复产物或数量过多')
        self.capture(main)
        for name in inputs:
            self.capture(name)
        for name in self.discover(main, inputs):
            self.capture(name)


def checklist(root, paths):
    result = {}
    for rel in paths:
        text = (root / rel).read_text(encoding='utf8')
        version = hashlib.sha256(text.encode()).hexdigest()[:12]
        items = re.findall(r'^\s*-\s+\[ \]\s+(.+)$', text, re.M)
        if not items:
            raise ValueError(f'规则缺少验收项 {rel}')
        for index, item in enumerate(items, 1):
            result[f'{Path(rel).parent.name}/{version}/{index}'] = item
    return result


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'重复检查字段 {key}')
        result[key] = value
    return result


def validate_checks(raw, expected, primary, review_id):
    checks = json.loads(raw, object_pairs_hook=unique_keys)
    if not isinstance(checks, dict):
        raise ValueError('检查清单必须是 JSON 对象')
    if review_id:
        if checks.get('review_id') != review_id:
            raise ValueError('核查清单与当前任务、轮次或文件版本不符，请重新执行 review')
        checks = checks.get('items')
    if not isinstance(checks, dict) or checks.keys() != expected.keys():
        raise ValueError('检查项缺失、多余或版本不符，请重新读取 checklist')
    primary_pass = False
    for name, row in checks.items():
        if (not isinstance(row, dict) or row.get('status') not in ('pass', 'na')
                or not isinstance(row.get('evidence'), str) or not row['evidence'].strip()
                or row.get('criterion', expected[name]) != expected[name]):
            raise ValueError(f'检查项未通过或缺核查依据 {name}')
        if name.startswith(primary + '/') and row['status'] == 'pass':
            primary_pass = True
    if not primary_pass:
        raise ValueError(f'主技能 {primary} 必须至少通过一项本项规则，领域检查不能代替')


def check_revision(state, proof):
    """Keep previous scope even if repair prerequisites shifted the step index."""
    previous = next((event for event in reversed(state['history'])
                     if event['action'] == 'pass' and event['skill'] == state['steps'][state['index']]
                     and event.get('stage_id', event['index']) == proof['stage_id']), None)
    if not previous:
        return
    prior_files = set(previous.get('dependencies', {})) - {previous.get('checks')}
    if prior_files and not proof['dependencies']:
        raise ValueError('不能把已有外部证据的步骤改为独立产物')
    if not set(previous.get('claims', ())).issubset(proof['claims']):
        raise ValueError('复核不得遗漏原主张编号')
    if not proof.get('change_reason'):
        if prior_files - proof['dependencies'].keys():
            raise ValueError('复核缺少原依赖，替换文件须用 --change-reason 说明版本对应关系')
        if previous['sha256'] == proof['sha256']:
            raise ValueError('复核须更新产物，确需沿用原文时用 --change-reason 说明复核依据')


def snapshot(state, state_path, args, root, rules):
    if not args.artifact.strip():
        raise ValueError('请用 --artifact 指定产物')
    files = EvidenceFiles(state_path)
    artifact = Artifact.parse(files.workspace, args.artifact)
    claims = [name.strip() for name in args.claim]
    if not all(claims) or len(set(claims)) != len(claims):
        raise ValueError('主张编号不能为空或重复')
    inputs = sorted(set(args.depends_on))
    files.collect(artifact.filename, inputs)
    proof = dict(artifact=args.artifact, artifact_file=artifact.filename, anchor=artifact.anchor,
                 sha256=files.versions.pop(artifact.filename), claims=sorted(claims), sources=inputs,
                 rule_versions={rel: digest(root / rel) for rel in rules},
                 dependencies=files.versions, link_versions=files.links)
    if args.self_contained:
        if not args.self_contained.strip() or inputs or proof['dependencies']:
            raise ValueError('独立产物声明与实际依赖冲突')
        proof['self_contained'] = args.self_contained.strip()
    if state.get('strict'):
        if not inputs and not args.self_contained.strip():
            raise ValueError('请用 --depends-on 登记输入，独立产物用 --self-contained 说明原因')
        if inputs and not claims:
            raise ValueError('请用 --claim 绑定主张或证据编号')
        if args.change_reason.strip():
            proof['change_reason'] = args.change_reason.strip()
        index = state['index']
        proof['stage_id'] = state['stage_ids'][index] if 'stage_ids' in state else index
        check_revision(state, proof)
        # Bind the exact file snapshot and the persisted run, including prior decisions,
        # accepted predecessors and every rollback. Never hash the verdicts into their own ID.
        identity = state.get('run_id') or str(state_path.resolve())
        bound = json.dumps([identity, state, proof], sort_keys=True, separators=(',', ':')).encode()
        proof['review_id'] = hashlib.sha256(bound).hexdigest()
    return proof


def review_form(state, state_path, args, root, rules):
    proof = snapshot(state, state_path, args, root, rules)
    return dict(review_id=proof['review_id'],
                items={key: dict(criterion=label, status='', evidence='')
                       for key, label in checklist(root, rules).items()})


def prepare(state, state_path, args, root, rules):
    if state.get('strict') and not args.checks:
        raise ValueError('请用 review 生成逐项核查表，填写后用 --checks 提交')
    proof = snapshot(state, state_path, args, root, rules)
    if args.checks:
        files = EvidenceFiles(state_path)
        location = args.checks
        review = files.path(location)
        if any(review.samefile(files.path(item))
               for item in (proof['artifact_file'], *proof['dependencies'])):
            raise ValueError('检查清单必须与证据文件独立')
        raw = files.capture(location, read=True)
        validate_checks(raw, checklist(root, rules), state['steps'][state['index']], proof.get('review_id'))
        proof['dependencies'].update(files.versions)
        proof['link_versions'].update(files.links)
        proof['checks'] = location
    return proof


def changed_files(state_path, event, root):
    files = EvidenceFiles(state_path)
    artifact = event['artifact']
    # Older records used the display label as the key in link_versions.
    main = event.get('artifact_file', artifact.partition('#')[0].strip())
    dependencies = event.get('dependencies', {})
    changed = []
    for name, expected in [(main, event['sha256']), *dependencies.items()]:
        key = artifact if name == main and 'artifact_file' not in event else name
        try:
            files.capture(name)
            if files.versions[name] != expected:
                changed.append(name)
            elif 'link_versions' in event and files.links[name] != event['link_versions'].get(key):
                changed.append(name)
            elif 'artifact_file' not in event and '#' in name:
                changed.append(name)  # Older snapshots stripped '#' even in input paths.
        except (OSError, ValueError, RuntimeError):
            changed.append(name)
    # A previously missing text reference can become a dependency after approval.
    # Re-walk links on show, including old records affected by path normalization.
    if not changed and 'sources' in event and 'dependencies' in event:
        try:
            for name in files.discover(main, event['sources']):
                if name not in dependencies:
                    changed.append(name)
        except (OSError, ValueError, RuntimeError):
            changed.append(main)
    for rel, expected in event.get('rule_versions', {}).items():
        try:
            if digest(root / rel) == expected:
                continue
        except (OSError, ValueError, RuntimeError):
            pass
        changed.append(rel)
    return list(dict.fromkeys(changed))
