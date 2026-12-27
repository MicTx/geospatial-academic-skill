"""Install only inventoried files. Never replace a directory or follow a managed link."""
import argparse
import ast
import builtins
from contextlib import ExitStack
from functools import lru_cache
import hashlib
from importlib.machinery import BYTECODE_SUFFIXES, EXTENSION_SUFFIXES, SOURCE_SUFFIXES, PathFinder
from inspect import Parameter, Signature
import json
import os
from pathlib import Path
import re
import stat
import symtable
import sys
import tempfile
import zipfile
from typing import NamedTuple, Optional

ROOT = Path(__file__).resolve().parents[1]
NAME = 'geo-academy'
RECEIPT = '.geo-academy.json'
PENDING = '.geo-academy.pending'
INVENTORY = 'scripts/runtime.json'
IDENTITY = '@installation'
PARSER_FILES = {'scripts/_commonmark/' + name for name in (
    '__init__.py', 'common.py', 'node.py', 'blocks.py', 'inlines.py', 'normalize_reference.py', 'LICENSE')}
# Fingerprint of the offline source distribution, including the upstream license.
# Recompute only when updating or patching the vendored parser.
PARSER_SHA256 = '228ebf2457159c24699ba13df17364a53fbe4f5b4f68d8ce5b0f1ce8110fe63f'
# User and project roots relative to HOME and cwd respectively.
PLATFORMS = {
    'claude-code': ('.claude/skills', '.claude/skills'),
    'copilot': ('.copilot/skills', '.github/skills'),
    'cursor': ('.cursor/rules', '.cursor/rules'),
    'windsurf': ('.codeium/windsurf/skills', '.windsurf/rules'),
    'cline': ('.cline/skills', '.clinerules/skills'),
    'codex': ('.agents/skills', '.agents/skills'),
    'gemini': ('.gemini/skills', '.gemini/skills'),
    'kiro': ('.kiro/skills', '.kiro/skills'),
    'trae': ('.trae/rules', '.trae/rules'),
    'goose': ('.config/goose/skills', '.goose/skills'),
    'opencode': ('.config/opencode/skills', '.opencode/skills'),
    'roo-code': ('.roo/skills', '.roo/skills'),
    'kilo-code': ('.kilocode/skills', '.kilocode/skills'),
    'factory': ('.factory/skills', '.factory/skills'),
    'junie': ('.junie/skills', '.junie/skills'),
    'antigravity': ('.gemini/antigravity/skills', '.agent/skills'),
    'universal': ('.agents/skills', '.agents/skills'),
}

# v3.4.0 (ce10dc2) generated these files inside the installation. The old
# shell formatter also stripped horizontal rules, so today's adapter differs.
# Windsurf wrote outside the installation and is deliberately not included.
LEGACY_PLAIN = [6917, '971742f8ba50a8d7d8d9b7632da58d71a17d5b806f1d311b48afa6b150ed2f54']
LEGACY_ADAPTERS = {
    'cursor': ('geo-academy.mdc', [7487, 'b8ee95ba9b1ff63527205ff470b5a6db740331bcae640dbfed8f8a438f242478']),
    'junie': ('guidelines.md', LEGACY_PLAIN),
    **{platform: ('geo-academy.md', LEGACY_PLAIN)
       for platform in ('cline', 'roo-code', 'kilo-code', 'trae')},
}
ADAPTER_FILES = {'cursor': 'geo-academy.mdc', 'junie': 'guidelines.md',
                 **{k: 'geo-academy.md' for k in ('cline', 'roo-code', 'kilo-code', 'trae', 'windsurf')}}


def inventory():
    """Keys allowlist package members. Values identify the untracked 3.4.0 release."""
    check_parents(ROOT, ROOT / INVENTORY)
    files = json.loads(read_regular(ROOT / INVENTORY) or b'{}')
    required = {INVENTORY, 'SKILL.md', 'AGENT.md', 'install.sh', *REQUIRED_API, *PARSER_FILES}
    if not isinstance(files, dict) or not required <= files.keys():
        raise ValueError('Incomplete runtime inventory')
    for rel in files:
        p = Path(rel)
        if (not p.parts or p.is_absolute() or any(x.startswith('.') for x in p.parts)
                or str(p) != rel or '\\' in rel):
            raise ValueError(f'Invalid package path {rel}')
    return files


def signature(data):
    return [len(data), hashlib.sha256(data).hexdigest()]


def read_regular(path):
    if path.is_symlink():
        raise ValueError(f'Refusing symlink {path}')
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError(f'Expected regular file {path}')
    return path.read_bytes()


def check_parents(root, path):
    for part in path.relative_to(root).parts[:-1]:
        root = root / part
        if root.is_symlink() or (root.exists() and not root.is_dir()):
            raise ValueError(f'Unsafe parent {root}')


# Public symbols used across the bundled entry points. Never import code from an
# installation being checked: it may be customized or broken.
REQUIRED_API = {
    'scripts/paper_loop.py': {'main', 'plan', 'record', 'advance', 'rule_files', 'display'},
    'scripts/routes.py': {'ROOT', 'TRIGGERS', 'DOMAINS', 'directory', 'ALIASES', 'table'},
    'scripts/evidence.py': {'review_form', 'checklist', 'changed_files', 'prepare', 'snapshot'},
    'scripts/intent.py': {'parse_request', 'stored_policy', 'repair_allowed', 'writing_scope',
                          'AUDIT', 'LITERATURE', 'NO_PROSE', 'WHOLE_PAPER', 'WRITERS'},
    'scripts/install_skill.py': {'inventory', 'payload', 'plan', 'apply', 'main'},
    'scripts/check_agent_md.py': {'lint', 'main'},
    'scripts/literature.py': {'LiteratureSearchLoop', 'LiteratureDeduplicator',
                              'LiteratureScreener', 'LiteratureWorkflow', 'crossref', 'main'},
    'scripts/run_evals.py': {'read_spec', 'check_catalog', 'run', 'main'},
}

