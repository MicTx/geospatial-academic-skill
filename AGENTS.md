# AGENTS.md — Geo-Academy

> Cross-platform agent instruction file (AAIF format). This file makes the skill
> discoverable by tools that read AGENTS.md (Codex CLI, Cursor, Roo Code, Kilo
> Code, Kiro, Goose, and 10+ others). For the full dispatch logic, see
> [AGENT.md](./AGENT.md); for the entry point, see [SKILL.md](./SKILL.md).

## Routing and loop

For new multi-stage papers and revisions, read [the supervisor protocol](./SUPERVISOR.md)
and prefix the normalized goal with `导师`. Use `--strict` for new tracked work,
`--only SKILL` for bounded work and the original file for resumed runs.

For a manuscript, revision or resumed run, follow [the paper loop](./AGENT.md#paper-loop)
before keyword dispatch. Inspect materials, run the current skill and its rules,
and record evidence before advancing. Respect a narrow task request.
The planner uses [routes.py](./scripts/routes.py). Regenerate the table in
[AGENT.md](./AGENT.md#route-catalog) with `python3 -B scripts/routes.py` after alias changes.
Every component links its local rules and the paper loop. Rule checklist IDs
include the rule version. Register source files with `--depends-on`, bind claims
with `--claim` and run `review` before each strict `pass` with the same evidence options.
Fill in `items` in a fresh `--checks` file. Its `review_id` binds the run, history,
claims, files and rules. At least one primary-skill check must pass.
Use `show` before delivery. A new round invalidates the previous review.
After `recheck`, retain claim IDs and explain replaced inputs or unchanged reports
with `--change-reason`. Never substitute an independent report for registered sources.

[Intent parsing](./scripts/intent.py) separates materials, directives and denials.
`--material` overrides inventory inference. A mention or `--only` filter grants no
permission. Attach pending conditions to the whole operation list before routing.
A versioned policy controls planning, companion selection and repairs. Reconcile
unversioned and v1–v5 plans in memory on `show`. Policy v6 resolves every label
in a chain, including questions and restrictions inside bulleted headings.
Only an independent author instruction
can reopen scope. A nested task label, a polite edit request at the end of a
prohibition or a quoted noun in a reviewer comment cannot grant permission.
Compare the old route against the request even when `intent` is absent or was
already normalized. Replay implicit section requests when identifying obsolete
steps. Preserve stage IDs, decisions and retry counts. A displaced route with
conflicting history must stop at `scope_conflict`.
Repeated `--only` values are distinct ordered stages. Deduplicate only the set of
permitted repairs. A stage ID survives insertions, retries and evidence rechecks.
Keep filenames literal for `--depends-on` and `--checks`. Split Markdown fragments
before URL decoding and preserve `..` across symlinks until filesystem resolution.
Local `file:` links use the same checks as relative paths. Parse links in footnote
bodies while ignoring literal examples in fenced code and math spans. Both the
catalog and the evidence tracker use the [offline CommonMark parser](./scripts/_commonmark/__init__.py).
Resolve Markdown and static HTML destinations (including `srcset`) through the
same file checks. Follow `.markdown` and other report extensions recursively.
Footnotes own their indented paragraphs. In Markdown and raw HTML attributes,
decode only complete named entities before splitting and percent-decoding URLs.
When updating the bundled parser, keep its license and refresh `PARSER_SHA256`
from the LF-normalized bytes of `PARSER_FILES` in sorted path order.
While `needs_review` is visible, allow only `show` and `recheck`. Refused operations
must leave the state file and retry budget unchanged. Compare the exact bytes
read by each writer under a stable publication lock before replacing the state.
Revalidate accepted evidence inside the lock immediately before publication.
A delayed `pass` must never overwrite a decision or accept stale inputs.

Test literature deduplication over input permutations. Preserve Crossref types
and signed or comparative evidence. Lossy keyword matching cannot establish
identity or scientific equivalence. A placeholder DOI cannot supply a title.
Reject repeated JSON keys, fields outside a rule's type and non-text abstracts.
Keep MathML operand boundaries through local and Crossref imports. Case 4 binds
each value to a metric, unit, validation group and model role. Retain table
captions across sample counts and unit lines. RMSE cannot satisfy MAE.
Screen visible text only, excluding hidden HTML and unselected MathML branches.
Use structural keys for comparison and publication types for citation exports.

The installer copies only [inventoried files](./scripts/runtime.json). Add new runtime
files to the inventory with a null value. Existing non-null values identify shipping
files from v3.4.0 before installation receipts existed. Keep them stable.
For isolated validation run `sh install.sh --platform codex --path <empty-dir>`.
Custom targets and project installs do not update any other skill root.
Persist platform and scope in `@installation` in the receipt and retain the
identity across interrupted writes. A path-only update must keep its adapter.
For both `--path` and `--project`, classify the resolved directory against user
roots first, then standard project paths. Test both orders on legacy targets.
Compare the nearest existing filesystem identities before creating project paths.
Test aliases on case-insensitive volumes. In `--all` only, ignore a legacy universal
symlink if its real primary installation is in the same batch.
Installation and rollback compare each planned version before changing files.
Recognize the original v3.4.0 generated platform rules by exact signatures in
`install_skill.py`. Check bundled calls against the effective provider signatures
after preserving customizations, including class methods and constructors. Reject
shadowing packages even on no-op installs. Never import target code.
Resume an interrupted upgrade with the same source and target. Keep its
`.geo-academy.pending` marker, `.geo-update-*` staging files, ZIP and `.previous` together.
The installer recomputes the interrupted plan before writing and rejects conflicts.
During a fresh install the root `SKILL.md` is published first. Rollback must remove
new empty child directories before that marker so interruption still permits retry.
The `.previous` directory retains old inodes for delayed saves by open editors. Rollback preserves displaced versions as `*.interrupted`.
Run `python3 -B -m unittest discover -s scripts -p 'test_*.py'` and
`python3 -B scripts/run_evals.py` in both source and isolated installs.

## What This Skill Does

Geo-Academy is an academic paper writing assistance system for the geospatial
domain (GIS, remote sensing, spatial analysis, urban planning). It targets
publication in TOP SCI journals and top Chinese core journals. The system
integrates 34 component skills covering literature research, paper writing,
reviewer response, and empirical research methodology.

## Activation

Invoke with `/geo-academy` or by using a phrase in the dispatch table — the
dispatcher matches the input and routes to the appropriate component skill.

### Trigger Phrases

Use the [dispatch table](./AGENT.md#route-catalog) from [routes.py](./scripts/routes.py).
Match the user's scope before planning. Check the current skill and context rules before passing.

## Two Input Paths

- **Path A (topic-driven)** — Topic → Literature and design → Analysis and evidence checks → Outline → Draft and review → Formatting
- **Path B (material-driven)** — Inspect results, draft or reviews → Trace claims and gaps → Draft, diagnose or revise within scope

The [15-step workflow](./research-paper-writing/references/fifteen-steps.md)
runs inside `research-paper-writing`. Outline requests end at step 12. A
structure check returns evidence gaps and locations without rewriting the draft.

## Component Skills (34)

| Category | Skills |
|----------|--------|
| Literature | literature-search-loop, literature-screening, literature-pdf, literature-login, literature-deduplication, literature-workflow |
| Writing | research-paper-writing, review-paper-writing, methodology-paper, short-communication, interdisciplinary-writing |
| Review | revision-letter, rejection-strategy |
| Tools | research-question-design, journal-templates, top-journal-analysis, tools-integration, results-export |
| Domain | remote-sensing, gis-applications, spatial-analysis, urban-planning |
| Empirical research | scientific-question-design, experimental-design, planted-truth, data-acquisition, gis-spatial-analysis, quantitative-methods, causal-inference, results-analysis, acceptance-gate, conclusion-abstraction, philosophical-analysis, innovation-refinement |

## Journal Mode Detection

The dispatcher first detects the target journal mode, which shapes all
downstream output:

| Mode | Trigger keywords | Output style |
|------|-----------------|--------------|
| TOP SCI (English) | SCI, top journal, ISPRS, RSE, IEEE TGARS, Nature, Science | English, novelty + methodological rigor |
| Top Chinese core | 中文核心, EI, 遥感学报, 测绘学报, 武汉大学学报 | Chinese, application value + practice |

## Usage

```
# Write a paper
"写一篇关于城市热岛效应的遥感SCI论文"

# Reviewer response
"回复审稿意见：审稿人认为方法部分不够详细"

# Empirical research
"帮我设计一个关于城市绿地的实验"

# Literature research
"找一些关于土地利用变化的文献"
```

## Details

- **Dispatch center:** [AGENT.md](./AGENT.md) — full routing table, dependency
  handling, MCP tool mapping, evidence checks and host responsibilities.
- **Entry point:** [SKILL.md](./SKILL.md) — trigger word tables, skill
  classification, and output formats.
- **Each component skill** lives in its own directory with a `SKILL.md`
  (workflow) and `rules.md` (quality checks).

## Installation

```bash
git clone https://github.com/MicTx/geospatial-academic-skill.git
cd geospatial-academic-skill
sh install.sh --platform claude-code --dry-run
sh install.sh --platform claude-code
```

For Codex, replace `claude-code` with `codex` in both commands. See
[README_EN.md](./README_EN.md) for upgrades and recovery.
