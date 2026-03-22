---
name: empirical
description: >
  End-to-end publication-quality empirical research workflow using Stata. Trigger this skill
  whenever the user mentions "empirical results", "run a regression", "baseline results",
  "robustness check", "placebo test", "fixed effects", "clustering", "Stata do-file",
  "publication-quality tables", or any request to produce academic empirical output from data.
  Also trigger when the user says "empirical" alone, or asks to produce LaTeX regression tables.
  This skill MUST be used for any multi-step empirical workflow — do not attempt to wing it
  without consulting this skill.
---

# Empirical Skill

A structured workflow for producing **end-to-end, publication-quality empirical results** using Stata, culminating in clean LaTeX output. Covers four canonical sections of an empirical paper: Baseline Results, Robustness Checks, Identification / Placebo Tests, and Mechanism Tests.

---

## ⚠️ Core Principles (Never Violate)

1. **Never fabricate data or results.** If a variable is missing, STOP and ask the user before proceeding.
2. **Always ask before skipping a section.** If data is unavailable for a section, explicitly ask: *"I don't have [X variable]. Should I skip this section and move to the next?"*
3. **Never invent control variables.** Draw controls from user-uploaded literature or from the standard list below.
4. **Never proceed ambiguously.** When the research question, dependent variable, or main independent variable is unclear, ask the user first.
5. **LaTeX output must be publication-quality.** Use `esttab` / `outreg2` for tables; follow journal formatting norms.

---

## Workflow Overview

```
Step 0: Understand the Research Question
Step 1: Data Audit
Step 2: Baseline Results
Step 3: Robustness Checks
Step 4: Identification / Placebo Tests
Step 5: Mechanism Tests
Step 6: Compile LaTeX Output
```

At each step, confirm with the user before moving to the next.

---

## Step 0 — Understand the Research Question

Before writing any Stata code, ask (if not already clear):

- **Main IV (independent variable / treatment):** What is X?
- **Main DV (dependent variable / outcome):** What is Y?
- **Unit of observation:** Firm-level? Individual-level? Country-level?
- **Panel structure:** Is there a time dimension? What is the time variable?
- **Identification strategy:** OLS? IV? RDD? DiD? Other?
- **Data file(s):** What is the path and format of the dataset(s)?

Do not proceed until these are confirmed.

---

## Step 1 — Data Audit

Run the following before any regression:

```stata
* ── Data Audit ──────────────────────────────────────────────
use "[USER_DATA_PATH]", clear
describe
summarize
codebook, compact

* Check key variables exist
ds [IV] [DV]            // confirm main vars
tab [time_var]          // check survey waves
tab [region_var]        // check geographic unit
```

After the audit:
- Report: N observations, N firms/units, time coverage, share of missing values for key vars.
- Flag any variable that is entirely missing or has >30% missing.
- Ask user how to handle missingness before proceeding.

---

## Step 2 — Baseline Results

### 2a. Specification

The canonical baseline specification is:

```
Y_it = α + β·X_it + γ·Controls_it + FE + ε_it
```

**Fixed Effects (build up progressively across columns):**
| Column | Fixed Effects |
|--------|--------------|
| (1) | None (raw correlation) |
| (2) | Survey wave FE |
| (3) | Region FE |
| (4) | Region × Survey wave FE |
| (5) | Region × Survey wave FE + firm-level controls |

**Standard Firm-Level Controls** (include if available; ask user which to include):
- `firm_size` — log(employees) or log(assets)
- `firm_age` — years since founding
- `ownership` — SOE dummy, foreign dummy, or private dummy
- `ceo_female` — CEO gender dummy
- `business_group` — group membership dummy

**Clustering:** Default to firm-level clustering (`vce(cluster firm_id)`).

### 2b. Stata Template

```stata
* ── Baseline Results ─────────────────────────────────────────
eststo clear

* Column 1: No FE, no controls
eststo m1: reghdfe [DV] [IV], noabsorb vce(cluster [firm_id])

* Column 2: Survey wave FE
eststo m2: reghdfe [DV] [IV], absorb([wave_var]) vce(cluster [firm_id])

* Column 3: Region FE
eststo m3: reghdfe [DV] [IV], absorb([region_var]) vce(cluster [firm_id])

* Column 4: Region × Wave FE
eststo m4: reghdfe [DV] [IV], absorb([region_var]#[wave_var]) vce(cluster [firm_id])

* Column 5: Full spec with controls
eststo m5: reghdfe [DV] [IV] [CONTROLS], absorb([region_var]#[wave_var]) vce(cluster [firm_id])

* Export
esttab m1 m2 m3 m4 m5 using "baseline.tex", replace ///
    label booktabs b(3) se(3) star(* 0.10 ** 0.05 *** 0.01) ///
    mtitles("(1)" "(2)" "(3)" "(4)" "(5)") ///
    stats(N r2_a, labels("Observations" "Adj. R²")) ///
    title("Table 1: Baseline Results") ///
    note("Standard errors clustered at firm level in parentheses. * p<0.10, ** p<0.05, *** p<0.01.")
```

**After running:** Report β coefficient, SE, significance, and N. Ask user: *"Do the baseline results look reasonable? Shall I proceed to robustness checks?"*

---

## Step 3 — Robustness Checks

Run these checks sequentially; produce one combined table per robustness theme.

### 3a. Additional Control Variables