CLI_ENTRY = {
    'scripts/paper_loop.py': 'main()',
    'scripts/install_skill.py': 'main()',
    'scripts/check_agent_md.py': 'raise SystemExit(main())',
    'scripts/literature.py': 'main()',
    'scripts/run_evals.py': 'sys.exit(main())',
    'scripts/routes.py': 'print(table())',
}


def imports(nodes):
    return {(getattr(node, 'level', 0), getattr(node, 'module', None), alias.name, alias.asname)
            for node in nodes if isinstance(node, (ast.Import, ast.ImportFrom)) for alias in node.names}


def call_signature(args):
    """Reconstruct the binding rules only. Never evaluate defaults or annotations."""
    parameters = []
    required = len(args.posonlyargs) + len(args.args) - len(args.defaults)
    for i, arg in enumerate([*args.posonlyargs, *args.args]):
        kind = Parameter.POSITIONAL_ONLY if i < len(args.posonlyargs) else Parameter.POSITIONAL_OR_KEYWORD
        parameters.append(Parameter(arg.arg, kind, default=Parameter.empty if i < required else None))
    if args.vararg:
        parameters.append(Parameter(args.vararg.arg, Parameter.VAR_POSITIONAL))
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        parameters.append(Parameter(arg.arg, Parameter.KEYWORD_ONLY,
                                    default=Parameter.empty if default is None else None))
    if args.kwarg:
        parameters.append(Parameter(args.kwarg.arg, Parameter.VAR_KEYWORD))
    return Signature(parameters)


class RuntimeModule(NamedTuple):
    bindings: set
    exports: dict
    uses: tuple
    methods: dict


def bundled_uses(scope, symbols, inherited):
    """Track top-level functions and imports without leaking aliases across scopes."""
    aliases = inherited.copy()
    if not isinstance(scope, ast.Module):
        for symbol in symbols.get_symbols():
            if symbol.is_local():
                aliases.pop(symbol.get_name(), None)
    nodes, nested = list(scope.body), []
    for node in nodes:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            nested.append(node)
            # Defaults, decorators and bases belong to the enclosing scope.
            nodes.extend(c for c in ast.iter_child_nodes(node) if not isinstance(c, ast.stmt))
        else:
            nodes.extend(ast.iter_child_nodes(node))
    for _, module, name, alias in imports(nodes):
        provider = f'scripts/{module or name}.py'
        if provider in REQUIRED_API:
            aliases[alias or name] = provider, name if module else None
            if module:
                yield provider, name, None
    for node in nodes:
        call = node if isinstance(node, ast.Call) else None
        expr = call.func if call else node
        if call and isinstance(expr, ast.Name) and expr.id in aliases:
            provider, name = aliases[expr.id]
            if name is not None:
                yield provider, name, call
        elif (isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name)
              and expr.value.id in aliases):
            provider, name = aliases[expr.value.id]
            if name is None:
                yield provider, expr.attr, call
    children = {(c.get_name(), c.get_lineno()): c for c in symbols.get_children()}
    for node in nested:
        child = children.get((node.name, node.lineno))
        if child is None:
            raise ValueError(f'Cannot resolve scope of {node.name} on line {node.lineno}')
        yield from bundled_uses(node, child, aliases)


def positional_names(signature):
    return [p.name for p in signature.parameters.values()
            if p.kind in (Parameter.POSITIONAL_ONLY, Parameter.POSITIONAL_OR_KEYWORD)]


def check_call(call, target, expected, local):
    """Check both arity and the roles of positional arguments actually supplied."""
    positional = sum(not isinstance(a, ast.Starred) for a in call.args)
    keywords = {k.arg: None for k in call.keywords if k.arg is not None}
    unpacked = positional != len(call.args) or len(keywords) != len(call.keywords)
    if unpacked and not local:
        raise TypeError('cannot verify unpacked arguments across modules')
    # Local forwarding functions may supply additional arguments dynamically.
    # Still check every parameter known to be supplied at the call site.
    bind = target.bind_partial if unpacked else target.bind
    bind(*([None] * positional), **keywords)
    if expected is None or expected is target:
        return
    # A legal bind can silently send "only" to an inserted "debug" option.
    # An extra trailing option or a parameter passed by name does not shift slots.
    actual = positional_names(target)
    for i, wanted in enumerate(positional_names(expected)[:positional]):
        if i >= len(actual) and wanted not in target.parameters:
            continue  # A generic *args wrapper has no named slot to compare.
        received = actual[i] if i < len(actual) else '*args'
        if received != wanted:
            raise TypeError(f'argument {i + 1} expected {wanted}, now binds to {received}')


def method_contracts(tree):
    """Extract class interfaces including receiver binding, without creating instances."""
    result = {}
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef):
            continue
        for method in cls.body:
            if not isinstance(method, ast.FunctionDef):
                continue
            kind = next((dec.id for dec in method.decorator_list if isinstance(dec, ast.Name)
                         and dec.id in ('staticmethod', 'classmethod', 'property')), 'instance')
            signature = call_signature(method.args)
            if kind != 'staticmethod':
                params = list(signature.parameters.values())
                if not params or params[0].kind in (Parameter.KEYWORD_ONLY, Parameter.VAR_KEYWORD):
                    raise ValueError(f'Missing method receiver {cls.name}.{method.name}')
                if params[0].kind != Parameter.VAR_POSITIONAL:
                    signature = signature.replace(parameters=params[1:])
            result[cls.name + '.' + method.name] = kind, signature
    return result


