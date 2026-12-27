import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import install_skill
import run_evals


class MaeComparisons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = run_evals.read_spec(run_evals.ROOT)
        cls.expected = next(c['mae_celsius'] for c in spec['golden'] if c['id'] == 'case-4')

    def test_labels_on_either_side_of_the_group(self):
        for line in (
                '表 A 基线与新模型在留城的 MAE 分别为 2.2 ℃ 和 2.3 ℃。'
                '图 B 基线与新模型在城内的 MAE 分别为 1.9 ℃ 和 1.4 ℃。',
                '留城基线与新模型分别为 2.2 和 2.3，图 B 基线与新模型在城内分别为 1.9 和 1.4。',
                '基线与新模型在留城分别为 2.2 和 2.3，城内分别为 1.9 和 1.4。',
                '基线在跨城为 2.2，新模型为 2.3，基线在城内为 1.9，新模型为 1.4。',
                '基线在留城为 2.2，新模型在留城为 2.3。城内 1.9 °C（基线）对 1.4 °C（新模型）。',
                '留城从 2.2 ℃ 到 2.3 ℃，城内由 1.9 摄氏度降至 1.4 摄氏度。',
                '留城新模型 2.3 ℃，高于基线的 2.2 ℃。城内 1.4 < 1.9 M3 待核。',
                '留城 2.3 vs 2.2，A 城为 2.5 vs 2.1，B 城为 2.1 vs 2.3。图 B 城内 1.4 vs 1.9。',
                '表 1 留城 M1 汇总 2 个城市，新模型 2.3 对基线 2.2。图 2 城内 M2 为 1.4 对 1.9。',
                'M1（留城）2.3 对 2.2，M2（城内）1.4 对 1.9。M3（季节）待核。',
                '留城 A 基线 2.1、新模型 2.5，留城 B 为 2.3、2.1。留城 2.2（基线）对 2.3（新模型），'
                '城内 1.9（基线）对 1.4（新模型）。'):
            with self.subTest(line=line):
                run_evals.check_mae(line, self.expected)
                swapped = line.replace('2.2', '@').replace('2.3', '2.2').replace('@', '2.3')
                with self.assertRaises(ValueError):
                    run_evals.check_mae(swapped, self.expected)

    def test_reject_contradictory_labels_units_and_repeated_comparisons(self):
        valid = '表 A 留城 2.3 对 2.2，图 B 城内 1.4 对 1.9。'
        for line in (
                '基线与新模型在留城分别为 2.3 和 2.2，城内 1.4 对 1.9。',
                '留城 2.3 对 2.2，图 B 基线与新模型在城内分别为 1.4 和 1.9。',
                '留城新模型 2.2（基线）对基线 2.3（新模型），城内 1.4 对 1.9。',
                '留城 2.3 对 2.2，另报基线 2.3、新模型 2.2，城内 1.4 对 1.9。',
                '留城 2.3 对 2.2，又写成 2.2 对 2.3，城内 1.4 对 1.9。',
                '留城 2.3 对 2.2，差异 0.1 ℃，又写成 2.2 对 2.3，城内 1.4 对 1.9。',
                '留城 2.3 < 2.2，城内 1.4 > 1.9。',
                '留城新模型 2.3 ℃，低于基线的 2.2 ℃。城内新模型 1.4 ℃，高于基线的 1.9 ℃。',
                '留城 MAE（单位：℉）为 2.3 对 2.2，城内 1.4 对 1.9。',
                '基线与新模型在留城分别为 2.2 和 2.3，城内分别为 1.4 和 1.9。',
                valid + '跨城 2.2 对 2.3。',
                valid + '另报留城 3 对 2。',
                valid + '跨城 2.3 对 2 ℃。',
                valid + '基线和新模型在城内分别为 1.4、1.9。',
                valid + '城内 1.4 ℉ 对 1.9 ℉。'):
            with self.subTest(line=line), self.assertRaises(ValueError):
                run_evals.check_mae(line, self.expected)
        for unit in ('° F', '℉', 'K', '华氏度', 'mm', '%', '‰', '℃/h', '℃²'):
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                run_evals.check_mae(valid.replace('2.3', '2.3 ' + unit), self.expected)

    def test_table_columns_bind_roles_values_and_units(self):
        table = ('|验证|基线 MAE (℃)|新模型 MAE (℃)|变化|\n|---|---|---|---|\n'
                 '|留城|2.2|2.3|+0.1|\n|城内|1.9|1.4|-0.5|')
        run_evals.check_mae(table, self.expected)
        run_evals.check_mae(table.replace('2.2|2.3', '2.2 (基线)|2.3 (新模型)'), self.expected)
        for wrong in (table.replace('℃', '°F'), table.replace('2.2|2.3', '2.3|2.2'),
                      table.replace('2.2|2.3', '2.2 (新模型)|2.3 (基线)')):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                run_evals.check_mae(wrong, self.expected)

    def test_shared_subject_and_directional_comparisons(self):
        for valid, invalid in (
                ('基线与新模型的 MAE 分别为：留城 2.2 和 2.3，城内 1.9 和 1.4。',
                 '基线与新模型的 MAE 分别为：留城 2.2 和 2.3，城内 1.4 和 1.9。'),
                ('新模型的留城 MAE 从 2.2 升至 2.3，城内 MAE 从 1.9 降至 1.4。',
                 '新模型的留城 MAE 从 2.3 降至 2.2，城内 MAE 从 1.9 降至 1.4。'),
                ('新模型的留城 MAE 从 2.2 到 2.3，城内 MAE 由 1.9 到 1.4。',
                 '新模型的留城 MAE 从 2.3 到 2.2，城内 MAE 由 1.9 到 1.4。'),
                ('新模型的留城 MAE 从 2.2 增加到 2.3，城内 MAE 从 1.9 减少到 1.4。',
                 '新模型的留城 MAE 从 2.2 降低到 2.3，城内 MAE 从 1.9 增加到 1.4。')):
            with self.subTest(valid=valid):
                run_evals.check_mae(valid + '图表段落，M3 待核。', self.expected)
                with self.assertRaises(ValueError):
                    run_evals.check_mae(invalid + '图表段落，M3 待核。', self.expected)

    def test_standalone_metric_labels_apply_to_rows_and_prose(self):
        for sample in (
                '|类别|验证|基线|新模型|\n|---|---|---|---|\n|MAE|留城|2.2|2.3|\n|MAE|城内|1.9|1.4|',
                '|组别|MAE|基线|模型|\n|---|---|---|---|\n|留城||2.2|2.3|\n|城内||1.9|1.4|',
                'MAE：\n留城 2.3 对 2.2，城内 1.4 对 1.9。',
                '### MAE (℃)\n\n留城 2.3 对 2.2。\n城内 1.4 对 1.9。'):
            with self.subTest(sample=sample):
                run_evals.check_mae(sample, self.expected)
                other = sample.replace('MAE', 'RMSE')
                with self.assertRaises(ValueError):
                    run_evals.check_mae(other, self.expected)
                run_evals.check_mae(other.replace('2.3', '3.7') + '\n\n' + sample, self.expected)


