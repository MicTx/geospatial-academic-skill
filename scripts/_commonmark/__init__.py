"""Offline parser core from commonmark 0.9.2 (BSD-3-Clause, see LICENSE).

PyPI commonmark-0.9.2-py2.py3-none-any.whl
SHA256 cc7dfaea4557c79e32ce1ad36727185ea8cfe9c7e797cf79297c5cdffe6c7f5a

Parser only. Imports are package-relative, Python 3 supplies entity decoding
and case folding. Text runs match at the cursor and stop at dollar signs
for the math hook. Named entities require a complete match. The optional
footnotes container parses continuation blocks with the ordinary block rules.
No renderers, network code or Python 2 shims are needed.
"""
from .blocks import Parser
from .inlines import InlineParser

__all__ = ['Parser', 'InlineParser']