def check_methods(rel, source, actual):
    """Preserved classes must support calls allowed by the shipping interface."""
    for name, (kind, expected) in source.methods.items():
        current = actual.methods.get(name)
        if not current or current[0] != kind:
            raise ValueError(f'Missing or changed method {rel}: {name}')
        target = current[1]
        if target == expected:
            continue
        positions = positional_names(target)
        try:
            # Check mandatory and optional calls, both positional and named.
            for full in (False, True):
                args, kwargs, named = [], {}, {}
                for p in expected.parameters.values():
                    if p.kind in (Parameter.VAR_POSITIONAL, Parameter.VAR_KEYWORD):
                        if not any(q.kind == p.kind for q in target.parameters.values()):
                            raise TypeError('missing variadic parameter')
                        continue
                    if not full and p.default != Parameter.empty:
                        continue
                    if p.kind == Parameter.KEYWORD_ONLY:
                        kwargs[p.name] = None
                    else:
                        if len(args) < len(positions) and positions[len(args)] != p.name:
                            raise TypeError(f'positional parameter {p.name} shifted')
                        args.append(None)
                    if p.kind != Parameter.POSITIONAL_ONLY:
                        named[p.name] = None
                target.bind(*args, **kwargs)
                positional_only = sum(p.kind == Parameter.POSITIONAL_ONLY and
                                      (full or p.default == Parameter.empty) for p in expected.parameters.values())
                target.bind(*args[:positional_only], **named)
        except TypeError as error:
            raise ValueError(f'Incompatible method in {rel}: {name}: {error}') from error


def check_import_paths(dest, modules):
    """Inspect import precedence without importing any part of the target."""
    scripts = dest / 'scripts'
    if not scripts.is_dir():
        return
    managed = {Path(rel).stem for rel in modules}
    imports_used = {(module or name).split('.')[0] for mod in modules.values()
                    for _, module, name, _ in mod.bindings}
    suffixes = EXTENSION_SUFFIXES + SOURCE_SUFFIXES + BYTECODE_SUFFIXES
    # A package is searched before a same-named module. Native extensions
    # precede .py, and a local file can mask an imported standard library.
    parser_modules = {Path(f).stem for f in PARSER_FILES if f.endswith('.py')}
    external = imports_used - set(sys.builtin_module_names) - {'_commonmark'}
    for folder, bundled, names in ((scripts, managed, managed | external),
                                   (scripts / '_commonmark', parser_modules, parser_modules)):
        if not folder.is_dir():
            continue
        for name in names:
            package = folder / name
            if package.is_dir() and any(os.path.lexists(package / ('__init__' + ext)) for ext in suffixes):
                raise ValueError(f'Package would shadow runtime import {name}: {package}')
            for ext in EXTENSION_SUFFIXES if name in bundled else suffixes:
                candidate = folder / (name + ext)
                if os.path.lexists(candidate):
                    raise ValueError(f'File would shadow runtime import {name}: {candidate}')


def validate_interfaces(package, preserved=None, *, dest=None):
    """Compare calls in the final composition against the supplied source contract."""
    source = {rel: analyze_python(rel, package[rel]) for rel in REQUIRED_API}
    modules = source.copy()
    for rel, data in (preserved or {}).items():
        if rel in modules:
            modules[rel] = analyze_python(rel, data)
            check_methods(rel, source[rel], modules[rel])
    if dest is not None:
        check_import_paths(dest, modules)
    for caller, module in modules.items():
        for provider, name, call in module.uses:
            exports = modules[provider].exports
            if name not in exports:
                raise ValueError(f'{caller} requires missing {name} in {provider}')
            if call is None:
                continue
            location = f'{caller}:{call.lineno} calling {name} in {provider}'
            target = exports[name]
            if target is None:
                raise ValueError(f'Expected a function: {location}')
            try:
                check_call(call, target, source[provider].exports.get(name), caller == provider)
            except TypeError as error:
                raise ValueError(f'Incompatible call: {location}: {error}') from error


def validate_runtime(rel, data, tree):
    """Check the executable path and its dependencies without loading target code."""
    entry = CLI_ENTRY.get(rel)
    if entry:
        guard = ast.parse(f"if __name__ == '__main__':\n    {entry}").body[0]
        if not any(isinstance(node, ast.If) and ast.dump(node.test) == ast.dump(guard.test)
                   and ast.dump(node.body[0]) == ast.dump(guard.body[0]) for node in tree.body):
            raise ValueError(f'Missing CLI entry in {rel}: {entry}')
        name = 'table' if entry == 'print(table())' else 'main'
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        if len(functions) != 1:
            raise ValueError(f'Expected one {name} function in {rel}')
        function = functions[0]
        args = function.args
        if (len(args.posonlyargs) + len(args.args) > len(args.defaults) or None in args.kw_defaults
                or not any(isinstance(node, ast.Call) for node in ast.walk(function))):
            raise ValueError(f'Invalid CLI function {name} in {rel}')

    # A missing global may be used only inside a function, comprehension or class.
    symbols = symtable.symtable(data, rel, 'exec')
    defined = {s.get_name() for s in symbols.get_symbols() if s.is_assigned() or s.is_imported()}
    known = set(vars(builtins)) | {'__file__', '__cached__'} | defined
    scopes = [symbols]
    missing = set()
    while scopes:
        scope = scopes.pop()
        missing.update(s.get_name() for s in scope.get_symbols()
                       if s.is_referenced() and s.is_global() and s.get_name() not in known)
        scopes.extend(scope.get_children())
    if missing:
        raise ValueError(f'Unresolved names in {rel}: {sorted(missing)}')
    # A name bound in only one of the package/standalone branches looks defined
    # to symtable. Check both branches, including aliases and relative imports.
    for node in tree.body:
        if (isinstance(node, ast.If) and isinstance(node.test, ast.Name)
                and node.test.id == '__package__'):
            relative, direct = (imports(child for stmt in branch for child in ast.walk(stmt))
                                for branch in (node.body, node.orelse))
            if not relative or any(level != 1 for level, *_ in relative) or {
                    (0, *binding) for _, *binding in relative} != direct:
                raise ValueError(f'Inconsistent package and standalone imports in {rel}')
    bindings = imports(ast.walk(tree))
    # find_spec on a dotted name can import its parent. Only probe top-level
    # names and check bundled modules against the inventory instead of sys.path.
    for level, module, name, _ in bindings:
        top = (module or name).partition('.')[0]
        if module == '_commonmark' and level <= 1 and name in ('Parser', 'InlineParser'):
            continue
        provider = f'scripts/{top}.py'
        if provider in REQUIRED_API:
            if level > 1 or (module or name) != top:
                raise ValueError(f'Unknown bundled import {module or name} in {rel}')
            continue
        if (top == 'fcntl' and os.name != 'posix') or (top == 'msvcrt' and os.name != 'nt'):
            continue
        if level or (top not in sys.builtin_module_names and PathFinder.find_spec(top) is None):
            raise ValueError(f'Unknown import {top} in {rel}')
    exports = dict.fromkeys(defined)
    functions = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            exports[node.name] = call_signature(node.args)
            functions[node.name] = rel, node.name
    uses = tuple(bundled_uses(tree, symbols, functions))
    return RuntimeModule(bindings, exports, uses, method_contracts(tree))


