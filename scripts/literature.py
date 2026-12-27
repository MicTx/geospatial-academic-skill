"""Traceable literature search, conservative deduplication, screening and export."""
import argparse
import csv
from datetime import datetime, timezone
from difflib import SequenceMatcher
from html.parser import HTMLParser
from itertools import combinations
import json
from pathlib import Path
import re
import tempfile
import time
from typing import NamedTuple
from unicodedata import normalize
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def read_json(data):
    """Reject duplicate keys before a configuration or record loses information."""
    def unique(pairs):
        item = {}
        for key, value in pairs:
            if key in item:
                raise ValueError(f'Duplicate JSON field {key!r}')
            item[key] = value
        return item

    return json.loads(data, object_pairs_hook=unique)


def terms(values, name):
    if (not isinstance(values, list) or not values
            or not all(isinstance(v, str) and v.strip() for v in values)):
        raise ValueError(f'Expected a nonempty list of strings for {name}')
    return [v.strip() for v in values]


def records_list(records):
    if not isinstance(records, list):
        raise ValueError('Expected a JSON list of records')
    for i, row in enumerate(records):
        if (not isinstance(row, dict) or not isinstance(row.get('title'), str)
                or (not row['title'].strip() and row.get('incomplete_title') is not True)):
            raise ValueError(f'Record {i} needs a title or an explicit incomplete_title marker')
        raw = row.get('crossref_raw')
        if raw is not None and not isinstance(raw, dict):
            raise ValueError(f'Record {i}: crossref_raw must be an object')
        for source in (row, raw or {}):
            if source.get('abstract') is not None and not isinstance(source['abstract'], str):
                raise ValueError(f'Record {i}: abstract must be text or null')
    return records


class _Expression(NamedTuple):
    kind: str
    text: str  # conservative comparison with equivalent unmarked scientific text
    structure: str
    visible: str

    def atom(self):
        return self.kind in ('mi', 'mn', 'mtext', 'text') and re.fullmatch(
            r'\w+|(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?', self.text) is not None


