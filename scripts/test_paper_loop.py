import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import paper_loop as p


class Routing(unittest.TestCase):
    def test_catalog(self):
        for skill, words in p.TRIGGERS.items():
            self.assertIn(skill, p.plan(words.split('|')[0])['steps'])
            for name in ('SKILL.md', 'rules.md'):
                self.assertTrue((p.ROOT / p.directory(skill) / name).is_file(), skill)
        self.assertEqual(len(p.TRIGGERS), 34)
        self.assertIn('id="paper-loop"', (p.ROOT / 'AGENT.md').read_text())
        for entry in ('SKILL.md', 'AGENTS.md'):
            self.assertIn('AGENT.md#paper-loop', (p.ROOT / entry).read_text())

    def test_routes(self):
        review = p.plan('遥感系统综述 全流程 中文核心')
        self.assertIn('remote-sensing', review['context'])
        self.assertEqual(review['mode'], '中文核心')
        self.assertIn('literature-screening', review['steps'])
        self.assertNotIn('experimental-design', review['steps'])
        self.assertNotIn('causal-inference', p.plan('写论文')['steps'])
        self.assertIn('causal-inference', p.plan('因果推断论文 全流程')['steps'])
        self.assertEqual(p.plan('遥感论文只做文献去重')['steps'], ['literature-deduplication'])
        self.assertEqual(p.plan('写综述', 'reviews')['steps'][0], 'revision-letter')
        self.assertEqual(p.plan('写论文', 'draft')['steps'][0], 'top-journal-analysis')
        self.assertEqual(p.plan('拒稿后转投', 'reviews')['steps'][0], 'rejection-strategy')
        self.assertRaises(ValueError, p.plan, '你好')

    def test_natural_requests(self):
        for goal, expected in [
            ('找一些关于土地利用变化的文献', 'literature-search-loop'),
            ('帮我设计一个关于城市绿地的实验', 'experimental-design'),
            ('已有初稿，只写摘要', 'research-paper-writing'),
            ('有审稿意见，只核查引用', 'literature-search-loop'),
            ('已有初稿，帮我预审', p.AUDIT),
            ('只做空间分析写作', 'spatial-analysis')]:
            with self.subTest(goal=goal):
                self.assertEqual(p.plan(goal)['steps'], [expected])

    def test_material_and_scope(self):
        s = p.plan('已有结果，写论文，不做因果推断，不要导出Word')
        self.assertEqual(s['material'], 'results')
        for skill in ('data-acquisition', 'experimental-design', 'causal-inference', 'results-export'):
            self.assertNotIn(skill, s['steps'])
        self.assertEqual(p.plan('已有初稿，预审并润色')['steps'],
                         [p.AUDIT, 'research-paper-writing', p.AUDIT])
        self.assertEqual(p.plan('已有初稿，写论文', 'reviews')['steps'][0], 'revision-letter')
        self.assertNotIn('codex-autoresearch', [c['name'] for c in
                         p.companions(p.plan('定量分析，不做自主实验'))])
        self.assertRaises(ValueError, p.plan, '不要写论文')
        self.assertRaises(ValueError, p.plan, '遥感，只做未知工作')

    def test_dependencies(self):
        s = p.plan('遥感系统综述和荟萃分析，导出Word')
        self.assertLess(s['steps'].index('quantitative-methods'), s['steps'].index('review-paper-writing'))
        self.assertNotIn('data-acquisition', s['steps'])
        self.assertEqual(s['steps'][-1], 'results-export')
        self.assertEqual(p.plan('筛选文献，文献去重，找文献')['steps'],
                         ['literature-search-loop', 'literature-deduplication', 'literature-screening'])
        s = p.plan('回复审稿，补充空间分析并画图')
        self.assertEqual(s['steps'][:3], ['gis-spatial-analysis', 'tools-integration', 'revision-letter'])

    def test_quantitative_validation_routes(self):
        controls = 'planted-truth'
        gate = 'acceptance-gate'
        for goal, expected in [('导师 DEM 只做合成真值对照', controls),
                               ('已有结果，只做结果验收', gate),
                               ('only use planted-truth', controls),
                               ('run an acceptance gate', gate)]:
            with self.subTest(goal=goal):
                state = p.plan(goal)
                self.assertEqual(state['steps'], [expected])
                if state['supervised']:
                    self.assertEqual(p.brief(state)['skill'], expected)

        steps = p.plan('写遥感论文全流程，合成真值对照和结果验收')['steps']
        ordered = ['experimental-design', controls, 'quantitative-methods', 'results-analysis', gate]
        self.assertEqual([step for step in steps if step in ordered], ordered)
        for goal in ('写遥感论文全流程', '写遥感系统综述全流程',
                     '写论文全流程，不做合成真值和结果验收'):
            self.assertTrue({controls, gate}.isdisjoint(p.plan(goal)['steps']), goal)
        review = p.plan('写系统综述，荟萃分析、合成真值和结果验收')['steps']
        self.assertLess(review.index(controls), review.index('quantitative-methods'))
        self.assertLess(review.index('quantitative-methods'), review.index(gate))

    def test_repair_from_findings(self):
        s = p.plan('预审')
        p.advance(s, 'fail', 'R2 缺跨区验证')
        self.assertEqual(s['steps'], ['quantitative-methods', p.AUDIT])
        p.advance(s, 'pass', '验证表 3')
        p.advance(s, 'fail', '引用不符', 'literature-pdf')
        self.assertEqual(s['steps'][s['index']], 'literature-pdf')
        self.assertEqual(s['history'][-1]['target'], 'literature-pdf')

    def test_companions(self):
        cases = [('核查引用', 'academic-research-suite'),
                 ('回复审稿', 'research-writing-skill'),
                 ('MATLAB', 'scientific-toolkit-skill'),
                 ('答辩PPT', 'office-academic-skill'),
                 ('自主实验', 'codex-autoresearch')]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for goal, name in cases:
                state = p.plan(goal)
                result = p.companions(state, root)[-1]
                self.assertEqual(result['name'], name)
                self.assertFalse(result['installed'])
                self.assertEqual(result['requires_git_authorization'], goal == '自主实验')
                (root / name).mkdir()
                (root / name / 'SKILL.md').touch()
                self.assertTrue(p.companions(state, root)[-1]['installed'])
                while state['status'] == 'active':
                    p.advance(state, 'pass', '核验记录')
                self.assertEqual(p.companions(state, root), [])

    def test_companion_reroute(self):
        s = p.plan('回复审稿 loop 并导出 Word', 'reviews')
        self.assertEqual(s['steps'][-1], 'results-export')
        p.advance(s, 'fail', '缺基线', 'quantitative-methods')
        self.assertEqual([c['name'] for c in p.companions(s)], ['scientific-toolkit-skill'])
        p.advance(s, 'pass', '表 1')
        self.assertEqual(p.companions(s)[0]['name'], 'research-writing-skill')
        p.advance(s, 'pass', '回复信第2页')
        self.assertEqual(p.companions(s)[0]['name'], 'academic-research-suite')
        p.advance(s, 'pass', '审核记录')
        self.assertEqual(p.companions(s)[0]['name'], 'office-academic-skill')
        self.assertEqual(p.companions(p.plan('导出 BibTeX')), [])
        self.assertEqual(p.companions(p.plan('生成Word文档'))[0]['name'], 'office-academic-skill')

    def test_revision(self):
        s = p.plan('回复审稿 全流程', 'reviews')
        p.advance(s, 'fail', 'R2 缺跨区验证', 'quantitative-methods')
        self.assertEqual(s['steps'], ['quantitative-methods', 'revision-letter',
                                      'top-journal-analysis', 'journal-templates'])
        for step in s['steps']:
            p.advance(s, 'pass', '已核对 ' + step)
        self.assertEqual(s['status'], 'done')
        self.assertEqual(p.plan('只做预审', 'draft')['steps'], ['top-journal-analysis'])
        self.assertIn('research-paper-writing', p.plan('写一篇关于城市热岛效应的遥感 SCI 论文')['steps'])
        self.assertNotIn('data-acquisition', p.plan('写论文', 'results')['steps'])

    def test_loop(self):
        s = p.plan('写论文')
        start = s['steps'][0]
        self.assertRaises(ValueError, p.advance, s, 'pass', ' ')
        p.advance(s, 'pass', '问题表#1')
        p.advance(s, 'fail', '范围不清', start)
        self.assertEqual(s['index'], 0)
        p.advance(s, 'pass', '问题表#2')
        p.advance(s, 'fail', '范围不清', start)
        self.assertEqual(s['status'], 'stalled')
        self.assertRaises(ValueError, p.advance, s, 'pass', 'x')

    def test_budget(self):
        s = p.plan('画图', limit=1)
        p.advance(s, 'fail', '缺单位')
        p.advance(s, 'fail', '缺比例尺')
        self.assertEqual(s['status'], 'limit')

    def test_scope_blocks_unrequested_work(self):
        for goal in ('只做预审', '预审，不做定量分析'):
            s = p.plan(goal)
            p.advance(s, 'fail', '缺跨区验证')
            self.assertEqual(s['status'], 'blocked')
            self.assertEqual(s['steps'], [p.AUDIT])
            self.assertEqual(s['history'][-1]['target'], 'quantitative-methods')
            self.assertEqual(s['retries'], 0)

    def test_preview(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'absent.json'
            preview = json.loads(subprocess.check_output(
                [sys.executable, '-B', p.__file__, str(path), 'plan', '已有初稿，预审']))
            self.assertFalse(path.exists())
            self.assertEqual(preview['current'], p.AUDIT)
            self.assertEqual(preview['reason'], '现稿诊断')

    def test_resume(self):
        with tempfile.TemporaryDirectory() as temp:
            cmd = [sys.executable, '-B', p.__file__, str(Path(temp)/'run.json')]
            def run(*args):
                return json.loads(subprocess.check_output(cmd + list(args)))
            run('start', '画图')
            run('block', '缺数据')
            self.assertEqual(run('show')['status'], 'blocked')
            run('resume', '数据表 v2')
            self.assertEqual(run('pass', '图1已核对')['status'], 'done')
            self.assertEqual(len(run('show')['history']), 3)


if __name__ == '__main__':
    unittest.main()
