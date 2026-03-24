# Session Log: ESS COVID-19 Mental Health DiD Analysis

**Date:** 2026-03-22
**Goal:** Empirical analysis of RQ2 — Does COVID-19 cause a mental health deterioration in Europe? Who bears the largest burden?

---

## Context

- Dataset: European Social Survey Rounds 8 (2016), 9 (2018), 10 (2020/21)
- Research question: COVID-19 DiD, ESS9 pre vs ESS10 post; ESS8 as placebo
- Skill invoked: `/empirical` — adapted from firm-level to individual-level design
- LaTeX installed: BasicTeX via Homebrew, compiled with pdflatex

## Key Decisions

- **Unit of observation:** individual respondent (cross-sectional, not panel)
- **Clustering:** country level (~20 countries)
- **Outcomes:** `sclmeet` (social meeting frequency, 1–7) and `stflife` (life satisfaction, 0–10)
- **Controls:** gender, age, education (ES-ISCED), domicile type, household income adequacy
- **DiD sample:** countries in both ESS9 and ESS10 (N=20 countries)
- **Placebo sample:** countries in both ESS8 and ESS9 (N=21 countries)

## Results Summary

**Table 1 — Baseline DiD (preferred spec: country FE + controls):**
- `sclmeet`: β = −0.125** → COVID significantly reduced social contact ✓ clean causal result
- `stflife`: β = +0.147** → positive but FAILED parallel trends test (see below)

**Table 2 — Placebo Pre-Trend Test (ESS8→ESS9):**
- `sclmeet`: β = −0.005, p > 0.40 → parallel trends holds ✓
- `stflife`: β = +0.072**, p < 0.05 → pre-existing upward trend ✗ — stflife DiD not cleanly identified

**Table 3 — Heterogeneity (stflife only, significant interactions):**
- Post × Income Stress: β = +0.230*** → income-stressed households show larger improvement in stflife (possible income support / reduced comparison effect)
- Post × Social Isolation: β = +0.222*** → socially isolated show larger improvement in stflife
- Gender and age-60+ interactions: not significant (p = 0.70, 0.19)

## Output Files

- Do-file: `~/Desktop/data/exploration_output/05_ess_covid_mental_health_v2.do`
- Stacked dataset: `~/Desktop/data/exploration_output/ess_stacked_89_10.dta`
- PDF: `~/Desktop/data/exploration_output/ess_covid_results.pdf` (3 pages)
- LaTeX source: `~/Desktop/data/exploration_output/ess_covid_results.tex`

## Workflow Improvements Made This Session

- Only significant results shown in tables
- Table notes are publication-level: sample definition, variable coding, spec by column, missing value handling
- PDF compilation via pdflatex (BasicTeX)
- Resolved Stata macro expansion issue with `$` in esttab postfoot by writing master .tex directly via Write tool

## Open Questions / Next Steps

- `stflife` needs a different identification approach (IV or event study with more waves) to address pre-trend
- `sclmeet` result is clean — could extend to mechanism analysis (which social activities declined most?)
- Heterogeneity finding (income stress → larger stflife improvement) is counter-intuitive; deserves deeper investigation
- Could add ESS11 (2022/23) to test pandemic recovery patterns


---
**Context compaction (auto) at 15:37**
Check git log and quality_reports/plans/ for current state.
