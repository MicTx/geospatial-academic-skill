"""Use a disposable HOME, working directory and source snapshot in every test."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import install_skill as installer


class Install(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.home = self.base / 'home'
        self.project = self.base / 'project'
        self.project.mkdir()
        self.dest = self.home / '.agents/skills/geo-academy'
        self.source = self.base / 'source'
        for rel in installer.inventory():
            dest = self.source / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(installer.ROOT / rel, dest)

    def cli(self, *args, fail=False):
        result = subprocess.run(['sh', str(self.source / 'install.sh'), *map(str, args)],
                                env={**os.environ, 'HOME': str(self.home)},
                                cwd=self.project, text=True, capture_output=True)
        self.assertEqual(result.returncode != 0, fail, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def interrupt(self, event, rel, failure='AGENT.md', *, options=('--platform', 'codex')):
        """Kill a real install without running finally blocks or the normal rollback."""
        inject = """
import os, sys
from pathlib import Path
source, dest, event, rel, failure, *options = sys.argv[1:]
sys.path.insert(0, str(Path(source) / 'scripts'))
import install_skill as installer
target = Path(dest) / rel
replace, link, write = os.replace, os.link, installer.atomic_write
def capture(src, dst, **kwargs):
    replace(src, dst, **kwargs)
    if event in ('captured', 'rollback') and src == target:
        os._exit(73)
def publish(src, dst, **kwargs):
    if event == 'rollback' and dst == Path(dest) / failure:
        raise OSError('simulated write failure')
    if event == 'staged' and dst == target:
        os._exit(73)
    link(src, dst, **kwargs)
    if event == 'published' and dst == target:
        os._exit(73)
def finish(path, *args, **kwargs):
    write(path, *args, **kwargs)
    if event == 'finished' and path == target:
        os._exit(73)