@lru_cache(maxsize=32)
def analyze_python(rel, data):
    # Reuse the static analysis across targets and readback only for identical
    # bytes. A local edit always gets a separate analysis, even on a no-op run.
    try:
        if rel not in REQUIRED_API:
            compile(data, rel, 'exec')
            return None
        tree = ast.parse(data, filename=rel)
        compile(tree, rel, 'exec')
    except (ValueError, SyntaxError) as error:
        raise ValueError(f'Invalid Python in {rel}: {error}') from error
    names = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))
             and any(not isinstance(line, (ast.Pass, ast.Expr)) for line in node.body)}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    if target.id.isupper():
                        names.add(target.id)
                    else:
                        names.discard(target.id)
    missing = REQUIRED_API[rel] - names
    if missing:
        raise ValueError(f'Incomplete module {rel}, missing {sorted(missing)}')
    return validate_runtime(rel, data, tree)


def validate_file(rel, data, reference=None):
    """Validate the on-disk runtime without executing local customizations."""
    if not data or not data.strip():
        raise ValueError(f'Missing or empty file {rel}')
    if rel in PARSER_FILES and reference is not None and data != reference:
        raise ValueError(f'Customized bundled Markdown parser: {rel}')
    if rel.endswith('.py'):
        module = analyze_python(rel, data)
        if module and reference is not None and analyze_python(rel, reference).bindings - module.bindings:
            raise ValueError(f'Missing or changed runtime imports in {rel}')
    elif rel.endswith('.json'):
        try:
            json.loads(data)
        except ValueError as error:
            raise ValueError(f'Invalid JSON in {rel}') from error
    elif rel.endswith('/rules.md') and b'- [ ]' not in data:
        raise ValueError(f'No checklist in {rel}')
    elif rel == 'SKILL.md' or rel.endswith('/SKILL.md'):
        name = NAME if rel == 'SKILL.md' else Path(rel).parent.name
        header = data.decode().split('---', 2)
        if (len(header) != 3 or header[0] or f'\nname: {name}\n' not in header[1]
                or '\ndescription: ' not in header[1]):
            raise ValueError(f'Invalid {rel}')


def payload(files):
    package = {}
    for rel in files:
        path = ROOT / rel
        check_parents(ROOT, path)
        data = read_regular(path)
        validate_file(rel, data)
        package[rel] = data
    parser = hashlib.sha256()
    for path in sorted(PARSER_FILES):
        parser.update(package[path].replace(b'\r\n', b'\n'))
    if parser.hexdigest() != PARSER_SHA256:
        raise ValueError('The bundled CommonMark parser or license has changed')
    components = [key for key in package if key.endswith('/SKILL.md')]
    if len(components) != 34 or any(str(Path(k).with_name('rules.md')) not in package for k in components):
        raise ValueError('Expected 34 complete components')
    validate_interfaces(package)
    return package


def adapter(platform, package):
    name = ADAPTER_FILES.get(platform)
    if not name:
        return {}
    front, body = package['SKILL.md'].decode().split('---', 2)[1:]
    if platform == 'cursor':
        desc = next(line for line in front.splitlines() if line.startswith('description: '))
        return {name: f'---\n{desc}\nglobs:\nalwaysApply: true\n---{body}'.encode()}
    return {name: body.lstrip().encode()}


def detect(home, cwd):
    result = []
    for platform, (user, project) in PLATFORMS.items():
        if platform == 'universal':
            continue
        if ((home / user).parent.is_dir() or (cwd / project).parent.is_dir()
                or (platform == 'codex' and (home / '.codex').is_dir())):
            result.append(platform)
    return result


class Installation(NamedTuple):
    platform: str
    scope: str

    def metadata(self):
        return dict(version=1, platform=self.platform, scope=self.scope)


def read_identity(metadata):
    if (not isinstance(metadata, dict) or metadata.get('version') != 1
            or not isinstance(metadata.get('platform'), str) or metadata['platform'] not in PLATFORMS
            or metadata.get('scope') not in ('user', 'project', 'custom')):
        raise ValueError('Invalid installation identity')
    return Installation(metadata['platform'], metadata['scope'])


def project_hosts(dest):
    """Match whole directory components, independent of the invoking cwd."""
    return {name for name, (_, project) in PLATFORMS.items()
            if dest.match(str(Path(project) / NAME))}


def location_key(path):
    """Use the closest existing directory entry plus the uncreated tail.

    On case-insensitive volumes resolve() may retain a different spelling of
    HOME. lstat keeps a legacy final symlink distinct from its target.
    """
    tail = []
    while True:
        try:
            info = path.lstat()
            return (info.st_dev, info.st_ino, *reversed(tail))
        except FileNotFoundError:
            if path.parent == path:
                raise
            tail.append(os.path.normcase(path.name))
            path = path.parent


def user_hosts():
    home = Path.home().resolve()
    return {name: (home / user).resolve() / NAME for name, (user, _) in PLATFORMS.items()}