class _MathElement:
    """Reduce an element after all its children, retaining each operand separately."""

    _operators = {
        'lt': '<', 'gt': '>', 'leq': '≤', 'geq': '≥', 'eq': '=', 'neq': '≠',
        'approx': '≈', 'equivalent': '≡', 'plus': '+', 'minus': '−',
        'times': '×', 'divide': '÷', 'power': '^', 'and': '∧', 'or': '∨', 'not': '¬',
    }
    _tokens = {'mi', 'mn', 'mo', 'mtext'}
    roots = _tokens | _operators.keys() | {
        'math', 'mrow', 'msub', 'msup', 'msubsup', 'mfrac', 'msqrt', 'mroot', 'mfenced',
        'mtable', 'mover', 'munder', 'munderover', 'apply', 'ci', 'cn', 'csymbol', 'interval',
        'matrix', 'piecewise', 'maction', 'semantics', 'mphantom',
    }
    # Unknown attributes may change meaning (e.g. interval closure). Ignore
    # only presentation, document-local identifiers and namespace declarations.
    _decoration = {'id', 'xml:id', 'class', 'style', 'display', 'displaystyle', 'color', 'background',
                   'mathcolor', 'mathbackground', 'mathsize', 'fontsize', 'xmlns'}

    def __init__(self, name, attrs):
        self.name = name
        self.attrs = {k: v for k, v in attrs if k not in self._decoration and not k.startswith('xmlns:')}
        self.children = []

    def add_text(self, data):
        if self.children and isinstance(self.children[-1], str):
            self.children[-1] += data
        else:
            self.children.append(data)

    @staticmethod
    def _simple_row(args):
        # Only flatten unambiguous sequences of atoms and symbolic operators.
        # A second operand needs its own boundary, even for adjacent numbers.
        need_operand = True
        for arg in args:
            if arg.kind == 'mo':
                if need_operand and arg.text in ('+', '-', '−', '±'):
                    continue
                if need_operand or not re.fullmatch(r'[<>=!]=|[<>≤≥=≠≈≡+\-−±×÷*/·∧∨]', arg.text):
                    return False
                need_operand = True
            elif need_operand and (arg.atom() or arg.kind in ('msub', 'msup')):
                need_operand = False
            else:
                return False
        return not need_operand

    def presentation(self, args):
        """Render mathematical glyphs and operands, never XML metadata."""
        name = self.name
        values = [arg.visible for arg in args]
        if name in ('annotation', 'annotation-xml', 'mphantom', 'malignmark'):
            return ''
        if name == 'semantics':
            return values[0] if values else ''
        if name == 'maction':
            # Selection counts children from 1. Tooltips and status text are
            # auxiliary branches. Keep every branch in the comparison key.
            choice = self.attrs.get('selection') if self.attrs.get('actiontype') == 'toggle' else None
            try:
                index = int(choice or '1')
            except ValueError:
                index = 1
            if not values:
                return ''
            return values[index - 1] if 1 <= index <= len(values) else values[0]
        if name in self._operators and not args:
            return self._operators[name]
        if name in ('msub', 'msup') and len(args) == 2:
            return values[0] + ('^(' if name == 'msup' else '_(') + values[1] + ')'
        if name == 'mfrac' and len(args) == 2:
            return f'({values[0]})/({values[1]})'
        if name == 'msqrt':
            return '√(' + ' '.join(values) + ')'
        if name == 'interval' and len(args) == 2:
            closure = self.attrs.get('closure', 'closed')
            return (('(' if closure.startswith('open') else '[') + ', '.join(values)
                    + (')' if closure.endswith('open') else ']'))
        if name == 'apply' and len(args) >= 3 and args[0].kind == 'mo':
            return '(' + values[0].join(values[1:]) + ')'
        if name in ('math', 'mrow') and self._simple_row(args):
            return ''.join(values)
        return ' '.join(value for value in values if value)

    def finish(self):
        args = []
        for child in self.children:
            if isinstance(child, str):
                text = ' '.join(child.split())
                if not text:
                    continue  # Pretty-print indentation is not an operand.
                child = _Expression('text', text, json.dumps(text, ensure_ascii=False), text)
            args.append(child)

        name = 'mrow' if self.name == 'math' else self.name
        attrs = json.dumps(self.attrs, ensure_ascii=False, sort_keys=True) if self.attrs else ''
        # Quoted text and explicit argument boundaries also protect literal commas
        # and parentheses inside identifiers. Unknown Content MathML keeps its name.
        structure = name + attrs + '(' + ','.join(a.structure for a in args) + ')'
        text = structure
        if not attrs:
            if name in self._operators and not args:
                symbol = self._operators[name]
                return _Expression('mo', symbol, symbol, symbol)
            if name in self._tokens and len(args) == 1 and args[0].kind == 'text':
                text = args[0].text
            elif name == 'mrow':
                if len(args) == 1:
                    return args[0]
                if not args or self._simple_row(args):
                    text = ''.join(a.text for a in args)
            elif name in ('msub', 'msup') and len(args) == 2 and args[0].atom():
                text = args[0].text + ('^(' if name == 'msup' else '_(') + args[1].text + ')'
        return _Expression(name, text, structure, self.presentation(args))


class PaperText(NamedTuple):
    """Only display text may feed keyword screening and bibliographic output."""
    display: str
    evidence: str


