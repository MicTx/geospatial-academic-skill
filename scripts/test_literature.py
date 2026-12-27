import copy
import csv
from io import BytesIO
from itertools import permutations
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import literature as lib

ROOT = Path(__file__).resolve().parents[1]
GOOD = dict(title='Urban heat island mapping by satellite', year=2021, authors=['Li, A.'],
            abstract='Landsat remote sensing', doi='10.1234/example')
OTHER = dict(title='Coffee prices: an editorial', year=2022, authors=['Wu, B.'],
             abstract='Coffee markets', url='https://example.org/other')
INCLUDE = [{'name': 'topic', 'keywords': ['urban heat island', 'UHI']},
           {'name': 'method', 'keywords': ['remote sensing', 'satellite']}]
EXCLUDE = [{'name': 'type', 'keywords': ['review', 'editorial']}]
CRITERIA = dict(inclusion=INCLUDE, exclusion=EXCLUDE)
EXAMPLE = json.loads((ROOT / 'literature-workflow/references/example.json').read_text())


def crossref_response(items):
    payload = json.dumps({'status': 'ok', 'message': {'items': items}}).encode()
    return patch.object(lib, 'urlopen', return_value=BytesIO(payload))


class Literature(unittest.TestCase):
    def check_orders(self, records, counts, config=EXAMPLE):
        """Compare decisions by content while verifying each permutation's original indices."""
        workflow = lib.LiteratureWorkflow(config)
        baseline = original_order = None
        for order in permutations(records):
            rows = copy.deepcopy(list(order))
            report = workflow.run(records=rows)
            self.assertEqual(report['search']['records'], list(order))
            dedup, screen = report['deduplication'], report['screening']
            self.assertEqual(tuple(screen[k] for k in ('total', 'included', 'excluded', 'pending')), counts)
            kept = dedup['kept_indices']
            self.assertEqual(len(kept), dedup['unique_count'])
            self.assertEqual(len(kept) + dedup['duplicate_count'], len(rows))
            indices = kept.copy()
            for group in dedup['duplicate_groups']:
                self.assertIn(group['representative'], kept)
                self.assertEqual(len(group['matches']), len(group['duplicates']))
                indices.extend(group['duplicates'])
                paper = dedup['unique_papers'][kept.index(group['representative'])]
                original = rows[group['representative']]
                for field, value in paper.items():
                    if field != 'deduplication_conflicts' and original.get(field) != value:
                        source = group['field_sources'][field]
                        self.assertIn(source, group['duplicates'])
                        self.assertEqual(rows[source][field], value)
            self.assertEqual(sorted(indices), list(range(len(rows))))
            for pair in dedup['review_pairs']:
                self.assertTrue(set(pair) <= set(kept))
            decisions = []
            for key in ('included_papers', 'excluded_papers', 'pending_papers'):
                for paper in screen[key]:
                    decision = paper['screening_decision'].copy()
                    index = decision.pop('index')
                    self.assertEqual(paper, dict(dedup['unique_papers'][index],
                                                 screening_decision=paper['screening_decision']))
                    decisions.append(json.dumps(dict(paper, screening_decision=decision), sort_keys=True))
            if baseline is None:
                baseline = sorted(decisions)
                original_order = report
            self.assertEqual(sorted(decisions), baseline)
        return original_order

    def test_compatible_schemas_and_stateless_decisions(self):
        for criteria in (CRITERIA, dict(inclusion_criteria=INCLUDE, exclusion_criteria=EXCLUDE)):
            screener = lib.LiteratureScreener(criteria)
            papers = [dict(GOOD), dict(OTHER)]
            for _ in range(2):
                result = screener.screen(papers)
                self.assertEqual((result['included'], result['excluded']), (1, 1))
                self.assertEqual(result['included_papers'][0]['title'], GOOD['title'])
                self.assertTrue(result['excluded_papers'][0]['screening_decision']['reasons'])
            self.assertEqual(papers, [GOOD, OTHER])

    def test_errors_and_uncertainty(self):
        for criteria in [{}, {'inclusions': INCLUDE}, dict(CRITERIA, inclusion_criteria=INCLUDE),
                         {'inclusion': [{'type': 'unknown'}]}, {'inclusion': [{'keywords': []}]}]:
            with self.assertRaises(ValueError):
                lib.LiteratureScreener(criteria)
        years = dict(inclusion=[{'name': 'year', 'type': 'range', 'min': 2020, 'max': 2022}])
        screened = lib.LiteratureScreener(years).screen([GOOD, {'title': 'missing'}, dict(GOOD, year=2018)])
        self.assertEqual([screened[key] for key in ('included', 'pending', 'excluded')], [1, 1, 1])

    def test_duplicates_and_versions(self):
        papers = [GOOD, dict(GOOD, doi='https://doi.org/10.1234/EXAMPLE'), OTHER,
                  dict(GOOD, doi='10.1234/version2')]
        result = lib.LiteratureDeduplicator().deduplicate(papers)
        self.assertEqual(result['unique_count'], 3)
        self.assertEqual(result['duplicate_count'], 1)
        self.assertEqual(result['unique_papers'][0], GOOD)
        self.assertTrue(result['review_pairs'])
        self.assertEqual(result['duplicate_groups'][0]['duplicates'], [1])
        no_id = dict(GOOD, doi='')
        self.assertEqual(lib.LiteratureDeduplicator().deduplicate([no_id, no_id])['unique_count'], 1)

    def test_missing_year_cannot_bridge_distinct_papers(self):
        row = dict(title='UHI satellite', authors=['Li'])
        rows = [row, dict(row, year=2020), dict(row, year=2021)]
        report = self.check_orders(rows, (3, 2, 0, 1))
        self.assertEqual(report['deduplication']['review_pairs'], [[0, 1], [0, 2], [1, 2]])
        self.assertEqual(report['screening']['pending_papers'][0]['screening_decision']['missing'], ['year'])
        for attrs in (dict(year=None), dict(year='unknown'), dict(year=2021, authors=[' ']),
                      dict(year='', url='  ')):
            missing = dict(row, **attrs)
            self.assertEqual(lib.LiteratureDeduplicator().deduplicate([missing, missing])['unique_count'], 2)
        self.check_orders([dict(row, year=' 2021 '), dict(row, year=2021)], (1, 1, 0, 0))

    def test_complete_record_wins_and_complementary_fields_are_traced(self):
        partial = dict(title='UHI', doi='10.1234/uhi')
        complete = dict(partial, year=2021, abstract='satellite', authors=['Li'])
        for identifier in (dict(doi='https://doi.org/10.1234/UHI'),
                           dict(doi='', url='https://example.org/uhi')):
            rows = [dict(partial, **identifier), dict(complete, **identifier)]
            report = self.check_orders(rows, (1, 1, 0, 0))
            self.assertEqual(report['deduplication']['unique_papers'], [rows[1]])
            self.assertEqual(report['deduplication']['kept_indices'], [1])
            self.assertEqual(report['deduplication']['duplicate_groups'][0]['duplicates'], [0])
        rows = [dict(partial, year=2021), dict(partial, abstract='satellite'),
                dict(doi='doi:10.1234/UHI', title='', incomplete_title=True, journal='Remote sensing')]
        report = self.check_orders(rows, (1, 1, 0, 0))
        group = report['deduplication']['duplicate_groups'][0]
        self.assertEqual(group['matches'], ['doi', 'doi'])
        self.assertEqual(group['field_sources']['journal'], 2)
        self.assertEqual(len(group['field_sources']), 2)

    def test_screening_fields_are_preserved_without_merging_source_ids(self):
        config = copy.deepcopy(EXAMPLE)
        config['screening']['inclusion'].append({'name': 'area', 'keywords': ['city'], 'fields': ['region']})
        primary = dict(GOOD, id='a', database='source A')
        extra = dict(title=GOOD['title'], doi=GOOD['doi'], region='city', id='b', database='source B')
        report = self.check_orders([primary, extra], (1, 1, 0, 0), config)
        self.assertEqual(report['deduplication']['duplicate_groups'][0]['field_sources'], {'region': 1})
        self.assertEqual(report['screening']['included_papers'][0]['id'], 'a')
        self.check_orders([dict(primary, region='rural'), extra], (2, 0, 0, 2), config)

    def test_conflicting_metadata_and_ambiguous_bridge_stay_pending(self):
        row = dict(title='UHI satellite', doi='10.1234/uhi', year=2021)
        for field, left, right in (('version', 'preprint', 'published'), ('type', 'series', 'article'),
                                   ('authors', ['Li'], ['Hu']), ('abstract', 'A', 'B')):
            with self.subTest(field=field):
                rows = [row, dict(row, **{field: left}), dict(row, **{field: right})]
                report = self.check_orders(rows, (3, 0, 0, 3))
                self.assertEqual(len(report['deduplication']['review_pairs']), 3)
                for paper in report['screening']['pending_papers']:
                    self.assertEqual(paper['screening_decision']['conflicts'], [field])
        for changes in (dict(year=2020), dict(title='Another UHI satellite study')):
            self.check_orders([row, dict(row, **changes)], (2, 0, 0, 2))
        self.check_orders([row, row, dict(row, year=None), dict(row, year=2020)], (3, 0, 0, 3))
        for attrs in (dict(url='https://example.org/uhi'), dict(authors=['Li'])):
            first = dict(row, doi='', version='preprint', **attrs)
            self.check_orders([first, dict(first, version='published')], (2, 0, 0, 2))
        shared = dict(row, doi='', url='https://example.org/uhi')
        self.check_orders([shared, dict(shared, year=None), dict(shared, year=2020)], (3, 0, 0, 3))

    def test_fuzzy_review_is_symmetric_and_never_merges(self):
        rows = [dict(title='satellite tide'), dict(title='satellite diet')]
        for order in permutations(rows):
            result = lib.LiteratureDeduplicator().deduplicate(list(order))
            self.assertEqual(result['review_pairs'], [[0, 1]])
            self.assertEqual(result['unique_count'], 2)

    def test_scientific_conflicts_survive_doi_matching_in_both_orders(self):
        for left, right in [('p < 0.05', 'p > 0.05'), ('p ≤ 0.05', 'p < 0.05'),
                            ('ΔT = +2.5 K', 'ΔT = -2.5 K'), ('+', '−'),
                            ('bias 2.5 K', 'bias 2 5 K'), ('1e-3', '1e+3'),
                            ('1 mm', '1 Mm'), ('25 °C', '25 C'), ('m/s', 'm·s'),
                            ('Na+', 'Na−'), ('5%', '5‰'), ('A ≠ B', 'A = B')]:
            with self.subTest(left=left, right=right):
                rows = [dict(GOOD, abstract=t) for t in (left, right)]
                report = self.check_orders(rows, (2, 0, 0, 2))
                self.assertEqual(report['deduplication']['review_pairs'], [[0, 1]])
                for paper in report['screening']['pending_papers']:
                    self.assertEqual(paper['screening_decision']['conflicts'], ['abstract'])

    def test_scientific_fields_and_missing_bridge(self):
        config = copy.deepcopy(EXAMPLE)
        config['screening']['inclusion'].append(
            dict(name='estimate', type='keyword_preferred', fields=['estimate'], keywords=['bias']))
        for field, left, right in [('title', 'UHI satellite +2 K', 'UHI satellite -2 K'),
                                   ('keywords', ['mM'], ['mm']), ('version', 'v1.2', 'v1-2'),
                                   ('estimate', 'bias +0.5', 'bias -0.5'),
                                   ('estimate', 0, -0.5), ('estimate', ['A', 'B'], ['A B'])]:
            with self.subTest(field=field, left=left):
                rows = [dict(GOOD, **{field: v}) for v in (left, right)]
                report = self.check_orders(rows, (2, 0, 0, 2), config)
                self.assertEqual(report['deduplication']['unique_papers'][0]['deduplication_conflicts'],
                                 [field])
        for identity in ({}, {'doi': ''}, {'doi': '', 'url': 'https://example.org/article', 'authors': []}):
            rows = [dict(GOOD, abstract=text, **identity)
                    for text in ('p < 0.05', None, 'p > 0.05', 'p &lt; 0.05')]
            report = self.check_orders(rows, (3, 0, 0, 3))
            self.assertEqual(report['deduplication']['duplicate_count'], 1)
            for paper in report['screening']['pending_papers']:
                self.assertEqual(paper['screening_decision']['conflicts'], ['abstract'])

    def test_equivalent_markup_and_typography_preserve_originals(self):
        texts = ['<jats:p><italic>p</italic> &lt; 0.05, ΔT = &minus;2.5&nbsp;K</jats:p>',
                 'p<0.05, ΔT=−2.5 K', '  p < 0.05,  ΔT = -2.5 K\n']
        report = self.check_orders([dict(GOOD, abstract=t) for t in texts], (1, 1, 0, 0))
        self.assertEqual(report['deduplication']['duplicate_count'], 2)
        self.check_orders([dict(GOOD, abstract=t) for t in ('p &le; 0.05', 'p <= 0.05')], (1, 1, 0, 0))
        self.check_orders([dict(GOOD, title='URBAN heat-island mapping by SATELLITE')], (1, 1, 0, 0))

    def test_author_boundaries_and_empty_values_are_not_identity_proof(self):
        for authors in ([None], [{}], [{'family': ' '}], ['...']):
            with self.subTest(authors=authors):
                row = dict(GOOD, doi='', authors=authors)
                self.check_orders([row, row], (2, 2, 0, 0))
        self.check_orders([GOOD, dict(GOOD, authors=['Li', 'A.'])], (2, 0, 0, 2))
        self.check_orders([GOOD, dict(GOOD, authors='LI, A.')], (1, 1, 0, 0))

    def test_title_words_are_only_candidates_for_corroborated_matches(self):
        for identifier in (dict(doi=''), dict(doi='', authors=[], url='https://example.org/record')):
            pair = [dict(GOOD, title='UHI satellite ' + delta, **identifier) for delta in ('+2 K', '-2 K')]
            report = self.check_orders(pair, (2, 0, 0, 2))
            self.assertEqual(report['screening']['pending_papers'][0]['deduplication_conflicts'], ['title'])

    def test_search_no_implicit_provider_or_silent_failure(self):
        with self.assertRaises(ValueError):
            lib.LiteratureSearchLoop().search(['heat'])
        for bad in (None, {}, [None], [{}]):
            with self.assertRaises(ValueError):
                lib.LiteratureSearchLoop(lambda *args: bad).search(['heat'], ['local'])
        def error(*args):
            raise OSError('offline')
        with self.assertRaises(OSError):
            lib.LiteratureSearchLoop(error).search(['heat'], ['local'])
        with patch.object(lib.time, 'sleep') as pause:
            runner = lib.LiteratureSearchLoop(lambda *args: [GOOD], delay=5)
            self.assertEqual(len(runner.search(['heat'], ['a', 'b'])), 2)
            self.assertEqual(len(runner.search(['heat'], ['a'])), 1)
            pause.assert_called_once_with(5)
        self.assertNotIn('database', GOOD)

    def test_crossref_fixture(self):
        item = {'title': [GOOD['title']], 'DOI': GOOD['doi'], 'published': {'date-parts': [[2021]]},
                'author': [{'family': 'Li', 'given': 'A.'}], 'URL': 'https://example.org/paper'}
        with patch.object(lib, 'urlopen') as http:
            http.return_value.__enter__.return_value.read.return_value = json.dumps(
                {'status': 'ok', 'message': {'items': [item]}}).encode()
            result = lib.crossref('urban heat', 'crossref', 5)
            self.assertEqual(result[0]['year'], 2021)
            self.assertEqual(result[0]['doi'], GOOD['doi'])
            self.assertIn('urban+heat', http.call_args.args[0].full_url)

    def test_crossref_keeps_science_and_raw_item_without_tag_or_attribute_keywords(self):
        text = 'p < 0.05, satellite data excluded for bias > 2 K'
        for source in (text, text.replace('<', '&lt;').replace('>', '&gt;')):
            markup = (f'<jats:abstract><jats:p title="review > 0">{source}</jats:p>'
                      '<jats:p><i>ΔT</i> = &#x2212;2.5&nbsp;K &amp; x<y, z>w</jats:p></jats:abstract>')
            item = dict(title=['UHI'], DOI=GOOD['doi'], abstract=markup)
            config = lib.configure_workflow('heat', ['heat'], inclusion=INCLUDE, exclusion=[
                dict(name='bias', fields=['abstract'], keywords=['satellite data excluded']),
                dict(name='markup', fields=['abstract'], keywords=['review', 'jats'])])
            with self.subTest(source=source), crossref_response([item]):
                report = lib.LiteratureWorkflow(config, lib.crossref).run()
                row = report['search']['records'][0]
                self.assertEqual(row['abstract'], text + ' ΔT = −2.5 K & x<y, z>w')
                self.assertEqual(row['crossref_raw'], item)
                local = dict(title='UHI', doi=GOOD['doi'], abstract=markup)
                for result in (report, self.check_orders([local], (1, 0, 1, 0), config)):
                    decision = result['screening']['excluded_papers'][0]['screening_decision']
                    self.assertEqual(decision['reasons'], ['bias'])
                    self.assertEqual(decision['passed'], ['topic', 'method', 'markup'])

    def test_markup_preserves_cdata_comparisons_and_script_positions(self):
        cases = [('<p>y<p, z>0</p>', 'y<p, z>0'),
                 ('<p>x<y</p><p>y>z</p>', 'x<y y>z'),
                 ('<p><![CDATA[x<y, p < 0.05]]></p>', 'x<y, p < 0.05'),
                 ('<jats:p>A<jats:inline-graphic href="review"/>B</jats:p>', 'AB'),
                 ('<jats:p>ΔT = &plusmn;2.5&nbsp;K<br/>p &gt; 0.05</jats:p>', 'ΔT = ±2.5 K p > 0.05')]
        with crossref_response([dict(title=['UHI'], abstract=source) for source, _ in cases]):
            rows = lib.crossref('heat', 'crossref', 5)
        self.assertEqual([r['abstract'] for r in rows], [expected for _, expected in cases])
        rows = [dict(GOOD, abstract=pattern.format(tag=t)) for t in ('sup', 'sub')
                for pattern in ('m<{tag}>2</{tag}>', '<mml:m{tag}><mml:mi>m</mml:mi>2</mml:m{tag}>')]
        self.check_orders(rows, (2, 0, 0, 2))

    def test_crossref_and_local_metadata_have_the_same_decisions(self):
        config = lib.configure_workflow('heat', ['heat'], inclusion=[
            dict(name=key, fields=[key], keywords=[value])
            for key, value in [('language', 'en'), ('version', 'v2'), ('keywords', 'UHI'),
                               ('region', 'city')]], exclusion=[
            dict(name='preprint', type='exclude_values', fields=['type'], values=['posted-content'])])
        base = dict(title='UHI', doi=GOOD['doi'], language='en', version='v2', keywords=['UHI'], region='city')
        journal = dict(base, type='journal-article')
        preprint = dict(base, type='posted-content')

        def compare(rows, counts):
            local = self.check_orders(rows, counts, config)
            items = [dict(title=[r['title']], DOI=r['doi'],
                          **{k: v for k, v in r.items() if k not in ('title', 'doi')}) for r in rows]
            with crossref_response(items):
                provider = lib.LiteratureWorkflow(config, lib.crossref).run()
            with crossref_response(items):
                saved = lib.crossref('heat', 'crossref', len(items))
                replay = lib.LiteratureWorkflow(config).run(records=saved)
            self.assertEqual(replay['search']['records'], saved)
            for original, imported in zip(rows, provider['search']['records']):
                self.assertEqual({key: imported.get(key) for key in original}, original)
            for key in ('included_papers', 'excluded_papers', 'pending_papers'):
                for result in (provider, replay):
                    self.assertEqual([r['screening_decision'] for r in result['screening'][key]],
                                     [r['screening_decision'] for r in local['screening'][key]])
            self.assertEqual(provider['deduplication']['review_pairs'], local['deduplication']['review_pairs'])

        compare([journal, dict(preprint, doi='10.1234/preprint'), dict(base, doi='10.1234/unknown')],
                (3, 1, 1, 1))
        for change in (dict(type='posted-content'), dict(language='zh'), dict(version='v1'),
                       dict(keywords=['review']), dict(region='rural')):
            for pair in permutations((journal, dict(journal, **change))):
                with self.subTest(change=change, first=pair[0]):
                    compare(list(pair), (2, 0, 0, 2))

    def test_crossref_conflict_with_local_record_and_equivalent_duplicate(self):
        item = dict(title=[GOOD['title']], DOI=GOOD['doi'], abstract='<jats:p>p &gt; 0.05</jats:p>',
                    issued={'date-parts': [[2021]]}, author=[{'family': 'Li', 'given': 'A.'}])
        with crossref_response([item]):
            imported = lib.crossref('heat', 'crossref', 5)[0]
        self.check_orders([imported, dict(GOOD, abstract='p > 0.05')], (1, 1, 0, 0))
        self.check_orders([imported, dict(GOOD, abstract='p < 0.05')], (2, 0, 0, 2))

    def test_crossref_missing_title_never_uses_doi_as_evidence(self):
        item = dict(DOI='10.1234/review', abstract='UHI satellite', issued={'date-parts': [[2021]]})
        for changes in ({}, dict(title=[]), dict(title=['  ']), dict(DOI='')):
            with self.subTest(changes=changes), patch.object(lib, 'urlopen') as http:
                http.return_value.__enter__.return_value.read.return_value = json.dumps(
                    {'status': 'ok', 'message': {'items': [dict(item, **changes)]}}).encode()
                report = lib.LiteratureWorkflow(EXAMPLE, lib.crossref).run()
                record = report['search']['records'][0]
                self.assertEqual(record['title'], '')
                self.assertTrue(record['incomplete_title'])
                self.assertEqual(report['screening']['pending'], 1)
                decision = report['screening']['pending_papers'][0]['screening_decision']
                self.assertEqual(decision['reasons'], [])
                self.assertEqual(decision['missing'], ['title', 'publication type'])
        legacy = dict(title=item['DOI'], doi=item['DOI'], incomplete_title=True, year=2021,
                      abstract=item['abstract'])
        self.check_orders([legacy], (1, 0, 0, 1))
        self.check_orders([legacy, dict(title='UHI satellite', doi=item['DOI'])], (1, 1, 0, 0))
        self.check_orders([dict(legacy, year=2000)], (1, 0, 1, 0))
        missing = dict(legacy, title='', doi='', authors=['Li'])
        self.assertEqual(self.check_orders([missing, missing], (2, 0, 0, 2))['deduplication']['review_pairs'], [])
        with self.assertRaises(ValueError):
            lib.LiteratureScreener(CRITERIA).screen([{'title': ''}])

    def test_config_errors_stop_before_search(self):
        cfg = lib.configure_workflow('heat', ['heat'], inclusion=INCLUDE, exclusion=[])
        for block, key in [('keywords', 'exclude'), ('search', 'year_range'), ('deduplication', 'method')]:
            bad = copy.deepcopy(cfg)
            bad.setdefault(block, {})[key] = 'unsupported'
            with self.assertRaises(ValueError):
                lib.LiteratureWorkflow(bad)
        with self.assertRaises(ValueError):
            lib.LiteratureScreener({'inclusion': [dict(INCLUDE[0], feilds=['title'])]})

    def test_workflow_export(self):
        config = lib.configure_workflow('urban heat', ['heat'], inclusion=INCLUDE, exclusion=EXCLUDE,
                                        export_formats=['json', 'csv', 'bibtex', 'ris'])
        source = [GOOD, GOOD, OTHER]
        before = copy.deepcopy(source)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'run'
            result = lib.LiteratureWorkflow(config).run(records=source, output=dest)
            self.assertEqual(result['screening']['included'], 1)
            self.assertEqual(result['search']['records'], before)
            self.assertEqual(source, before)
            self.assertEqual(json.loads((dest / 'report.json').read_text()), result)
            with (dest / 'included.csv').open() as file:
                self.assertEqual(list(csv.DictReader(file))[0]['title'], GOOD['title'])
            for file in ('included.ris', 'included.bib'):
                self.assertIn(GOOD['title'], (dest / file).read_text())
            with self.assertRaises(FileExistsError):
                lib.LiteratureWorkflow(config).run(records=source, output=dest)

    def test_executable_reference_examples(self):
        for skill in ('literature-search-loop', 'literature-deduplication', 'literature-screening'):
            doc = next((ROOT / skill / 'references').glob('implementation*.md'))
            code = re.search(r'```python\n(.*?)\n```', doc.read_text(), re.S)[1]
            subprocess.run([sys.executable, '-B', '-c', code], cwd=ROOT, check=True)

    def test_documented_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            example = (ROOT / 'literature-workflow/references/implementation-and-examples.md').read_text()
            records = re.search(r'```json\n(.*?)\n```', example, re.S)[1]
            (base / 'records.json').write_text(records)
            cmd = [sys.executable, '-B', str(ROOT / 'scripts/literature.py'),
                   '--config', str(ROOT / 'literature-workflow/references/example.json'),
                   '--records', 'records.json', '--output', 'out']
            subprocess.run(cmd, cwd=base, capture_output=True, check=True)
            result = json.loads((base / 'out/report.json').read_text())
            self.assertEqual(result['screening']['included'], 1)
            self.assertEqual(result['screening']['excluded'], 1)

    def test_cli_conflicts_never_enter_included_exports(self):
        rows = [dict(GOOD, abstract=t) for t in ('p < 0.05', 'p > 0.05', 'p &lt; 0.05')]
        rows.append(dict(GOOD, doi='10.1234/independent', title='UHI satellite observations'))
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / 'records.json').write_text(json.dumps(rows))
            cmd = [sys.executable, '-B', str(ROOT / 'scripts/literature.py'),
                   '--config', str(ROOT / 'literature-workflow/references/example.json'),
                   '--records', 'records.json', '--output', 'out']
            run = subprocess.run(cmd, cwd=base, capture_output=True, check=True)
            self.assertEqual(json.loads(run.stdout), dict(total=3, included=1, excluded=0, pending=2))
            report = json.loads((base / 'out/report.json').read_text())
            self.assertEqual(report['search']['records'], rows)
            self.assertEqual(report['deduplication']['duplicate_count'], 1)
            group = report['deduplication']['duplicate_groups'][0]
            self.assertEqual({group['representative'], *group['duplicates']}, {0, 2})
            for paper in report['screening']['pending_papers']:
                self.assertEqual(paper['screening_decision']['conflicts'], ['abstract'])
            for suffix in ('json', 'csv', 'bib', 'ris'):
                output = (base / f'out/included.{suffix}').read_text()
                self.assertIn(rows[-1]['doi'], output)
                self.assertNotIn(GOOD['doi'], output)

    def test_mathml_operators_remain_distinct(self):
        for x, y in [('lt','gt'), ('minus','plus'), ('leq','lt'), ('times','divide'),
                     ('neq','eq'), ('approx','equivalent')]:
            def formula(op):
                return ('<mml:math><mml:apply><mml:' + op + '/><mml:ci>p</mml:ci>'
                        '<mml:cn>0.05</mml:cn></mml:apply></mml:math>')
            rows = [dict(GOOD, abstract=formula(op)) for op in (x,y)]
            self.check_orders(rows, (2, 0, 0, 2))
            with crossref_response([dict(title=[r['title']], DOI=r['doi'], abstract=r['abstract'],
                                         issued={'date-parts': [[2021]]}) for r in rows]):
                records = lib.crossref('heat', 'crossref', 2)
                self.assertNotEqual(records[0]['abstract'], records[1]['abstract'])
                self.check_orders(records, (2, 0, 0, 2))

    def test_mathml_fractions_keep_arguments_in_local_crossref_and_exports(self):
        def fraction(a, b):
            return (f'<mml:math><mml:mfrac><mml:mn>{a}</mml:mn><mml:mn>{b}</mml:mn>'
                    '</mml:mfrac></mml:math>')

        formulas = [fraction(1, 125), fraction(11, 25)]
        local = [dict(GOOD, abstract=t) for t in formulas]
        equivalent = formulas[0].replace('mml:', '').replace('><', '>\n  <')
        items = [dict(title=[GOOD['title']], DOI=GOOD['doi'], abstract=t,
                      issued={'date-parts': [[2021]]}) for t in formulas]
        with crossref_response(items):
            imported = lib.crossref('heat', 'crossref', len(items))
        self.assertNotEqual(imported[0]['abstract'], imported[1]['abstract'])
        self.assertEqual([row['crossref_raw'] for row in imported], items)
        self.check_orders([local[0], imported[0], dict(GOOD, abstract=equivalent)], (1, 1, 0, 0))
        for rows in (local, imported, [local[0], imported[1], imported[0]]):
            result = self.check_orders(rows, (2, 0, 0, 2))
            for paper in result['screening']['pending_papers']:
                self.assertEqual(paper['screening_decision']['conflicts'], ['abstract'])
        with tempfile.TemporaryDirectory() as tmp:
            for i, order in enumerate(permutations(local)):
                dest = Path(tmp) / str(i)
                lib.LiteratureWorkflow(EXAMPLE).run(records=list(order), output=dest)
                self.assertEqual(json.loads((dest / 'included.json').read_text()), [])
                for suffix in ('csv', 'bib', 'ris'):
                    self.assertNotIn(GOOD['doi'], (dest / f'included.{suffix}').read_text())

    def test_nested_and_content_mathml_preserve_child_boundaries(self):
        for template in (
                '<mroot>{}</mroot>', '<mfrac><msqrt>{}</msqrt><mn>2</mn></mfrac>',
                '<mrow>{}</mrow>', '<msubsup><mi>x</mi>{}</msubsup>',
                '<mtable><mtr><mtd>{}</mtd></mtr></mtable>',
                '<apply><plus/>{}</apply>'):
            with self.subTest(template=template):
                self.check_orders([dict(GOOD, abstract='<math>' + template.format(
                    f'<mn>{a}</mn><mn>{b}</mn>') + '</math>') for a, b in [(1, 125), (11, 25)]],
                    (2, 0, 0, 2))
        for left, right in (
                ('<apply><sin/><ci>x</ci></apply>', '<apply><cos/><ci>x</ci></apply>'),
                ('<cn type="rational">1<sep/>2</cn>', '<cn type="e-notation">1<sep/>2</cn>'),
                ('<mfrac><mi>a,b</mi><mi>c</mi></mfrac>', '<mfrac><mi>a</mi><mi>b,c</mi></mfrac>'),
                ('<mi>a+b</mi><mo>+</mo><mi>c</mi>', '<mi>a</mi><mo>+</mo><mi>b+c</mi>'),
                ('<mn>1</mn></math><math><mn>125</mn>', '<mn>11</mn></math><math><mn>25</mn>'),
                ('<mrow><mi>a</mi><mo>+</mo><mi>b</mi></mrow><mi>c</mi>',
                 '<mi>a</mi><mo>+</mo><mrow><mi>b</mi><mi>c</mi></mrow>')):
            with self.subTest(left=left):
                self.check_orders([dict(GOOD, abstract=f'<math>{s}</math>') for s in (left, right)],
                                  (2, 0, 0, 2))

    def test_mathml_equivalent_markup_and_plain_symbols(self):
        for markup, text in (
                ('<mi>p</mi><mo>&lt;</mo><mn>0.05</mn>', 'p < 0.05'),
                ('<mi>x</mi><mo>=</mo><mo>−</mo><mn>2.5</mn>', 'x = -2.5'),
                ('<mrow><mi>p</mi><mo>≤</mo><mn>0.05</mn></mrow>', 'p &lt;= 0.05'),
                ('<msup><mi>m</mi><mn>2</mn></msup>', 'm<sup>2</sup>'),
                ('<apply><minus/><ci>x</ci><cn>1</cn></apply>',
                 '<mml:math><mml:apply><mml:minus/><mml:ci>x</mml:ci><mml:cn>1</mml:cn>'
                 '</mml:apply></mml:math>')):
            with self.subTest(markup=markup):
                self.check_orders([dict(GOOD, abstract=s) for s in (f'<math>{markup}</math>', text)],
                                  (1, 1, 0, 0))

    def test_mathml_attributes_preserve_interval_and_unknown_semantics(self):
        def interval(attrs):
            return f'<interval {attrs}><cn>0</cn><cn>0.05</cn></interval>'

        plain = interval('closure="open"')
        styled = ('<mml:math xmlns:mml="http://www.w3.org/1998/Math/MathML">'
                  + interval('id="r1" style="color:red" closure="open" mathcolor="red"')
                  + '</mml:math>')
        self.check_orders([dict(GOOD, abstract=t) for t in (plain, styled)], (1, 1, 0, 0))
        for other in (interval('closure="closed"'), interval('closure="open" intent="other"')):
            with self.subTest(other=other):
                rows = [dict(GOOD, abstract=t) for t in (plain, other)]
                self.check_orders(rows, (2, 0, 0, 2))
                with crossref_response([dict(title=[r['title']], DOI=r['doi'], abstract=r['abstract'],
                                             issued={'date-parts': [[2021]]}) for r in rows]):
                    self.check_orders(lib.crossref('heat', 'crossref', 2), (2, 0, 0, 2))

    def test_mathml_metadata_never_supplies_screening_terms(self):
        title = 'Population survival model'
        for body in (
            '<mml:mi xlink:href="https://example.org/UHI/satellite">x</mml:mi>',
            '<mi xref="urban-heat-island-satellite">x</mi>',
            '<semantics><mi>x</mi><annotation encoding="text/plain">UHI satellite</annotation></semantics>',
            '<mphantom><mtext>UHI satellite</mtext></mphantom><mi>x</mi>',
        ):
            with self.subTest(body=body):
                abstract = 'Estimated <mml:math>' + body + '</mml:math>.'
                local = dict(GOOD, title=title, abstract=abstract)
                self.check_orders([local], (1, 0, 1, 0))
                raw = dict(title=[title], DOI=GOOD['doi'], abstract=abstract, issued={'date-parts': [[2021]]})
                with crossref_response([raw]):
                    provider = lib.LiteratureWorkflow(EXAMPLE, lib.crossref).run()
                row = provider['search']['records'][0]
                self.assertEqual(row['crossref_raw'], raw)
                self.assertEqual(row['abstract'], 'Estimated x.')
                self.assertEqual(provider['screening']['included'], 0)
                self.check_orders([row, local], (1, 0, 1, 0))
        visible = '<math><mtext>UHI satellite</mtext></math>'
        self.check_orders([dict(GOOD, title=title, abstract=visible)], (1, 1, 0, 0))

    def test_type_drives_container_and_export_fields(self):
        types = [
            ('book-chapter', 'incollection', 'CHAP', 'booktitle', 'T2'),
            ('proceedings-article', 'inproceedings', 'CPAPER', 'booktitle', 'T2'),
            ('journal-article', 'article', 'JOUR', 'journal', 'JO'),
            ('book', 'book', 'BOOK', None, None),
            ('posted-content', 'misc', 'GEN', None, None),
            ('unknown-custom-type', 'misc', 'GEN', None, None),
        ]
        for kind, bib, ris, container_key, ris_tag in types:
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                name = 'Evidence Collection'
                title = '<i>Urban heat island</i> by satellite'
                raw = dict(type=kind, title=[title], DOI=GOOD['doi'],
                           **{'container-title': [name], 'issued': {'date-parts': [[2021]]}})
                with crossref_response([raw]):
                    imported = lib.crossref('heat', 'crossref', 1)[0]
                for key, record in [('crossref', imported), ('local', dict(GOOD, type=kind,
                                                                          journal=name, title=title))]:
                    out = Path(tmp) / key
                    result = lib.LiteratureWorkflow(EXAMPLE).run(records=[record], output=out)
                    self.assertEqual(result['search']['records'][0], record)
                    self.assertEqual(json.loads((out / 'included.json').read_text())[0]['type'], kind)
                    with (out / 'included.csv').open() as stream:
                        csv_row = next(csv.DictReader(stream))
                    self.assertEqual(csv_row['type'], kind)
                    self.assertEqual(csv_row['title'], 'Urban heat island by satellite')
                    bibtex = (out / 'included.bib').read_text()
                    ris_text = (out / 'included.ris').read_text()
                    self.assertTrue(bibtex.startswith('@' + bib + '{'))
                    self.assertTrue(ris_text.startswith('TY  - ' + ris + '\n'))
                    self.assertNotIn('<i>', bibtex + ris_text)
                    if kind != 'journal-article':
                        self.assertNotIn('journal = ', bibtex)
                        self.assertNotIn('JO  - ', ris_text)
                    if container_key:
                        self.assertIn(container_key + ' = {' + name + '}', bibtex)
                        self.assertIn(ris_tag + '  - ' + name, ris_text)

    def test_duplicate_json_fields_and_rule_shape_fail_before_export(self):
        config = '{"screening":{"inclusion":[{"name":"topic","keywords":["UHI"]}]},"export":{"formats":["json"]}}'
        row = '{"title":"UHI review","abstract":"existing"}'
        repeated = ('"exclusion":[{"name":"reviews","keywords":["review"]}],'
                    '"exclusion":[{"name":"editorials","keywords":["editorial"]}],')
        for cfg, record in (
                (config.replace('"inclusion":', repeated + '"inclusion":'), row),
                (config.replace('"keywords":', '"keywords":["other"],"keywords":'), row),
                (config, row.replace('"title":', '"title":"other","title":')),
                (config, row.replace('"existing"', '{"value":"UHI"}')),
                (config, row.replace('"existing"', '["UHI"]'))):
            with self.subTest(cfg=cfg, record=record), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                (root / 'c.json').write_text(cfg)
                (root / 'r.json').write_text('[' + record + ']')
                proc = subprocess.run([sys.executable, '-B', ROOT / 'scripts/literature.py', '--config', 'c.json',
                                       '--records', 'r.json', '--output', 'out'], cwd=root, capture_output=True)
                self.assertEqual(proc.returncode, 2)
                self.assertFalse((root / 'out').exists())
                self.assertNotIn(b'Traceback', proc.stderr)
        for rule in (dict(type='range', min=2010, max=2024, keywords=['ignored']),
                     dict(keywords=['UHI'], values=['ignored']), dict(keywords=['UHI'], min=2020),
                     dict(type='exclude_values', values=['review'], keywords=['ignored'])):
            with self.subTest(rule=rule), self.assertRaises(ValueError):
                lib.LiteratureScreener({'inclusion': [dict(rule, name='criterion')]})

    def test_abstract_never_uses_container_repr_as_visible_text(self):
        hidden = '<math><mi href="https://example.org/UHI/satellite">x</mi></math>'
        base = dict(title='Population survival model', year=2020)
        self.check_orders([dict(base, abstract=hidden)], (1, 0, 1, 0))
        self.check_orders([dict(base, abstract=None)], (1, 0, 0, 1))
        for value in ([hidden], {'source': 'UHI satellite'}, 12, False, []):
            with self.subTest(value=value):
                row = dict(base, abstract=value)
                for obj in (row, dict(base, crossref_raw={'abstract': value})):
                    with self.assertRaises(ValueError):
                        lib.LiteratureWorkflow(EXAMPLE).run(records=[obj])
                    with self.assertRaises(ValueError):
                        lib.LiteratureScreener(EXAMPLE['screening']).screen([obj])
                with crossref_response([dict(title=[row['title']], abstract=value)]), self.assertRaises(ValueError):
                    lib.crossref('heat', 'crossref', 1)

    def test_hidden_html_and_mathml_selection_do_not_supply_keywords(self):
        title = 'Coastal erosion'
        for extra in ('<script>UHI satellite</script>', '<style>UHI satellite</style>',
                      '<template><b>UHI satellite</b></template>', '<span hidden>UHI satellite</span>',
                      '<div style="display: none !important"><br><em>UHI satellite</em></div>',
                      '<span hidden="hidden">UHI satellite</span>',
                      '<span style="visibility:hidden">UHI satellite</span>',
                      '<math><maction actiontype="toggle" selection="1">'
                      '<mi>x</mi><mtext>UHI satellite</mtext></maction></math>',
                      '<math><maction actiontype="toggle" selection="1">'
                      '<mi hidden>x</mi><mtext>UHI satellite</mtext></maction></math>',
                      '<mml:math><mml:maction actiontype="tooltip"><mml:mi>x</mml:mi>'
                      '<mml:mtext>UHI satellite</mml:mtext></mml:maction></mml:math>'):
            with self.subTest(extra=extra):
                abstract = 'Coastal erosion. ' + extra + ' Visible.'
                row = dict(GOOD, title=title, abstract=abstract)
                self.check_orders([row], (1, 0, 1, 0))
                raw = dict(title=[title], abstract=abstract, issued={'date-parts': [[2021]]})
                with crossref_response([raw]):
                    result = lib.LiteratureWorkflow(EXAMPLE, lib.crossref).run()
                saved = result['search']['records'][0]
                self.assertNotIn('UHI', saved['abstract'])
                self.assertIn('Visible.', saved['abstract'])
                self.assertEqual(saved['crossref_raw'], raw)
                self.assertEqual(result['screening']['excluded'], 1)
        for markup in ('<math><maction actiontype="toggle" selection="2"><mi>x</mi>'
                       '<mtext>UHI satellite</mtext></maction></math>',
                       '<span hidden>not shown</span>UHI satellite'):
            self.check_orders([dict(GOOD, title=title, abstract=markup)], (1, 1, 0, 0))