def reconcile_identity(dest, previous, scope):
    """Repair scope mistakes only at an independently identified host root."""
    if scope == 'user' and previous.scope != 'user':
        user = user_hosts()[previous.platform]
        if location_key(dest) == location_key(user):
            return Installation(previous.platform, scope)
    if previous.scope != 'custom' or scope != 'project':
        return previous
    hosts = project_hosts(dest)
    if previous.platform in hosts:
        return Installation(previous.platform, scope)
    # Older path-only migrations defaulted to universal when no rule
    # identified the host. Windsurf was the one legacy adapter generated
    # outside the skill directory. A new local rule still goes through plan().
    if previous.platform == 'universal' and len(hosts) == 1:
        host = next(iter(hosts))
        if host not in ADAPTER_FILES or host == 'windsurf':
            return Installation(host, scope)
    return previous


def resolve_installation(dest, requested, scope, pending, canonical):
    """Recover the original host before deriving any platform-specific output."""
    raw = read_regular(dest / RECEIPT)
    receipt = json.loads(raw) if raw is not None else {}
    if not isinstance(receipt, dict):
        raise ValueError(f'Invalid receipt at {dest}')
    journal_data = json.loads(pending) if pending else {}
    if not isinstance(journal_data, dict):
        raise ValueError(f'Invalid installation journal at {dest}')
    # The receipt itself can be between capture and publication. The journal
    # is verified against the backup and recomputed plan before any writes.
    rules = set(receipt).intersection(ADAPTER_FILES.values())
    if 'installation' in journal_data or IDENTITY in receipt:
        previous = read_identity(journal_data.get('installation', receipt.get(IDENTITY)))
        previous = reconcile_identity(dest, previous, scope)
        if IDENTITY in receipt:
            # Check the rule inventory against the host that wrote this
            # receipt, before adopting a repaired project identity.
            recorded = read_identity(receipt[IDENTITY])
            rule = ADAPTER_FILES.get(recorded.platform)
            if (reconcile_identity(dest, recorded, scope) != previous
                    or rules != ({rule} if rule else set())):
                raise ValueError(f'Inconsistent platform receipt at {dest}')
        if (requested and requested != previous.platform and
                {requested, previous.platform} != {'codex', 'universal'}):
            raise ValueError(f'Platform conflict at {dest}: installed for {previous.platform}')
        if scope != 'custom' and scope != previous.scope:
            raise ValueError(f'Installation scope conflict at {dest}: {previous.scope}')
        return previous

    # For flat receipts, recover only what the old rule names actually prove.
    # Several hosts share the same plain rule, so do not guess between them.
    if not rules and (not receipt or requested is None):
        rules = {name for name in ADAPTER_FILES.values() if (dest / name).is_file()}
    if len(rules) > 1:
        raise ValueError(f'Ambiguous platform rules at {dest}')
    if rules:
        candidates = {host for host, filename in ADAPTER_FILES.items() if filename in rules}
        if requested is None:
            matches = candidates & canonical if canonical else candidates
            if len(matches) != 1:
                raise ValueError(f'Specify --platform to identify the existing rule at {dest}')
            requested = next(iter(matches))
        if requested not in candidates:
            raise ValueError(f'Platform conflicts with the existing rule at {dest}')
    if requested is None and canonical:
        requested = 'codex' if 'codex' in canonical else next(iter(canonical))
    return Installation(requested or 'universal', scope)


def destinations(args):
    home, cwd = Path.home().resolve(), Path.cwd().resolve()
    if args.path is not None and not args.path.strip():
        raise ValueError('Empty --path')
    if args.all and (args.path or args.platform):
        raise ValueError('--all cannot be combined with --path or --platform')
    if args.path and args.project:
        raise ValueError('Choose --project or --path')
    if args.all:
        platforms = detect(home, cwd) + ['universal']
    elif args.platform:
        platforms = [args.platform]
    elif args.path:
        platforms = ['universal']
    else:
        platforms = detect(home, cwd)
        if not platforms and (home / '.agents').is_dir():
            platforms = ['universal']
        if not platforms:
            raise ValueError('No platform detected. Specify --platform.')
        platforms = platforms[:1]
    targets, aliases, by_location = {}, set(), {}
    # Cache only within this read-only planning pass.
    key = lru_cache(maxsize=None)(location_key)
    users, user_paths = user_hosts(), {}
    for name, user in users.items():
        user_paths.setdefault(key(user), set()).add(name)
    user_ancestors = {key(parent) for user in users.values() for parent in user.parents} if args.project else set()
    for platform in platforms:
        base = PLATFORMS[platform][int(args.project)]
        path = Path(args.path).expanduser() if args.path else (cwd if args.project else home) / base / NAME
        if not args.path:
            check_parents(cwd if args.project else home, path)
        if path.is_symlink():
            if args.all and not args.project and key(path) == key(users['universal']):
                aliases.add(path)
                continue
            raise ValueError(f'Install target is a link. Choose its explicit destination: {path}')
        dest = path.resolve()
        identity = key(dest)
        if args.project and (identity in user_paths or identity in user_ancestors or
                             any(key(parent) in user_paths for parent in dest.parents)):
            raise ValueError(f'Project target overlaps a user installation: {dest}')
        if (any(identity == key(p) for base_dir in (home, cwd, ROOT)
                for p in (base_dir, *base_dir.parents)) or
                (any(key(p) == key(ROOT) for p in dest.parents)
                 and not (args.project and key(cwd) == key(ROOT) and dest == path))):
            raise ValueError(f'Unsafe installation path {dest}')
        if dest.exists() and (not dest.is_dir() or (dest / '.git').exists()):
            raise ValueError(f'Refusing non-directory or source checkout {dest}')
        if identity in by_location:
            continue  # Codex and universal share the same skill directory.
        # --path describes how we found the target. Its physical layout,
        # including an existing project's host directory, identifies scope.
        if identity in user_paths:
            scope, canonical = 'user', user_paths[identity]
        else:
            canonical = project_hosts(dest)
            scope = 'project' if canonical else 'custom'
        requested = args.platform if args.path else platform
        if canonical and requested and requested not in canonical:
            raise ValueError(f'Platform does not match {scope} target at {dest}')
        targets[dest] = resolve_installation(dest, requested, scope, read_regular(dest / PENDING), canonical)
        by_location[identity] = dest
    for alias in aliases:
        # v3.4.0 created a secondary link. Skip it only when its existing
        # primary installation will itself be validated in this batch.
        primary = by_location.get(key(alias.resolve(strict=True)))
        if primary is None or not (primary / 'SKILL.md').is_file():
            raise ValueError(f'Unrecognized installation link: {alias}')
    return targets