class _PaperText(HTMLParser):
    """Render JATS/HTML fragments without treating mathematical '<' as markup."""

    _blocks = {'abstract', 'sec', 'title', 'p', 'div', 'br', 'break', 'hr', 'li', 'tr', 'td',
               'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}
    _tag_tail = re.compile(r'\s*(/?>)|\s+[\w:.-]+\s*=')
    _scripts = {'sup': '^(', 'sub': '_('}
    _invisible = {'script', 'style', 'template', 'head', 'noscript'}
    _void = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
             'meta', 'param', 'source', 'track', 'wbr'}
    _hidden_style = re.compile(
        r'(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*(?:hidden|collapse)|'
        r'content-visibility\s*:\s*hidden)\s*(?:!\s*important\s*)?(?:;|$)', re.I)

    def handle_data(self, data):
        if self.hidden:
            return
        if self.math:
            self.math[-1].add_text(data)
        else:
            self.parts.append(data)

    def unknown_decl(self, data):
        if data.startswith('CDATA['):
            self.handle_data(data[6:])

    def handle_starttag(self, tag, attrs):
        name = tag.split(':')[-1]
        attributes = dict(attrs)
        if (self.hidden or name in self._invisible or 'hidden' in attributes
                or self._hidden_style.search(attributes.get('style') or '')):
            if self.math and not self.hidden:
                # Even an invisible child occupies its position in maction.
                self.math[-1].children.append(_Expression('hidden', '', 'hidden()', ''))
            if name not in self._void:
                self.hidden.append(tag)
            return
        if self.math or tag.startswith('mml:') or name in _MathElement.roots:
            self.math.append(_MathElement(name, attrs))
        elif name in self._blocks:
            self.parts.append(' ')
        elif name in self._scripts:
            self.parts.append(self._scripts[name])

    def handle_endtag(self, tag):
        if self.hidden:
            if tag == self.hidden[-1]:
                self.hidden.pop()
            return
        name = tag.split(':')[-1]
        if self.math and name == self.math[-1].name:
            expr = self.math.pop().finish()
            if self.math:
                self.math[-1].children.append(expr)
            else:
                if self.parts and isinstance(self.parts[-1], _Expression):
                    if 'mo' not in (self.parts[-1].kind, expr.kind):
                        self.parts.append(' ')
                self.parts.append(expr)
        elif name in self._blocks:
            self.parts.append(' ')
        elif name in self._scripts:
            self.parts.append(')')

    def render(self, value):
        # HTMLParser accepts even "x<y, z>w" as a start tag with attributes.
        # Protect unpaired variable names before parsing real tags and entities.
        closing = {tag.lower() for tag in re.findall(r'</([\w:.-]+)\s*>', value)}

        def opener(match):
            if not match[1]:  # Leave CDATA literal, including raw inequalities.
                return match[0]
            tag = match[1].lower()
            tail = self._tag_tail.match(value, match.end())
            if tag in closing and re.match(r'\s+hidden\b', value[match.end():], re.I):
                return match[0]  # Boolean HTML attribute without an equals sign.
            if tail and (tail[1] != '>' or tag in closing or
                         tag.split(':')[-1] in {'br', 'hr', 'break', 'img', 'wbr'}):
                return match[0]
            return '&lt;' + match[1]

        self.parts, self.math, self.hidden = [], [], []
        self.feed(re.sub(r'<!\[CDATA\[.*?\]\]>|<([a-zA-Z][\w:.-]*)', opener, value, flags=re.S))
        self.close()
        if self.hidden:
            raise ValueError('Unclosed hidden element in bibliographic text')
        while self.math:
            self.handle_endtag(self.math[-1].name)
        def render_parts(attribute):
            rendered = ''.join(p if isinstance(p, str) else getattr(p, attribute) for p in self.parts)
            return ' '.join(rendered.split())
        return PaperText(render_parts('visible'), render_parts('text'))


def text_views(value):
    if '<' in value or '&' in value:
        return _PaperText().render(value)
    text = ' '.join(value.split())
    return PaperText(text, text)


def paper_text(value):
    return text_views(value).display


def field_value(row, field, *, compare=False):
    # Older Crossref imports stored a DOI in title when the actual title was missing.
    if field == 'title' and row.get('incomplete_title'):
        return None
    source = row.get('crossref_raw')
    raw = source.get(field) if isinstance(source, dict) else None
    value = row.get(field, raw)
    if field in ('title', 'abstract') and isinstance(value, str):
        # Saved Crossref records have display text alongside the untouched
        # source. Recover the scientific structure from it on replay, including
        # records saved by the old adapter with the comparison string on top.
        if isinstance(raw, list):
            raw = next((s for s in raw if isinstance(s, str) and paper_text(s)), '')
        if isinstance(raw, str) and raw:
            views = text_views(raw)
            if value not in (raw, views.display, views.evidence):
                views = text_views(value)  # local correction or a merged field
        else:
            views = text_views(value)
        return views.evidence if compare else views.display
    return value


_BIBLIOGRAPHIC_FIELDS = ('title', 'authors', 'year', 'journal', 'booktitle', 'container_title',
                         'version', 'type', 'subtype',
                         'abstract', 'language', 'keywords', 'subject')


def _project_crossref(record, fields):
    """Keep the provider item intact and expose configured fields on the adapter's copy."""
    raw = record.get('crossref_raw')
    if isinstance(raw, dict):
        for key in fields:
            if key in raw:
                record.setdefault(key, raw[key])


class Publication(NamedTuple):
    bib: str
    ris: str
    container: str = ''


