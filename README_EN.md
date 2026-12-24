# Geospatial Academic Writing Skills

## Paper routing and revision loops

For a new multi-stage paper or revision, follow the [supervisor protocol](./SUPERVISOR.md). The supervisor assigns each step, challenges the evidence, and records decisions that require the author. See the [worked examples](./SUPERVISOR-CASES.md) for an English research paper and a Chinese review. Keep the original state file when resuming a project.

Preview a plan without writing a state file. The [dispatcher](./AGENT.md#paper-loop) selects from 34 built-in skills and five optional helpers. The host agent checks evidence, handles missing inputs and resumes interrupted work.

```bash
python3 scripts/paper_loop.py - plan 'supervisor Remote sensing systematic review, end-to-end'
```

<div align="center">

[![License](https://img.shields.io/badge/license-CC%20BY--NC--SA%204.0-green.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![GitHub stars](https://img.shields.io/github/stars/MicTx/geospatial-academic-skill?style=social)](https://github.com/MicTx/geospatial-academic-skill)
[![Version](https://img.shields.io/badge/version-3.3.0-blue.svg)](https://github.com/MicTx/geospatial-academic-skill)

**A comprehensive Skills and Rules system for top-tier SCI academic writing in the geospatial domain**

[English](./README_EN.md) | [中文](./README.md)

</div>

---

## Introduction

Geospatial Academic Writing Skills is an academic paper writing assistance system designed for geospatial science (GIS, Remote Sensing, Spatial Analysis, Urban Planning, etc.). Through systematic Skills design, this project helps researchers:

- Master the structure and logic of geospatial domain papers
- Enhance writing depth and innovation
- Integrate modern AI tools to improve writing efficiency
- Follow top-tier journal publication standards

## Key Features

| Feature | Description |
|---------|-------------|
| Philosophical Depth | Unique DIAMOND framework and philosophical thinking integration |
| Domain Customization | Specialized guidance for RS, GIS, Urban Planning, etc. |
| Tool Integration | Complete workflow tools from literature search to visualization |
| Standards Compliance | Supporting Rules system ensures academic standards |
| Top Journal Orientation | Case analysis and rejection handling strategies |

---

## Overview

### Paper Type Skills (5)

| Module | Path | Features |
|--------|------|----------|
| Review Paper | [review-paper-writing/](review-paper-writing/) | DIAMOND framework, philosophical dimension |
| Research Paper | [research-paper-writing/](research-paper-writing/) | Optimized IMRAD |
| Methodology Paper | [methodology-paper/](methodology-paper/) | Algorithm description, ablation studies |
| Short Communication | [short-communication/](short-communication/) | Rapid publication |
| Revision Letter | [revision-letter/](revision-letter/) | Reviewer response strategies |

### Domain-Specific Skills (4)

| Module | Path | Features |
|--------|------|----------|
| Remote Sensing | [domain-skills/remote-sensing/](domain-skills/remote-sensing/) | Sensor selection, preprocessing |
| GIS | [domain-skills/gis-applications/](domain-skills/gis-applications/) | Spatial analysis, WebGIS |
| Urban Planning | [domain-skills/urban-planning/](domain-skills/urban-planning/) | Urban sprawl, transportation |
| Spatial Analysis | [domain-skills/spatial-analysis/](domain-skills/spatial-analysis/) | Spatial statistics, regression |

### Advanced Modules (4)

| Module | Path | Features |
|--------|------|----------|
| Research Question Design | [research-question-design/](research-question-design/) | PICOT/FINER framework |
| Top Journal Analysis | [top-journal-analysis/](top-journal-analysis/) | ISPRS/RSE/Nature case studies |
| Rejection Strategy | [rejection-strategy/](rejection-strategy/) | Appeal, transfer strategies |
| Interdisciplinary Writing | [interdisciplinary-writing/](interdisciplinary-writing/) | CS/Social/Environmental science |

### Tools & Standards

| Module | Path | Features |
|--------|------|----------|
| Tools Integration | [tools-integration/](tools-integration/) | Python visualization, code templates |
| Journal Templates | [journal-templates/](journal-templates/) | English + Chinese journal guides |

### Literature Workflow (6)

| Module | Path | Rules |
|------|------|-------|
| Search Loop | [literature-search-loop/](literature-search-loop/) | [rules](literature-search-loop/rules.md) |
| Screening | [literature-screening/](literature-screening/) | [rules](literature-screening/rules.md) |
| Deduplication | [literature-deduplication/](literature-deduplication/) | [rules](literature-deduplication/rules.md) |
| Login | [literature-login/](literature-login/) | [rules](literature-login/rules.md) |
| PDF Parsing | [literature-pdf/](literature-pdf/) | [rules](literature-pdf/rules.md) |
| Full Workflow | [literature-workflow/](literature-workflow/) | [rules](literature-workflow/rules.md) |

---

## Rules System

Each key Skill is paired with Rules to ensure stable, high-quality LLM reasoning.

| Rules File | Function |
|-----------|----------|
| [literature-search-loop/rules.md](literature-search-loop/rules.md) | Search delay, result handling, prohibited actions |
| [literature-screening/rules.md](literature-screening/rules.md) | Screening criteria, PRISMA compliance, quality checks |
| [literature-deduplication/rules.md](literature-deduplication/rules.md) | Match threshold, dedup strategy, manual confirmation |
| [literature-login/rules.md](literature-login/rules.md) | Auth safety, ToS compliance, session management |
| [research-question-design/rules.md](research-question-design/rules.md) | PICOT/FINER framework, quality assessment |
| [revision-letter/rules.md](revision-letter/rules.md) | Reply format, wording norms, quality checks |

---

## Quick Start

### Trigger Words

| Trigger | Function |
|---------|----------|
| "写论文" | Generate a research paper |
| "写综述" | Generate a review paper |
| "写方法" | Generate a methodology paper |
| "短通讯" | Generate a short communication / Letter |
| "帮我看看" | Analyze a paper / reviewer comments |
| "回复审稿" | Generate a reviewer response |
| "拒稿" | Handle rejection / appeal |
| "找文献" | Start literature research |
| "筛选文献" | Screen and manage literature |
| "研究问题" | Design research questions |
| "期刊模板" | Journal format templates |
| "调整格式" | Format to journal requirements |
| "工具" | Code / tool integration |
| "画图" | Generate figures / visualizations |
| "导出" | Export references / BibTeX |
| "跨学科" | Interdisciplinary writing |
| "遥感" | Remote sensing consultation |
| "GIS" | GIS application consultation |
| "空间分析" | Spatial analysis consultation |
| "城市规划" | Urban planning consultation |

### Two Input Paths

**Path A: Topic-driven**
```
Input topic → Literature research → Framework design → Content drafting → Format adjustment
```

**Path B: Material-driven**
```
Upload draft / reviewer comments → Analyze material → Improvement suggestions → Rewrite
```

### Usage

Choose the appropriate trigger word; the system automatically dispatches the matching Skill:

```bash
# Core Writing
[Invoke: review-paper-writing]     # Review paper
[Invoke: research-paper-writing]   # Research paper

# Advanced Modules
[Invoke: research-question-design]      # Research question design
[Invoke: top-journal-analysis]          # Journal analysis
[Invoke: rejection-strategy]            # Handle rejection

# Domain-Specific
[Invoke: remote-sensing]
[Invoke: gis-applications]
[Invoke: urban-planning]
[Invoke: spatial-analysis]
```

For targeted empirical checks, request `planted-truth` or `acceptance-gate` directly.

### Local Usage

```bash
# Clone the project
git clone https://github.com/MicTx/geospatial-academic-skill.git

# View directory structure
cd geospatial-academic-skill
./install.sh --platform codex
```

---

## Project Structure

```
geospatial-academic-skill/
├── SKILL.md                       # Entry (trigger table, classification, outputs)
├── AGENT.md                       # Dispatch center (routing, dependencies, MCP, journal mode)
├── AGENTS.md                      # AAIF cross-platform entry file
├── README.md / README_EN.md       # Project intro
├── CONTRIBUTING.md                # Contribution guide
├── LICENSE                        # CC BY-NC-SA 4.0
├── install.sh                     # Cross-platform installer (17 platforms)
├── scripts/                       # Eval runner
├── evals/                         # Eval spec + golden cases
│
├── Literature (6)
│   ├── literature-search-loop/    # Search loop
│   ├── literature-screening/      # Screening
│   ├── literature-pdf/            # PDF parsing
│   ├── literature-login/          # Database login
│   ├── literature-deduplication/  # Deduplication
│   └── literature-workflow/       # Full workflow
├── Writing (5)
│   ├── research-paper-writing/    # Research paper
│   ├── review-paper-writing/      # Review paper
│   ├── methodology-paper/         # Methodology paper
│   ├── short-communication/       # Short communication
│   └── interdisciplinary-writing/ # Interdisciplinary writing
├── Review (2)
│   ├── revision-letter/           # Revision letter
│   └── rejection-strategy/        # Rejection strategy
├── Tools (5)
│   ├── research-question-design/  # Research question design
│   ├── journal-templates/         # Journal templates
│   ├── top-journal-analysis/      # Top journal analysis
│   ├── tools-integration/         # Tools integration
│   └── results-export/            # Results export
├── Domain (4) → domain-skills/
│   ├── remote-sensing/            # Remote sensing
│   ├── gis-applications/          # GIS applications
│   ├── spatial-analysis/          # Spatial analysis
│   └── urban-planning/            # Urban planning
└── Empirical research (10)
    ├── scientific-question-design/    # Scientific question design
    ├── experimental-design/           # Experimental design
    ├── planted-truth/                 # Synthetic truth controls
    ├── data-acquisition/             # Data acquisition
    ├── gis-spatial-analysis/         # GIS spatiotemporal analysis
    ├── quantitative-methods/         # Quantitative methods
    ├── causal-inference/             # Causal inference
    ├── results-analysis/             # Results analysis
    ├── acceptance-gate/              # Quantitative validation
    ├── conclusion-abstraction/       # Conclusion abstraction
    ├── philosophical-analysis/       # Philosophical analysis
    └── innovation-refinement/        # Innovation refinement
```

---

## Statistics

| Metric | Value |
|--------|-------|
| Total Skills | 34 |
| Writing | 5 |
| Literature | 6 |
| Tools | 5 |
| Domain-Specific | 4 |
| Empirical Research | 12 |
| Review/Revision | 2 |
| Rules Documents | 34 (all paired) |
| Paper Types Covered | 5 |
| Journals Guide | 10+ |

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### Ways to Contribute

- Report bugs
- Suggest new features
- Improve documentation
- Submit code/template improvements
- Add new Skills

### Development Standards

1. Fork the project
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add some amazing feature'`)
4. Push the branch (`git push origin feature/amazing-feature`)
5. Create a Pull Request

---

## License

Skill content and documentation are licensed under **CC BY-NC-SA 4.0**.

<div align="center">

[![License: CC BY-NC-SA 4.0](https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

</div>

**Allowed:**
- Freely share and use
- Create derivative works

**Required:**
- Attribution
- NonCommercial use only
- Share alike

**Prohibited:**
- Commercial use

### Software license

Project software is licensed under [PolyForm Noncommercial 1.0.0](./LICENSE-CODE). Commercial use requires separate written authorization. The original [agent-skill-creator](https://github.com/FrancyJGLisboa/agent-skill-creator) template portions in `install.sh` and `scripts/run_evals.py` retain their [MIT notice](./NOTICE-MIT).

---

## Contact

- GitHub: [geospatial-academic-skill](https://github.com/MicTx/geospatial-academic-skill)
- Discussions: [GitHub Discussions](https://github.com/MicTx/geospatial-academic-skill/issues)

---

## Acknowledgments

Thanks to:

- Titan Protocol specification system
- Du et al. (2024) paper analysis
- All geospatial researchers

---

## Citation

If you use this project in your research, please cite:

```bibtex
@software{geospatial-academic-skill,
  title = {Geospatial Academic Writing Skills},
  author = {Geospatial Academic Writing Team},
  year = {2026},
  url = {https://github.com/MicTx/geospatial-academic-skill},
  license = {CC BY-NC-SA 4.0}
}
```

---

<div align="center">

**[Back to Top](#)**

*This project is built following the Titan Protocol specifications*

</div>