def merge_markdown(rel, old, new, known):
    if not isinstance(known, list) or len(known) != 2:
        return None
    size = known[0]
    if not isinstance(size, int) or size <= 0 or signature(old[:size]) != known:
        return None
    suffix = old[size:]
    if not suffix or (rel.endswith('.md') and suffix.startswith(b'\n')):
        return new + suffix
    return None


class Change(NamedTuple):
    before: Optional[bytes]
    after: bytes
    retained: Optional[Path] = None


def journal(dest, retained, changes):
    """Bind one upgrade to a directory, a backup and exact before/after bytes."""
    identity = dest.stat()
    entries = {str(path.relative_to(dest)): [
        signature(item.before) if item.before is not None else None, signature(item.after)]
        for path, item in changes.items()}
    record = {'version': 1, 'directory': [identity.st_dev, identity.st_ino],
              'backup': retained.name, 'changes': entries}
    if dest / RECEIPT in changes:
        record['installation'] = json.loads(changes[dest / RECEIPT].after)[IDENTITY]
    return json.dumps(record, sort_keys=True).encode()


def prior_versions(dest, raw, allowed):
    """Read only allowlisted backup members. The plan must reproduce the journal."""
    record = json.loads(raw)
    if not isinstance(record, dict):
        raise ValueError(f'Invalid installation journal at {dest}')
    name, entries = record.get('backup'), record.get('changes')
    if (not isinstance(name, str) or not re.fullmatch(r'\.geo-academy-backup-[a-z0-9_]+\.previous', name)
            or not isinstance(entries, dict) or not entries or not entries.keys() <= allowed):
        raise ValueError(f'Invalid installation journal at {dest}')
    retained = dest.parent / name
    marker = retained / PENDING
    check_parents(dest.parent, marker)
    if read_regular(marker) != raw or not marker.samefile(dest / PENDING):
        raise ValueError(f'Unmatched installation journal at {dest}')
    originals = {}
    for rel in entries:
        version = retained / (rel + '.previous')
        check_parents(retained, version)
        originals[rel] = read_regular(version)
    return retained, originals


def captured(path, version, data):
    """Only a matching captured inode and staged replacement explain a gap."""
    for private in path.parent.glob('.geo-update-*'):
        if private.is_symlink() or not private.is_dir():
            continue
        saved, staged = private / 'previous', private / 'new'
        if (saved.is_symlink() or not saved.is_file() or staged.is_symlink()
                or not staged.is_file()):
            continue
        if saved.samefile(version) and read_regular(staged) == data:
            return True
        # A process can also stop while rolling back a published update.
        if staged.samefile(version) and read_regular(saved) == data:
            return True
    return False


def remaining_changes(dest, raw, retained, updates, current):
    # Never replay instructions from disk. Recompute the complete original upgrade
    # from the source and retained versions before skipping any published writes.
    if journal(dest, retained, updates) != raw:
        raise ValueError(f'Interrupted upgrade differs from source or backups at {dest}')
    todo = {}
    for path, item in updates.items():
        rel = str(path.relative_to(dest))
        actual = current[rel]
        if actual == item.after:
            continue
        version = retained / (rel + '.previous') if item.before is not None else None
        if actual == item.before:
            if version and not path.samefile(version):
                raise ValueError(f'File identity changed after interruption: {path}')
        elif actual is not None or not version or not captured(path, version, item.after):
            raise ValueError(f'File changed after interruption: {path}')
        todo[path] = Change(actual, item.after, version)
    return todo


def plan(dest, platform, files, package):
    if isinstance(platform, Installation):
        target = platform
    else:
        target = resolve_installation(dest, platform, 'custom', read_regular(dest / PENDING), set())
    platform = target.platform
    # Bootstrap with the installation marker, before any other file or subfolder.
    desired = {'SKILL.md': package['SKILL.md'], **package, **adapter(platform, package)}
    raw = read_regular(dest / PENDING)
    versions = {}
    if raw is not None:
        retained, versions = prior_versions(dest, raw, {*desired, RECEIPT})
    root = read_regular(dest / 'SKILL.md')
    if dest.exists() and any(dest.iterdir()):
        header = (versions.get('SKILL.md', root) or b'').split(b'---', 2)
        if len(header) < 3 or b'\nname: geo-academy\n' not in header[1]:
            raise ValueError(f'Not an existing {NAME} installation: {dest}')
    current = {}
    for rel in [*desired, RECEIPT]:
        check_parents(dest, dest / rel)
        current[rel] = root if rel == 'SKILL.md' else read_regular(dest / rel)
    original = {**current, **versions}
    receipt = dest / RECEIPT
    before = original[RECEIPT]
    previous = json.loads(before) if before is not None else files
    if not isinstance(previous, dict):
        raise ValueError(f'Invalid receipt {receipt}')
    if IDENTITY in previous and reconcile_identity(dest, read_identity(previous[IDENTITY]), target.scope) != target:
        raise ValueError(f'Installation identity changed at {dest}')
    if before is None and platform in LEGACY_ADAPTERS:
        # Only adopt an exact generated file. A prefix match could silently
        # accept a custom rule that never belonged to an installation receipt.
        rule, known = LEGACY_ADAPTERS[platform]
        if signature(original.get(rule) or b'') == known:
            previous = {**files, rule: known}
    updates, conflicts, preserved = {}, [], {}
    for rel, data in desired.items():
        path = dest / rel
        old = original[rel]
        if old is not None and old != data:
            if signature(data) == previous.get(rel):
                validate_file(rel, old, data)
                preserved[rel] = old
                if not rel.endswith('.md'):
                    print(f'Preserving customized file {path}')
                continue
            data = merge_markdown(rel, old, data, previous.get(rel))
            if data is None:
                conflicts.append(rel)
                continue
        if old != data:
            updates[path] = Change(old, data)
    if conflicts:
        raise ValueError(f'Local edits in {dest}. No changes made. Merge manually: {", ".join(conflicts)}')
    validate_interfaces(package, preserved, dest=dest)
    fingerprints = {k: signature(v) for k, v in desired.items()}
    meta = json.dumps({IDENTITY: target.metadata(), **fingerprints}, sort_keys=True, indent=2).encode()
    if before != meta:
        updates[receipt] = Change(before, meta)
    if raw is not None:
        return remaining_changes(dest, raw, retained, updates, current)
    return updates