# The container of a chapter, a proceedings paper and a journal article can
# have the same title. Determine the reference type independently of its name.
JOURNAL = Publication('article', 'JOUR', 'journal')
CHAPTER = Publication('incollection', 'CHAP', 'booktitle')
BOOK = Publication('book', 'BOOK')
GENERIC = Publication('misc', 'GEN')
PUBLICATIONS = {
    'journal-article': JOURNAL, 'article': JOURNAL,
    'book-chapter': CHAPTER, 'book-section': CHAPTER, 'reference-entry': CHAPTER,
    'proceedings-article': Publication('inproceedings', 'CPAPER', 'booktitle'),
    'proceedings': Publication('proceedings', 'CONF'),
    'book': BOOK, 'edited-book': BOOK, 'monograph': BOOK, 'reference-book': BOOK,
    'report': Publication('techreport', 'RPRT'), 'dataset': Publication('misc', 'DATA'),
    'dissertation': Publication('misc', 'THES'),
}


def publication(row):
    kind = str(field_value(row, 'type') or '').strip().casefold()
    if not kind and row.get('journal'):
        return JOURNAL  # legacy local records with no type at all
    return PUBLICATIONS.get(kind, GENERIC)


def container_title(row):
    raw = (row.get('container_title') or row.get('booktitle') or row.get('journal')
           or field_value(row, 'container-title') or '')
    if isinstance(raw, list):
        raw = raw[0] if raw else ''
    return paper_text(str(raw))


def crossref(query, database, limit):
    """Public metadata only. Opt in explicitly to send the search string."""
    if database != 'crossref':
        raise ValueError(f'No provider for {database}')
    params = urlencode({'query.bibliographic': query, 'rows': limit})
    request = Request('https://api.crossref.org/works?' + params,
                      headers={'User-Agent': 'Geo-Academy/3.5.0 (literature search)'})
    with urlopen(request, timeout=30) as stream:
        response = read_json(stream.read())
    if response.get('status') != 'ok' or not isinstance(response.get('message'), dict):
        raise ValueError('Invalid Crossref response')
    items = response['message'].get('items')
    if not isinstance(items, list):
        raise ValueError('Missing Crossref items')
    records = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError('Invalid Crossref item')
        if item.get('abstract') is not None and not isinstance(item['abstract'], str):
            raise ValueError(f'Crossref item {i}: abstract must be text or null')
        titles = item.get('title') if item.get('title') is not None else []
        if not isinstance(titles, list) or not all(isinstance(t, str) for t in titles):
            raise ValueError(f'Invalid Crossref title list in item {i}')
        titles = (paper_text(t) for t in titles)
        title = next((t for t in titles if t), '')
        date = item.get('published') or item.get('issued') or {}
        year = (date.get('date-parts') or [[None]])[0]
        authors = [', '.join(filter(None, [author.get('family'), author.get('given')]))
                   or author.get('name', '') for author in item.get('author') or []]
        record = dict(title=title, year=year[0] if year else None, authors=authors,
                      url=item.get('URL', ''), doi=item.get('DOI', ''),
                      abstract=paper_text(item.get('abstract') or ''),
                      incomplete_title=not bool(title), crossref_raw=item)
        _project_crossref(record, _BIBLIOGRAPHIC_FIELDS)
        container = container_title(record)
        if container:
            record[publication(record).container or 'container_title'] = container
        records.append(record)
    return records_list(records)


class LiteratureSearchLoop:
    def __init__(self, provider=None, delay=5, max_results=50):
        if not isinstance(delay, (int, float)) or not 3 <= delay <= 3600:
            raise ValueError('Search delay must be 3–3600 seconds')
        if type(max_results) is not int or not 1 <= max_results <= 50:
            raise ValueError('Expected 1–50 records per search')
        self.provider, self.delay, self.limit = provider, delay, max_results
        self.log = []

    def search(self, keywords, databases=None):
        if not callable(self.provider):
            raise ValueError('Provide an authorized search provider or use local records')
        queries = terms(keywords, 'keywords')
        sources = terms(['crossref'] if databases is None else databases, 'databases')
        rows, self.log = [], []
        for query in queries:
            for source in sources:
                if self.log:
                    time.sleep(self.delay)
                started = datetime.now(timezone.utc).isoformat()
                batch = records_list(self.provider(query, source, self.limit))
                if len(batch) > self.limit or len(rows) + len(batch) > 500:
                    raise ValueError('Search budget exceeded. Split and document the batches.')
                self.log.append(dict(database=source, query=query, time=started, count=len(batch),
                                     limit=self.limit, at_limit=len(batch) == self.limit))
                rows.extend(dict(row, database=source, query=query) for row in batch)
        return rows