os.replace, os.link, installer.atomic_write = capture, publish, finish
sys.argv = ['install_skill.py', *options]
installer.main()
"""
        result = subprocess.run([sys.executable, '-I', '-B', '-c', inject,
                                 str(self.source), str(self.dest), event, rel, failure, *map(str, options)],
                                env={**os.environ, 'HOME': str(self.home)},
                                cwd=self.project, capture_output=True, text=True)
        self.assertEqual(result.returncode, 73, result.stdout + result.stderr)

    def retry(self):
        def snapshot():
            return {file: file.read_bytes() for file in self.dest.parent.rglob('*') if file.is_file()}
        before = snapshot()
        self.cli('--platform', 'codex', '--dry-run')
        self.assertEqual(before, snapshot())
        self.cli('--platform', 'codex')
        after = snapshot()
        self.assertIn('(0 changes)', self.cli('--platform', 'codex'))
        self.assertEqual(after, snapshot())

    def test_interrupted_fresh_rollback_can_retry(self):
        for failure in ('AGENT.md', 'acceptance-gate/rules.md', 'evals/golden/case-4/input.txt'):
            with self.subTest(failure=failure):
                self.home = self.base / ('home-' + Path(failure).stem)
                self.dest = self.home / '.agents/skills/geo-academy'
                self.interrupt('rollback', 'SKILL.md', failure)
                self.assertFalse((self.dest / 'SKILL.md').exists())
                self.assertFalse(any(self.dest.iterdir()))
                self.retry()
                self.assertEqual((self.dest / 'SKILL.md').read_bytes(), (self.source / 'SKILL.md').read_bytes())

    def test_first_install_interruption(self):
        for event, rel in [('staged', 'SKILL.md'), ('published', 'AGENT.md'),
                           ('finished', 'SKILL.md')]:
            with self.subTest(event=event):
                self.home = self.base / event
                self.dest = self.home / '.agents/skills/geo-academy'
                self.interrupt(event, rel)
                self.assertFalse((self.dest / installer.RECEIPT).exists())
                self.retry()
                for name in installer.inventory():
                    self.assertEqual((self.source / name).read_bytes(), (self.dest / name).read_bytes())

    def prepare_upgrade(self, name):
        self.cli('--platform', 'codex')
        path = self.dest / name
        original = path.read_bytes()
        notes = b'\n## Personal notes\n'
        path.write_bytes(original + notes)
        new = original + b'\n## New upstream section\n'
        (self.source / name).write_bytes(new)
        return path, new + notes

    def test_retry_after_capture_of_installation_marker(self):
        root, expected = self.prepare_upgrade('SKILL.md')
        old = root.read_bytes()
        other = self.dest / 'mine.txt'
        other.write_bytes(b'private')
        self.interrupt('captured', 'SKILL.md')
        self.assertFalse(root.exists())
        self.retry()
        self.assertEqual(root.read_bytes(), expected)
        self.assertEqual(other.read_bytes(), b'private')
        self.assertTrue(any(p.read_bytes() == old for p in self.dest.parent.rglob('SKILL.md.previous')))
        archive = next(self.dest.parent.glob('*.zip'))
        with zipfile.ZipFile(archive) as z:
            self.assertEqual(z.read('SKILL.md'), old)

    def test_partial_upgrade_does_not_lose_or_duplicate_notes(self):
        for event in ('captured', 'published', 'finished'):
            with self.subTest(event=event):
                self.home = self.base / event
                self.dest = self.home / '.agents/skills/geo-academy'
                doc, expected = self.prepare_upgrade('AGENT.md')
                (self.source / 'README.md').write_text('next update ' + event)
                self.interrupt(event, 'AGENT.md')
                self.retry()
                self.assertEqual(doc.read_bytes(), expected)
                self.assertEqual((self.dest / 'README.md').read_text(), 'next update ' + event)

    def test_retry_after_receipt_capture_preserves_customizations(self):
        doc, expected = self.prepare_upgrade('AGENT.md')
        custom = self.dest / 'scripts/literature.py'
        data = custom.read_bytes() + b'\n# custom\n'
        custom.write_bytes(data)
        self.interrupt('captured', installer.RECEIPT)
        self.retry()
        self.assertEqual(doc.read_bytes(), expected)
        self.assertEqual(custom.read_bytes(), data)

    def test_repeated_interruptions_through_receipt_publication(self):
        doc, expected = self.prepare_upgrade('SKILL.md')
        doc.chmod(0o600)
        (self.source / 'README.md').write_text('next version')
        self.interrupt('captured', 'SKILL.md')
        self.interrupt('published', 'SKILL.md')
        self.interrupt('captured', 'README.md')
        self.interrupt('published', installer.RECEIPT)
        self.retry()
        self.assertEqual(doc.read_bytes(), expected)
        self.assertEqual(doc.stat().st_mode & 0o777, 0o600)
        self.assertEqual((self.dest / 'README.md').read_text(), 'next version')
        self.assertEqual(len(list(self.dest.parent.glob('*.zip'))), 1)
        self.assertFalse((self.dest / installer.PENDING).exists())

    def test_legacy_installation_retries_without_an_initial_receipt(self):
        self.dest.mkdir(parents=True)
        original = (self.source / 'SKILL.md').read_bytes()
        (self.dest / 'SKILL.md').write_bytes(original + b'\nlegacy notes')
        inventory = self.source / installer.INVENTORY
        files = json.loads(inventory.read_bytes())
        files['SKILL.md'] = installer.signature(original)
        inventory.write_text(json.dumps(files))
        new = original + b'\nupstream'
        (self.source / 'SKILL.md').write_bytes(new)
        self.interrupt('captured', 'SKILL.md')
        self.retry()
        self.assertEqual((self.dest / 'SKILL.md').read_bytes(), new + b'\nlegacy notes')

    def test_legacy_generated_rules(self):
        # Use the v3.4.0 SKILL.md blob when local history is available. The
        # standalone runtime ships without Git or historical source files.
        if not (installer.ROOT / '.git').exists() or not shutil.which('git'):
            self.skipTest('Requires local v3.4.0 source')
        result = subprocess.run(['git', 'cat-file', 'blob', 'e96d732d409f7a1c50a1a14441e2f643d858b1ea'],
                                cwd=installer.ROOT, capture_output=True,
                                env={**os.environ, 'GIT_NO_LAZY_FETCH': '1', 'GIT_ALLOW_PROTOCOL': ''})
        if result.returncode:
            self.skipTest('No local v3.4.0 blob')
        legacy = result.stdout
        self.assertEqual(installer.signature(legacy), installer.inventory()['SKILL.md'])
        # The old awk generator dropped every standalone --- line, even in the body.
        front, body = legacy.split(b'---\n', 2)[1:]
        plain = b''.join(line for line in body.splitlines(True) if line != b'---\n')
        desc = next(line for line in front.splitlines() if line.startswith(b'description: '))
        cursor = b'---\n' + desc + b'\nglobs:\nalwaysApply: true\n---\n' + plain
        rules = {}
        for platform in ('cursor', 'cline', 'roo-code', 'kilo-code', 'trae', 'junie'):
            root = self.project / installer.PLATFORMS[platform][1] / installer.NAME
            shutil.copytree(self.source, root)
            (root / 'SKILL.md').write_bytes(legacy)
            name = {'cursor': 'geo-academy.mdc', 'junie': 'guidelines.md'}.get(platform, 'geo-academy.md')
            rule = root / name
            rule.write_bytes(cursor if platform == 'cursor' else plain)
            rules[platform] = rule
        args = ('--all', '--project')
        # A valid prefix is insufficient for adopting an unreceipted rule.
        rules['cline'].write_bytes(plain + b'\npersonal configuration')
        self.assertIn('geo-academy.md', self.cli(*args, fail=True))
        self.assertEqual(rules['cursor'].read_bytes(), cursor)
        self.assertEqual(rules['cline'].read_bytes(), plain + b'\npersonal configuration')
        rules['cline'].write_bytes(plain)
        self.cli(*args)
        for platform, rule in rules.items():
            with self.subTest(platform=platform):
                root, name = rule.parent, rule.name
                original = cursor if platform == 'cursor' else plain
                expected = installer.adapter(platform, {'SKILL.md': (self.source / 'SKILL.md').read_bytes()})
                self.assertEqual(rule.read_bytes(), expected[name])
                receipt = json.loads((root / installer.RECEIPT).read_bytes())
                self.assertEqual(receipt[name], installer.signature(expected[name]))
                with zipfile.ZipFile(next(root.parent.glob('*.zip'))) as archive:
                    self.assertEqual(archive.read(name), original)
        self.assertEqual(self.cli(*args).count('(0 changes)'), len(rules) + 1)

    def test_legacy_rule_customizations_block_writes(self):
        for platform, name in [('cursor', 'geo-academy.mdc'), ('cline', 'geo-academy.md'),
                               ('junie', 'guidelines.md')]:
            with self.subTest(platform=platform):
                root = self.project / installer.PLATFORMS[platform][1] / installer.NAME
                root.mkdir(parents=True)
                shutil.copyfile(self.source / 'SKILL.md', root / 'SKILL.md')
                rule = root / name
                rule.write_bytes(b'personal configuration')
                self.assertIn(name, self.cli('--platform', platform, '--project', fail=True))
                self.assertEqual(rule.read_bytes(), b'personal configuration')
                self.assertEqual(set(root.iterdir()), {root / 'SKILL.md', rule})
                self.assertFalse(list(root.parent.glob('*.zip')))

    def test_rollback_during_resume_can_be_retried(self):
        root, expected = self.prepare_upgrade('SKILL.md')
        before = root.read_bytes()
        self.interrupt('captured', 'SKILL.md')
        with patch.object(installer, 'ROOT', self.source):
            files = installer.inventory()
            package = installer.payload(files)
            for _ in range(2):
                changes = installer.plan(self.dest, 'codex', files, package)
                pending = {self.dest: (self.dest / installer.PENDING).read_bytes()}
                def stop():
                    raise OSError('readback failed')
                with self.assertRaisesRegex(OSError, 'readback failed'):
                    installer.install({self.dest: changes}, pending, stop)
                self.assertEqual(root.read_bytes(), before)
        self.retry()
        self.assertEqual(root.read_bytes(), expected)
        self.assertEqual(len(list(self.dest.parent.rglob('SKILL.md.interrupted'))), 2)

    def test_retry_never_overwrites_an_edit_to_already_published_file(self):
        doc, expected = self.prepare_upgrade('AGENT.md')
        readme = self.dest / 'README.md'
        old = readme.read_bytes()
        (self.source / 'README.md').write_text('next version')
        self.interrupt('finished', 'AGENT.md')
        doc.write_bytes(expected + b'newer edit')
        self.cli('--platform', 'codex', fail=True)
        self.assertEqual(doc.read_bytes(), expected + b'newer edit')
        self.assertEqual(readme.read_bytes(), old)

    def test_retry_rejects_replaced_or_corrupt_state(self):
        doc, _ = self.prepare_upgrade('SKILL.md')
        self.interrupt('captured', 'SKILL.md')
        saved = next(self.dest.glob('.geo-update-*/previous'))
        original = saved.read_bytes()
        saved.write_bytes(original + b'\nlate editor save')
        self.cli('--platform', 'codex', fail=True)
        self.assertFalse(doc.exists())
        self.assertEqual(saved.read_bytes(), original + b'\nlate editor save')
        saved.write_bytes(original)
        staged = saved.with_name('new')
        prior = staged.read_bytes()
        staged.write_bytes(b'untrusted')
        self.cli('--platform', 'codex', fail=True)
        self.assertFalse(doc.exists())
        staged.write_bytes(prior)
        journal = self.dest / installer.PENDING
        raw = journal.read_bytes()
        journal.unlink()
        journal.write_bytes(raw)
        self.cli('--platform', 'codex', fail=True)
        self.assertFalse(doc.exists())
        self.assertEqual(journal.read_bytes(), raw)
        journal.unlink()
        os.link(next(self.dest.parent.glob('*.previous/' + installer.PENDING)), journal)
        doc.write_bytes(b'concurrent replacement')
        self.cli('--platform', 'codex', fail=True)
        self.assertEqual(doc.read_bytes(), b'concurrent replacement')
        self.assertEqual(saved.read_bytes(), original)

    def test_recovery_cannot_adopt_an_unrelated_directory(self):
        root, _ = self.prepare_upgrade('SKILL.md')
        self.interrupt('captured', 'SKILL.md')
        unrelated = self.project / 'unrelated'
        shutil.copytree(self.dest, unrelated)
        (unrelated / 'private').write_bytes(b'local')
        self.cli('--path', unrelated, fail=True)
        self.assertFalse((unrelated / root.name).exists())
        self.assertEqual((unrelated / 'private').read_bytes(), b'local')

    @unittest.skipUnless(os.name == 'posix', 'POSIX advisory lock')
    def test_running_upgrade_is_not_mistaken_for_a_crash(self):
        import fcntl
        doc, expected = self.prepare_upgrade('SKILL.md')
        self.interrupt('captured', 'SKILL.md')
        fd = os.open(self.dest, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.cli('--platform', 'codex', fail=True)
            self.assertFalse(doc.exists())
        finally:
            os.close(fd)
        self.retry()
        self.assertEqual(doc.read_bytes(), expected)

    def test_path_guards(self):
        for dest in (self.source, self.source.parent, self.source / 'scripts',
                     self.project, self.home, Path('/')):
            self.cli('--platform', 'codex', '--path', dest, fail=True)
        self.assertTrue((self.source / 'SKILL.md').is_file())
        other = self.project / 'skills/other/SKILL.md'
        other.parent.mkdir(parents=True)
        other.write_text('sibling')
        self.cli('--path', other.parent.parent, fail=True)
        self.assertEqual(other.read_text(), 'sibling')
        link = self.project / 'copy'
        link.symlink_to(self.source)
        self.cli('--path', link, fail=True)
        self.assertTrue(link.is_symlink())
        self.cli('--path', '', fail=True)
        self.cli('--all', '--path', 'copy', fail=True)

    def test_scopes_and_payload(self):
        self.dest.mkdir(parents=True)
        custom = self.dest / 'mine'
        custom.write_text('local')
        for name in ('.env.local', 'run.json', 'scripts/private.py', 'scripts/__pycache__/x.pyc'):
            file = self.source / name
            file.parent.mkdir(exist_ok=True)
            file.write_text('private')
        self.cli('--platform', 'claude-code', '--project')
        self.cli('--platform', 'windsurf', '--path', 'custom path')
        self.assertEqual([custom], list(self.dest.iterdir()))
        self.assertFalse((self.home / '.codeium').exists())
        for loc in ('.claude/skills/geo-academy', 'custom path'):
            files = {str(f.relative_to(self.project / loc)) for f in (self.project / loc).rglob('*')
                     if f.is_file()}
            self.assertIn('SKILL.md', files)
            self.assertFalse({'.env.local', 'run.json', 'scripts/private.py', 'scripts/__pycache__/x.pyc'} & files)

    def test_upgrade_and_conflict(self):
        self.cli('--platform', 'codex', '--dry-run')
        self.assertFalse(self.dest.exists())
        self.cli('--platform', 'codex')
        doc = self.dest / 'AGENT.md'
        before = doc.read_bytes()
        doc.write_bytes(before + b'\n## Local notes\n')
        custom = self.dest / 'unmanaged'
        custom.write_text('mine')
        (self.source / 'AGENT.md').write_bytes(before + b'\n## New section\n')
        self.assertIn('AGENT.md', self.cli('--platform', 'codex', '--dry-run'))
        self.assertNotIn(b'New section', doc.read_bytes())
        self.cli('--platform', 'codex')
        self.assertEqual(doc.read_bytes(), before + b'\n## New section\n\n## Local notes\n')
        self.assertEqual(custom.read_text(), 'mine')
        archives = list(self.dest.parent.rglob('*.zip'))
        self.assertEqual(len(archives), 1)
        with zipfile.ZipFile(archives[0]) as z:
            self.assertEqual(z.read('AGENT.md'), before + b'\n## Local notes\n')
        modified = doc.stat().st_mtime_ns
        self.cli('--platform', 'codex')
        self.assertEqual(doc.stat().st_mtime_ns, modified)
        doc.write_text('structurally changed')
        (self.source / 'README.md').write_text('another change')
        self.cli('--platform', 'codex')
        self.assertEqual(doc.read_text(), 'structurally changed')
        self.assertEqual((self.dest / 'README.md').read_text(), 'another change')
        (self.source / 'AGENT.md').write_text('conflicting change')
        (self.source / 'README.md').write_text('blocked update')
        self.cli('--platform', 'codex', fail=True)
        self.assertEqual(doc.read_text(), 'structurally changed')
        self.assertNotEqual((self.dest / 'README.md').read_text(), 'blocked update')

    def test_project_parent_cannot_redirect_to_home(self):
        (self.home / '.claude').mkdir(parents=True)
        (self.project / '.claude').symlink_to(self.home / '.claude')
        self.cli('--platform', 'claude-code', '--project', fail=True)
        self.assertFalse((self.home / '.claude/skills').exists())

    def test_managed_symlink_and_missing_source(self):
        self.cli('--platform', 'codex')
        tool = self.dest / 'scripts'
        other = self.base / 'other'
        tool.rename(other)
        tool.symlink_to(other)
        self.cli('--platform', 'codex', fail=True)
        (self.source / 'scripts/paper_loop.py').unlink()
        self.cli('--path', 'empty', fail=True)
        self.assertFalse((self.project / 'empty').exists())

    def test_rollback(self):
        first = self.project / 'a'
        first.write_text('original')
        new = self.project / 'new'
        third = self.project / 'c'
        write = installer.atomic_write
        def injected_failure(path, *args):
            if path == third:
                raise OSError('simulatedIOError')
            write(path, *args)
        with patch.object(installer, 'atomic_write', side_effect=injected_failure):
            with self.assertRaisesRegex(OSError, 'simulatedIOError'):
                installer.apply({first: b'change', new: b'new', third: b'third'})
        self.assertEqual(first.read_text(), 'original')
        self.assertFalse(new.exists() or third.exists())

    def test_every_platform(self):
        for name in installer.PLATFORMS:
            with self.subTest(name=name):
                self.cli('--platform', name, '--project', '--dry-run')
        (self.home / '.claude').mkdir(parents=True)
        self.cli('--all', '--project')
        self.assertFalse(self.dest.exists())
        self.assertTrue((self.project / '.agents/skills/geo-academy/SKILL.md').exists())

    def test_corrupt_runtime_is_not_a_verified_customization(self):
        self.cli('--platform', 'codex')
        driver = self.dest / 'scripts/paper_loop.py'
        for data in (b'', b'   ', b'not valid python\n', b'print("no planner")\n'):
            driver.write_bytes(data)
            message = self.cli('--platform', 'codex', fail=True)
            self.assertIn('paper_loop.py', message)
            self.assertNotIn('Installation verified', message)
            self.assertEqual(driver.read_bytes(), data)
        driver.unlink()
        self.cli('--platform', 'codex')
        self.assertEqual(driver.read_bytes(), (self.source / 'scripts/paper_loop.py').read_bytes())

    def test_reject_late_edits_even_after_backup(self):
        self.cli('--platform', 'codex')
        files = installer.inventory()
        package = installer.payload(files)
        name = 'AGENT.md'
        package[name] += b'\nupstream\n'
        plan = installer.plan(self.dest, 'codex', files, package)
        installer.backup(self.dest, plan)
        local = self.dest / name
        newer = local.read_bytes() + b'\nmy edits\n'
        local.write_bytes(newer)
        with self.assertRaisesRegex((OSError, ValueError), 'changed'):
            installer.apply(plan)
        self.assertEqual(local.read_bytes(), newer)

    def test_late_created_file_is_not_overwritten(self):
        self.cli('--platform', 'codex')
        path = self.dest / 'scripts/routes.py'
        path.unlink()
        files = installer.inventory()
        plan = installer.plan(self.dest, 'codex', files, installer.payload(files))
        path.write_bytes(b'concurrent')
        with self.assertRaises((OSError, ValueError)):
            installer.apply(plan)
        self.assertEqual(path.read_bytes(), b'concurrent')

    def test_rollback_keeps_concurrent_edits(self):
        a, b = self.project / 'a', self.project / 'b'
        a.write_bytes(b'old')
        write = installer.atomic_write
        def mutate(path, *args):
            if path == b:
                a.write_bytes(b'edited by another writer')
                raise OSError('write failure')
            write(path, *args)
        with patch.object(installer, 'atomic_write', side_effect=mutate):
            with self.assertRaises(OSError):
                installer.apply({a: b'new', b: b'blocked'})
        self.assertEqual(a.read_bytes(), b'edited by another writer')
        self.assertFalse(b.exists())

    def test_link_failure_and_interleaved_save_preserve_original(self):
        target = self.project / 'existing'
        target.write_bytes(b'old')
        with patch.object(installer.os, 'link', side_effect=OSError('unsupported')):
            with self.assertRaises(OSError):
                installer.apply({target: b'upgrade'})
        self.assertEqual(target.read_bytes(), b'old')
        replace = os.replace
        def interleave(path, other):
            target.write_bytes(b'late save')
            replace(path, other)
        with patch.object(installer.os, 'replace', side_effect=interleave):
            with self.assertRaises(OSError):
                installer.apply({target: b'upgrade'})
        self.assertEqual(target.read_bytes(), b'late save')

    def test_publish_failure_restores_snapshot_if_links_stop_working(self):
        target = self.project / 'existing'
        target.write_bytes(b'old')
        link = os.link
        def fail_on_publish(src, dst, **kwargs):
            if dst == target:
                raise OSError('unavailable')
            link(src, dst, **kwargs)
        with patch.object(installer.os, 'link', side_effect=fail_on_publish):
            with self.assertRaises(OSError):
                installer.apply({target: b'upgrade'})
        self.assertEqual(target.read_bytes(), b'old')

    def test_final_readback_detects_new_changes(self):
        first = self.project / 'a'
        last = self.project / 'b'
        first.write_bytes(b'prior')
        write = installer.atomic_write
        def writer(path, *args):
            write(path, *args)
            if path == last:
                first.write_bytes(b'edit during second write')
        with patch.object(installer, 'atomic_write', side_effect=writer):
            with self.assertRaises(OSError):
                installer.apply({first: b'new', last: b'next'})
        self.assertEqual(first.read_bytes(), b'edit during second write')
        self.assertFalse(last.exists())

    def test_truncated_importable_modules(self):
        self.cli('--platform', 'codex')
        for name in ['routes', 'evidence', 'literature', 'run_evals', 'install_skill']:
            module = self.dest / 'scripts' / (name + '.py')
            before = module.read_bytes()
            module.write_text('from pathlib import Path\nimport re\n')
            self.assertIn(module.name, self.cli('--platform', 'codex', fail=True))
            module.write_bytes(before)

    def test_missing_or_inert_cli_guards(self):
        self.cli('--platform', 'codex')
        for name in ('paper_loop', 'install_skill', 'check_agent_md', 'literature', 'routes', 'run_evals'):
            module = self.dest / 'scripts' / (name + '.py')
            before = module.read_bytes()
            body, guard, _ = before.rpartition(b'\nif __name__')
            self.assertTrue(guard)
            for replacement in (b'', b'\nif __name__ == "__main__":\n    pass\n'):
                with self.subTest(name=name, replacement=replacement):
                    try:
                        module.write_bytes(body + replacement)
                        self.assertIn(module.name, self.cli('--platform', 'codex', fail=True))
                        self.assertEqual(module.read_bytes(), body + replacement)
                    finally:
                        module.write_bytes(before)

    def test_missing_runtime_imports(self):
        self.cli('--platform', 'codex')
        for name, line in (('paper_loop', 'import argparse'), ('paper_loop', '    import evidence'),
                           ('paper_loop', '    from . import evidence'), ('evidence', 'import hashlib'),
                           ('routes', 'import re'), ('literature', 'import json'),
                           ('run_evals', '    import routes'), ('check_agent_md', 'import re'),
                           ('install_skill', 'import zipfile')):
            with self.subTest(name=name, line=line):
                module = self.dest / 'scripts' / (name + '.py')
                before = module.read_text()
                try:
                    self.assertIn(line + '\n', before)
                    module.write_text(before.replace(line + '\n', '', 1))
                    self.assertIn(module.name, self.cli('--platform', 'codex', fail=True))
                finally:
                    module.write_text(before)

    def test_source_needs_both_import_paths_and_installer_bootstrap(self):
        for name, split in [('paper_loop', b'    import evidence\n'),
                            ('install_skill', b'\nif __name__')]:
            with self.subTest(name=name):
                module = self.source / 'scripts' / (name + '.py')
                before = module.read_bytes()
                head, sep, tail = before.partition(split)
                self.assertTrue(sep)
                try:
                    module.write_bytes(head if name == 'install_skill' else head + tail)
                    self.assertIn(module.name, self.cli('--platform', 'codex', fail=True))
                    self.assertFalse(self.dest.exists())
                finally:
                    module.write_bytes(before)

    def test_cli_entry_requires_a_callable_and_working_imports(self):
        self.cli('--platform', 'codex')
        module = self.dest / 'scripts/paper_loop.py'
        before = module.read_text()
        for changed in (before.replace('def main():', 'def main(argument):'),
                        before.replace('def main():', 'def main():\n    return 0\n\ndef unused():'),
                        before.replace('import argparse', 'import missing_argparse as argparse'),
                        before.replace('import argparse', 'import argparse\nimport nonexistent_geo_module')):
            with self.subTest(change=changed[:60]):
                try:
                    module.write_text(changed)
                    self.assertIn(module.name, self.cli('--platform', 'codex', fail=True))
                finally:
                    module.write_text(before)

    def check_preserved_provider(self, parameters, *expected_terms):
        source = self.source / 'scripts/paper_loop.py'
        current = source.read_text()
        old = current.replace('parse_request(goal, material, only)', 'parse_request(goal, material, only=only)')
        self.assertNotEqual(old, current)
        source.write_text(old)
        args = ('--platform', 'codex')
        self.cli(*args)
        provider = self.dest / 'scripts/intent.py'
        customized = provider.read_text().replace("def parse_request(goal, material='auto', only=()",
                                                 "def parse_request(goal, material='auto', " + parameters)
        self.assertNotEqual(customized, provider.read_text())
        provider.write_text(customized)
        self.assertIn('(0 changes)', self.cli(*args))

        source.write_text(current)
        receipt = (self.dest / installer.RECEIPT).read_bytes()
        for options in [('--dry-run',), ()]:
            with self.subTest(options=options):
                message = self.cli(*args, *options, fail=True)
                for expected in ('paper_loop.py', 'intent.py', 'parse_request', *expected_terms):
                    self.assertIn(expected, message)
                self.assertEqual((self.dest / 'scripts/paper_loop.py').read_text(), old)
                self.assertEqual(provider.read_text(), customized)
                self.assertEqual((self.dest / installer.RECEIPT).read_bytes(), receipt)
                self.assertEqual(list(self.dest.parent.iterdir()), [self.dest])
        return provider

    def test_new_caller_must_accept_preserved_provider_before_upgrade(self):
        self.check_preserved_provider('*, only=()')

    def test_positional_arguments_must_still_bind_to_the_intended_parameter(self):
        provider = self.check_preserved_provider('debug=False, *, only=()', 'only', 'debug')
        args = ('--platform', 'codex')
        compatible = provider.read_text().replace('debug=False, *, only=()', 'only=(), debug=False')
        provider.write_text(compatible)
        self.cli(*args)
        self.assertEqual(provider.read_text(), compatible)
        self.assertIn('(0 changes)', self.cli(*args))

    def test_local_cli_call_and_variadic_helpers(self):
        args = ('--platform', 'codex')
        self.cli(*args)
        planner = self.dest / 'scripts/paper_loop.py'
        original = planner.read_text()
        changed = original.replace("def plan(goal, material='auto', limit=3, *,",
                                   "def plan(goal, material='auto', *, limit=3,")
        self.assertNotEqual(changed, original)
        planner.write_text(changed)
        with self.subTest('CLI calls plan with three positional arguments'):
            message = self.cli(*args, fail=True)
            self.assertIn('paper_loop.py', message)
            self.assertIn('plan', message)
            self.assertEqual(planner.read_text(), changed)
        planner.write_text(original + '''
def forward(*args, **kwargs):
    return plan(*args, **kwargs)

def invoke(goal, **kwargs):
    return forward(goal, only=(), **kwargs)
''')
        self.assertIn('(0 changes)', self.cli(*args))

    def test_incompatible_calls_cannot_pass_a_noop_install(self):
        self.cli('--platform', 'codex')
        for name, call, replacement in (
            ('intent', "def parse_request(goal, material='auto', only=()",
             "def parse_request(goal, material='auto', *, only=()"),
            ('intent', "def parse_request(goal, material='auto', only=()",
             "def parse_request(goal, material='auto', debug=False, *, only=()"),
            ('routes', 'def directory(skill)', 'def directory(skill, *, extra)'),
            ('paper_loop', 'def plan(goal,', 'def plan(goal, required,'),
            ('paper_loop', 'evidence.checklist(ROOT, rules)', 'evidence.checklist(ROOT, typo=rules)'),
            ('evidence', 'def checklist(root, paths)', 'def checklist(root, *, paths)'),
            ('run_evals', 'planner.plan(phrase)', 'planner.plan(phrase, invalid=True)'),
        ):
            with self.subTest(name=name, call=call):
                module = self.dest / 'scripts' / (name + '.py')
                original = module.read_text()
                changed = original.replace(call, replacement)
                self.assertNotEqual(changed, original)
                try:
                    module.write_text(changed)
                    message = self.cli('--platform', 'codex', fail=True)
                    self.assertIn(module.name, message)
                    self.assertNotIn('(0 changes)', message)
                    self.assertEqual(module.read_text(), changed)
                finally:
                    module.write_text(original)

    def test_new_export_and_alias_must_bind_statically(self):
        caller = self.source / 'scripts/paper_loop.py'
        provider = self.source / 'scripts/intent.py'
        with caller.open('a') as stream:
            stream.write('\nfrom intent import extra_check as custom\ncustom(1, key=2)\n')
        with provider.open('a') as stream:
            stream.write('\ndef extra_check(value, /, *, required):\n    return value\n')
        self.assertIn('extra_check', self.cli('--platform', 'codex', fail=True))
        self.assertFalse(self.dest.exists())
        provider.write_text(provider.read_text().replace('*, required):', '*, key):'))
        self.cli('--platform', 'codex')
        self.assertIn('(0 changes)', self.cli('--platform', 'codex'))

    def test_custom_function_scopes_do_not_rebind_bundled_calls(self):
        self.cli('--platform', 'codex')
        with (self.dest / 'scripts/paper_loop.py').open('a') as stream:
            stream.write('\ndef custom(evidence, parse_request):\n    return evidence.get(parse_request())\n')
        with (self.dest / 'scripts/run_evals.py').open('a') as stream:
            stream.write('\ndef custom():\n    import routes as planner\n    return planner.table()\n')
        self.assertIn('(0 changes)', self.cli('--platform', 'codex'))

    def test_validation_never_executes_customized_scripts(self):
        self.cli('--platform', 'codex')
        marker = self.project / 'executed'
        for name in ('install_skill', 'routes', 'paper_loop', 'intent', 'evidence', 'literature',
                     'check_agent_md', 'run_evals'):
            module = self.dest / 'scripts' / (name + '.py')
            with module.open('a') as stream:
                stream.write(f'\nopen({str(marker)!r}, "w").close()\n')
        self.assertIn('(0 changes)', self.cli('--platform', 'codex'))
        self.assertFalse(marker.exists())

    def test_clean_cli_entry_points_produce_output(self):
        self.cli('--platform', 'codex')
        for name, options in (('paper_loop', ['--help']), ('check_agent_md', []),
                              ('routes', []), ('run_evals', ['--help']),
                              ('literature', ['--help']), ('install_skill', ['--help'])):
            with self.subTest(name=name):
                path = self.dest / 'scripts' / (name + '.py')
                self.assertEqual(path.read_bytes(), (self.source / 'scripts' / path.name).read_bytes())
                result = subprocess.run([sys.executable, '-B', str(path), *options],
                                        env={**os.environ, 'HOME': str(self.home)}, cwd=self.project,
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout.strip())

    def test_editor_flush_during_publication(self):
        target = self.project / 'existing'
        target.write_bytes(b'old')
        link = os.link
        with target.open('r+b') as editor:
            editor.write(b'edit after capture')
            def save_before_link(src, dst, **kw):
                if dst == target and Path(src).name == 'new':
                    editor.flush()
                    os.fsync(editor.fileno())
                link(src, dst, **kw)
            with patch.object(installer.os, 'link', side_effect=save_before_link):
                with self.assertRaises(OSError):
                    installer.apply({target: b'upgrade'})
        self.assertEqual(target.read_bytes(), b'edit after capture')

    def test_delayed_editor_flush_survives_completed_upgrade(self):
        self.cli('--platform', 'codex')
        file = self.dest / 'README.md'
        with file.open('ab') as editor:
            editor.write(b'\nnotes from an open editor')
            (self.source / 'README.md').write_text('new upstream')
            self.cli('--platform', 'codex')
            editor.flush()
            os.fsync(editor.fileno())
        self.assertEqual(file.read_bytes(), b'new upstream')
        versions = list(self.dest.parent.rglob('README.md.previous'))
        self.assertTrue(any(p.read_bytes().endswith(b'notes from an open editor') for p in versions))

    def test_delayed_save_on_published_file_after_rollback(self):
        a, b = self.project / 'a', self.project / 'b'
        a.write_bytes(b'original')
        for existing in (True, False):
            path = a if existing else self.project / 'created'
            open_files = []
            note = b'open version ' + path.name.encode()
            def verify():
                editor = path.open('ab')
                open_files.append(editor)
                editor.write(note)
                raise ValueError('rollback after publication')

            try:
                with self.assertRaises(ValueError):
                    installer.apply({path: b'published', b: b'new'}, verify=verify)
            finally:
                for editor in open_files:
                    editor.close()
            self.assertEqual(a.read_bytes(), b'original')
            self.assertFalse(b.exists())
            self.assertEqual(path.exists(), existing)
            self.assertTrue(any(f.read_bytes().endswith(note)
                                for f in self.project.rglob('*.interrupted')))

    def test_path_inherits_adapter_and_rejects_unrelated_platform(self):
        dst = self.project / 'custom'
        args = ('--platform', 'cursor', '--path', dst)
        self.cli(*args)
        original = (dst / installer.RECEIPT).read_bytes()
        rule = dst / 'geo-academy.mdc'
        before = rule.read_bytes()
        with (self.source / 'SKILL.md').open('ab') as stream:
            stream.write(b'\nnew release\n')
        preview = self.cli('--path', dst, '--dry-run')
        self.assertIn(rule.name, preview)
        self.assertEqual((dst / installer.RECEIPT).read_bytes(), original)
        self.assertEqual(rule.read_bytes(), before)
        self.cli('--path', dst)
        self.assertTrue(rule.read_bytes().endswith(b'new release\n'))
        receipt = json.loads((dst / installer.RECEIPT).read_bytes())
        self.assertEqual(receipt[rule.name], installer.signature(rule.read_bytes()))
        self.assertEqual(receipt[installer.IDENTITY]['platform'], 'cursor')
        self.assertIn('(0 changes)', self.cli(*args))
        self.assertIn('(0 changes)', self.cli('--path', dst))
        snapshot = {f: f.read_bytes() for f in self.project.rglob('*') if f.is_file()}
        self.cli('--platform', 'junie', '--path', dst, fail=True)
        self.assertEqual(snapshot, {f: f.read_bytes() for f in self.project.rglob('*') if f.is_file()})

    def test_project_cannot_use_a_user_installation(self):
        self.cli('--platform', 'codex')
        old = self.project
        self.project = self.home
        with (self.source / 'AGENT.md').open('ab') as stream:
            stream.write(b'\nproject-only change\n')
        snapshot = {p: p.read_bytes() for p in self.home.rglob('*') if p.is_file()}
        for options in [('--platform', 'codex'), ('--all',), ('--platform', 'cursor')]:
            for flags in ([], ['--dry-run']):
                self.cli('--project', *options, *flags, fail=True)
                self.assertEqual(snapshot, {p: p.read_bytes() for p in self.home.rglob('*') if p.is_file()})
        self.project = old
        self.cli('--project', '--platform', 'codex')
        self.assertEqual(snapshot, {p: p.read_bytes() for p in self.home.rglob('*') if p.is_file()})

    def test_legacy_flat_receipt_reconstructs_rule_identity(self):
        for host, name in [('cursor', 'geo-academy.mdc'), ('junie', 'guidelines.md'),
                           ('trae', 'geo-academy.md')]:
            target = self.project / host
            self.cli('--platform', host, '--path', target)
            path = target / installer.RECEIPT
            flat = json.loads(path.read_bytes())
            flat.pop(installer.IDENTITY, None)
            path.write_text(json.dumps(flat))
            with (self.source / 'SKILL.md').open('ab') as stream:
                stream.write(b'\nnew upstream\n')
            if host == 'trae':
                self.cli('--path', target, fail=True)
                self.cli('--path', target, '--platform', host)
            else:
                self.cli('--path', target)
            self.assertTrue((target / name).read_bytes().endswith(b'new upstream\n'))
            self.assertIn('(0 changes)', self.cli('--path', target))

    def test_bundled_parser_cannot_be_dropped_or_silently_replaced(self):
        self.cli('--platform', 'codex')
        parser = self.dest / 'scripts/_commonmark/inlines.py'
        data = parser.read_bytes()
        parser.write_text('pass')
        self.assertIn(parser.name, self.cli('--platform', 'codex', fail=True))
        self.assertEqual(parser.read_text(), 'pass')
        parser.unlink()
        self.cli('--platform', 'codex')
        self.assertEqual(parser.read_bytes(), data)
        inventory = self.source / installer.INVENTORY
        files = json.loads(inventory.read_bytes())
        del files['scripts/_commonmark/node.py']
        inventory.write_text(json.dumps(files))
        self.cli('--path', self.project / 'clean', fail=True)
        self.assertFalse((self.project / 'clean').exists())

    def test_legacy_secondary_link_is_not_an_independent_installation(self):
        target = self.project / '.cursor/rules/geo-academy'
        self.dest.parent.mkdir(parents=True)
        self.dest.symlink_to(target, target_is_directory=True)
        before = self.dest.lstat()
        self.cli('--project', '--platform', 'cursor')
        self.assertEqual(before.st_ino, self.dest.lstat().st_ino)
        self.assertEqual(os.readlink(self.dest), str(target))
        self.assertTrue((target / 'geo-academy.mdc').is_file())
        self.cli('--platform', 'codex', fail=True)

    def test_resume_path_upgrade_while_receipt_is_captured(self):
        self.dest = self.project / 'custom'
        args = ('--path', self.dest)
        self.cli('--platform', 'cursor', *args)
        with (self.source / 'SKILL.md').open('ab') as stream:
            stream.write(b'\nsecond release\n')
        self.interrupt('captured', installer.RECEIPT, options=args)
        self.assertFalse((self.dest / installer.RECEIPT).exists())
        marker = self.dest / installer.PENDING
        original = marker.read_bytes()
        self.cli('--platform', 'junie', *args, fail=True)
        self.assertEqual(marker.read_bytes(), original)
        self.assertIn('cursor ->', self.cli(*args, '--dry-run'))
        self.cli(*args)
        self.assertFalse(marker.exists())
        rule = self.dest / 'geo-academy.mdc'
        self.assertTrue(rule.read_bytes().endswith(b'second release\n'))
        self.assertIn('(0 changes)', self.cli(*args))

    def test_contradictory_or_damaged_identity_never_drops_adapter(self):
        dest = self.project / 'standalone'
        self.cli('--platform', 'cursor', '--path', dest)
        receipt = dest / installer.RECEIPT
        record = json.loads(receipt.read_text())
        data = (dest / 'geo-academy.mdc').read_bytes()
        for bad in (None, {'version': 1, 'platform': 'codex', 'scope': 'custom'},
                    {'version': 99, 'platform': 'cursor', 'scope': 'custom'}):
            receipt.write_text(json.dumps({**record, installer.IDENTITY: bad}))
            original = receipt.read_bytes()
            self.cli('--path', dest, fail=True)
            self.assertEqual(receipt.read_bytes(), original)
            self.assertEqual((dest / 'geo-academy.mdc').read_bytes(), data)

    def test_inert_but_valid_bundled_source_cannot_ship(self):
        (self.source / 'scripts/_commonmark/blocks.py').write_text('pass\n')
        self.assertIn('CommonMark', self.cli('--platform', 'codex', fail=True))
        self.assertFalse(self.dest.exists())

    def test_path_first_migration_preserves_project_identity(self):
        for host in ('codex', 'cursor', 'claude-code', 'junie', 'trae'):
            with self.subTest(host=host):
                relative = Path(installer.PLATFORMS[host][1]) / installer.NAME
                dest = self.project / relative
                self.cli('--platform', host, '--project')
                receipt = dest / installer.RECEIPT
                flat = json.loads(receipt.read_bytes())
                flat.pop(installer.IDENTITY)
                receipt.write_text(json.dumps(flat))
                legacy = receipt.read_bytes()
                self.cli('--path', dest, '--dry-run')
                self.assertEqual(receipt.read_bytes(), legacy)
                self.cli('--path', dest)
                saved = json.loads(receipt.read_bytes())[installer.IDENTITY]
                self.assertEqual((saved['scope'], saved['platform']), ('project', host))
                self.assertIn('(0 changes)', self.cli('--platform', host, '--project'))
                self.assertIn('(0 changes)', self.cli('--path', relative))

    def test_previously_misclassified_project_receipt_is_repaired_conservatively(self):
        for host, old_host in [('cursor', 'cursor'), ('claude-code', 'universal'), ('windsurf', 'universal')]:
            with self.subTest(host=host):
                self.cli('--platform', host, '--project')
                dest = self.project / installer.PLATFORMS[host][1] / installer.NAME
                receipt = dest / installer.RECEIPT
                record = json.loads(receipt.read_bytes())
                record[installer.IDENTITY].update(scope='custom', platform=old_host)
                if host == 'windsurf':
                    # In v3.4.0 the generated rule lived outside this directory.
                    rule = installer.ADAPTER_FILES[host]
                    record.pop(rule)
                    (dest / rule).unlink()
                receipt.write_text(json.dumps(record))
                before = receipt.read_bytes()
                if host == 'windsurf':
                    (dest / rule).write_bytes(b'local rule')
                    self.cli('--platform', host, '--project', fail=True)
                    self.assertEqual((dest / rule).read_bytes(), b'local rule')
                    self.assertEqual(receipt.read_bytes(), before)
                    (dest / rule).unlink()
                self.cli('--platform', host, '--project', '--dry-run')
                self.assertEqual(receipt.read_bytes(), before)
                self.cli('--platform', host, '--project')
                repaired = json.loads(receipt.read_bytes())[installer.IDENTITY]
                self.assertEqual((repaired['scope'], repaired['platform']), ('project', host))
                if host == 'windsurf':
                    self.assertIn(rule, json.loads(receipt.read_bytes()))
                    self.assertTrue((dest / rule).is_file())
                self.assertIn('(0 changes)', self.cli('--path', dest))

    def test_case_alias_of_home_cannot_be_a_project(self):
        self.home.mkdir()
        alternate = self.home.with_name('HOME')
        if not alternate.exists():
            alternate.symlink_to(self.home, target_is_directory=True)
        self.assertTrue(alternate.samefile(self.home))
        self.project = self.home
        self.home = alternate
        for flags in (['--dry-run'], []):
            self.cli('--project', '--platform', 'codex', *flags, fail=True)
            self.assertFalse(self.dest.exists())
        self.cli('--platform', 'codex')
        (self.dest / installer.RECEIPT).unlink()
        before = {f: f.read_bytes() for f in self.dest.rglob('*') if f.is_file()}
        self.cli('--project', '--platform', 'codex', fail=True)
        self.assertEqual(before, {f: f.read_bytes() for f in self.dest.rglob('*') if f.is_file()})

    def test_batch_skips_only_a_proven_secondary_link(self):
        self.cli('--platform', 'claude-code')
        main = self.home / '.claude/skills' / installer.NAME
        self.dest.parent.mkdir(parents=True, exist_ok=True)
        self.dest.symlink_to(main, target_is_directory=True)
        original = self.dest.lstat()
        (self.source / 'AGENT.md').write_text('Upstream for batch update')
        self.cli('--all', '--dry-run')
        self.cli('--all')
        self.assertEqual((main / 'AGENT.md').read_text(), 'Upstream for batch update')
        self.assertEqual(original.st_ino, self.dest.lstat().st_ino)
        self.assertEqual(os.readlink(self.dest), str(main))
        self.cli('--platform', 'codex', fail=True)
        self.dest.unlink()
        self.dest.symlink_to(self.project, target_is_directory=True)
        self.cli('--all', fail=True)
        self.assertFalse((self.project / installer.RECEIPT).exists())

    def test_legacy_untracked_rule_note_survives(self):
        self.cli('--platform', 'codex')
        (self.dest / installer.RECEIPT).unlink()
        rule = self.dest / 'acceptance-gate/rules.md'
        original = rule.read_bytes()
        self.assertEqual(installer.inventory()['acceptance-gate/rules.md'], installer.signature(original))
        rule.write_bytes(original + b'\n## My notes\n')
        self.cli('--platform', 'codex', '--dry-run')
        self.cli('--platform', 'codex')
        self.assertEqual(rule.read_bytes(), original + b'\n## My notes\n')
        self.assertIn('(0 changes)', self.cli('--platform', 'codex'))

    def test_repair_user_identity_at_canonical_path_only(self):
        self.cli('--platform', 'cursor')
        folder = self.home / '.cursor/rules' / installer.NAME
        receipt = folder / installer.RECEIPT
        for scope in ('custom', 'project'):
            data = json.loads(receipt.read_bytes())
            data[installer.IDENTITY]['scope'] = scope
            receipt.write_text(json.dumps(data))
            before = receipt.read_bytes()
            self.cli('--platform', 'cursor', '--dry-run')
            self.assertEqual(receipt.read_bytes(), before)
            self.cli('--path', folder)
            self.assertEqual(json.loads(receipt.read_text())[installer.IDENTITY]['scope'], 'user')
            self.assertIn('(0 changes)', self.cli('--platform', 'cursor'))

    def test_import_shadows_do_not_pass_or_execute(self):
        self.cli('--platform', 'codex')
        for name in ('intent/__init__.py', 'evidence/__init__.py', '_commonmark/common/__init__.py',
                     'json.py', 'html/__init__.py'):
            with self.subTest(name=name):
                shadow = self.dest / 'scripts' / name
                shadow.parent.mkdir(parents=True, exist_ok=True)
                marker = self.base / 'executed'
                shadow.write_text(f'open({str(marker)!r}, "w").close()\n')
                try:
                    for opts in (['--dry-run'], []):
                        self.cli('--platform', 'codex', *opts, fail=True)
                        self.assertFalse(marker.exists())
                        self.assertTrue(shadow.exists())
                finally:
                    shadow.unlink()
        self.assertIn('(0 changes)', self.cli('--platform', 'codex'))

    def test_preserved_class_contracts_reject_required_arguments(self):
        self.cli('--platform', 'codex')
        for module, original, changed in (
                ('intent', 'def policy(self):', 'def policy(self, language):'),
                ('literature', 'def __init__(self, criteria):', 'def __init__(self, criteria, language):'),
                ('evidence', 'def collect(self, main, inputs):', 'def collect(self, inputs, main):')):
            path = self.dest / 'scripts' / (module + '.py')
            prior = path.read_text()
            self.assertIn(original, prior)
            path.write_text(prior.replace(original, changed))
            try:
                self.assertIn(module, self.cli('--platform', 'codex', fail=True))
                self.assertIn(changed, path.read_text())
                path.write_text(prior.replace(original, original.replace('):', ', extra=None):')))
                self.assertIn('(0 changes)', self.cli('--platform', 'codex'))
            finally:
                path.write_text(prior)