def unchanged(path, expected):
    if path.parent.resolve() != path.parent.absolute() or read_regular(path) != expected:
        raise OSError(f'File changed during installation: {path}')


def restore_entry(saved, path):
    """Restore with exclusive creation. Never replace a third-party save."""
    try:
        os.link(saved, path, follow_symlinks=False)
    except FileExistsError:
        raise
    except OSError:
        # Links can fail after a successful probe (ACLs or transient errors).
        data = read_regular(saved)
        with path.open('xb') as stream:
            os.fchmod(stream.fileno(), stat.S_IMODE(saved.stat().st_mode))
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    saved.unlink()


def keep_interrupted(path, retained=None, created=(), folders=None):
    """Keep the published inode alive when a rollback displaces it."""
    if retained:
        version = retained.with_suffix('.interrupted')
        if version.exists() or version.is_symlink():
            # An interrupted upgrade can have more than one failed resume.
            folder = tempfile.mkdtemp(prefix='.geo-academy-rollback-', dir=retained.parent)
            version = Path(folder) / version.name
    else:
        parent = path.parent
        while parent in created:
            parent = parent.parent
        if folders is None:
            folders = {}
        if parent not in folders:
            folders[parent] = Path(tempfile.mkdtemp(prefix='.geo-academy-rollback-', dir=parent))
        version = folders[parent] / (str(path.relative_to(parent)) + '.interrupted')
        version.parent.mkdir(parents=True, exist_ok=True)
    os.link(path, version, follow_symlinks=False)
    print(f'Interrupted version for delayed saves: {version}', file=sys.stderr)
    return version


def atomic_write(path, data, mode, expected, retained=None, restore=None):
    """Publish only if the captured version is the planned one, even on rollback.

    Moving the old entry before the last comparison and using a create-only link
    ensure that a concurrent save is never blindly replaced.
    """
    unchanged(path, expected)
    # Staging the very first SKILL.md inside the empty target would turn a
    # pre-publication interruption into an unrecognizable non-empty directory.
    # The same bootstrap requirement applies when rolling back the first entry:
    # interrupted removal must not leave a staging directory in the empty target.
    bootstrap = path.name == 'SKILL.md' and (expected is None or data is None)
    parent = path.parent.parent if bootstrap else path.parent
    private = Path(tempfile.mkdtemp(dir=parent, prefix='.geo-update-'))
    staged, saved = private / 'new', private / 'previous'
    published = False
    try:
        if data is not None:
            if restore is not None:
                # Restore the exact captured inode so a later retry can verify it.
                unchanged(restore, data)
                os.link(restore, staged, follow_symlinks=False)
                unchanged(staged, data)
            else:
                with staged.open('xb') as temp:
                    temp.write(data)
                    temp.flush()
                    os.fchmod(temp.fileno(), mode)
                    os.fsync(temp.fileno())
            if expected is not None:
                # Fail before moving an existing file on volumes without hard links.
                probe = private / 'probe'
                os.link(staged, probe)
                probe.unlink()
        unchanged(path, expected)
        if expected is not None:
            os.replace(path, saved)
            unchanged(saved, expected)
            if retained and not saved.samefile(retained):
                raise OSError(f'File identity changed after backup: {path}')
        if data is not None:
            os.link(staged, path)
            published = True
        if expected is not None:
            # An editor may still have the captured inode open for writing.
            unchanged(saved, expected)
            saved.unlink()
    except BaseException:
        if saved.exists() or saved.is_symlink():
            try:
                if published and path.exists() and path.samefile(staged):
                    version = keep_interrupted(path, retained)
                    atomic_write(path, None, mode, data, version)
                restore_entry(saved, path)
            except (OSError, ValueError) as error:
                raise OSError(f'Restore incomplete. Prior entry saved at {saved}') from error
        raise
    finally:
        staged.unlink(missing_ok=True)
        if not saved.exists() and not saved.is_symlink():
            private.rmdir()