def normal(value):
    """Lossy word key for keywords and finding candidates. Never proves agreement."""
    return re.sub(r'[\W_]+', ' ', str(value if value is not None else '').casefold()).strip()


def doi(record):
    return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)', '',
                  str(record.get('doi') or '').strip().casefold())


def evidence_key(field, value):
    """Compare known values conservatively. Preserve scientific case, punctuation and structure."""
    if value is None:
        return ''
    if isinstance(value, (list, tuple)):
        parts = tuple(evidence_key(field, entry) for entry in value)
        return ('list', parts) if any(parts) else ''
    if isinstance(value, dict):
        parts = tuple((key, evidence_key(field, value[key])) for key in sorted(value))
        return ('object', parts) if any(v for _, v in parts) else ''

    # Compatibility normalization would turn exponents such as m² into m2.
    text = normalize('NFC', ' '.join(str(value).split()))
    if field == 'authors':
        return text.casefold() if re.search(r'[^\W_]', text) else ''
    if field in ('type', 'subtype', 'language'):
        return text.casefold()
    text = text.replace('−', '-').replace('<=', '≤').replace('>=', '≥').replace('!=', '≠')
    return re.sub(r' *([<>=≤≥≠]) *', r'\1', text)


class _RecordIdentity:
    """Look for corroborated candidates independently of agreement on the evidence."""

    def __init__(self, metadata, title):
        self.doi, self.url = metadata['doi'], metadata['url']
        self.title_words = normal(title)
        year, authors = metadata['year'], metadata['authors']
        valid_year = isinstance(year, str) and re.fullmatch(r'[1-9][0-9]{3}', year)
        self.author_year = (authors, year) if authors and valid_year else None

    def match(self, other):
        if self.doi != other.doi:
            return None
        if re.fullmatch(r'10\.\d{4,9}/\S+', self.doi):
            return 'doi'
        if not self.title_words or self.title_words != other.title_words:
            return None
        if self.url and self.url == other.url:
            return 'url'
        if self.author_year and self.author_year == other.author_year:
            return 'metadata'
        return None


class LiteratureDeduplicator:
    """Keep every representative. Flag uncertain pairs without silently merging."""

    def __init__(self, threshold=0.85, *, screening_fields=()):
        if not isinstance(threshold, (int, float)) or not 0.85 <= threshold <= 1:
            raise ValueError('Set title_threshold between 0.85 and 1')
        self.threshold = threshold
        self.fields = sorted(set(_BIBLIOGRAPHIC_FIELDS).union(screening_fields))

    def _metadata(self, row):
        values = {}
        for key in self.fields:
            value = field_value(row, key, compare=True)
            if key == 'authors' and isinstance(value, str):
                value = [value]
            values[key] = evidence_key(key, value)
        values.update(doi=doi(row), url=str(row.get('url') or '').strip())
        return values

    def _similar(self, a, b):
        if not a or not b:
            return False
        if a == b:
            return True
        # SequenceMatcher.ratio can differ when the arguments are reversed.
        matcher = SequenceMatcher(None, a, b, autojunk=False)
        return (matcher.quick_ratio() >= self.threshold and
                (matcher.ratio() >= self.threshold or
                 SequenceMatcher(None, b, a, autojunk=False).ratio() >= self.threshold))

    def deduplicate(self, papers):
        metadata = [self._metadata(row) for row in records_list(papers)]
        identities = [_RecordIdentity(meta, field_value(row, 'title')) for meta, row in zip(metadata, papers)]
        compatible = [{i} for i in range(len(papers))]
        conflicts = [set() for _ in papers]
        candidates = []
        for i, j in combinations(range(len(papers)), 2):
            left, right = identities[i], identities[j]
            match = left.match(right)
            if match or (left.url and left.url == right.url) or self._similar(left.title_words, right.title_words):
                candidates.append((i, j))
            if not match:
                continue
            a, b = metadata[i], metadata[j]
            different = {k for k in self.fields if a[k] and b[k] and a[k] != b[k]}
            # Older imports used journal for every kind of container.
            if not different.intersection(('journal', 'booktitle', 'container_title')):
                containers = [evidence_key('container_title', container_title(papers[k])) for k in (i, j)]
                if all(containers) and containers[0] != containers[1]:
                    different.add('container_title')
            if different:
                conflicts[i].update(different)
                conflicts[j].update(different)
            else:
                compatible[i].add(j)
                compatible[j].add(i)

        # Merge only records with identical sets of compatible originals (including
        # themselves). A missing field cannot tie two incompatible versions together.
        groups = {}
        for i, neighbors in enumerate(compatible):
            groups.setdefault(frozenset(neighbors), []).append(i)

        def priority(i):
            return (not metadata[i]['title'], -sum(bool(v) for v in metadata[i].values()),
                    json.dumps(papers[i], sort_keys=True, ensure_ascii=False))

        representatives, unique, merged = {}, {}, []
        for neighbors, members in groups.items():
            ranked = sorted(members, key=priority)
            rep = ranked[0]
            paper = papers[rep].copy()
            for i in members:
                representatives[i] = rep
            if len(members) > 1:
                duplicates = [i for i in members if i != rep]
                sources = {}
                for key, value in metadata[rep].items():
                    if value:
                        continue
                    for i in ranked[1:]:
                        if metadata[i][key]:
                            source = papers[i]
                            paper[key] = source[key] if key in source else field_value(source, key)
                            sources[key] = i
                            break
                merged.append(dict(representative=rep, duplicates=duplicates, field_sources=sources,
                                   matches=[identities[rep].match(identities[i]) for i in duplicates]))
            unresolved = set().union(*(conflicts[i] for i in neighbors))
            if unresolved or len(neighbors) > len(members):
                paper['deduplication_conflicts'] = sorted(unresolved) or ['identity']
            unique[rep] = paper

        kept = sorted(unique)
        review = {tuple(sorted((representatives[i], representatives[j]))) for i, j in candidates
                  if representatives[i] != representatives[j]}
        return dict(original_count=len(papers), unique_count=len(kept), duplicate_count=len(papers)-len(kept),
                    duplicate_groups=merged, review_pairs=[list(pair) for pair in sorted(review)],
                    kept_indices=kept, unique_papers=[unique[i] for i in kept])


