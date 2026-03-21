# CLAUDE.MD -- Academic Research with Claude Code

**Project:** My Research Projects
**Researcher:** Jiafu An, HKU
**Branch:** main

---

## Core Principles

- **Plan first** -- enter plan mode before non-trivial tasks; save plans to `quality_reports/plans/`
- **Verify after** -- run/render and confirm output at the end of every task
- **Quality gates** -- nothing ships below 80/100
- **[LEARN] tags** -- when corrected, save `[LEARN:category] wrong → right` to MEMORY.md

---

## Folder Structure

```
my-project/
├── CLAUDE.MD                    # This file
├── .claude/                     # Rules, skills, agents, hooks
├── Quarto/                      # RevealJS .qmd files + theme
├── docs/                        # GitHub Pages (auto-generated)
├── scripts/                     # Utility scripts
├── quality_reports/             # Plans, session logs, merge reports
├── explorations/                # Research sandbox
├── templates/                   # Session log, quality report templates
└── master_supporting_docs/      # Papers and reference materials

~/Desktop/data/                  # Datasets for Stata exploration
~/Desktop/papers/                # Papers for reading and analysis
```

---

## Commands

```bash
# Stata (batch mode)
source ~/.zshrc && stata-mp -b do scripts/your_analysis.do
cat scripts/your_analysis.log

# Quarto
quarto render Quarto/file.qmd

# Quality score
python scripts/quality_score.py Quarto/file.qmd

# Python
python scripts/your_script.py

# R
Rscript scripts/your_script.R
```

---

## Quality Thresholds

| Score | Gate | Meaning |
|-------|------|---------|
| 80 | Commit | Good enough to save |
| 90 | PR | Ready for deployment |
| 95 | Excellence | Aspirational |

---

## Skills Quick Reference

| Command | What It Does |
|---------|-------------|
| `/literature` | 将文献学术内容存入 literature.md |
| `/reference` | 将文献引用信息存入 reference.md |
| `/commit [msg]` | Stage, commit, PR, merge |
| `/proofread [file]` | Grammar/typo/overflow review |
| `/deploy [file]` | Render Quarto + sync to docs/ |
| `/review-paper [file]` | Manuscript review |
| `/lit-review [topic]` | Literature search + synthesis |
| `/research-ideation [topic]` | Research questions + strategies |
| `/interview-me [topic]` | Interactive research interview |
| `/data-analysis [dataset]` | End-to-end data analysis |
| `/learn [skill-name]` | Extract discovery into persistent skill |
| `/context-status` | Show session health + context usage |
| `/deep-audit` | Repository-wide consistency audit |

---

## Current Project State

<!-- Add a row here for each project as you create files.
     Example: | My Paper | `scripts/analysis.do` | In progress | DiD on firm-level panel |
     Leave this table empty until you have actual files. -->

| Project | Files | Status | Notes |
|---------|-------|--------|-------|
| (none yet) | -- | -- | -- |