def backup(dest, changes):
    if not any(item.before is not None for item in changes.values()):
        return
    with tempfile.NamedTemporaryFile(dir=dest.parent, prefix='.geo-academy-backup-',
                                     suffix='.zip', delete=False) as file:
        with zipfile.ZipFile(file, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for path, item in changes.items():
                unchanged(path, item.before)
                if item.before is not None:
                    info = zipfile.ZipInfo.from_file(path, path.relative_to(dest))
                    archive.writestr(info, item.before, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(file.name) as archive:
        if archive.testzip():
            raise ValueError(f'Backup verification failed {file.name}')
    # Keep an independent ZIP snapshot AND a name for every replaced inode.
    # Buffered saves to old descriptors after the install remain recoverable.
    retained = Path(file.name).with_suffix('.previous')
    retained.mkdir(mode=0o700)
    for path, item in changes.items():
        if item.before is None:
            continue
        unchanged(path, item.before)
        version = retained / (str(path.relative_to(dest)) + '.previous')
        version.parent.mkdir(parents=True, exist_ok=True)
        os.link(path, version, follow_symlinks=False)
        unchanged(version, item.before)
        changes[path] = item._replace(retained=version)
    print(f'Backup of replaced files: {file.name}')
    print(f'Prior file versions for late editor saves: {retained}')
    return retained


def begin_update(dest, changes):
    retained = backup(dest, changes)
    if retained is None:
        return None
    raw = journal(dest, retained, changes)
    marker = retained / PENDING
    with marker.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.link(marker, dest / PENDING, follow_symlinks=False)
    return raw


def finish_update(dest, raw):
    marker = dest.parent / json.loads(raw)['backup'] / PENDING
    unchanged(marker, raw)
    atomic_write(dest / PENDING, None, 0o600, raw, marker)


def verify_installations(targets, files, package):
    for dest, platform in targets.items():
        # Include unchanged files in the readback. An empty diff is not a health check.
        remaining = plan(dest, platform, files, package)
        if remaining:
            raise OSError(f'Incomplete installation at {dest}: {next(iter(remaining))}')


def ensure_directory(directory, created):
    missing = []
    for parent in (directory, *directory.parents):
        if parent.exists():
            break
        missing.append(parent)
    for parent in reversed(missing):
        parent.mkdir()
        created.append(parent)


def remove_empty(created):
    for folder in reversed(created):
        try:
            folder.rmdir()
        except OSError:
            pass  # Never remove non-empty folders.


def apply(changes, verify=None, roots=()):
    undo, created = [], []
    changes = {path: item if isinstance(item, Change) else Change(read_regular(path), item)
               for path, item in changes.items()}
    for path, item in changes.items():
        unchanged(path, item.before)
    try:
        for path, item in changes.items():
            old, data = item.before, item.after
            mode = 0o755 if path.name == 'install.sh' else 0o644
            if old is not None or item.retained:
                mode = stat.S_IMODE((item.retained or path).stat().st_mode)
            ensure_directory(path.parent, created)
            atomic_write(path, data, mode, old, item.retained)
            undo.append((path, item, mode))
            unchanged(path, data)
        if verify:
            verify()
        for path, item in changes.items():
            unchanged(path, item.after)
            if item.retained and item.before is not None:
                unchanged(item.retained, item.before)
    except BaseException:
        failures, folders = [], {}
        for path, item, mode in reversed(undo):
            try:
                # SKILL.md is the first entry published for a new installation.
                # Keep it until every newly created child directory is gone, so
                # a stopped rollback leaves either an identifiable tree or an
                # empty target. Never adopt or remove unrelated directories.
                if path.name == 'SKILL.md' and path.parent in roots and item.before is None:
                    remove_empty([folder for folder in created if path.parent in folder.parents])
                restore = item.retained
                previous = read_regular(restore) if restore else item.before
                if previous is None and item.before is not None:
                    restore = None
                    previous = item.before
                unchanged(path, item.after)
                version = keep_interrupted(path, item.retained, [*roots, *created], folders)
                atomic_write(path, previous, mode, item.after, version, restore)
            except (OSError, ValueError) as error:
                failures.append(str(error))
        remove_empty(created)
        if failures:
            raise OSError('Rollback stopped for changed files: ' + ', '.join(failures))
        raise


def install(plans, pending, verify):
    """A live writer's publication gap must not be resumed by a second writer."""
    created, fresh, started = [], [], {}
    with ExitStack() as locks:
        try:
            for dest, changes in plans.items():
                ensure_directory(dest, created)
                if os.name == 'posix':
                    import fcntl
                    fd = os.open(dest, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                    locks.callback(os.close, fd)
                    try:
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except BlockingIOError as error:
                        raise OSError(f'Installation already running at {dest}') from error
                unchanged(dest / PENDING, pending[dest])
                if pending[dest] is None:
                    root = changes.get(dest / 'SKILL.md')
                    if root and root.before is None:
                        if any(dest.iterdir()):
                            raise ValueError(f'Install target no longer empty: {dest}')
                        fresh.append(dest)
                    pending[dest] = begin_update(dest, changes)
                    if pending[dest] is not None:
                        started[dest] = pending[dest]
            apply({path: item for changes in plans.values() for path, item in changes.items()},
                  verify=verify, roots=[*fresh, *created])
        except BaseException:
            remove_empty(created)
            # A failed resume can still have writes from an earlier process.
            for dest, raw in started.items():
                if all(read_regular(path) == item.before or
                       (item.retained and path.exists() and path.samefile(item.retained))
                       for path, item in plans[dest].items()):
                    finish_update(dest, raw)
            raise
        for dest, raw in pending.items():
            if raw is not None:
                finish_update(dest, raw)


def main():
    parser = argparse.ArgumentParser(description='Incremental Geo-Academy installer. '
                                     'Only update known files, preserve appended Markdown notes.')
    parser.add_argument('--platform', choices=PLATFORMS)
    parser.add_argument('--project', action='store_true', help='Only install in the current project')
    parser.add_argument('--path', help='Exact target directory, empty or existing Geo-Academy')
    parser.add_argument('--all', action='store_true', help='All detected platforms and universal')
    parser.add_argument('--dry-run', action='store_true', help='Preview without writing')
    args = parser.parse_args()
    try:
        files = inventory()
        package = payload(files)
        plans, pending = {}, {}
        targets = destinations(args)
        for dest, target in targets.items():
            pending[dest] = read_regular(dest / PENDING)
            plans[dest] = plan(dest, target, files, package)
            unchanged(dest / PENDING, pending[dest])
            print(f'{target.platform} -> {dest} ({len(plans[dest])} changes)')
            if args.dry_run:
                for path in plans[dest]:
                    print('Update' if path.exists() else 'Create', path.relative_to(dest))
        if args.dry_run:
            return
        install(plans, pending, lambda: verify_installations(targets, files, package))
        print('Installed files checked. Start a new session to load geo-academy.')
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