Source additional controls from:
1. User-uploaded literature files (search for control variables used in similar papers)
2. Standard list: leverage ratio, ROA, TFP, industry FE interactions, local GDP per capita, local corruption index

```stata
* ── Robustness: Additional Controls ─────────────────────────
eststo clear
eststo r1: reghdfe [DV] [IV] [BASELINE_CONTROLS] [EXTRA_CONTROLS_1], ///
    absorb([region_var]#[wave_var]) vce(cluster [firm_id])
* ... repeat for different control sets

esttab r1 r2 r3 using "robustness_controls.tex", replace ///
    label booktabs b(3) se(3) star(* 0.10 ** 0.05 *** 0.01) ///
    title("Table 2: Robustness — Additional Controls") ///
    note("...")
```

### 3b. Alternative Clustering Strategies

```stata
* ── Robustness: Clustering ───────────────────────────────────
eststo clear

* Two-way cluster: firm × wave
eststo c1: reghdfe [DV] [IV] [CONTROLS], ///
    absorb([region_var]#[wave_var]) vce(cluster [firm_id] [wave_var])

* Region-level cluster
eststo c2: reghdfe [DV] [IV] [CONTROLS], ///
    absorb([region_var]#[wave_var]) vce(cluster [region_var])

esttab c1 c2 using "robustness_clustering.tex", replace ///
    label booktabs b(3) se(3) star(* 0.10 ** 0.05 *** 0.01) ///
    mtitles("Two-way Cluster" "Region Cluster") ///
    title("Table 3: Robustness — Clustering Strategies") ///
    note("...")
```

**⚠️ Missing data check:** Before each robustness run, verify that the required variables exist. If not, ask the user.

---

## Step 4 — Identification / Placebo Tests

This section is **context-specific**. Ask the user:

> *"What identification strategy or placebo test would you like to use? For example:*
> - *Geographic placebo (same latitude, different region where treatment is absent)*
> - *Regression Discontinuity Design (RDD)*
> - *Difference-in-Differences with parallel trends test*
> - *Randomization inference*
> - *Other?"*

### 4a. Geographic Placebo (Example)

```stata
* ── Placebo: Comparison Region ───────────────────────────────
* Use only placebo sample (e.g., Latin America if Africa is treatment)
keep if [placebo_region_dummy] == 1

eststo p1: reghdfe [DV] [IV] [CONTROLS], ///
    absorb([region_var]#[wave_var]) vce(cluster [firm_id])

esttab p1 using "placebo_geographic.tex", replace ///
    label booktabs b(3) se(3) star(* 0.10 ** 0.05 *** 0.01) ///
    title("Table 4: Placebo Test — [Region Name]") ///
    note("Sample restricted to [placebo region]. Coefficient on [IV] should be insignificant.")
```

### 4b. RDD Template

See `references/identification_rdd.md` for full RDD workflow (if applicable).

**⚠️ If the data required for the identification test is absent:** Stop and ask the user before skipping.

---

## Step 5 — Mechanism Tests

Ask the user:
> *"What mechanisms do you want to test? Do you have survey data capturing intermediate outcomes (e.g., managerial beliefs, risk aversion, trust in institutions)?"*

Structure: regress each proposed mechanism variable on the main IV, then run mediation or heterogeneity analysis.

```stata
* ── Mechanisms ───────────────────────────────────────────────
eststo clear

foreach mech_var in [MECHANISM_VAR_1] [MECHANISM_VAR_2] [MECHANISM_VAR_3] {
    eststo: reghdfe `mech_var' [IV] [CONTROLS], ///
        absorb([region_var]#[wave_var]) vce(cluster [firm_id])
}

esttab using "mechanisms.tex", replace ///
    label booktabs b(3) se(3) star(* 0.10 ** 0.05 *** 0.01) ///
    title("Table 5: Mechanism Tests") ///
    note("Each column represents a separate regression with a different mechanism variable as the dependent variable.")
```

---

## Step 6 — Compile LaTeX Output

After all tables are produced, generate a master LaTeX file:

```stata
* ── Generate all do-files in sequence ────────────────────────
do "01_baseline.do"
do "02_robustness_controls.do"
do "03_robustness_clustering.do"
do "04_identification.do"
do "05_mechanisms.do"
```

Then compile the LaTeX wrapper (see `references/latex_template.md` for the full template).

**LaTeX formatting standards:**
- Use `booktabs` package (`\toprule`, `\midrule`, `\bottomrule`)
- Column headers: boldface, centered
- Stars: *, **, *** for 10%, 5%, 1%
- Note row below each table explaining clustering and significance levels
- Table titles above the table body
- Number tables sequentially (Table 1, Table 2, …)
- Font: match target journal (default: 11pt Times or Computer Modern)

---

## Conversation Protocol

At every section boundary, say:

> *"I've completed [Section X]. Here's a summary of what was done and the key results: [brief summary]. Shall I proceed to [Section X+1], or would you like to adjust anything first?"*

If a required variable is missing:

> *"I need [variable name] for this step but don't see it in the dataset. Options: (1) skip this section entirely, (2) use a proxy variable — do you have [suggestion]?, or (3) pause so you can provide the data. What would you prefer?"*

---

## Reference Files

| File | Contents |
|------|----------|
| `references/latex_template.md` | Full LaTeX wrapper for compiling all tables |
| `references/identification_rdd.md` | RDD workflow with `rdrobust` and `rddensity` |
| `references/controls_library.md` | Annotated list of common control variables from literature |

Read the relevant reference file when the corresponding section is reached.