def normalize_criteria(criteria):
    if not isinstance(criteria, dict):
        raise ValueError('Expected a screening object')
    result = {'inclusion': [], 'exclusion': []}
    seen = set()
    for key, rules in criteria.items():
        group = key.removesuffix('_criteria')
        if group not in result or group in seen or not isinstance(rules, list):
            raise ValueError(f'Invalid or duplicate criteria {key}')
        seen.add(group)
        for rule in rules:
            if not isinstance(rule, dict) or not isinstance(rule.get('name'), str) or not rule['name'].strip():
                raise ValueError('Name every screening criterion')
            kind = rule.get('type', 'keyword_required' if group == 'inclusion' else 'exclude_keywords')
            normalized = dict(rule, type=kind)
            if kind == 'range':
                if (set(rule) - {'name', 'type', 'min', 'max', 'field'}
                        or not isinstance(rule.get('field', 'year'), str)
                        or not rule.get('field', 'year').strip()
                        or any(type(rule.get(k)) is not int for k in ('min', 'max'))
                        or rule['min'] > rule['max']):
                    raise ValueError(f'Invalid range criterion {rule["name"]}')
                if 'field' in rule:
                    normalized['field'] = rule['field'].strip()
            elif kind in ('keyword_required', 'keyword_preferred', 'exclude_keywords', 'exclude_values'):
                operand = 'values' if kind == 'exclude_values' else 'keywords'
                if (set(rule) - {'name', 'type', 'fields', 'logic', operand}
                        or (group == 'exclusion' and kind == 'keyword_preferred')):
                    raise ValueError(f'Invalid fields or group for {kind}: {rule["name"]}')
                normalized[operand] = terms(rule.get(operand), rule['name'])
                normalized['fields'] = terms(rule.get('fields', ['title', 'abstract']), 'fields')
                if rule.get('logic', 'OR') not in ('OR', 'AND'):
                    raise ValueError('Invalid keyword logic')
            else:
                raise ValueError(f'Unknown criterion {kind}')
            result[group].append(normalized)
    if not any(r['type'] != 'keyword_preferred' for rules in result.values() for r in rules):
        raise ValueError('At least one screening criterion is required')
    return result


def keyword_hit(text, term):
    word = normal(term)
    if not word:
        raise ValueError('Empty keyword')
    if word.isascii():
        return f' {word} ' in f' {text} '
    return word in text


