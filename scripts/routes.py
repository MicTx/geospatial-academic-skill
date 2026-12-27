"""Single catalog for literal aliases, CLI dispatch and the published table."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = {'remote-sensing', 'gis-applications', 'spatial-analysis', 'urban-planning'}
ALIASES = {
    'revision-letter': '回复审稿|审稿意见|返修|审稿回复|rebuttal|reviewer comments|revision|response',
    'rejection-strategy': '拒稿|转投|rejection|申诉|appeal|投稿策略',
    'review-paper-writing': '中文综述|写综述|综述论文|系统综述|系统评价|systematic review|review paper|literature review|review|survey',
    'methodology-paper': '写方法|方法论文|方法论|算法|方法描述|methodology paper|methodology|framework',
    'short-communication': '短通讯|short communication|letter|rapid communication',
    'interdisciplinary-writing': '跨学科|interdisciplinary|合作写作|多学科',
    'research-paper-writing': '写论文|研究论文|撰写论文|研究文章|实证研究|research paper|original research|15 步写作法|论文提纲|论文逻辑检查|润色|改稿|polish|proofread',
    'top-journal-analysis': '帮我看看|预审|顶刊分析|审稿模拟|top journal|高引论文|发表趋势|journal analysis|peer review',
    'literature-workflow': '文献工作流|文献全流程|literature workflow',
    'literature-login': '文献登录|数据库登录|登录数据库|database login|认证|authentication',
    'literature-pdf': '下载全文|文献PDF|获取全文|PDF解析|提取PDF|text extraction|metadata parsing',
    'literature-search-loop': '找文献|文献检索|搜索文献|检索文献|文献搜索|literature search|database search|核查引用|系统综述搜索',
    'literature-screening': '筛选文献|文献筛选|screening|paper screening|PRISMA',
    'literature-deduplication': '文献去重|去重|deduplication|重复检测|删除重复',
    'research-question-design': '研究问题|research question|PICOT|FINER|研究设计',
    'scientific-question-design': '找科学问题|科学问题|选题',
    'experimental-design': '实验设计|experimental design',
    'planted-truth': '合成真值|预埋真值|planted truth|planted-truth',
    'data-acquisition': '获取数据|数据获取|data acquisition',
    'gis-spatial-analysis': '空间分析|空间建模|spatial analysis',
    'quantitative-methods': '定量分析|荟萃分析|meta-analysis|统计分析|quantitative methods',
    'causal-inference': '因果推断|因果识别|causal inference',
    'results-analysis': '分析结果|结果分析|分析数据',
    'acceptance-gate': '结果验收|验收结果|acceptance gate|acceptance-gate',
    'conclusion-abstraction': '提炼结论|写结论',
    'philosophical-analysis': '哲学思辨',
    'innovation-refinement': '创新点|创新性',
    'tools-integration': '画图|工具|制图|可视化|Python|代码生成|tool integration',
    'journal-templates': '期刊模板|调整格式|排版|投稿准备|投稿指南|journal template|author guidelines',
    'results-export': '导出|bibtex|export',
    'remote-sensing': '遥感|remote sensing|Landsat|Sentinel|影像处理|RS',
    'gis-applications': 'GIS|地理信息系统|地理空间|spatial|webgis|arcgis',
    'spatial-analysis': '空间分析写作|时空分析|spatial statistics|空间统计',
    'urban-planning': '城市规划|urban planning|城市研究|城市扩张|交通',
}
ALIASES = {k: v.split('|') for k, v in ALIASES.items()}
# Broad labels are safe as standalone requests only, not incidental words in a paper.
STANDALONE = {'review', 'response', 'letter', 'survey', 'framework', '算法', 'methodology',
              'spatial', 'Python', '认证', '交通', 'top journal', '方法论', '研究设计'}
PATTERNS = {
    'review-paper-writing': r'写[^，。；]{0,50}综述',
    'research-paper-writing': r'(?:写|撰写)[^，。；]{0,60}论文|SCI\s*论文',
    'literature-search-loop': r'找[^，。；]{1,36}文献',
    'experimental-design': r'设计[^，。；]{0,36}实验',
    'literature-screening': r'去重(?:和|与|及|并|后|、)筛选',
}


def pattern(phrase):
    if phrase in STANDALONE:
        return '^' + re.escape(phrase) + '$'
    if phrase.isascii():
        return r'(?<![a-z])' + re.escape(phrase).replace(r'\ ', r'\s+') + r'(?![a-z])'
    return re.escape(phrase)


TRIGGERS = {k: '|'.join([pattern(alias) for alias in aliases] +
                        ([PATTERNS[k]] if k in PATTERNS else [])) for k, aliases in ALIASES.items()}


def directory(skill):
    if skill not in TRIGGERS:
        raise ValueError(f'Unknown skill {skill}')
    return ('domain-skills/' if skill in DOMAINS else '') + skill


def table():
    return '\n'.join(['<!-- routes:begin -->', '| 技能 | 触发词 |', '|---|---|'] +
                     [f'| [{name}](./{directory(name)}/SKILL.md) | {"、".join(aliases)} |'
                      for name, aliases in ALIASES.items()] + ['<!-- routes:end -->'])


if __name__ == '__main__':
    print(table())
