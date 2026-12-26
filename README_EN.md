# Geo-Academy

Geo-Academy · Geospatial research, academic writing and evidence-guided revision loops

[中文](./README.md) · [Latest release](https://github.com/MicTx/geospatial-academic-skill/releases/latest) · [Documentation](#documentation)

## Quick start

Get the project with Git, then use Python 3 to preview a task that checks existing results.

```bash
git clone https://github.com/MicTx/geospatial-academic-skill.git
cd geospatial-academic-skill
python3 scripts/paper_loop.py - plan 'Results available, run an acceptance gate'
```

The JSON output lists `acceptance-gate` as the current and only step. Use this route to check the evaluation samples and criteria before deciding how broadly to state a finding.

## Installation

**Codex CLI.** Run `sh install.sh --platform codex` in the cloned repository. Start a new session and invoke `$geo-academy` with your request. The installer recreates the destination. If you have local changes, use `--dry-run` to locate the destination and back them up first.

**Claude Code.** Use this command for a first installation.

```bash
git clone https://github.com/MicTx/geospatial-academic-skill.git ~/.claude/skills/geo-academy
```

Start a new session and invoke `/geo-academy` with your request. For other hosts, run `sh install.sh --help` or point your agent at [SKILL.md](./SKILL.md).

## Example tasks

| What you have | Example request | Expected output |
| --- | --- | --- |
| A research question and a spatial analysis pipeline | Use planted-truth to check DEM surface change | Known values, tolerances, fault cases, and control results |
| Quantitative results | Results available, run an acceptance gate for my urban heat island study | Holdout regions, reference sources, measured errors, and supported claims |
| Verified results and figures | Results available, prepare a 15-step paper outline | Main claim, evidence table, introduction and discussion plans, paragraph purposes and figure order |
| Manuscript draft | Manuscript draft, check Methods and Results alignment | Locations of missing methods and unreported results |
| A review topic | Supervisor, remote sensing systematic review of urban green space, end-to-end | Search and screening records, an evidence table, and a review draft |
| Reviewer comments and a manuscript | Supervisor, help respond to reviewer comments and check cross-city validation | Point-by-point responses, evidence locations, and a revision checklist |

**Planted truth** checks whether an analysis pipeline recovers a known change and detects faulty inputs. **The acceptance gate** checks whether independent references, spatial or temporal holdouts, and measured errors support a claim. Use each skill on its own or within a multi-stage study. [Planted truth](./planted-truth/SKILL.md) · [Acceptance gate](./acceptance-gate/SKILL.md)

Supervisor mode records artifacts, author decisions, and reasons for rework. Reuse the existing state file to resume. The host agent runs the analysis and checks evidence. Authors confirm the research intent, authorship, and submission decisions.

## From results to a draft

Starting with v3.4.0, original research articles use [Drake and Han’s 15 steps (2025)](https://doi.org/10.1371/journal.pcbi.1013505). Steps 1–12 establish the argument and order the figures. Steps 13–15 add topic sentences, closing sentences and supporting evidence, in that order. A topic alone yields a plan and open questions. The [two-city example](./research-paper-writing/references/paragraph-templates.md) shows how to handle a reversal in model ranking.

> /geo-academy Supervisor, results available. Draft an SCI research paper on urban heat using the 15-step writing method. State one central finding and match each objective to the methods and results. Use CARS for the introduction, address competing explanations in the discussion, and plan paragraphs and figures before drafting. Flag unsupported claims and preserve conflicting results. Never invent data, tests or sources.

## Documentation

- [Skill entry point](./SKILL.md) lists tasks and domain modules for GIS, remote sensing, spatial analysis, and urban planning.
- [Paper workflow](./AGENT.md#paper-loop) explains how to plan from existing materials, record evidence, and resume work.
- [Supervisor protocol](./SUPERVISOR.md) and [worked examples](./SUPERVISOR-CASES.md) cover cross-city validation, review screening, and revision evidence.

## Contributing

Read the [contribution guide](./CONTRIBUTING.md). Report reproducible routing problems or suggest skill improvements in [Issues](https://github.com/MicTx/geospatial-academic-skill/issues). Run the checks below from the repository root.

```bash
python3 -B -m unittest discover -s scripts -p 'test_*.py'
python3 -B scripts/run_evals.py
```

## License

Skill content and documentation use [CC BY-NC-SA 4.0](./LICENSE). Software uses [PolyForm Noncommercial 1.0.0](./LICENSE-CODE). Commercial use requires separate written authorization. The original agent-skill-creator templates retain their [MIT notice](./NOTICE-MIT).

## Citation and acknowledgments

```bibtex
@software{geospatial-academic-skill,
  title = {Geospatial Academic Writing Skills},
  author = {Geospatial Academic Writing Team},
  version = {3.4.0},
  year = {2026},
  url = {https://github.com/MicTx/geospatial-academic-skill},
  license = {CC BY-NC-SA 4.0}
}
```

Thanks to the Titan Protocol, the Du et al. (2024) paper analysis, and the geospatial research community.
