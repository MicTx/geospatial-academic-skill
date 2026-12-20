"""Exercise the same state files and CLI as a host, including a second session."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import paper_loop as p


class Evidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / 'run.json'

    def cli(self, *args, error=None):
        cmd = [sys.executable, '-B', p.__file__, str(self.state), *args]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def accept(self, name, **kwargs):
        return self.cli('pass', '逐项与原始表核对', '--artifact', name,
                        '--challenge', '逐城拆分，未检验新城市', **kwargs)

    def test_missing_empty_and_changed(self):
        self.cli('start', '导师 只做预审')
        path = self.root / 'review.md'
        before = self.state.read_bytes()
        self.accept(path.name, error='No such file')
        path.write_text('  ')
        self.accept(path.name, error='空')
        self.assertEqual(before, self.state.read_bytes())
        path.write_text('仅支持城内预测')
        self.assertEqual(self.accept('review.md#结论')['status'], 'done')
        path.write_text('换了数据版本')
        self.assertEqual(self.cli('show')['supervisor']['stale'][0]['skill'], p.AUDIT)
        self.assertEqual(self.cli('recheck')['current'], p.AUDIT)
        self.assertEqual(self.accept(path.name)['supervisor']['stale'], [])
        path.unlink()
        self.assertTrue(self.cli('show')['supervisor']['stale'])

    def test_revision_chain(self):
        self.cli('start', '导师 中文核心 回复审稿 全流程')
        reply = self.root / 'reply.md'
        reply.write_text('R1 已将因果结论改为相关性，见第2段')
        self.accept(reply.name)
        review = self.root / 'review.md'
        review.write_text('复查第2段，措辞已收窄')
        self.accept(review.name)
        reply.write_text('R1 修订定位改为第3段')
        self.accept(review.name, error='recheck')
        card = self.cli('recheck')['supervisor']
        self.assertEqual(card['accepted'], [])
        self.assertEqual(card['skill'], 'revision-letter')
        self.assertEqual(self.accept(reply.name)['current'], p.AUDIT)
        self.assertEqual(self.accept(review.name)['current'], 'journal-templates')

    def test_two_complete_handoffs(self):
        # Synthetic exercise only. The CLI validates provenance, not scientific merit.
        for mode, goal, question, answer, finding in [
            ('TOP SCI', '导师 SCI research paper 全流程', '部署时是否有目标城标签？',
             '无标签，主分析采用留城验证', 'Held-out MAE: 2.3 vs 2.2 °C.'),
            ('中文核心', '导师 中文核心 热岛综述全流程', '是否分开测量结局？',
             '地表温度单列，不替代热舒适', '3 份报告对应 2 项研究，不能合并。'),
        ]:
            self.state = self.root / (mode + '.json')
            s = self.cli('start', goal)
            self.assertEqual(s['mode'], mode)
            self.cli('ask', question)
            s = self.cli('answer', answer)
            steps = s['steps']
            for index, skill in enumerate(steps):
                self.assertEqual(s['supervisor']['skill'], skill)
                self.assertEqual(s['supervisor']['decisions'][0]['answer'], answer)
                file = self.root / f'{mode}-{index}.md'
                file.write_text(f"{skill} 练习记录\n{answer}\n{finding}")
                s = self.cli('pass', '模拟交接', '--artifact', file.name,
                             '--challenge', s['supervisor']['challenge'] + answer)
            self.assertEqual(s['status'], 'done')
            self.assertEqual(len(s['supervisor']['accepted']), len(steps))
            index = steps.index('literature-screening')
            (self.root / f'{mode}-{index}.md').write_text('筛选记录新增反例')
            self.assertEqual(self.cli('show')['supervisor']['status'], 'needs_review')
            card = self.cli('recheck')['supervisor']
            self.assertEqual(card['skill'], 'literature-screening')
            self.assertEqual(len(card['accepted']), index)

    def test_cases(self):
        cases = (p.ROOT / 'SUPERVISOR-CASES.md').read_text()
        for term in ('Abstract', 'Methods', 'Results', 'Discussion', 'R1', '纳入', '排除', '作者'):
            self.assertIn(term, cases)
        for goal, expected in [('导师 中文核心 城市热岛综述全流程', 'review-paper-writing'),
                               ('导师 SCI urban heat research paper', 'research-paper-writing')]:
            s = self.cli('plan', goal)
            self.assertIn(expected, s['steps'])
            self.assertFalse(self.state.exists())


if __name__ == '__main__':
    unittest.main()
