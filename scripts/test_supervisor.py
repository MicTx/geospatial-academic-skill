import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import paper_loop as p


class Supervisor(unittest.TestCase):
    def test_paths(self):
        for goal, mode, writer in [
            ('导师带我写中文学术论文', '中文核心', 'research-paper-writing'),
            ('supervisor systematic review', 'TOP SCI', 'review-paper-writing'),
            ('导师 中文系统综述全流程', '中文核心', 'review-paper-writing'),
            ('导师 SCI论文全流程', 'TOP SCI', 'research-paper-writing'),
        ]:
            s = p.plan(goal)
            self.assertEqual(s['mode'], mode)
            self.assertIn(writer, s['steps'])
            self.assertEqual(s['steps'][-1], 'journal-templates')
            while s['status'] == 'active':
                card = p.brief(s)
                self.assertTrue(card['challenge'])
                self.assertIn(mode, card['standard'])
                self.assertRaises(ValueError, p.advance, s, 'pass', '完成')
                p.advance(s, 'pass', '已核对', artifact='v1#3', challenge='检查反例表2')
            self.assertEqual(p.brief(s)['status'], 'done')
            self.assertEqual(len(p.brief(s)['accepted']), len(s['steps']))

    def test_scope_and_legacy(self):
        s = p.plan('导师只做预审')
        self.assertEqual(s['steps'], [p.AUDIT])
        s.pop('supervised', None)
        p.advance(s, 'pass', '旧版核验记录')
        self.assertIsNone(p.brief(s))
        self.assertEqual(set(p.GUIDANCE), set(p.TRIGGERS))
        for entry in ['SKILL.md', 'AGENTS.md', 'AGENT.md', 'README.md']:
            self.assertIn('SUPERVISOR.md', (p.ROOT / entry).read_text())
        self.assertTrue((p.ROOT / 'SUPERVISOR.md').is_file())

    def test_language_and_material(self):
        s = p.plan('导师 用中文讨论SCI论文', 'results')
        self.assertEqual(s['mode'], 'TOP SCI')
        self.assertNotIn('data-acquisition', s['steps'])
        self.assertIn('review-paper-writing', p.plan('导师 中文综述')['steps'])
        self.assertEqual(p.plan('导师 已有初稿，预审')['steps'], [p.AUDIT])
        self.assertEqual(p.plan('导师 只写摘要')['steps'], ['research-paper-writing'])
        p.advance(s, 'block', '缺输出表')
        self.assertRaises(ValueError, p.advance, s, 'answer', '替代')
        p.advance(s, 'resume', '收到输出表')
        self.assertEqual(p.brief(s)['status'], 'active')

    def test_writing_handoff(self):
        for goal, expected in [('已有结果，只做15步写作提纲，不写正文', '1–12'),
                               ('已有结果，按15步写作法，先别写正文', '1–12'),
                               ('已有初稿，只检查 Methods 与 Results 是否对应', '缺口'),
                               ('已有初稿，预审并润色', '保留原有结构'),
                               ('已有初稿，只写摘要', '指定'),
                               ('已有结果，按十五步法写论文', '13–15')]:
            with self.subTest(goal=goal):
                state = p.plan('导师 ' + goal)
                while state['steps'][state['index']] != 'research-paper-writing':
                    p.advance(state, 'pass', '演练', artifact='前序记录', challenge='反查')
                card = p.brief(state)
                self.assertIn(expected, card['task'])
                guide = p.ROOT / card['guide']
                self.assertTrue(guide.is_file())
                self.assertIn('10.1371/journal.pcbi.1013505', guide.read_text())
                if state['scoped']:
                    self.assertNotIn('最后写摘要', card['task'])
                p.advance(state, 'block', '缺少原始结果')
                self.assertNotIn('guide', p.brief(state))
                p.advance(state, 'resume', '收到原始结果')
                self.assertEqual(p.brief(state), card)

    def test_author_and_rework(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'state.json'
            def run(*args):
                return json.loads(subprocess.check_output(
                    [sys.executable, '-B', p.__file__, str(path), *args]))['supervisor']
            run('start', '导师指导返修', '--material', 'reviews')
            run('ask', 'R1 是否允许披露样区？')
            self.assertIn('R1', run('show')['pending'])
            before = path.read_bytes()
            with self.assertRaises(ValueError):
                p.advance(json.loads(before), 'resume', '自行决定')
            self.assertEqual(run('answer', '作者要求脱敏')['skill'], 'revision-letter')
            (path.parent / '回复v1').write_text('R1 样区脱敏，地图已复核')
            card = run('pass', 'R1行号一致', '--artifact', '回复v1#R1', '--challenge', '核查地图脱敏')
            self.assertEqual(card['skill'], p.AUDIT)
            card = run('fail', '回复遗漏')
            self.assertEqual(card['accepted'], [])
            self.assertEqual(card['skill'], 'revision-letter')
            self.assertIn('脱敏', card['decisions'][0]['answer'])


if __name__ == '__main__':
    unittest.main()