class LiteratureScreener:
    def __init__(self, criteria):
        self.criteria = normalize_criteria(criteria)

    @staticmethod
    def _check_criterion(row, rule):
        """True = matched, None = insufficient fields. Exclusions are applied by the caller."""
        if rule['type'] == 'range':
            raw = str(field_value(row, rule.get('field', 'year'))).strip()
            if not re.fullmatch(r'-?\d+', raw):
                return None
            return rule['min'] <= int(raw) <= rule['max']
        fields = rule.get('fields', ['title', 'abstract'])
        texts = [normal(field_value(row, key)) for key in fields]
        keys = rule.get('values') if rule['type'] == 'exclude_values' else rule['keywords']
        checks = [any(keyword_hit(text, term) for text in texts) for term in keys]
        matched = all(checks) if rule.get('logic') == 'AND' else any(checks)
        if not matched and not all(texts):
            return None
        return matched

    def screen(self, papers):
        buckets = {key: [] for key in ('included', 'excluded', 'pending')}
        for i, paper in enumerate(records_list(papers)):
            failures, missing, preferred, matched = [], [], [], []
            if not field_value(paper, 'title'):
                missing.append('title')
            for group, rules in self.criteria.items():
                for rule in rules:
                    hit = self._check_criterion(paper, rule)
                    if rule['type'] == 'keyword_preferred':
                        if hit:
                            preferred.append(rule['name'])
                        continue
                    if hit is None:
                        missing.append(rule['name'])
                        continue
                    reject_on_match = group == 'exclusion' or rule['type'].startswith('exclude_')
                    if hit == reject_on_match:
                        failures.append(rule['name'])
                    else:
                        matched.append(rule['name'])
            conflicts = paper.get('deduplication_conflicts')
            if conflicts or (missing and not failures):
                key = 'pending'
            else:
                key = 'excluded' if failures else 'included'
            decision = dict(index=i, status=key, reasons=failures, missing=missing, preferred=preferred, passed=matched)
            if conflicts:
                decision['conflicts'] = conflicts
            buckets[key].append(dict(paper, screening_decision=decision))
        return dict(total=len(papers), **{k: len(v) for k, v in buckets.items()},
                    **{k + '_papers': v for k, v in buckets.items()})


def configure_workflow(topic, primary_keywords, *, inclusion, exclusion, export_formats=None):
    return dict(research_topic=topic, keywords={'primary': primary_keywords},
                search={'databases': ['crossref'], 'delay': 5, 'max_results': 50},
                screening=dict(inclusion=inclusion, exclusion=exclusion),
                export={'formats': ['json'] if export_formats is None else export_formats})


def citation_record(row):
    """Return the display projection. Keep original metadata in the audit record."""
    entry = row.copy()
    for field in ('title', 'abstract'):
        if field in row:
            entry[field] = field_value(row, field)
    kind = publication(row)
    container = container_title(row)
    if container:
        entry['container_title'] = container
        for key in ('journal', 'booktitle'):
            if key == kind.container:
                entry[key] = container
            else:
                entry.pop(key, None)
    return entry


def bibliography(papers):
    bib, ris = [], []

    def clean(value):
        return ' '.join(str(value or '').split())

    for index, row in enumerate(papers, 1):
        kind = publication(row)
        authors = row.get('authors') or []
        if isinstance(authors, str):
            authors = [authors]
        fields = dict(title=clean(row['title']), author=' and '.join(map(clean, authors)),
                      year=clean(row.get('year')), doi=doi(row), url=clean(row.get('url')))
        source_type = clean(row.get('type'))
        container = clean(row.get('container_title'))
        if kind.container:
            fields[kind.container] = container
        elif container and kind.bib == 'misc':
            fields['howpublished'] = container
        if kind.bib == 'misc' and source_type:
            fields['note'] = source_type
        bib.append(f'@{kind.bib}{{record{index},')
        for key, value in fields.items():
            if value:
                value = re.sub(r'([{}%&#_$])', r'\\\1', value.replace('\\', ' '))
                bib.append('  ' + key + ' = {' + value + '},')
        bib.append('}\n')
        ris.extend(['TY  - ' + kind.ris, 'TI  - ' + fields['title']])
        ris.extend('AU  - ' + clean(author) for author in authors)
        for tag, value in [('PY', fields['year']), ('JO' if kind == JOURNAL else 'T2', container),
                           ('M3', source_type), ('DO', fields['doi']), ('UR', fields['url'])]:
            if value:
                ris.append(tag + '  - ' + value)
        ris.append('ER  - \n')
    return '\n'.join(bib), '\n'.join(ris)