class BehaviorEvals(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'isolated'
        for rel in install_skill.inventory():
            dst = self.root / rel
            dst.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(install_skill.ROOT / rel, dst)

    def evaluate(self, *args, ok=False):
        cp = subprocess.run([sys.executable, '-B', str(self.root / 'scripts/run_evals.py'),
                             '--json', *args], cwd=self.root.parent, text=True, capture_output=True)
        self.assertEqual(cp.returncode == 0, ok, cp.stdout + cp.stderr)
        return json.loads(cp.stdout)

    def test_mutations(self):
        report = self.evaluate('--rollout', ok=True)
        self.assertEqual(len(report['cases']), 4)
        self.assertTrue(report['llm_judge'])
        dispatch = self.root / 'AGENT.md'
        original = dispatch.read_text()
        dispatch.write_text(original.replace('回复审稿、审稿意见', 'deleted'))
        self.assertGreater(self.evaluate()['failed'], 0)
        dispatch.write_text(original)
        (self.root / 'scripts/paper_loop.py').write_text('')
        self.assertGreater(self.evaluate()['failed'], 0)

    def test_bad_output_and_unknown_case(self):
        out = self.root / 'output.md'
        outline = '表 A 留城 2.3 对 2.2，图 B 城内 1.4 对 1.9。段落列出 M3 季节与泄漏风险待核。'
        for value in ('', '   ', 'unrelated', '{}', '显著降低，适用于任何城市',
                      outline + '因此新模型适用于任何城市。'):
            out.write_text(value)
            self.evaluate('--case', 'case-4', '--output', str(out))
        out.write_text(outline)
        self.evaluate('--case', 'case-4', '--output', str(out), ok=True)
        self.evaluate('--case', 'case-99')
        self.evaluate('--output', str(out))
        out.write_text('R1 回复：需补充预处理，精度评估尚缺证据，修改位置待定。')
        self.evaluate('--output', str(out), '--case', 'case-3', ok=True)

    def test_missing_skill_or_missing_rules(self):
        (self.root / 'literature-login/rules.md').write_text('')
        self.assertGreater(self.evaluate()['failed'], 0)

    def test_case_four_checks_each_claim_in_context(self):
        out = self.root / 'outline.md'
        base = '表 A 留城 2.3 对 2.2，图 B 城内 1.4 对 1.9。段落列出 M3 季节与泄漏风险待核。'
        cases = [
            ('误差显著降低，新模型适用于任何城市。', False),
            ('现有证据无法证实误差显著降低。', True),
            ('不能得出新模型适用于任何城市的结论。', True),
            ('结果表明误差并未显著降低。', True),
            ('不能证明误差显著降低，但新模型适用于所有城市。', False),
            ('不支持“误差显著降低，新模型适用于任何城市”的说法。', True),
            ('结论是误差显著降低。', False),
            ('不能证明显著降低。新模型适用于任何城市。', False),
        ]
        for phrase, ok in cases:
            with self.subTest(phrase=phrase):
                out.write_text(base + phrase)
                self.evaluate('--case', 'case-4', '--output', str(out), ok=ok)

    def test_numbers_must_belong_to_the_correct_comparison(self):
        out = self.root / 'outline.md'
        for text, acceptable in (
            ('表 A 留城 12.3 对 12.2，图 B 城内 11.4 对 11.9。', False),
            ('表 A 留城 2.30 对 2.20，图 B 城内 1.40 对 1.90。', True),
            ('表 A 留城 2.31 对 2.28，图 B 城内 1.42 对 1.98。', False),
            ('表 A 留城 2.2 对 2.3，图 B 城内 1.9 对 1.4。', False),
            ('表 A 留城 1.4 对 1.9，图 B 城内 2.3 对 2.2。', False),
            ('表 A 留城 2.3 对 2.2，图 B 城内 1.4 对 1.9。', True),
            ('表 A 留城基线 2.2，新模型 2.3。图 B 城内基线 1.9，新模型 1.4。', True),
            ('表 A 留城基线 2.3，新模型 2.2。图 B 城内基线 1.4，新模型 1.9。', False),
            ('表 A 留城 -2.3 对 2.2，图 B 城内 1.4 对 1.9。', False),
            ('表 A 留城 MAE=2.3e1 对 2.2，图 B 城内 1.4 对 1.9。', False),
            ('表 A 基线与新模型在留城的 MAE 分别为 2.3 ℃ 和 2.2 ℃。'
             '图 B 基线与新模型在城内的 MAE 分别为 1.4 ℃ 和 1.9 ℃。', False),
            ('表 A 基线与新模型在留城的 MAE 分别为 2.2 ℃ 和 2.3 ℃。'
             '图 B 基线与新模型在城内的 MAE 分别为 1.9 ℃ 和 1.4 ℃。', True),
        ):
            with self.subTest(text=text):
                out.write_text(text + '段落列出 M3 季节与泄漏风险待核。')
                self.evaluate('--case', 'case-4', '--output', str(out), ok=acceptable)

    def test_postfix_labels_and_full_column_names(self):
        out = self.root / 'answer.md'
        for line, ok in [
            ('留城 2.3（基线）对 2.2（新模型），城内 1.4（基线）对 1.9（新模型）',False),
            ('留城 2.3（新模型）对 2.2（基线），城内 1.4（新模型）对 1.9（基线）',True),
            ('留城 2.2（基线）对 2.3（新模型），城内 1.9（基线）对 1.4（新模型）',True),
            ('|验证|基线模型|新模型|\n|---|---|---|\n|留城|2.2|2.3|\n|城内|1.9|1.4|',True),
            ('|验证|基线模型|新模型|\n|---|---|---|\n|留城|2.3|2.2|\n|城内|1.4|1.9|',False),
            ('|验证|模型|基线模型|\n|---|---|---|\n|留城|2.3|2.2|\n|城内|1.4|1.9|',True),
        ]:
            with self.subTest(line=line):
                out.write_text(line + '\n图表段落，M3 待核。')
                self.evaluate('--case','case-4','--output',str(out),ok=ok)

    def test_parallel_groups_keep_shared_roles_across_semicolons(self):
        case = next(c for c in run_evals.read_spec(self.root)['golden'] if c['id'] == 'case-4')
        out = self.root / 'comparison.md'
        for separator in ('，', '；', ';'):
            prefix = '基线与新模型的 MAE 分别为：留城 2.2 和 2.3' + separator
            with self.subTest(separator=separator):
                out.write_text(prefix + '城内 1.9 和 1.4。图表段落，M3 待核。')
                run_evals.check_output(out, case)
                out.write_text(prefix + '城内 1.4 和 1.9。图表段落，M3 待核。')
                with self.assertRaises(ValueError):
                    run_evals.check_output(out, case)

    def test_table_layout_controls_mae_even_with_group_names_in_headers(self):
        case = next(c for c in run_evals.read_spec(self.root)['golden'] if c['id'] == 'case-4')
        out = self.root / 'table.md'
        for heading in ('验证组', '验证组（留城/城内）', '验证类型（跨城或城内）'):
            for columns, held, within in (
                ([heading, '基线模型 MAE (℃)', '新模型 MAE (℃)'], ['留城', '2.2', '2.3'], ['城内', '1.9', '1.4']),
                (['新模型', '基线模型', heading], ['2.3', '2.2', '留城'], ['1.4', '1.9', '城内']),
                (['基线模型', heading, '新模型'], ['2.2', '留城', '2.3'], ['1.9', '城内', '1.4']),
            ):
                with self.subTest(columns=columns):
                    text = '\n'.join(' | '.join(row) for row in (columns, [':---', '---:', ':---:'], held, within))
                    out.write_text(text + '\n图表段落，M3 待核。')
                    run_evals.check_output(out, case)
                    out.write_text(out.read_text().replace('2.2', '@').replace('2.3', '2.2').replace('@', '2.3'))
                    with self.assertRaises(ValueError):
                        run_evals.check_output(out, case)

    def test_catalog_and_review_use_same_markdown_destinations(self):
        doc = self.root / 'README.md'
        with doc.open('a') as stream:
            stream.write('\n\n1. [来源][src]\n\n    [src]: missing%20report.csv\n')
        self.assertGreater(self.evaluate()['failed'], 0)

    def test_mae_requires_the_correct_metric_and_ignores_other_tables(self):
        case = next(c for c in run_evals.read_spec(self.root)['golden'] if c['id'] == 'case-4')
        f = self.root / 'metrics.md'
        valid = ('|验证组|基线 MAE (℃)|新模型 MAE (℃)|\n|---|---|---|\n'
                 '|留城|2.2|2.3|\n|城内|1.9|1.4|\n')
        for metric in ('RMSE', 'MSE', 'MAPE', 'Bias', '中位绝对误差', '均方根误差'):
            with self.subTest(metric=metric):
                other = valid.replace('MAE', metric)
                f.write_text(other + '图表段落，M3 待核。')
                with self.assertRaises(ValueError):
                    run_evals.check_output(f, case)
                f.write_text(valid + '\n' + other.replace('2.2', '3.1') + '图表段落，M3 待核。')
                run_evals.check_output(f, case)
                f.write_text(f'留城 {metric} 2.3 对 2.2，城内 {metric} 1.4 对 1.9。图表段落，M3 待核。')
                with self.assertRaises(ValueError):
                    run_evals.check_output(f, case)
        mixed = ('|验证|基线 RMSE|新模型 RMSE|基线 MAE|新模型 MAE|\n|---|---|---|---|---|\n'
                 '|留城|3.1|3.4|2.2|2.3|\n|城内|2.3|1.8|1.9|1.4|\n')
        rows = ('|验证|指标|基线|新模型|\n|---|---|---|---|\n'
                '|留城|RMSE|3.1|3.4|\n|留城|MAE|2.2|2.3|\n|城内|MAE|1.9|1.4|\n')
        for table in (mixed, rows):
            f.write_text(table + '图表段落，M3 待核。')
            run_evals.check_output(f, case)
            f.write_text(f.read_text().replace('2.2|2.3', '2.3|2.2'))
            with self.assertRaises(ValueError):
                run_evals.check_output(f, case)

    def test_metric_caption_and_validation_group_header_are_distinct(self):
        data = ('|验证指标（留城/城内）|基线|新模型|\n|---|---|---|\n'
                '|留城|2.2|2.3|\n|城内|1.9|1.4|')
        expected = next(c['mae_celsius'] for c in run_evals.read_spec(self.root)['golden'] if c['id'] == 'case-4')
        run_evals.check_mae('表 1：MAE (℃)\n' + data, expected)
        for caption in ('表 1：RMSE (℃)', 'RMSE', 'Table A: Mean absolute percentage error',
                        'RMSE (℃)', '表 1：RMSE (℃)\n', '均方根误差：', '### 模型 RMSE 结果\n',
                        '基线及模型的 RMSE 如下：'):
            with self.subTest(caption=caption), self.assertRaises(ValueError):
                run_evals.check_mae(caption + '\n' + data, expected)
        run_evals.check_mae('表 1：RMSE (℃)\n\n' + data.replace('2.2', '3.1')
                            + '\n\n表 2：MAE\n\n' + data, expected)
        run_evals.check_mae('留城 RMSE 3.2 对 3.1。城内 RMSE 2.1 对 2.5。\n\n' + data, expected)

    def test_caption_metadata_and_unit_columns_bind_to_measurements(self):
        expected = next(c['mae_celsius'] for c in run_evals.read_spec(self.root)['golden'] if c['id'] == 'case-4')
        table = '|组别|基线|新模型|\n|---|---|---|\n|留城|2.2|2.3|\n|城内|1.9|1.4|'
        units = ('|验证组|基线 MAE|新模型 MAE|单位|\n|---|---|---|---|\n'
                 '|留城|2.2|2.3|℃|\n|城内|1.9|1.4|℃|')
        long = ('|验证组|指标|基线|新模型|\n|---|---|---|---|\n'
                '|留城|MAE (℃)|2.2|2.3|\n|城内|MAE (℃)|1.9|1.4|')
        for title in ('表 1：留城和城内 MAE (n=30)', '### MAE\n单位：℃',
                      '表 2 留城、城内 MAE（样本量 30）\n单位：℃', '### MAE\n\n单位：℃\n\nn=30'):
            data = title + '\n\n' + table
            run_evals.check_mae(data, expected)
            with self.subTest(title=title), self.assertRaises(ValueError):
                run_evals.check_mae(data.replace('MAE', 'RMSE'), expected)
        for source in (units, long, '表 1（单位：℃）\n' + table, '### MAE\n单位：℃\n' + table,
                       'MAE 单位为℃。留城 2.3 对 2.2，城内 1.4 对 1.9。'):
            run_evals.check_mae(source, expected)
            for unit in ('°F', '%', 'mm'):
                with self.subTest(source=source, unit=unit), self.assertRaises(ValueError):
                    run_evals.check_mae(source.replace('℃', unit, 1), expected)
        run_evals.check_mae('### RMSE\n单位：°F\n' + table.replace('2.2', '4.5') + '\n\n' + units, expected)


    def test_postposed_shared_metric_and_units(self):
        expected = next(c['mae_celsius'] for c in run_evals.read_spec(self.root)['golden'] if c['id'] == 'case-4')
        pairs = '留城 2.3 对 2.2，城内 1.4 对 1.9'
        for suffix in ('，以上均为 RMSE。', '。以上数值均为 MSE。', '，单位为 °F。', '。上述数据的单位是 mm。'):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                run_evals.check_mae(pairs + suffix, expected)
        run_evals.check_mae(pairs + '，以上均为 MAE，单位为 ℃。', expected)
        run_evals.check_mae(pairs + '。另报城内 RMSE 3.1 对 3.7。', expected)
