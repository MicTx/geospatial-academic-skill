import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import paper_loop as p
import routes


class Contract(unittest.TestCase):
    def test_outlines_never_expand(self):
        for goal in ['只要提纲', '只需提纲', '只需要提纲', '只做提纲', '只要提纲，不写正文',
                     '只列提纲', '只想要提纲', '给个提纲', '只需一份大纲', '只做提纲，不要写论文', '仅限论文提纲', '按15步写论文，先不写正文',
                     'only prepare an outline', 'paper outline only']:
            with self.subTest(goal=goal):
                s = p.plan('导师，已有结果，' + goal)
                self.assertEqual(s['steps'], ['research-paper-writing'])
                self.assertEqual(s['deliverable'], 'outline')
                self.assertIn('1–12', p.brief(s)['task'])
                p.advance(s, 'fail', '缺跨区验证')
                self.assertEqual(s['status'], 'blocked')

    def test_no_audit_is_preserved(self):
        for goal in ['只润色摘要，不要预审', '只做摘要润色，不做预审', '润色，不要预审',
                     'only proofread the abstract, no peer review', 'only polish the abstract without peer review']:
            s = p.plan('导师，已有初稿，' + goal)
            self.assertEqual(s['steps'], ['research-paper-writing'], goal)
            self.assertEqual(s['deliverable'], 'polish')
            self.assertIn('润色', p.brief(s)['task'])
            self.assertIn(p.AUDIT, s['excluded'])
            p.advance(s, 'fail', '补审', p.AUDIT)
            self.assertEqual(s['status'], 'blocked')

    def test_limits_and_repairs(self):
        for goal in ['只做结果验收', '仅限结果验收', '仅验收结果', 'only run an acceptance gate',
                     'run an acceptance gate only', '只做结果验收，只列问题', 'Results available, run an acceptance gate']:
            s = p.plan('导师 ' + goal)
            self.assertEqual(s['steps'], ['acceptance-gate'])
            p.advance(s, 'fail', '缺跨区验证')
            self.assertEqual(s['status'], 'blocked', goal)
        for goal in ['导师，不要写论文', '导师，只做未定义任务', '导师，已有结果，只做泡咖啡',
                     '只做结果验收，不要验收结果']:
            with self.assertRaises(ValueError, msg=goal):
                p.plan(goal)
        self.assertEqual(p.plan('导师，只做文献去重和筛选')['steps'],
                         ['literature-deduplication', 'literature-screening'])
        self.assertEqual(p.plan('导师，已有审稿意见，只回复审稿意见')['steps'], ['revision-letter'])
        self.assertNotIn('literature-search-loop', p.plan('导师，写论文，不要检索文献')['steps'])

    def test_polish_and_check_are_distinct(self):
        for goal in ['只检查论文逻辑，不改稿', '只做论文逻辑检查，不改写正文',
                     '只做逻辑检查', '只做结构检查', 'only check the abstract']:
            s = p.plan('导师，已有初稿，' + goal)
            self.assertEqual(s['steps'], ['research-paper-writing'], goal)
            self.assertIn('不改写正文', p.brief(s)['task'])
        for goal in ['只修改摘要', '只改方法', '只写一个摘要', '仅修改讨论部分', 'only edit the abstract']:
            s = p.plan('导师，已有初稿，' + goal)
            self.assertEqual(s['deliverable'], 'section', goal)
            self.assertTrue(s['scoped'])

    def test_explicit_limits(self):
        s = p.plan('导师，已有结果，验收一下', only=['acceptance-gate'])
        self.assertEqual(s['allowed_steps'], ['acceptance-gate'])
        p.advance(s, 'fail', '缺跨区验证')
        self.assertEqual(s['status'], 'blocked')
        with self.assertRaises(ValueError):
            p.plan('导师，不要预审', only=[p.AUDIT])

    def test_published_routes(self):
        self.assertIn(routes.table(), (p.ROOT / 'AGENT.md').read_text())
        for name, triggers in routes.ALIASES.items():
            for phrase in triggers:
                with self.subTest(name=name, phrase=phrase):
                    s = p.plan(phrase)
                    self.assertIn(name, s['steps'] + s['context'])

    def test_every_entry_requires_rules(self):
        for skill in p.TRIGGERS:
            path = p.ROOT / p.directory(skill)
            text = (path / 'SKILL.md').read_text()
            self.assertIn('](./rules.md)', text, skill)
            self.assertIn('AGENT.md#paper-loop)', text, skill)
            self.assertTrue((path / 'rules.md').read_text().strip())
        s = p.plan('遥感，只做结果验收')
        self.assertEqual(p.rule_files(s), ['acceptance-gate/rules.md',
                                          'domain-skills/remote-sensing/rules.md'])
        with tempfile.TemporaryDirectory() as temp, patch.object(p, 'ROOT', Path(temp)):
            with self.assertRaises((ValueError, OSError)):
                p.advance(s, 'pass', '无规则不可放行')
        self.assertEqual(s['history'], [])

    def test_negated_actions_do_not_enter_plans(self):
        cases = [
            ('只做文献筛选，不登录数据库', 'literature-screening', 'literature-login'),
            ('只做文献去重，不下载全文', 'literature-deduplication', 'literature-pdf'),
            ('只做结果验收，别做定量分析', 'acceptance-gate', 'quantitative-methods'),
            ('仅结果验收，勿做因果推断', 'acceptance-gate', 'causal-inference'),
            ('只做预审，不修改正文', p.AUDIT, 'research-paper-writing'),
            ('只做预审，不想改摘要', p.AUDIT, 'research-paper-writing'),
            ('只做文献去重，别筛选文献', 'literature-deduplication', 'literature-screening'),
            ('只做结果验收，不能做定量分析', 'acceptance-gate', 'quantitative-methods'),
            ('只做预审，不允许润色', p.AUDIT, 'research-paper-writing'),
            ('only screening, no database login', 'literature-screening', 'literature-login'),
            ('only screening, never log in', 'literature-screening', 'literature-login'),
        ]
        for goal, step, banned in cases:
            for only in ([], [step]):
                with self.subTest(goal=goal, only=only):
                    s = p.plan(goal, only=only)
                    self.assertEqual(s['steps'], [step])
                    self.assertIn(banned, s['excluded'])
                    self.assertTrue(s['prohibitions'])
                    p.advance(s, 'fail', '返工', banned)
                    self.assertEqual(s['status'], 'blocked')
            with self.assertRaises(ValueError, msg=goal):
                p.plan(goal, only=[step, banned])

    def test_negative_clause_is_separate_from_output(self):
        for goal in ('导师，写论文，不做文献检索和筛选', '导师，写论文，不要检索或筛选文献',
                     '导师，写论文，跳过文献检索、去重及筛选'):
            state = p.plan(goal)
            for name in ('literature-search-loop', 'literature-screening'):
                self.assertIn(name, state['excluded'])
                self.assertNotIn(name, state['steps'])
        for goal in ('写论文，不要润色', '导师，已有结果，全流程论文，不要润色'):
            self.assertIn('research-paper-writing', p.plan(goal)['steps'])
        self.assertEqual(p.plan('只润色摘要，不修改正文')['deliverable'], 'polish')
        self.assertEqual(p.plan('导师，已有结果，写论文，不要正文')['deliverable'], 'outline')
        for goal in ('只写摘要，不写摘要', '只改摘要，不改摘要'):
            with self.assertRaises(ValueError, msg=goal):
                p.plan(goal)

    def test_no_implicit_autoresearch(self):
        for goal in ['只做定量分析，不运行自主实验', '只做定量分析，不开展自主实验', '只做定量分析，勿自动调参',
                     'only quantitative methods, never run codex-autoresearch']:
            s = p.plan(goal, only=['quantitative-methods'])
            self.assertNotIn('codex-autoresearch', [item['name'] for item in p.companions(s)])
            self.assertTrue(s['prohibitions'])

    def test_coordinated_and_postposed_denials(self):
        for restriction in ['无须登录数据库或下载全文', '登录数据库和下载全文都不要做',
                            '登录数据库、下载全文一律禁止', '登录数据库和下载全文都不要做了',
                            '登录数据库和下载全文都不要做了，谢谢', '登录数据库和下载全文都不需要做啦', '毋须登录和下载全文',
                            '请勿登录数据库，也别下载全文', '不需要登录数据库、下载全文']:
            with self.subTest(restriction=restriction):
                s = p.plan('导师，只做文献筛选，' + restriction)
                self.assertEqual(s['steps'], ['literature-screening'])
                self.assertTrue({'literature-login', 'literature-pdf'} <= set(s['excluded']))
        for restriction in ['无须自动调参', '自动调参不要做', '不开展自主实验', '自动调参和自主实验都禁止']:
            s = p.plan('导师，只做定量分析，' + restriction)
            self.assertNotIn('codex-autoresearch', [x['name'] for x in p.companions(s)])
        self.assertEqual(p.plan('导师，只做预审，无须修改正文')['steps'], [p.AUDIT])

    def test_material_is_not_a_command(self):
        expected = [p.AUDIT, 'research-paper-writing', p.AUDIT]
        for missing in ('没有审稿意见', '未收到审稿意见', '暂无审稿人意见', '审稿意见尚未收到',
                        '还没有审稿意见', 'no reviewer comments', 'without reviewer comments'):
            for material in ('auto', 'draft'):
                with self.subTest(missing=missing, material=material):
                    state = p.plan('导师，已有初稿，' + missing + '，预审并润色', material)
                    self.assertEqual((state['material'], state['steps']), ('draft', expected))
        self.assertEqual(p.plan('导师，已有初稿，审稿意见，预审并润色', 'draft')['steps'], expected)
        self.assertEqual(p.plan('导师，已有初稿，收到审稿意见，回复审稿', 'draft')['steps'][0],
                         'revision-letter')
        self.assertNotIn('revision-letter', p.plan('已有初稿，检查“审稿意见”一词，预审', 'draft')['steps'])

    def test_permissions_and_scope_are_separate(self):
        for denied in ('未授权登录数据库或下载全文', '没有授权登录数据库和下载全文',
                       '登录数据库、下载全文均未授权', '登录数据库和下载全文不在范围内',
                       '排除登录数据库和下载全文', '未允许登录及下载全文',
                       'no permission to log in or download full text'):
            with self.subTest(denied=denied):
                goal = '导师，仅做文献筛选，' + denied
                for only in ([], ['literature-screening']):
                    state = p.plan(goal, only=only)
                    self.assertEqual(state['steps'], ['literature-screening'])
                    self.assertTrue({'literature-login','literature-pdf'} <= set(state['excluded']))
                    p.advance(state, 'fail', '需更多权限', 'literature-login')
                    self.assertEqual(state['status'], 'blocked')
                with self.assertRaises(ValueError):
                    p.plan(goal, only=['literature-screening','literature-login'])

    def test_companions_need_positive_intent(self):
        for denied in ('未授权自动调参', '自动调参没有授权', '没有同意自动调参', '自动调参除外',
                       '未授权运行自主实验', '“是否应该自动调参”是审稿人的问题',
                       '评估自动调参的风险', '题目是基于自动调参的模型', '自动调参是否合适？'):
            with self.subTest(denied=denied):
                state = p.plan('只做定量分析，' + denied, only=['quantitative-methods'])
                self.assertNotIn('codex-autoresearch',[item['name'] for item in p.companions(state)])
        self.assertIn('codex-autoresearch', [c['name'] for c in p.companions(p.plan('定量分析，请运行自主实验'))])
        s = p.plan('只做预审，不希望润色', only=[p.AUDIT])
        self.assertNotIn('research-writing-skill', [c['name'] for c in p.companions(s)])
        self.assertEqual(p.plan('只做预审，不对全文润色')['steps'], [p.AUDIT])
        self.assertEqual(p.plan('只做文献去重，不涉及文献筛选')['steps'], ['literature-deduplication'])

    def test_repair_cannot_add_unrequested_privileged_action(self):
        s = p.plan('导师，写论文，全流程')
        p.advance(s, 'fail', '查库需要新增登录', 'literature-login')
        self.assertEqual(s['status'], 'blocked')
        self.assertEqual(s['retries'], 0)
        self.assertNotIn('literature-login', s['steps'])

    def test_questions_are_not_executable_even_in_coordinated_lists(self):
        for words in ('是否要登录数据库和下载全文？', '登录数据库和下载全文？',
                      '审稿人问是否应该登录数据库和下载全文', '无需“登录数据库”或“下载全文”',
                      '讨论登录数据库和下载全文的风险', '暂未获准登录数据库和下载全文'):
            goal = '只做文献筛选，' + words
            with self.subTest(words=words):
                state = p.plan(goal)
                self.assertEqual(state['requested_operations'], [])
                self.assertEqual(state['steps'], ['literature-screening'])
                with self.assertRaises(ValueError):
                    p.plan(goal, only=['literature-screening', 'literature-login'])
        for text in ('只做定量分析，自动调参？', '只做定量分析，是否建议登录数据库并自动调参？'):
            self.assertEqual(p.plan(text)['requested_operations'], [])
        requested = p.plan('请登录数据库并下载全文')
        self.assertEqual(requested['steps'], ['literature-login', 'literature-pdf'])
        self.assertEqual(requested['requested_operations'], ['download', 'login'])

    def test_negative_material_does_not_swallow_requested_work(self):
        for words in ('已有初稿，还没收到审稿意见，预审并润色', '只有初稿，尚无任何审稿意见，预审并润色',
                      'manuscript draft, no reviewer comments, peer review and polish'):
            self.assertEqual(p.plan(words)['steps'], [p.AUDIT, 'research-paper-writing', p.AUDIT])
        self.assertEqual(p.plan('有初稿，没有分析结果，只做预审')['material'], 'draft')

    def test_authorization_condition_applies_to_whole_object_list(self):
        for suffix in ('未经我授权不得操作', '需经我授权后再做', '没有得到我的许可就别做',
                       '只有我同意才能进行', '必须经我批准', '在得到许可之前不得执行'):
            with self.subTest(suffix=suffix):
                s = p.plan('只做文献筛选，登录数据库和下载全文' + suffix)
                self.assertEqual(s['steps'], ['literature-screening'])
                self.assertEqual(s['requested_operations'], [])
                s = p.plan('只做定量分析，自动调参' + suffix)
                self.assertNotIn('codex-autoresearch', [x['name'] for x in p.companions(s)])

    def test_language_is_not_a_revision_request(self):
        for fragment in ('还没收到期刊的审稿意见', '没有收到编辑转来的审稿意见',
                         '暂无任何正式的审稿人意见', '审稿意见目前还没收到'):
            for material in ('draft', 'auto'):
                with self.subTest(fragment=fragment, material=material):
                    s = p.plan(f'导师，已有初稿，{fragment}，预审并润色，中文回复', material)
                    self.assertEqual(s['material'], 'draft')
                    self.assertEqual(s['language'], 'zh')
                    self.assertEqual(s['steps'], [p.AUDIT,'research-paper-writing',p.AUDIT])
        for request in ('回复审稿人意见，中文回复', '答复审稿人的意见', '已有初稿，已收到审稿意见，只写回复信'):
            self.assertIn('revision-letter', p.plan(request, 'draft')['steps'])

    def test_permission_groups_survive_clause_boundaries(self):
        for gated in (
            '等我授权后，再登录数据库并下载全文',
            '如果获得授权，请登录数据库，下载全文',
            '请先征得我的同意，然后登录数据库并下载全文',
            '只有我同意，才可以登录数据库、下载全文',
            '登录数据库，下载全文，以上均未授权',
            '登录数据库和下载全文，必须先经我批准',
            'If I approve, log in and download the full text',
            'log in, download the PDF, only after my approval',
            '待我确认后，\n请登录数据库并下载全文',
            '等我授权后再登录数据库，下载全文',
            '在我同意后，先从题录开始，再登录数据库并下载全文',
            '一旦我同意，登录数据库并下载全文',
            '如果获得许可，先筛选文献，登录数据库并下载全文',
            '在我确认前，登录数据库并下载全文',
            '登录数据库，下载全文都不要做',
            '禁止登录数据库，下载全文',
            'Once I authorize you, log in and download the PDF',
        ):
            with self.subTest(gated=gated):
                goal = '导师，只做文献筛选，' + gated
                s = p.plan(goal)
                self.assertEqual(s['requested_operations'], [])
                self.assertEqual(s['steps'], ['literature-screening'])
                self.assertTrue({'literature-login', 'literature-pdf'} <= set(s['excluded']))
                with self.assertRaises(ValueError):
                    p.plan(goal, only=['literature-screening', 'literature-login'])
        for suffix in ['等我确认后，再自动调参', 'If approved, run codex-autoresearch',
                       '自动调参，需先征得同意']:
            s = p.plan('只做定量分析，' + suffix, only=['quantitative-methods'])
            self.assertFalse(s['requested_operations'])
            self.assertNotIn('codex-autoresearch', [c['name'] for c in p.companions(s)])
        requested = p.plan('请登录数据库，下载全文需先获得批准')
        self.assertEqual(requested['requested_operations'], ['login'])
        self.assertEqual(requested['steps'], ['literature-login'])
        self.assertEqual(p.plan('请登录数据库，再下载全文')['requested_operations'], ['download', 'login'])
        self.assertEqual(p.plan('已获授权，请登录数据库并下载全文')['requested_operations'], ['download', 'login'])
        self.assertEqual(p.plan('先登录数据库，等我授权后，再下载全文')['requested_operations'], ['login'])
        self.assertEqual(p.plan('排除病例，登录数据库')['requested_operations'], ['login'])

    def test_incidental_response_is_not_a_revision(self):
        for subject in ('主题是 vegetation response to drought', '分析 dose-response curve',
                        '研究 response time', '比较 response variables', '主题为 coastal revision history'):
            with self.subTest(subject=subject):
                s = p.plan(f'导师，已有初稿，{subject}，预审并润色', 'draft')
                self.assertEqual(s['steps'], [p.AUDIT, 'research-paper-writing', p.AUDIT])
        for request in ('response', 'draft a response to the reviewers', 'reply to reviewer 2',
                        'author response letter', 'revision', 'reviewer rebuttal'):
            self.assertIn('revision-letter', p.plan(request, 'draft')['steps'])

    def test_stage_identity_survives_repairs_and_repeated_skills(self):
        sequence = [p.AUDIT, 'research-paper-writing', p.AUDIT]
        s = p.plan('预审，润色，再预审', only=sequence)
        self.assertEqual(s['steps'], sequence)
        self.assertEqual(s['allowed_steps'], sequence[:2])
        initial = list(s['stage_ids'])
        self.assertEqual(len(set(initial)), 3)
        p.advance(s, 'fail', '待核', p.AUDIT)
        p.advance(s, 'pass', '预审完成')
        p.advance(s, 'pass', '修改完成')
        p.advance(s, 'fail', '待核', p.AUDIT)
        self.assertEqual((s['status'], s['index']), ('active', 2))
        self.assertEqual(s['stage_ids'], initial)
        p.advance(s, 'pass', '终审完成')
        self.assertEqual(s['status'], 'done')
        s = p.plan('预审')
        first = s['stage_ids'][0]
        p.advance(s, 'fail', '缺基线', 'quantitative-methods')
        self.assertEqual(s['stage_ids'][1], first)
        self.assertNotEqual(s['stage_ids'][0], first)

    def test_restrictions_are_bound_before_scope_and_coordinated_actions(self):
        for mention in ('评估风险（登录数据库）', '讨论（登录数据库和下载全文）是否合理？',
                        '讨论是否需要(自动调参)', '示例（登录数据库，下载全文）'):
            self.assertEqual(p.plan('只做文献筛选，' + mention)['requested_operations'], [])
        for restriction in ('登录数据库、下载全文，都不允许', '登录数据库，下载全文，均不得执行',
                            '登录数据库并下载全文（未授权）', '登录数据库和下载全文，均不允许做'):
            with self.subTest(restriction=restriction):
                plan = p.plan('导师，只做文献筛选，' + restriction)
                self.assertEqual(plan['steps'], ['literature-screening'])
                self.assertFalse(plan['requested_operations'])
        for gate in ('only after I approve', 'only if I grant permission', 'only with my consent'):
            plan = p.plan('only quantitative methods, run codex-autoresearch ' + gate,
                          only=['quantitative-methods'])
            self.assertFalse(plan['requested_operations'])
            self.assertNotIn('codex-autoresearch', [c['name'] for c in p.companions(plan)])
        for suffix in ('预审并润色（未经许可不要登录数据库）', '预审并润色 (do not log in)',
                       '预审并润色，暂不返修', '研究 reviewer response time，预审并润色',
                       '预审并润色，不修回', '预审并润色并且等我同意后再登录数据库'):
            with self.subTest(suffix=suffix):
                plan = p.plan('导师，已有初稿，' + suffix, 'draft')
                self.assertEqual(plan['steps'], [p.AUDIT, 'research-paper-writing', p.AUDIT])
                self.assertFalse(plan['requested_operations'])

    def test_postposed_veto_is_independent_of_later_actions(self):
        for suffix in ('都不允许，自动调参也不允许', '均不得执行，暂不自动调参',
                       '以上均未授权，不做自主实验', '都禁止，等我同意后，再自动调参'):
            goal = '只做文献筛选，登录数据库，下载全文，' + suffix
            with self.subTest(goal=goal):
                state = p.plan(goal)
                self.assertEqual(state['steps'], ['literature-screening'])
                self.assertEqual(state['requested_operations'], [])
        for condition in ('only after I have approved', 'only after the author has agreed',
                          'only when explicitly authorized', 'once permission has been given'):
            goal = f'只做文献筛选，{condition}, log in and download the PDF'
            with self.subTest(goal=goal):
                legacy = p.plan('导师，登录数据库，下载全文，筛选文献')
                legacy.pop('policy_version')
                legacy['goal'] = goal
                for s in (p.plan(goal), p.reconcile_policy(legacy)):
                    self.assertEqual(s['requested_operations'], [])
                    self.assertEqual(s['steps'], ['literature-screening'])

    def test_directive_scope_owns_lists_and_preserves_negative_objects(self):
        operations = ('登录数据库', '下载全文', '自动调参')
        for heading in ('禁止以下操作：', '以下操作禁止：', '以下操作均不允许：', '未经允许不得：',
                        '禁止：', 'Do not perform these actions:'):
            for separator in ('\n', '\n- ', '\n  * ', '，', '、', '；'):
                with self.subTest(heading=heading, separator=separator):
                    items = separator.join(operations)
                    goal = '导师，只做文献筛选，' + heading + (separator if '\n' in separator else '') + items
                    for only in ((), ('literature-screening',)):
                        s = p.plan(goal, only=only)
                        self.assertEqual(s['steps'], ['literature-screening'])
                        self.assertEqual(s['requested_operations'], [])
                        self.assertTrue({'literature-login', 'literature-pdf'} <= set(s['excluded']))
                        self.assertEqual(s['allowed_steps'], ['literature-screening'])
                        p.advance(s, 'fail', '需要访问', 'literature-login')
                        self.assertEqual((s['status'], s['retries']), ('blocked', 0))
        for wording in ('禁止以下操作：\n1. 登录数据库\n2. 下载全文\n3. 自动调参',
                        '不允许以下操作:\n（1）登录数据库\n（2）下载全文\n（3）自动调参',
                        '请勿执行这些操作：\n• 登录数据库\n• 下载全文\n• 自动调参'):
            with self.subTest(wording=wording):
                s = p.plan('只做定量分析，' + wording, only=['quantitative-methods'])
                self.assertFalse(s['requested_operations'])
                self.assertTrue({'literature-login', 'literature-pdf'} <= set(s['excluded']))
                self.assertNotIn('codex-autoresearch', [x['name'] for x in p.companions(s)])

    def test_quoted_background_and_pending_questions_are_never_commands(self):
        for prefix in ('审稿人原话：', '审稿人问：', '论文题目是', '背景：', 'quoted: '):
            for items in ('请增加检索来源，登录数据库，下载全文', '下载全文，登录数据库',
                          '下载全文\n登录数据库\n自动调参', '自动调参，登录数据库，下载全文'):
                with self.subTest(prefix=prefix, items=items):
                    s = p.plan('导师，只做文献筛选，' + prefix + items)
                    self.assertEqual(s['steps'], ['literature-screening'])
                    self.assertEqual(s['requested_operations'], [])
        for phrase in ('先问我，再登录数据库并下载全文', '登录数据库，下载全文，先问我的意见',
                       '登录数据库、下载全文，请先询问我', 'ask me first, log in and download full text'):
            s = p.plan('导师，只做文献筛选，' + phrase)
            self.assertEqual(s['requested_operations'], [])
            self.assertEqual(s['steps'], ['literature-screening'])
        for phrase in ('先询问我，然后自动调参', '如果我同意，再自动调参'):
            s = p.plan('只做定量分析，' + phrase, only=['quantitative-methods'])
            self.assertFalse(s['requested_operations'])
            self.assertNotIn('codex-autoresearch', [x['name'] for x in p.companions(s)])

    def test_scope_end_and_positive_controls(self):
        for goal in ('审稿人原话：请登录数据库，下载全文。导师，只做文献筛选',
                     '论文题目是登录数据库，下载全文。只做文献筛选',
                     '审稿人原话：“登录数据库，下载全文”，只做文献筛选'):
            self.assertEqual(p.plan(goal)['steps'], ['literature-screening'])
        for goal in ('请登录数据库，再下载全文', '请执行以下操作：\n登录数据库\n下载全文',
                     '请执行以下操作：\n- 登录数据库\n- 下载全文'):
            self.assertEqual(p.plan(goal)['requested_operations'], ['download', 'login'])
        filtered = p.plan('请登录数据库、下载全文，并做文献筛选', only=['literature-screening'])
        self.assertEqual(filtered['requested_operations'], [])

    def test_list_scope_survives_item_punctuation_and_background_tasks(self):
        for heading in ('禁止以下操作：', '以下都不许做：', 'Do not do the following:', '先问过我再做：'):
            for bullets in ('- ', '1. ', '', '* ', '（一）'):
                for end in ('。', '.', ';', ''):
                    body = ''.join('\n' + bullets + term + end for term in
                                   ('登录数据库', '下载全文', '自动调参'))
                    with self.subTest(heading=heading, bullets=bullets, end=end):
                        s = p.plan('只做文献筛选，' + heading + body)
                        self.assertEqual((s['steps'], s['requested_operations']), (['literature-screening'], []))
                        self.assertTrue({'literature-login', 'literature-pdf'} <= set(s['excluded']))
        for section in ('审稿人原话：先检查附件，再修改摘要，登录数据库，下载全文',
                        '以下是审稿人原话：下载全文，登录数据库', '以下仅供参考：登录数据库，下载全文',
                        '审稿人建议：请增加来源，登录数据库，下载全文',
                        '审稿人原话：\n- 请先修改摘要。\n- 登录数据库。\n- 下载全文。',
                        '请先问过我，再登录数据库和下载全文'):
            with self.subTest(section=section):
                s = p.plan('导师，只做文献筛选，' + section)
                self.assertEqual((s['steps'], s['requested_operations']), (['literature-screening'], []))
        s = p.plan('导师，禁止以下操作：\n“登录数据库”\n“下载全文”\n任务：只做文献筛选')
        self.assertEqual(s['steps'], ['literature-screening'])
        self.assertTrue({'literature-login', 'literature-pdf'} <= set(s['excluded']))

    def test_narrow_delivery_after_restricted_list_and_local_reading(self):
        for final in ('只做文献筛选', '请整理文献筛选结果', '我的任务：只做文献筛选'):
            goal = '导师，禁止以下操作：\n登录数据库\n下载全文\n自动调参\n' + final
            state = p.plan(goal)
            self.assertEqual(state['steps'], ['literature-screening'])
            self.assertFalse(state['requested_operations'])
        for flags in ([], ['literature-pdf']):
            state = p.plan('导师，只做PDF解析，不下载全文', only=flags)
            self.assertEqual(state['steps'], ['literature-pdf'])
            self.assertFalse(state['requested_operations'])
            self.assertIn('不下载全文', state['prohibitions'])
        with self.assertRaises(ValueError):
            p.plan('literature-login', only=['literature-login'])

    def test_unpunctuated_list_owners_and_unknown_headings(self):
        for heading in ('禁止以下操作', '禁止事项', '## 禁止操作', '不允许以下动作', '审稿人原话',
                        'Reviewer comments', 'Do not perform the following', 'Forbidden actions:',
                        'The following actions are prohibited:', 'Examples:', '参考资料：'):
            with self.subTest(heading=heading):
                request = '只做文献筛选\n' + heading + '\n- 登录数据库\n- 下载全文\n- 自动调参'
                plan = p.plan(request)
                self.assertEqual(plan['requested_operations'], [])
                self.assertEqual(plan['steps'], ['literature-screening'])
        plan = p.plan('请执行以下操作\n1. 登录数据库\n2. 下载全文')
        self.assertEqual(plan['requested_operations'], ['download', 'login'])

    def test_restricted_list_items_cannot_act_as_author_boundaries(self):
        for lead in ('请修改摘要', '只写摘要', '请预审', '如何校验？', '第一个术语“表1”', '任务：请登录数据库',
                     '请修改摘要。但是需要翻译吗？', '请修改摘要，改为英文', 'Please proofread the abstract'):
            for prefix in ('禁止以下操作：', '审稿人原话：', '需我批准后才能做：'):
                with self.subTest(prefix=prefix, lead=lead):
                    goal = '导师，只做文献筛选，' + prefix + '\n- ' + lead + '\n- 登录数据库\n- 下载全文\n- 自动调参'
                    state = p.plan(goal)
                    self.assertEqual(state['steps'], ['literature-screening'])
                    self.assertEqual(state['allowed_steps'], state['steps'])
                    self.assertFalse(state['requested_operations'])
                    p.advance(state, 'fail', '请求实验', 'quantitative-methods')
                    self.assertEqual((state['status'], state['retries']), ('blocked', 0))
        for lead in ('请核对“表1”', '请核对表1', '“表1”的单位应修正', '请核实 `Table A`'):
            s = p.plan('导师，只做文献筛选，审稿人原话：' + lead + '，登录数据库，下载全文')
            self.assertFalse(s['requested_operations'])
            self.assertEqual(s['steps'], ['literature-screening'])
        s = p.plan('审稿人原话：\n- 只修改摘要\n- 下载全文\n我的任务：请登录数据库')
        self.assertEqual(s['requested_operations'], ['login'])
        self.assertEqual(s['steps'], ['literature-login'])

    def test_incidental_skill_inside_a_topic_does_not_end_the_section(self):
        for heading in ['论文题目：', '研究背景：', '审稿人原话：']:
            for intro in ('请修改摘要', '只做预审', '如何验证？', '题目含“表1”'):
                goal = '导师，只做文献筛选，' + heading + '\n' + intro + '\n登录数据库\n下载全文\n自动调参'
                with self.subTest(goal=goal):
                    state = p.plan(goal)
                    self.assertEqual(state['steps'], ['literature-screening'])
                    self.assertFalse(state['requested_operations'])

    def test_implicit_delivery_never_extends_an_existing_scope(self):
        for heading in ('论文题目：', '审稿人原话：', '禁止以下操作：', '待我授权后执行：'):
            for last in ('请修改摘要', '只写摘要', '请预审'):
                with self.subTest(heading=heading, last=last):
                    goal = '导师，只做文献筛选，' + heading + '\n登录数据库\n下载全文\n' + last
                    state = p.plan(goal)
                    self.assertEqual(state['allowed_steps'], ['literature-screening'])
                    self.assertFalse(state['requested_operations'])
        original = '导师，已有初稿，主题是 vegetation response to drought，预审并润色'
        self.assertEqual(p.plan(original.replace('预审并润色', '预审，润色'))['steps'],
                         p.plan(original)['steps'])
        for tail in ('，禁止登录数据库', '，禁止以下操作：\n登录数据库\n下载全文'):
            state = p.plan(original + tail)
            self.assertEqual(state['steps'], p.plan(original)['steps'])
            self.assertFalse(state['requested_operations'])
            self.assertIn('literature-login', state['excluded'])

    def test_nested_headings_and_questions_cannot_grant_permissions(self):
        for heading in ('禁止以下操作：', '审稿人原话：', '论文题目：', '需我批准后才能做：',
                        '是否可以执行以下操作？', '能否进行以下操作', 'May I do the following?',
                        '**禁止以下操作**：', '以下都不允许', '以下都禁止', 'Do not perform these actions:'):
            for prefix in ('', '  ', '- ', '1. ', '（一）'):
                goal = ('导师\n- 只做文献筛选\n' + prefix + heading +
                        '\n  - 任务：请修改摘要\n  - 登录数据库\n  - 下载全文\n  - 自动调参')
                with self.subTest(goal=goal):
                    state = p.plan(goal)
                    self.assertEqual(state['requested_operations'], [])
                    self.assertEqual(state['allowed_steps'], ['literature-screening'])
                    self.assertFalse(p.plan(goal, only=['quantitative-methods'])['requested_operations'])
        state = p.plan('导师\n- 我的任务：请登录数据库\n- 禁止以下操作：\n  - 下载全文')
        self.assertEqual(state['requested_operations'], ['login'])
        for heading in ('禁止以下操作：', '审稿人原话：'):
            for tail in ('请修改摘要', '只写摘要', '请检查“表1”，只写摘要'):
                state = p.plan('导师，已有初稿，预审，' + heading + '\n' + tail)
                self.assertEqual(state['steps'], [p.AUDIT])
        with self.assertRaises(ValueError):
            p.plan('导师，禁止以下操作：\n请修改摘要')
        self.assertEqual(p.plan('导师，禁止以下操作：\n请修改摘要\n我的任务：只做文献筛选')['steps'],
                         ['literature-screening'])


    def test_question_and_actions_on_one_line_are_one_scope(self):
        for label in ('是否可以执行以下操作？', '以下操作能做吗？', 'Can I perform the following?'):
            for sep in ('', ' ', '，', '\n'):
                goal = '导师，只做文献筛选，' + label + sep + '登录数据库，下载全文，自动调参'
                with self.subTest(goal=goal):
                    s = p.plan(goal)
                    self.assertFalse(s['requested_operations'])
                    self.assertEqual(s['steps'], ['literature-screening'])

    def test_protected_tail_is_not_a_delivery_without_an_author_boundary(self):
        for header in ('禁止以下操作：', '未经批准禁止以下操作：', '待我批准后才能做：'):
            for verb in ('请修改摘要', '只写摘要', '请预审', '请导出 Word', '请润色', 'Please proofread'):
                for prior in ('登录数据库', '登录数据库\n下载全文\n自动调参', '先核对登录数据库的条件'):
                    goal = '导师，' + header + '\n' + prior + '\n' + verb
                    with self.subTest(goal=goal), self.assertRaises(ValueError):
                        p.plan(goal)
        for quote in ('请检查“表1”，只写摘要', '核查引用，登录数据库，只修改摘要', '修改摘要，只做预审'):
            with self.subTest(quote=quote), self.assertRaises(ValueError):
                p.plan('导师，审稿人原话：' + quote)
        for goal in ('导师，禁止以下操作：\n登录数据库\n我的任务：请修改摘要',
                     '导师，审稿人原话：“请核对表1”，只写摘要'):
            self.assertEqual(p.plan(goal)['steps'], ['research-paper-writing'])

    def test_topic_list_cannot_reopen_with_a_nested_task_label(self):
        for title in ('论文题目：', '论文题目：区域研究', '主题是区域研究'):
            for label in ('- 任务：请登录数据库', '  我的任务：请下载全文', '  1. 任务：自动调参'):
                goal = '导师，' + title + '\n请修改摘要\n' + label
                with self.subTest(goal=goal), self.assertRaises(ValueError):
                    p.plan(goal)
        with self.assertRaises(ValueError):
            p.plan('导师，论文题目：\n只写摘要')
        goal = '导师，论文题目：\n请修改摘要\n我的任务：请登录数据库'
        self.assertEqual(p.plan(goal)['steps'], ['literature-login'])

    def test_colon_wrappers_never_override_inner_guards(self):
        for outer in ('任务：', '我的任务：任务：', '请问：', '说明：', '任务：请问：', 'Tasks: '):
            for guard in ('禁止以下操作：', '是否可以执行以下操作？', '审稿人原话：',
                          '待我确认后才能执行：', 'Do not do the following:'):
                goal = '导师，只做文献筛选\n- ' + outer + guard + '\n  - 登录数据库\n  - 下载全文\n  - 自动调参'
                with self.subTest(goal=goal):
                    s = p.plan(goal)
                    self.assertEqual(s['requested_operations'], [])
                    self.assertEqual(s['allowed_steps'], ['literature-screening'])
                    if '禁止' in guard or 'Do not' in guard:
                        self.assertTrue({'literature-login', 'literature-pdf'} <= set(s['excluded']))
        for inner in ('禁止以下操作：请登录数据库', '是否可以执行以下操作？登录数据库'):
            s = p.plan('导师，只做文献筛选，任务：' + inner + '，下载全文，自动调参')
            self.assertFalse(s['requested_operations'])
        s = p.plan('导师\n我的任务：请执行以下操作：\n- 登录数据库\n- 下载全文')
        self.assertEqual(s['requested_operations'], ['download', 'login'])
        s = p.plan('导师，只做文献筛选\n- 禁止以下操作：任务：请登录数据库\n  - 下载全文')
        self.assertFalse(s['requested_operations'])