def export(result, dest, formats):
    """Build a new output directory. The full audit trail is always written."""
    dest = Path(dest)
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        out = Path(temp) / 'results'
        out.mkdir()
        papers = [citation_record(row) for row in result['screening']['included_papers']]
        for filename, data in [('report.json', result), ('included.json', papers)]:
            if filename == 'report.json' or 'json' in formats:
                (out / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2,
                                                      allow_nan=False), encoding='utf8')
        if 'csv' in formats:
            with (out / 'included.csv').open('w', newline='', encoding='utf8') as stream:
                writer = csv.writer(stream)
                keys = ['title', 'authors', 'year', 'journal', 'doi', 'url', 'type', 'container_title']
                writer.writerow(keys)
                for row in papers:
                    data = [row.get(k) for k in keys]
                    data[1] = '; '.join(data[1]) if isinstance(data[1], list) else data[1]
                    writer.writerow(["'" + x if isinstance(x, str) and x.lstrip().startswith(
                        ('=', '+', '-', '@')) else x for x in data])
        if 'bibtex' in formats or 'ris' in formats:
            bib, ris = bibliography(papers)
            if 'bibtex' in formats:
                (out / 'included.bib').write_text(bib, encoding='utf8')
            if 'ris' in formats:
                (out / 'included.ris').write_text(ris, encoding='utf8')
        out.rename(dest)


class LiteratureWorkflow:
    def __init__(self, config, provider=None):
        if not isinstance(config, dict) or not isinstance(config.get('screening'), dict):
            raise ValueError('Expected a workflow with screening criteria')
        for name, keys in [('search', {'databases', 'delay', 'max_results'}),
                           ('keywords', {'primary', 'secondary'}),
                           ('deduplication', {'title_threshold'}), ('export', {'formats'})]:
            block = config.get(name, {})
            if not isinstance(block, dict) or set(block) - keys:
                raise ValueError(f'Unsupported options in {name}. See example.json')
        self.config = config
        self.screener = LiteratureScreener(config['screening'])
        fields = {field for rules in self.screener.criteria.values() for rule in rules
                  for field in ([rule.get('field', 'year')] if rule['type'] == 'range' else rule.get('fields', []))}
        self.deduper = LiteratureDeduplicator(config.get('deduplication', {}).get('title_threshold', .85),
                                             screening_fields=fields)
        self.formats = terms(config['export']['formats'], 'formats')
        if not set(self.formats) <= {'json', 'csv', 'bibtex', 'ris'}:
            raise ValueError('Unsupported export format')
        self.searcher = LiteratureSearchLoop(provider, **{key: config['search'][key]
                                             for key in ['delay', 'max_results'] if key in config.get('search', {})})

    def run(self, *, records=None, output=None):
        if output is not None and (Path(output).exists() or Path(output).is_symlink()):
            raise FileExistsError(output)
        if records is None:
            if self.searcher.delay < 5:
                raise ValueError('Allow at least five seconds between workflow searches')
            keys = self.config['keywords']
            primary = terms(keys['primary'], 'keywords')
            secondary = terms(keys['secondary'], 'secondary') if keys.get('secondary') else []
            queries = primary + [f'{a} {b}' for a in primary for b in secondary]
            records = self.searcher.search(queries, self.config['search']['databases'])
            for row in records:
                _project_crossref(row, self.deduper.fields)
            source, log = 'provider', self.searcher.log
        else:
            records = records_list(records)
            source, log = 'local', []
        dedup = self.deduper.deduplicate(records)
        screened = self.screener.screen(dedup['unique_papers'])
        result = dict(config=self.config, search=dict(source=source, queries=log, records=records),
                      deduplication=dedup, screening=screened)
        if output is not None:
            export(result, output, self.formats)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=Path)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--records', type=Path, help='Local JSON list of records')
    source.add_argument('--crossref', action='store_true', help='Send query strings to public Crossref')
    parser.add_argument('--output', type=Path, required=True, help='New directory for this run')
    args = parser.parse_args()
    try:
        cfg = read_json(args.config.read_text(encoding='utf8'))
        workflow = LiteratureWorkflow(cfg, crossref if args.crossref else None)
        rows = records_list(read_json(args.records.read_text(encoding='utf8'))) if args.records else None
        result = workflow.run(records=rows, output=args.output)
        print(json.dumps({key: result['screening'][key] for key in ('total', 'included', 'excluded', 'pending')}))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
