import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import paper_loop as p


class EvidenceContract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / 'run.json'
        self.data = self.root / 'results.csv'
        self.data.write_text('MAE\n2.3')
        (self.root / 'report.md').write_text('see results.csv, MAE=2.3')
        self.passed = ['pass', '核对报告', '--artifact', 'report.md', '--challenge', '检验划分']

    def run_cli(self, *args, failed=False):
        proc = subprocess.run([sys.executable, '-B', p.__file__, str(self.state), *args],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode != 0, failed, proc.stderr + proc.stdout[:100])
        return proc.stderr if failed else json.loads(proc.stdout)

    def test_report_dependency_and_claim(self):
        self.run_cli('start', '导师，只做结果验收')
        code = self.root / 'model.py'
        code.write_text('x = 123')
        result = self.run_cli(*self.passed, '--depends-on', 'model.py', '--claim', 'C1')
        self.assertEqual(result['status'], 'done')
        self.data.write_text('MAE\n7.9')
        result = self.run_cli('show')
        self.assertEqual(result['status'], 'needs_review')
        self.assertEqual(result['recorded_status'], 'done')
        self.assertEqual(result['supervisor']['accepted'], [])
        self.assertEqual(result['supervisor']['stale'][0]['changed'], ['results.csv'])
        self.assertEqual(result['supervisor']['stale'][0]['claims'], ['C1'])
        self.assertEqual(self.run_cli('recheck')['current'], 'acceptance-gate')
        self.run_cli(*self.passed, '--depends-on', 'model.py')
        code.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_relative_markdown_and_blocked_upstream(self):
        self.run_cli('start', '导师，回复审稿意见')
        folder = self.root / 'reports'
        folder.mkdir()
        (folder / 'table.md').write_text('源表 [数据](../results.csv#表1)')
        (self.root / 'report.md').write_text('[表](reports/table.md)\n[网络](https://example.org/x.csv)')
        self.run_cli(*self.passed)
        self.data.unlink()
        stale = self.run_cli('show')
        self.assertEqual(stale['status'], 'needs_review')
        self.assertIsNone(stale['current'])
        self.assertFalse(stale['companions'])
        self.assertIn('recheck', self.run_cli(*self.passed, failed=True))
        self.assertEqual(self.run_cli('recheck')['current'], 'revision-letter')
        self.run_cli(*self.passed, failed=True)

    def test_missing_dependencies_and_legacy(self):
        self.run_cli('start', '导师，已有结果，只做预审')
        original = self.state.read_bytes()
        for dep in ('absent.txt', 'run.json', ' ', 'report.md'):
            self.run_cli(*self.passed, '--depends-on', dep, failed=True)
            self.assertEqual(self.state.read_bytes(), original)
        self.run_cli(*self.passed)
        legacy = json.loads(self.state.read_text())
        event = legacy['history'][0]
        event.pop('dependencies')
        event.pop('rule_versions')
        self.state.write_text(json.dumps(legacy))
        self.assertEqual(self.run_cli('show')['status'], 'done')

    def test_local_reference_in_chinese_prose(self):
        self.run_cli('start', '导师，只做结果验收')
        (self.root / 'report.md').write_text('原始数据见results.csv中的第三行。')
        self.run_cli(*self.passed)
        self.data.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_external_link_requires_explicit_permission(self):
        self.run_cli('start', '导师，只做预审')
        with tempfile.TemporaryDirectory() as another:
            external = Path(another).resolve() / 'data.csv'
            external.write_text('MAE')
            (self.root / 'report.md').write_text(f'[数据]({external})')
            self.run_cli(*self.passed, failed=True)
            self.run_cli(*self.passed, '--depends-on', str(external))
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_rule_change_invalidates_history(self):
        self.run_cli('start', '导师，只做结果验收')
        self.run_cli(*self.passed)
        state = json.loads(self.state.read_text())
        path = 'acceptance-gate/rules.md'
        state['history'][0]['rule_versions'][path] = 'previous-version'
        self.state.write_text(json.dumps(state))
        self.assertIn(path, self.run_cli('show')['supervisor']['stale'][0]['changed'])

    def test_strict_rules_and_sources(self):
        data = self.run_cli('start', '导师，已有结果，只做结果验收', '--strict')
        self.assertGreaterEqual(len(data['checklist']), 4)
        self.run_cli(*self.passed, failed=True)
        checks = self.root / 'checks.json'
        verdicts = {k: dict(status='pass', evidence='report.md 核对 ' + v)
                    for k, v in data['checklist'].items()}
        opts = ['--checks', 'checks.json', '--claim', 'MAE-1']
        checks.write_text('{}')
        self.run_cli(*self.passed, *opts, failed=True)
        checks.write_text(json.dumps(verdicts))
        self.run_cli(*self.passed, *opts, failed=True)
        self.run_cli(*self.passed, *opts, '--depends-on', checks.name, failed=True)
        self.new_review('--claim', 'MAE-1', '--depends-on', 'results.csv')
        done = self.run_cli(*self.passed, *opts, '--depends-on', 'results.csv')
        self.assertEqual(done['status'], 'done')
        checks.write_text('{}')
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_self_contained_and_invalid_flags(self):
        data = self.run_cli('start', '只做预审', '--strict')
        checks = self.root / 'review.json'
        (self.root / 'report.md').write_text('评审要求')
        form = self.run_cli('review', '--artifact', 'report.md', '--self-contained', '无外部数据')
        form['items'] = {k: dict(status='na', evidence='不适用，独立练习') for k in data['checklist']}
        checks.write_text(json.dumps(form))
        self.run_cli('show', '--depends-on', 'results.csv', failed=True)
        self.run_cli(*self.passed, '--checks', checks.name, '--self-contained', '无外部数据', failed=True)
        values = form['items']
        values[next(iter(values))] = dict(status='pass', evidence='评审要求逐项核对')
        checks.write_text(json.dumps(form))
        self.assertEqual(self.run_cli(*self.passed, '--checks', checks.name,
                                      '--self-contained', '无外部数据')['status'], 'done')

    def new_review(self, *sources, filename='checks.json', primary=True):
        before = self.state.read_bytes()
        form = self.run_cli('review', '--artifact', 'report.md', *sources)
        self.assertEqual(before, self.state.read_bytes())
        for key, item in form['items'].items():
            applies = primary or not key.startswith('acceptance-gate/')
            item.update(status='pass' if applies else 'na',
                        evidence='按表中误差核对 ' + key if applies else '不适用，模拟对照')
        (self.root / filename).write_text(json.dumps(form))
        return form

    def test_recheck_binds_new_inputs_and_does_not_forget_evidence(self):
        self.run_cli('start', '导师 只做结果验收', '--strict')
        inputs = ['--claim', 'C1', '--depends-on', 'results.csv']
        command = [*self.passed, *inputs, '--checks', 'checks.json']
        self.new_review(*inputs)
        self.assertEqual(self.run_cli(*command)['status'], 'done')
        self.data.write_text('MAE\n7.9')
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')
        self.run_cli('recheck')
        before = self.state.read_bytes()
        self.run_cli(*command, failed=True)
        self.run_cli('review', '--artifact', 'report.md', '--self-contained', '独立报告', failed=True)
        self.run_cli('review', '--artifact', 'report.md', '--claim', 'C2',
                     '--depends-on', 'results.csv', failed=True)
        self.assertEqual(before, self.state.read_bytes())
        (self.root / 'report.md').write_text('复核 MAE=7.9，见 results.csv')
        self.new_review(*inputs, filename='checks-v2.json')
        out = self.run_cli('pass', '复算 MAE=7.9', '--artifact', 'report.md', '--challenge',
                           '核对原始行', *inputs, '--checks', 'checks-v2.json')
        self.assertEqual(out['status'], 'done')
        self.assertNotEqual(out['history'][0]['review_id'], out['history'][-1]['review_id'])

    def test_snapshot_cannot_move_across_inputs_steps_or_runs(self):
        self.run_cli('start', '导师，只做结果验收', '--strict')
        inputs = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.new_review(*inputs)
        args = [*self.passed, '--checks', 'checks.json']
        self.run_cli(*args, '--claim', 'C2', '--depends-on', 'results.csv', failed=True)
        self.data.write_text('MAE\n7.9')
        self.run_cli(*args, *inputs, failed=True)
        self.data.write_text('MAE\n2.3')
        self.state = self.root / 'other.json'
        self.run_cli('start', '导师，只做结果验收', '--strict')
        self.run_cli(*args, *inputs, failed=True)

    def test_domain_pass_cannot_replace_primary_checks(self):
        self.run_cli('start', '导师 只做遥感结果验收', '--strict', '--only', 'acceptance-gate')
        inputs = ['--claim', 'C1', '--depends-on', 'results.csv']
        form = self.new_review(*inputs, primary=False)
        self.assertTrue(any(x['status'] == 'pass' for x in form['items'].values()))
        self.assertIn('主技能', self.run_cli(*self.passed, *inputs, '--checks', 'checks.json', failed=True))

    def test_no_bypass_through_library(self):
        state = self.run_cli('start', '导师 只做结果验收', '--strict')
        with self.assertRaises(ValueError):
            p.advance(state, 'pass', '绕过 CLI', artifact='report.md', challenge='反例')

    def test_rule_ids_require_validated_review(self):
        state = self.run_cli('start', '导师，已有结果，只做结果验收', '--strict')
        inputs = ['--claim', 'C1', '--depends-on', 'results.csv']
        flat = {k: dict(status='pass', evidence='旧表') for k in state['checklist']}
        checks = self.root / 'checks.json'
        checks.write_text(json.dumps(flat))
        self.run_cli(*self.passed, *inputs, '--checks', checks.name, failed=True)
        form = self.new_review(*inputs)
        form['items'].pop(next(iter(form['items'])))
        checks.write_text(json.dumps(form))
        self.run_cli(*self.passed, *inputs, '--checks', checks.name, failed=True)

    def test_each_explicit_alias_tracks_retarget_and_deletion(self):
        self.run_cli('start', '导师，只做结果验收', '--strict')
        other = self.root / 'other.csv'
        alias = self.root / 'current.csv'
        other.write_bytes(self.data.read_bytes())
        alias.symlink_to(self.data.name)
        args = ['--claim', 'C1', '--depends-on', self.data.name, '--depends-on', other.name,
                '--depends-on', alias.name]
        self.new_review(*args)
        alias.unlink()
        alias.symlink_to(other.name)
        self.run_cli(*self.passed, *args, '--checks', 'checks.json', failed=True)
        self.new_review(*args)
        out = self.run_cli(*self.passed, *args, '--checks', 'checks.json')
        self.assertIn('current.csv', out['history'][-1]['dependencies'])
        alias.unlink()
        stale = self.run_cli('show')
        self.assertEqual(stale['status'], 'needs_review')
        self.assertIn(alias.name, stale['supervisor']['stale'][0]['changed'])

    def test_old_strict_history_cannot_certify_an_unbound_review(self):
        self.run_cli('start', '导师，只做结果验收', '--strict')
        args = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.new_review(*args)
        self.run_cli(*self.passed, *args, '--checks', 'checks.json')
        old = json.loads(self.state.read_text())
        old.pop('run_id')
        old['history'][0].pop('review_id')
        self.state.write_text(json.dumps(old))
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')
        self.assertEqual(self.run_cli('recheck')['status'], 'active')
        new_args = [*args, '--change-reason', '旧版记录迁移，重新核对原始数值']
        self.new_review(*new_args, filename='migration.json')
        out = self.run_cli(*self.passed, *new_args, '--checks', 'migration.json')
        self.assertEqual(out['status'], 'done')

    def test_report_alias_is_not_hidden_by_registered_targets(self):
        self.run_cli('start', '导师，只做结果验收', '--strict')
        other = self.root / 'other.csv'
        other.write_text('MAE\n7.9')
        alias = self.root / 'current.csv'
        alias.symlink_to(self.data.name)
        (self.root / 'report.md').write_text('[结果](current.csv)')
        args = ['--claim', 'C1', '--depends-on', self.data.name, '--depends-on', other.name]
        self.new_review(*args)
        alias.unlink()
        alias.symlink_to(other.name)
        self.run_cli(*self.passed, *args, '--checks', 'checks.json', failed=True)
        self.new_review(*args)
        out = self.run_cli(*self.passed, *args, '--checks', 'checks.json')
        self.assertIn(alias.name, out['history'][-1]['dependencies'])
        alias.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_hash_is_literal_for_data_and_checks(self):
        self.run_cli('start', '只做结果验收', '--strict')
        prefix = self.root / 'batch'
        prefix.write_text('2.3')
        data = self.root / 'batch#1.csv'
        data.write_text('2.3')
        report = self.root / 'report.md'
        report.write_text('见[原始表](batch%231.csv#表2)')
        source = ['--depends-on', data.name, '--claim', 'C1']
        checks = 'review#1.json'
        self.new_review(*source, filename=checks)
        data.write_text('7.9')
        self.run_cli(*self.passed, *source, '--checks', checks, failed=True)
        self.new_review(*source, filename=checks)
        done = self.run_cli(*self.passed, *source, '--checks', checks)
        self.assertEqual(done['status'], 'done')
        self.assertEqual(set(done['history'][0]['dependencies']), {checks, data.name})
        prefix.write_text('another file')
        self.assertEqual(self.run_cli('show')['status'], 'done')
        data.unlink()
        self.assertEqual(self.run_cli('show')['supervisor']['stale'][0]['changed'], [data.name])
        self.run_cli('recheck')
        self.run_cli('review', '--artifact', 'report.md', *source, failed=True)

    def test_encoded_markdown_file_is_not_a_fragment(self):
        (self.root / 'batch').write_text('header')
        data = self.root / 'batch#1.csv'
        data.write_text('2.3')
        (self.root / 'report.md').write_text('[表](batch%231.csv#A)')
        self.run_cli('start', '导师 只做结果验收')
        self.run_cli(*self.passed)
        data.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_hash_artifact_does_not_fall_back_to_prefix_after_deletion(self):
        (self.root / 'analysis').write_text('same')
        a = self.root / 'analysis#1.md'
        a.write_text('same')
        self.run_cli('start', '导师 只做预审')
        done = self.run_cli('pass', 'checked', '--artifact', a.name, '--challenge', 'checked')
        self.assertEqual(done['status'], 'done')
        a.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_parent_after_link_cannot_alias_a_registered_path(self):
        (self.root / 'edition/sub').mkdir(parents=True)
        actual = self.root / 'edition/results.csv'
        actual.write_text('2.3')
        (self.root / 'current').symlink_to('edition/sub', target_is_directory=True)
        (self.root / 'report.md').write_text('[实测](current/../results.csv)')
        self.run_cli('start', '只做结果验收', '--strict')
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.new_review(*opts)
        actual.write_text('7.9')
        self.run_cli(*self.passed, *opts, '--checks', 'checks.json', failed=True)
        self.new_review(*opts)
        done = self.run_cli(*self.passed, *opts, '--checks', 'checks.json')
        self.assertEqual(done['status'], 'done')
        actual.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_stale_is_a_transition_guard_not_just_display(self):
        self.run_cli('start', '导师，验收与提纲', '--strict', '--only', 'acceptance-gate',
                     '--only', 'research-paper-writing', '--limit', '1')
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.new_review(*opts)
        self.run_cli(*self.passed, *opts, '--checks', 'checks.json')
        self.data.write_text('7.9')
        before = self.state.read_bytes()
        for action in ('fail', 'ask', 'block', 'resume', 'answer', 'review', 'pass'):
            with self.subTest(action=action):
                message = self.run_cli(action, '尝试操作', failed=True)
                self.assertIn('recheck', message)
                self.assertEqual(before, self.state.read_bytes())
        out = self.run_cli('recheck')
        self.assertEqual((out['retries'], out['current']), (1, 'acceptance-gate'))

    def test_existing_block_is_resolved_before_stale_recheck(self):
        self.run_cli('start', '导师，已有审稿意见')
        self.run_cli(*self.passed)
        self.run_cli('ask', '确定验证样本？')
        self.data.write_text('MAE\n7.9')
        self.assertEqual(self.run_cli('show')['status'], 'blocked')
        self.run_cli('recheck', failed=True)
        self.assertEqual(self.run_cli('answer', '确认保留')['status'], 'needs_review')
        self.assertEqual(self.run_cli('recheck')['current'], 'revision-letter')

    def test_reference_style_markdown_is_part_of_the_review(self):
        data = self.root / 'batch#1.csv'
        data.write_text('MAE=2.3')
        (self.root / 'report.md').write_text('[结果][r]\n\n[R]: <batch%231.csv#A> "data"')
        self.run_cli('start', '导师 只做结果验收', '--strict')
        args = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.new_review(*args)
        data.write_text('MAE=7.9')
        self.run_cli(*self.passed, *args, '--checks', 'checks.json', failed=True)
        self.new_review(*args)
        done = self.run_cli(*self.passed, *args, '--checks', 'checks.json')
        self.assertIn(data.name, done['history'][-1]['dependencies'])
        data.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_escaped_and_balanced_destination_names(self):
        names = ['data (v2).csv','batch(4).csv', 'data A.csv']
        (self.root / 'report.md').write_text(
            '[v](<data (v2).csv>) [b](batch(4).csv#A) [other]\n\n[other]: data%20A.csv')
        for name in names:
            (self.root / name).write_text('MAE=2.3')
        self.run_cli('start', '导师，只做结果验收')
        done = self.run_cli(*self.passed)
        self.assertEqual(set(done['history'][0]['dependencies']), set(names))

    def test_repeated_only_requires_final_strict_review(self):
        self.run_cli('start', '导师，已有初稿，预审并润色，最后再预审', '--strict',
                     '--only', p.AUDIT, '--only', 'research-paper-writing', '--only', p.AUDIT)
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        for i, expected in enumerate(('research-paper-writing', p.AUDIT, None)):
            name = f'check-{i}.json'
            self.new_review(*opts, filename=name)
            if i == 2:
                self.run_cli(*self.passed, *opts, '--checks', 'check-0.json', failed=True)
            state = self.run_cli(*self.passed, *opts, '--checks', name)
            self.assertEqual(state['current'], expected)
        self.assertEqual(state['status'], 'done')
        self.assertEqual(len({e['stage_id'] for e in state['history']}), 3)
        (self.root / 'check-2.json').unlink()
        self.assertEqual(self.run_cli('recheck')['index'], 2)

    def test_migration_removes_forbidden_future_steps_without_rewriting_history(self):
        goal = '导师，只做文献筛选，未授权下载全文或数据库登录'
        old = dict(supervised=True, file_evidence=True, goal=goal, material='topic',
                   mode='TOP SCI', scoped=True, excluded=[], context=[], history=[], retries=0,
                   index=0, status='active', limit=3,
                   steps=['literature-screening', 'literature-pdf', 'literature-login'])
        for previous in (old, dict(old, requested_operations=['download', 'login'],
                                   features=[], allowed_steps=old['steps'])):
            self.state.write_text(json.dumps(previous))
            before = self.state.read_bytes()
            show = self.run_cli('show')
            self.assertEqual(before, self.state.read_bytes())
            self.assertEqual(show['steps'], ['literature-screening'])
            self.assertEqual(show['requested_operations'], [])
            self.assertTrue({'literature-pdf', 'literature-login'} <= set(show['excluded']))
            self.assertEqual(show['allowed_steps'], ['literature-screening'])
            done = self.run_cli(*self.passed)
            self.assertEqual((done['status'], done['current'], done['retries']), ('done', None, 0))
            self.assertEqual([e['skill'] for e in done['history']], ['literature-screening'])
            self.assertEqual(self.run_cli('show')['steps'], done['steps'])
            self.data.write_text('MAE\n7.9')
            self.assertEqual(self.run_cli('recheck')['current'], 'literature-screening')
            self.data.write_text('MAE\n2.3')

    def test_migration_never_grants_operations_or_certifies_a_forbidden_only_task(self):
        old = p.plan('导师，定量分析，自动调参')
        old.pop('policy_version', None)
        old.update(goal='导师，只做定量分析，等我确认后，再自动调参', file_evidence=True)
        self.state.write_text(json.dumps(old))
        result = self.run_cli('show')
        self.assertFalse(result['requested_operations'])
        self.assertNotIn('codex-autoresearch', [c['name'] for c in result['companions']])
        old.update(goal='导师，未经授权禁止登录数据库', steps=['literature-login'])
        self.state.write_text(json.dumps(old))
        original = self.state.read_bytes()
        result = self.run_cli('show')
        self.assertIsNone(result['current'])
        self.assertNotEqual(result['status'], 'done')
        for action in (self.passed, ['resume', '继续'], ['fail', '返工']):
            self.run_cli(*action, failed=True)
        self.assertEqual(self.state.read_bytes(), original)

    def test_local_uris_are_evidence_including_inherited_approval(self):
        self.run_cli('start', '只做结果验收', '--strict')
        file = self.root / '表 #1.csv'
        file.write_text('MAE=2.3')
        uri = file.resolve().as_uri()
        report = self.root / 'report.md'
        report.write_text(f'[表]({uri}#MAE)')
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.run_cli('review', '--artifact', report.name, '--self-contained', '无外部引用', failed=True)
        self.new_review(*opts)
        file.write_text('MAE=7.9')
        self.run_cli(*self.passed, *opts, '--checks', 'checks.json', failed=True)
        self.new_review(*opts)
        result = self.run_cli(*self.passed, *opts, '--checks', 'checks.json')
        self.assertIn(file.name, result['history'][0]['dependencies'])
        file.write_text('MAE=8.7')
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')
        # Simulate a legacy record that silently dropped a file URI.
        old = json.loads(self.state.read_text())
        old['history'][0]['dependencies'].pop(file.name)
        self.state.write_text(json.dumps(old))
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_uri_destinations_and_workspace_boundary(self):
        self.run_cli('start', '导师，只做结果验收')
        report = self.root / 'report.md'
        report.write_text('[表](file://other.example/share/table.csv)')
        self.run_cli(*self.passed, failed=True)
        with tempfile.TemporaryDirectory() as td:
            external = Path(td).resolve() / '外部数据.csv'
            external.write_text('mae')
            report.write_text(f'[表]({external.as_uri()})')
            self.run_cli(*self.passed, failed=True)
            self.run_cli(*self.passed, '--depends-on', str(external))
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_markdown_blocks_and_math_are_not_link_destinations(self):
        report = self.root / 'report.md'
        ignored = self.root / 'sample.csv'
        ignored.write_text('example')
        report.write_text(
            '观察结果。[^1]\n\n[^1]: 数据仅涵盖两个城市。\n'
            '式子 \\(E[Y](t)=0\\)，$[0,1](x)$。\n'
            '示例 `[示例](missing.csv)` 和 ``sample.csv = "data"``\n'
            '~~~python\ndf["a"](x)\n[table](absent.csv)\n~~~\n'
            '```md\n[r]: fake.csv\nsee sample.csv\n```\n'
            '$$\nE[Y](t)\n$$\n[1]: 2021 年完成验证。\n'
            '链接见脚注。[^2]\n\n[^2]: 来源见[表](results.csv)。')
        self.run_cli('start', '导师，只做结果验收')
        done = self.run_cli(*self.passed)
        self.assertEqual(set(done['history'][0]['dependencies']), {self.data.name})
        ignored.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'done')
        self.data.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_local_reference_destinations_and_code_span_paths(self):
        from evidence import references
        report = self.root / 'report.md'
        uri = (self.root / '表 #1.csv').resolve().as_uri()
        local = uri.replace('file:///', 'file://localhost/')
        for text in (f'<{uri}>', f'![图]({local}#A)', f'[图][r]\n\n[r]: <{uri}> "source"'):
            report.write_text(text)
            self.assertEqual(list(references(report)), [(str((self.root / '表 #1.csv').resolve()), True)])
        report.write_text('列名见 `results.csv`，示例是 `[表](fake.csv)`。')
        self.assertEqual(set(references(report)), {('results.csv', False)})

    def test_auto_revision_migration_honors_history_and_explicit_scope(self):
        goal = '导师，已有初稿，主题是 vegetation response to drought，预审并润色'
        legacy = p.plan('导师，已有初稿，返修并预审', 'draft')
        legacy.pop('policy_version')
        legacy.pop('stage_ids')
        legacy.update(goal=goal, steps=['revision-letter', p.AUDIT], file_evidence=True)
        self.state.write_text(json.dumps(legacy))
        before = self.state.read_bytes()
        result = self.run_cli('show')
        self.assertEqual(result['steps'], [p.AUDIT, 'research-paper-writing', p.AUDIT])
        self.assertEqual(result['previous_steps'], legacy['steps'])
        self.assertEqual(self.state.read_bytes(), before)
        self.state.write_text(json.dumps(dict(legacy, scoped=True, allowed_steps=legacy['steps'])))
        self.assertEqual(self.run_cli('show')['steps'], legacy['steps'])
        legacy.update(status='blocked', history=[dict(action='ask', note='需要意见信')])
        self.state.write_text(json.dumps(legacy))
        self.assertEqual(self.run_cli('show')['status'], 'scope_conflict')
        self.run_cli('answer', '继续', failed=True)

    def test_real_links_survive_currency_and_titles_do_not_create_inputs(self):
        tab = self.root / '留城结果.csv'
        tab.write_text('2.3')
        (self.root / 'fake.csv').write_text('0')
        (self.root / 'report.md').write_text(
            '报价 $20，[表](results.csv "示例 fake.csv") 成本 $40。参见留城结果.csv的数据。')
        self.run_cli('start', '导师，只做结果验收')
        out = self.run_cli(*self.passed)
        self.assertEqual(set(out['history'][0]['dependencies']), {self.data.name, tab.name})
        tab.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_price_and_math_do_not_hide_markdown_dependency(self):
        self.run_cli('start', '只做结果验收', '--strict')
        report = self.root / 'report.md'
        file = self.root / 'my results.csv'
        file.write_text('2.3')
        report.write_text('费用 $100，详见[表](my%20results.csv)，显著性为$p<0.05$。')
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.new_review(*opts)
        file.write_text('7.9')
        self.run_cli(*self.passed, *opts, '--checks', 'checks.json', failed=True)
        self.new_review(*opts)
        out = self.run_cli(*self.passed, *opts, '--checks', 'checks.json')
        self.assertIn(file.name, out['history'][0]['dependencies'])
        file.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_currency_cannot_hide_paths_before_greek_math(self):
        self.run_cli('start', '只做结果验收', '--strict')
        file = self.root / 'my results.csv'
        file.write_text('2.3')
        (self.root / 'report.md').write_text(
            '费用 $100/次，详见[表](my%20results.csv)，显著性为$α<0.05$。')
        args = ['--claim', 'C1', '--depends-on', 'results.csv']
        old = self.new_review(*args)
        file.write_text('7.9')
        self.run_cli(*self.passed, *args, '--checks', 'checks.json', failed=True)
        self.assertNotEqual(self.new_review(*args)['review_id'], old['review_id'])

    def test_currency_cannot_hide_html_resources_before_math(self):
        from evidence import references
        report = self.root / 'report.md'
        report.write_text('费用 $100/次，图见<img src="chart.webp">，按$α$计算。'
                          '单价 $10，表见<a href="raw%20data">文件</a>，取值$x$。')
        self.assertEqual(set(references(report)), {('chart.webp', True), ('raw data', True)})

    def test_container_references_bind_before_and_after_approval(self):
        data = self.root / 'my results.csv'
        data.write_text('MAE=2.3')
        (self.root / 'report.md').write_text('1. 原始数据见[表][raw]。\n\n    [raw]: my%20results.csv\n')
        self.run_cli('start', '导师，只做结果验收', '--strict')
        self.run_cli('review', '--artifact', 'report.md', '--self-contained', '不含引用', failed=True)
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        old = self.new_review(*opts)
        data.write_text('MAE=7.9')
        self.run_cli(*self.passed, *opts, '--checks', 'checks.json', failed=True)
        self.assertNotEqual(old['review_id'], self.new_review(*opts)['review_id'])
        done = self.run_cli(*self.passed, *opts, '--checks', 'checks.json')
        self.assertIn(data.name, done['history'][0]['dependencies'])
        data.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_rendered_destinations_are_bound_once(self):
        from evidence import references
        report = self.root / 'report.md'
        for markup, name in (
                ('[数据](R&amp;D.csv)', 'R&D.csv'), ('[数据](a&#32;b.csv)', 'a b.csv'),
                (r'[数据](run\_1.csv)', 'run_1.csv'), (r'[数据](A\&B.csv)', 'A&B.csv'),
                ('[数据](A%26amp%3BB.csv)', 'A&amp;B.csv'), ('[数据](a%2523b.csv#fig)', 'a%23b.csv'),
                ('1. 结果[表][src]\n\n    [src]: my%20results.csv "Sample"', 'my results.csv'),
                ('> 1. [表][s]\n>\n>     [s]: my%20results.csv', 'my results.csv'),
                ('[数据][src]\n\n[src]: data%20set.csv "second \\"quote\\" title"', 'data set.csv'),
                ('[表](\n   <my results.csv>\n)', 'my results.csv')):
            with self.subTest(markup=markup):
                report.write_text(markup)
                self.assertEqual(list(references(report)), [(name, True)])

    def test_rendered_link_cannot_be_replaced_by_raw_spelling(self):
        real = self.root / 'R&D.csv'
        real.write_text('2.3')
        (self.root / 'R&amp;D.csv').write_text('unrelated')
        (self.root / 'report.md').write_text('来源[表](R&amp;D.csv)')
        self.run_cli('start', '导师，只做结果验收')
        out = self.run_cli(*self.passed)
        self.assertEqual(set(out['history'][0]['dependencies']), {real.name})
        real.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_v1_list_scope_migration_is_read_only_until_accepted(self):
        for heading in ('禁止以下操作：', '审稿人原话：'):
            old = p.plan('导师，只做文献筛选，登录数据库，下载全文，自动调参')
            old.update(policy_version=1, file_evidence=True, retries=1,
                       goal='导师，只做文献筛选，' + heading + '\n登录数据库\n下载全文\n自动调参')
            initial_id = old['stage_ids'][old['steps'].index('literature-screening')]
            self.state.write_text(json.dumps(old))
            before = self.state.read_bytes()
            shown = self.run_cli('show')
            self.assertEqual(self.state.read_bytes(), before)
            self.assertEqual(shown['steps'], ['literature-screening'])
            self.assertEqual(shown['stage_ids'], [initial_id])
            self.assertEqual(shown['requested_operations'], [])
            self.assertEqual(shown['allowed_steps'], shown['steps'])
            done = self.run_cli(*self.passed)
            self.assertEqual((done['status'], done['retries']), ('done', 1))
            self.assertEqual(done['history'][0]['stage_id'], initial_id)
            self.assertGreater(json.loads(self.state.read_text())['policy_version'], 1)

    def test_dollar_literal_keeps_same_line_links_in_multiline_paragraphs(self):
        from evidence import references
        report = self.root / 'report.md'
        for trailing in ('', '，显著性为$α<0.05$。'):
            report.write_text('费用 $20/次，详见[表](my%20results.csv)' + trailing
                              + '\n第二次对照[图](demo.csv)在下方\n下一行')
            self.assertEqual(list(references(report)), [('my results.csv', True), ('demo.csv', True)])

    def test_v1_background_does_not_leave_an_implicit_analysis_stage(self):
        old = p.plan('导师，已有初稿，预审并润色，登录数据库，下载全文，自动调参')
        old.update(policy_version=1, file_evidence=True,
                   goal='导师，已有初稿，预审并润色，审稿人原话：增加说明，登录数据库，下载全文，自动调参')
        self.state.write_text(json.dumps(old))
        show = self.run_cli('show')
        self.assertEqual(show['steps'], [p.AUDIT, 'research-paper-writing', p.AUDIT])
        self.assertEqual(show['requested_operations'], [])
        old['goal'] = '导师，已有初稿，预审并润色，做定量分析，禁止以下操作：\n登录数据库\n下载全文\n自动调参'
        self.state.write_text(json.dumps(old))
        show = self.run_cli('show')
        self.assertIn('quantitative-methods', show['steps'])
        self.assertEqual(show['requested_operations'], [])
        self.assertNotIn('literature-pdf', show['steps'])

    def test_unversioned_routes_do_not_keep_steps_from_quoted_requests(self):
        for context in ('禁止以下操作：\n登录数据库\n下载全文\n自动调参',
                        '审稿人原话：请增加检索来源，登录数据库，下载全文，自动调参'):
            with self.subTest(context=context):
                old = dict(supervised=True, file_evidence=True, goal='导师，只做文献筛选，' + context,
                           material='topic', mode='TOP SCI', context=[], scoped=True, excluded=[],
                           history=[], retries=0, index=0, status='active', limit=3,
                           steps=['literature-screening', 'literature-pdf', 'quantitative-methods'])
                self.state.write_text(json.dumps(old))
                before = self.state.read_bytes()
                shown = self.run_cli('show')
                self.assertEqual(self.state.read_bytes(), before)
                self.assertEqual(shown['steps'], ['literature-screening'])
                self.assertEqual(shown['requested_operations'], [])
                self.assertEqual(self.run_cli(*self.passed)['status'], 'done')

    def test_v2_restricted_items_removed_on_resume(self):
        old = p.plan('导师，只做文献筛选，登录数据库，下载全文，自动调参，请修改摘要')
        old.update(policy_version=2, file_evidence=True, retries=1,
                   goal='导师，只做文献筛选，禁止以下操作：\n- 请修改摘要\n- 登录数据库\n- 下载全文\n- 自动调参')
        self.state.write_text(json.dumps(old))
        original = self.state.read_bytes()
        show = self.run_cli('show')
        self.assertEqual(original, self.state.read_bytes())
        self.assertEqual(show['requested_operations'], [])
        self.assertEqual(show['allowed_steps'], ['literature-screening'])
        self.assertEqual(show['steps'], show['allowed_steps'])
        self.assertEqual(show['stage_ids'], [old['steps'].index('literature-screening')])
        blocked = self.run_cli('fail', '核验', '--to', 'quantitative-methods')
        self.assertEqual((blocked['status'], blocked['retries']), ('blocked', 1))
        self.assertEqual(blocked['companions'], [])

    def test_html_dependencies_bind_strict_review_and_old_history(self):
        self.run_cli('start', '导师，只做结果验收', '--strict')
        image = self.root / 'plot #1.png'
        image.write_bytes(b'original')
        linked = self.root / 'R&D.md'
        linked.write_text('图见 <img SRC="plot%20%231.png#one" width="480">')
        (self.root / 'report.md').write_text('来源见 <a href="R&amp;D.md">观测</a>。')
        self.run_cli('review', '--artifact', 'report.md', '--self-contained', '无外部输入', failed=True)
        args = ['--claim', 'C1', '--depends-on', 'results.csv']
        old = self.new_review(*args)
        image.write_bytes(b'changed')
        self.run_cli(*self.passed, *args, '--checks', 'checks.json', failed=True)
        self.assertNotEqual(old['review_id'], self.new_review(*args)['review_id'])
        done = self.run_cli(*self.passed, *args, '--checks', 'checks.json')
        deps = done['history'][0]['dependencies']
        self.assertTrue({image.name, linked.name} <= deps.keys())
        image.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')
        old = json.loads(self.state.read_bytes())
        for name in [image.name, linked.name]:
            old['history'][0]['dependencies'].pop(name)
        self.state.write_text(json.dumps(old))
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')

    def test_html_resources_are_resolved_without_rendering_or_fetching(self):
        from evidence import references
        report = self.root / 'report.md'
        report.write_text('示例 `<img src="not.png">`\n\n'
                          '~~~html\n<a href="ignore.pdf">example</a>\n~~~\n\n'
                          '<figure><picture><source srcset="a.png 1x, b.png 2x">'
                          '<img src="plot.png" alt="not.csv"></picture></figure>\n\n'
                          '<!-- <a href="not.csv">x</a> -->\n\n'
                          '<a href="https://example.org/e.csv">网络</a>\n'
                          '<img src="data:image/png;base64,AAAA">\n'
                          '<a href="#local">页内</a>\n'
                          '<a href="R&amp;D.csv?ref=1#A">表格</a>\n'
                          '<img src="file:///data%20dir/test.png">')
        self.assertEqual(set(references(report)),
                         {(n, True) for n in ('plot.png', 'a.png', 'b.png', 'R&D.csv', '/data dir/test.png')})
        self.run_cli('start', '导师，只做结果验收')
        report.write_text('<img src="file://remote.example/plot.png">')
        self.run_cli(*self.passed, failed=True)
        report.write_text('<base href="sub/"><img src="results.csv">')
        self.run_cli(*self.passed, failed=True)

    def test_v2_background_cannot_leave_a_writing_step(self):
        old = p.plan('导师，只做文献筛选，修改摘要')
        old.update(policy_version=2, file_evidence=True,
                   goal='导师，只做文献筛选，审稿人原话：\n1. 只修改摘要\n2. 不用登录数据库')
        self.state.write_text(json.dumps(old))
        shown = self.run_cli('show')
        self.assertEqual(shown['steps'], ['literature-screening'])
        self.assertNotIn('修改摘要', shown['intent'])
        self.assertEqual(self.run_cli(*self.passed)['status'], 'done')

    def test_legacy_scope_replays_clean_intent_and_preserves_identity(self):
        state = dict(supervised=True, file_evidence=True, material='topic', mode='TOP SCI',
                     goal='导师，只做文献筛选，审稿人原话：核查引用，修改摘要', context=[],
                     steps=['literature-search-loop', 'literature-screening', 'research-paper-writing'],
                     scoped=True, excluded=[], index=0, status='active', retries=1, limit=3, history=[])
        self.state.write_text(json.dumps(state))
        original = self.state.read_bytes()
        projected = self.run_cli('show')
        self.assertEqual(projected['steps'], ['literature-screening'])
        self.assertEqual(projected['stage_ids'], [1])
        self.assertEqual(projected['allowed_steps'], projected['steps'])
        self.assertEqual(self.state.read_bytes(), original)
        self.assertEqual(self.run_cli(*self.passed)['retries'], 1)
        for version in (2, 3):
            old = p.plan('导师，已有初稿，预审，只修改摘要', 'draft')
            old.update(policy_version=version, file_evidence=True,
                       goal='导师，已有初稿，预审，审稿人原话：\n- 只修改摘要')
            self.state.write_text(json.dumps(old))
            show = self.run_cli('show')
            self.assertEqual(show['steps'], [p.AUDIT])
            self.assertNotIn('修改摘要', show['intent'])
            self.assertNotIn(show['stage_ids'][0], old['stage_ids'])
            self.assertEqual(self.run_cli(*self.passed)['history'][0]['skill'], p.AUDIT)
            old.update(status='blocked', history=[dict(action='ask', note='是否继续？')])
            self.state.write_text(json.dumps(old))
            self.assertEqual(self.run_cli('show')['status'], 'scope_conflict')
            self.run_cli('answer', '继续', failed=True)

    def test_earlier_pass_must_not_overwrite_a_concurrent_author_decision(self):
        self.run_cli('start', '导师，只做结果验收', '--strict')
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.new_review(*opts)
        # Pause one writer after verification. Let a second real CLI publish
        # a decision before the first writer tries to publish its old state.
        code = """
import sys
sys.path.insert(0, sys.argv.pop(1))
import paper_loop as loop
real_display = loop.display
def pause(*args):
    result = real_display(*args)
    print('ready', flush=True)
    input()
    return result
loop.display = pause
loop.main()
"""
        with subprocess.Popen([sys.executable, '-B', '-c', code, str(Path(p.__file__).parent),
                               str(self.state), *self.passed, *opts, '--checks', 'checks.json'],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True) as writer:
            self.assertEqual(writer.stdout.readline().strip(), 'ready')
            self.run_cli('ask', '作者需确认样本范围')
            saved = self.state.read_bytes()
            _, error = writer.communicate('\n', timeout=15)
            self.assertNotEqual(writer.returncode, 0, error)
        self.assertEqual(saved, self.state.read_bytes())
        self.assertEqual(self.run_cli('show')['status'], 'blocked')


    def test_markdown_variants_nested_footnotes_html_and_entities(self):
        from evidence import references
        report = self.root / 'report.md'
        body = ('正文[^1]\n\n[^1]: 见来源。\n\n    数据见[表](my%20results.csv)。\n\n'
                '    <img src="photo.webp" alt="p < 0.05">\n\n'
                '    ~~~html\n    <img src="fake.png">\n    ~~~\n\n'
                '        [code](ignored.csv)\n\n'
                '费用 $10/次，图见<img src="chart.webp" alt="p < 0.05">，按$α$计算。\n\n'
                '[原文](R&copycat;.csv) [版权](R&copy;.csv) [采样](a&#37;23b.csv#P)\n\n'
                '~~~\n[^2]: fake\n\n    [ignored](ignore.csv)\n~~~')
        report.write_text(body)
        expected = {'my results.csv', 'photo.webp', 'chart.webp', 'R&copycat;.csv', 'R©.csv', 'a#b.csv'}
        self.assertEqual({name for name, required in references(report) if required}, expected)
        for name in expected | {'R©cat;.csv'}:
            (self.root / name).write_text('initial')
        self.run_cli('start', '只做结果验收', '--strict')
        for ext in ('md', 'markdown'):
            name = 'appendix.' + ext
            (self.root / name).write_text(body)
            report.write_text('[附件](' + name + ')')
            args = ['--depends-on', name, '--claim', 'C1']
            self.run_cli('review', '--artifact', 'report.md', '--self-contained', '独立', failed=True)
            for changed in ('my results.csv', 'photo.webp', 'chart.webp', 'R&copycat;.csv'):
                target = self.root / changed
                old = self.new_review(*args)
                target.write_text('revised')
                self.run_cli(*self.passed, *args, '--checks', 'checks.json', failed=True)
                self.assertNotEqual(old['review_id'], self.new_review(*args)['review_id'])
                target.write_text('initial')
        self.new_review(*args)
        approved = self.run_cli(*self.passed, *args, '--checks', 'checks.json')
        deps = approved['history'][0]['dependencies']
        self.assertTrue(expected <= deps.keys())
        self.assertNotIn('R©cat;.csv', deps)
        for changed in expected:
            target = self.root / changed
            target.unlink()
            self.assertEqual(self.run_cli('show')['status'], 'needs_review')
            target.write_text('initial')
        self.assertEqual(self.run_cli('show')['status'], 'done')

    def test_supported_report_extensions_enforce_self_contained(self):
        self.run_cli('start', '只做结果验收', '--strict')
        for ext in ('md', 'MARKDOWN', 'mdown', 'mkdn', 'mkd', 'qmd', 'Rmd', 'txt'):
            with self.subTest(ext=ext):
                name = 'standalone.' + ext
                (self.root / name).write_text('[表](results.csv)')
                self.run_cli('review', '--artifact', name, '--self-contained', '不含引用', failed=True)

    def test_v4_unconfirmed_tail_stops_before_any_write(self):
        for goal in ('导师，禁止以下操作：\n登录数据库\n请修改摘要',
                     '导师，审稿人原话：请核对“表1”，只修改摘要'):
            state = p.plan('导师，只修改摘要')
            state.update(goal=goal, policy_version=4, retries=1, file_evidence=True)
            self.state.write_text(json.dumps(state))
            saved = self.state.read_bytes()
            view = self.run_cli('show')
            self.assertEqual(view['status'], 'scope_conflict')
            self.assertIsNone(view['current'])
            self.assertFalse(view['companions'])
            self.assertEqual(view['retries'], 1)
            self.run_cli(*self.passed, failed=True)
            self.assertEqual(self.state.read_bytes(), saved)

    def test_legacy_implicit_writing_is_removed_on_resume(self):
        for version in (2, 4, 5):
            for intent in ('只写结果', '只写方法', '只做结果', '只写引言'):
                with self.subTest(version=version, intent=intent):
                    old = p.plan('导师，已有初稿，预审，' + intent, 'draft')
                    self.assertEqual(old['steps'], ['research-paper-writing'])
                    if version == 2:
                        old.pop('only', None)
                    old.update(policy_version=version, file_evidence=True, retries=1,
                               goal='导师，已有初稿，预审，审稿人原话：\n- ' + intent)
                    self.state.write_text(json.dumps(old))
                    initial = self.state.read_bytes()
                    view = self.run_cli('show')
                    self.assertEqual(view['steps'], [p.AUDIT])
                    self.assertEqual(view['allowed_steps'], [p.AUDIT])
                    self.assertEqual(self.state.read_bytes(), initial)
                    self.assertEqual(view['retries'], 1)
                    self.assertNotIn(view['stage_ids'][0], old['stage_ids'])
                    done = self.run_cli(*self.passed)
                    self.assertEqual(done['history'][0]['skill'], p.AUDIT)

    def test_html_attribute_entities_bind_exact_targets(self):
        from evidence import references
        real = self.root / 'R&copycat;.csv'
        decoy = self.root / 'R©cat;.csv'
        for f in (real, decoy):
            f.write_text('initial')
        report = self.root / 'report.md'
        report.write_text('摘要[^1]\n\n[^1]: 说明。\n\n    <img src="R&copycat;.csv">')
        self.run_cli('start', '只做结果验收', '--strict')
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        previous = self.new_review(*opts)
        real.write_text('changed')
        self.run_cli(*self.passed, *opts, '--checks', 'checks.json', failed=True)
        self.assertNotEqual(previous['review_id'], self.new_review(*opts)['review_id'])
        completed = self.run_cli(*self.passed, *opts, '--checks', 'checks.json')
        self.assertIn(real.name, completed['history'][0]['dependencies'])
        self.assertNotIn(decoy.name, completed['history'][0]['dependencies'])
        decoy.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'done')
        real.unlink()
        self.assertEqual(self.run_cli('show')['status'], 'needs_review')
        report.write_text('<a href="R&amp;D.csv">data</a>\n<img srcset="R&copycat;.csv 1x, R&copy;.csv 2x">'
                          '\n<img src="a&#37;23b.png"><a href="R&amp;copy;.csv">text</a>')
        self.assertEqual({n for n, explicit in references(report) if explicit},
                         {'R&D.csv', 'R&copycat;.csv', 'R©.csv', 'a#b.png', 'R&copy;.csv'})

    def test_pass_revalidates_evidence_after_lock_wait(self):
        self.run_cli('start', '导师，只做结果验收', '--strict')
        opts = ['--claim', 'C1', '--depends-on', 'results.csv']
        self.new_review(*opts)
        original = self.state.read_bytes()
        # Synchronize at the real publication lock after the candidate has
        # been staged. The parent process holds the lock while changing data.
        code = """
import sys
sys.path.insert(0, sys.argv.pop(1))
import paper_loop as loop
acquire = loop.publication_lock
def announced(path):
    print('locking', flush=True)
    return acquire(path)
loop.publication_lock = announced
loop.main()
"""
        cmd = [sys.executable, '-B', '-c', code, str(Path(p.__file__).parent), str(self.state),
               *self.passed, *opts, '--checks', 'checks.json']
        for name in ('results.csv', 'report.md', 'checks.json'):
            with self.subTest(name=name):
                file = self.root / name
                data = file.read_bytes()
                with p.publication_lock(self.state):
                    writer = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                    self.assertEqual(writer.stdout.readline().strip(), 'locking')
                    file.write_bytes(data + b'\nlate change')
                with writer:
                    out, err = writer.communicate(timeout=15)
                file.write_bytes(data)
                self.assertNotEqual(writer.returncode, 0, out[:100] + err)
                self.assertEqual(self.state.read_bytes(), original)
        self.assertEqual(self.run_cli(*self.passed, *opts, '--checks', 'checks.json')['status'], 'done')

    def test_already_normalized_intent_does_not_hide_a_displaced_stage(self):
        goal = '导师，已有初稿，预审，审稿人原话：\n- 只写结果'
        for had_only_field in (False, True):
            old = p.plan('导师，已有初稿，预审，只写结果', 'draft')
            old.update(goal=goal, policy_version=5, file_evidence=True, status='blocked',
                       intent=p.plan(goal)['intent'], reason='现稿诊断', deliverable=None,
                       history=[dict(action='ask', note='确认任务范围', index=0, stage_id=0)])
            if not had_only_field:
                old.pop('only')
            self.state.write_text(json.dumps(old))
            saved = self.state.read_bytes()
            view = self.run_cli('show')
            self.assertEqual(view['status'], 'scope_conflict')
            self.assertEqual(view['history'], old['history'])
            self.assertIsNone(view['current'])
            self.run_cli('answer', '继续', failed=True)
            self.assertEqual(self.state.read_bytes(), saved)
        explicit = p.plan(goal, 'draft', only=['research-paper-writing', p.AUDIT])
        explicit['policy_version'] = 5
        self.assertEqual(p.reconcile_policy(explicit)['steps'], explicit['steps'])
