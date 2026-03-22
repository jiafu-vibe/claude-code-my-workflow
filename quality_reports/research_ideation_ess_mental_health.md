# Research Ideation: Mental Health in Europe — ESS Rounds 2–11

**Date:** 2026-03-22
**Author:** Jiafu An, HKU
**Dataset:** European Social Survey (ESS), Rounds 2–11 (2004–2023), ~471,794 respondents, 30+ countries

---

## Overview

Mental health has emerged as a defining public health challenge of the 21st century. In Europe, depression and anxiety disorders account for the largest share of years lived with disability, yet causal evidence on their economic, social, and behavioral determinants remains limited — partly because individual-level longitudinal data with exogenous variation in exposures are scarce.

The ESS offers a rare combination: a harmonized, cross-national, repeated cross-sectional survey spanning 20 years, covering two major macro shocks (the 2008–09 financial crisis and COVID-19), with validated mental health batteries (`flt*` items, GHQ-adjacent) and rich individual-level covariates. The 10-round structure creates a **country-year panel** when aggregated, enabling identification strategies that exploit cross-country variation in macro conditions, welfare institutions, and policy responses. The five ideas below span economic shocks, social isolation, health behaviors, institutional trust, and COVID-19 — all empirically feasible with the data in hand.

---

## Research Questions

---

### RQ1: Does unemployment causally worsen mental health, and does welfare state generosity moderate this effect? (Feasibility: **High**)

**Type:** Causal + Policy

**Hypothesis:** Job loss increases depression symptoms, loneliness, and reduces life satisfaction. However, the mental health cost of unemployment is significantly smaller in countries with more generous unemployment insurance (UI) replacement rates, because income security attenuates the financial stress channel. The effect of unemployment on mental health is thus heterogeneous by institutional context.

**Identification Strategy:**
- **Method:** Difference-in-differences with country-year macro variation
- **Treatment:** Individual unemployment (`uempla`, `pdwrk`) as within-cell variation; country-year unemployment rate (merge from Eurostat) as aggregate shock
- **Moderator:** UI replacement rate / unemployment benefit duration (from OECD Benefits and Wages database — merges to country-year cells)
- **Key specification:**
  ```
  MH_ict = α + β·Unemployed_ict + γ·(Unemployed_ict × UI_ct) +
           δ·X_ict + FE_c + FE_t + ε_ict
  ```
  where FE_c = country FE, FE_t = round FE, X = age, gender, education, marital status
- **Preferred outcomes:** `stflife` (all 10 rounds, N≈471K), `fltdpr` (pooled ESS3/6/7/11, N≈183K)
- **Key assumption:** Conditional on country and round FE, individual unemployment is not systematically correlated with unobserved mental health trends within country-years

**Data Requirements:**
- ESS all 10 rounds: `uempla`, `stflife`, `happy`, `fltdpr`, `hincfel`, demographics
- Eurostat: country-year unemployment rate (merge by `cntry` × round year)
- OECD Benefits and Wages: net UI replacement rate by country-year

**Potential Pitfalls:**
1. **Selection into unemployment:** Less healthy individuals may be more likely to lose jobs. *Mitigation:* Use country-year unemployment rate as IV for individual unemployment (Bartik-style); compare healthy vs. unhealthy prior to job loss using `uemp5yr` (history variable).
2. **Reverse causality:** Poor mental health → job loss. *Mitigation:* Focus on `uemp3m` (recent unemployment, less likely to reflect long-standing MH issues); use lagged UI rates.
3. **Measurement of welfare generosity:** Replacement rates vary by earnings level and family type. *Mitigation:* Use multiple OECD measures; robustness to different welfare state classifications (Esping-Andersen typology).

**Related Work:**
- Ruhm (2000, AER) — recessions and health (population-level, opposite direction)
- Marcus (2013, JHE) — unemployment and mental health Germany (SOEP panel)
- Cylus et al. (2015, Lancet) — austerity and mental health in Europe

---

### RQ2: Did the COVID-19 pandemic cause a mental health crisis, and who bore the largest burden? (Feasibility: **High**)

**Type:** Causal + Distributional

**Hypothesis:** The COVID-19 pandemic (2020–21) caused a significant deterioration in mental health relative to the pre-pandemic trend, with the burden concentrated among: (a) those who lost income (`hapirc19`), (b) those with pre-existing social isolation (`inprdsc` low, `sclmeet` low), and (c) younger adults and women. The mental health gap widens for those experiencing both economic shock and social isolation simultaneously.

**Identification Strategy:**
- **Method:** Difference-in-differences using ESS10 (2020/21) as post-treatment and ESS9 (2018) as pre-treatment, with ESS8 (2016) for placebo pre-trend
- **Treatment:** COVID-19 exposure proxied by: (1) country-level COVID mortality rates (merge from OWID), (2) income loss (`hapirc19`), (3) workplace change (`c19wplch`)
- **Outcome:** `stflife`, `happy`, `sclmeet`, `inprdsc` (available in both ESS9 and ESS10)
- **Key DiD:**
  ```
  MH_ict = α + β·Post_t + γ·Treated_ict + δ·(Post_t × Treated_ict) +
           FE_c + X_ict + ε_ict
  ```
  where Post = ESS10 indicator, Treated = income loss or high-COVID-country dummy
- **Heterogeneity:** Interact with age groups, gender, education, initial social connectedness (`inprdsc` in ESS9 — not available, but `sclmeet` is)
- **Placebo:** Show ESS8→ESS9 trend (pre-COVID) parallel across groups

**Data Requirements:**
- ESS8 (2016), ESS9 (2018), ESS10 (2020/21): `happy`, `stflife`, `sclmeet`, `inprdsc`, `gndr`, `agea`, `eisced`
- ESS10 COVID module: `hapirc19`, `c19wplch`
- Our World in Data COVID deaths by country-year (public, merge by `cntry` × year)

**Potential Pitfalls:**
1. **Selection into ESS10 sample:** Countries that participated in ESS10 may differ systematically. *Mitigation:* Restrict to countries present in both ESS9 and ESS10 (22 countries overlap).
2. **Pandemic coincided with other changes:** 2020 brought lockdowns, not just income shocks — hard to separate channels. *Mitigation:* Use `hapirc19` and `c19wplch` to distinguish income vs. workplace channels within ESS10.
3. **`inprdsc` not in ESS9:** Cannot directly test pre-COVID social network as moderator. *Mitigation:* Use `sclmeet` (available in both) as proxy; ESS6/7/8 establish relationship between `sclmeet` and `inprdsc` for imputation guidance.

**Related Work:**
- Brodeur et al. (2021, JDE) — COVID and wellbeing, 60 countries (Google Trends)
- Davillas & Jones (2021, HE) — COVID mental health burden UK (Understanding Society)
- Aknin et al. (2022, Nat. Human Behav.) — global well-being during COVID

---

### RQ3: Does social trust reduce depression? Evidence from cross-national variation in institutional trust (Feasibility: **High**)

**Type:** Causal / Mechanism

**Hypothesis:** Higher generalized social trust (`ppltrst`) reduces depressive symptoms through two channels: (1) a *direct* channel — trusting environments reduce threat appraisal and chronic stress; (2) an *indirect* channel — high-trust societies have stronger social networks and higher social participation, reducing loneliness. The effect of trust on mental health should be partially mediated by `sclmeet` and `fltlnl`.

**Identification Strategy:**
- **Method:** OLS with country × round FE; IV using historical trust instruments
- **Primary specification:**
  ```
  fltdpr_ict = α + β·ppltrst_ict + γ·X_ict + FE_ct + ε_ict
  ```
  where FE_ct = country × round fixed effects (absorbs all country-round variation)
- **IV approach:** Use country-level average trust from other rounds as instrument for individual trust (leave-one-out mean); alternatively, use historical instruments for trust (Nunn & Wantchekon 2011 slave trade, or Protestant Reformation exposure — both vary cross-nationally)
- **Mediation test:** Baron-Kenny decomposition through `sclmeet` and `fltlnl`
- **Available rounds for full battery:** ESS3, ESS6, ESS7, ESS11 (fltdpr available); ppltrst in all rounds
- **Heterogeneity:** Does trust matter more when objective social networks are thin (`inprdsc` = 0)?

**Data Requirements:**
- ESS all rounds: `ppltrst`, `pplfair`, `pplhlp` (trust), `stflife`, `happy` (wellbeing)
- ESS3/6/7/11: `fltdpr`, `fltlnl`, `sclmeet`, `inprdsc` (depression + social channels)
- Optional IV: Nunn & Wantchekon (2011) slave trade data by country; merge to `cntry`

**Potential Pitfalls:**
1. **Reverse causality:** Depressed people may report lower trust. *Mitigation:* IV using country-level historical instruments; within-country variation across rounds where trust changes slowly.
2. **Trust as personality trait:** Individual trust may proxy for optimistic disposition, confounding MH outcomes. *Mitigation:* Control for locus of control if available; use country-average trust variation rather than individual-level; show results robust to excluding country trust outliers.
3. **Social desirability:** High-trust respondents may also report better MH due to positive affect. *Mitigation:* Use `hlthhmp` (functional impairment) as more objective outcome.

**Related Work:**
- Nieminen et al. (2010, HE) — social capital and mental health Finland
- Fujiwara & Kawachi (2008, Soc. Sci. Med.) — social capital and self-rated health
- Algan & Cahuc (2010, QJE) — inherited trust and growth (IV approach template)

---

### RQ4: Does physical activity protect against depression and loneliness? Exploiting variation in sports culture across European countries (Feasibility: **Medium-High**)

**Type:** Causal / Mechanism

**Hypothesis:** More days of physical activity per week (`dosprt`) significantly reduces depression symptoms (`fltdpr`) and loneliness (`fltlnl`). The effect operates through two channels: a direct neurobiological channel (independent of social interaction) and an indirect social channel (sports as venue for social connection, raising `sclmeet`). The social channel should be stronger for team sports contexts and should be moderated by baseline social isolation.

**Identification Strategy:**
- **Method:** OLS with country FE + IV approach
- **IV:** Country-level sports participation rate (from Eurobarometer Special Survey on Sport, or OECD Health Statistics) as instrument for individual physical activity — exploits variation in national sports culture, club infrastructure, and public sports spending
- **Mediation test:** Does `dosprt` → `sclmeet` → `fltlnl` (indirect channel) vs. `dosprt` → `fltdpr` directly (biological channel)?
- **Available data:** ESS7 (2014, N=40,185) and ESS11 (2022/23, N=46,162) — both have `dosprt`, full `flt*` battery
- **Pooled N:** ~86,000 respondents across 2 rounds
- **Key test:** Compare effect on `fltlnl` (loneliness, social channel) vs. `fltdpr` (depression, possibly biological) — if social channel dominates, effect on loneliness > depression

**Data Requirements:**
- ESS7 and ESS11: `dosprt`, `fltdpr`, `fltlnl`, `fltsd`, `slprl`, `sclmeet`, `inprdsc`
- Eurobarometer Special Survey on Sport #472 (2017) or #412 (2014): country-level sports participation — public data
- Individual controls: age, gender, BMI (not in ESS, limitation), education, urban/rural

**Potential Pitfalls:**
1. **Reverse causality:** Depressed individuals exercise less (strong concern). *Mitigation:* IV using country sports culture; show effect holds across health status groups; note that ESS7 and ESS11 are separated by 7 years, allowing within-country sports culture changes as variation.
2. **Confounding with SES:** Higher-income individuals exercise more AND have better mental health. *Mitigation:* Control for `hinctnt` and `eisced`; test within education/income groups.
3. **Measurement:** `dosprt` is days/week but not type (team vs. solo). *Mitigation:* Acknowledge limitation; argue team sports drive social channel, solo drives biological — both predict `fltdpr` if hypothesis correct.

**Related Work:**
- Chekroud et al. (2018, Lancet Psychiatry) — exercise and mental health (1.2M US adults)
- Lechner (2009, JHE) — sports participation and earnings/health Germany
- Downward & Rasciute (2011, EJHE) — sports and subjective wellbeing ESS

---

### RQ5: How has the mental health gap between the lonely and the socially connected evolved over 20 years, and does it widen during recessions? (Feasibility: **High**)

**Type:** Descriptive + Causal

**Hypothesis:** The mental health penalty of loneliness (`fltlnl`) is large and has grown over time, particularly during the 2008–10 financial crisis and the COVID-19 period. The widening reflects that recessions disproportionately hurt the socially isolated — who have fewer informal insurance networks — amplifying the baseline mental health gap. The welfare state moderates this amplification: countries with stronger safety nets show less recession-induced widening.

**Identification Strategy:**
- **Step 1 (Descriptive):** Plot mean `fltdpr` (depression) by `fltlnl` category (lonely vs. not) over ESS rounds 3, 5, 6, 7, 11 — directly documents 20-year trend in mental health gap
- **Step 2 (Causal):** Triple-differences specification:
  ```
  MH_ict = α + β·Lonely_ict + γ·Recession_t + δ·(Lonely_ict × Recession_t) +
           θ·(Lonely_ict × Recession_t × UI_c) + FE_c + FE_t + X_ict + ε
  ```
  where Recession_t = ESS4/ESS5 (2008/2010) or ESS10 (COVID) indicator; UI_c = country welfare generosity
- **Key coefficient:** δ — does recession widen the lonely/non-lonely gap? θ — does welfare state compress it?
- **All-rounds specification:** `fltlnl` present in ESS3, ESS5, ESS6, ESS7, ESS11; `stflife` and `happy` available all rounds (can use `sclmeet` as loneliness proxy in non-fltlnl rounds)

**Data Requirements:**
- ESS3/5/6/7/11: `fltlnl`, `fltdpr`, `stflife`; all rounds for `sclmeet`-based proxy
- OECD: UI replacement rates, social spending by country-year (merge by `cntry` × round year)
- Eurostat: country-year GDP growth (recession indicator)

**Potential Pitfalls:**
1. **Loneliness not available in recession rounds:** ESS4 (2008) and ESS5 (2010) — `fltlnl` only in ESS5; must use `sclmeet` in ESS4. *Mitigation:* Show `sclmeet` and `fltlnl` are highly correlated in rounds where both available; use `sclmeet` as proxy in ESS4.
2. **Reverse causality in triple-diff:** Depression may cause loneliness (not just vice versa). *Mitigation:* Reverse regression as specification check; note identification is on the *change* in gap during recessions, not the level.
3. **Welfare state endogeneity:** Countries with generous welfare states may differ in other ways. *Mitigation:* Use within-country variation in spending (austerity cuts during crisis); include country FE in triple-diff.

**Related Work:**
- Cacioppo et al. (2006, J. Pers. Soc. Psych.) — loneliness and health mechanisms
- Holt-Lunstad et al. (2015, Persp. Psych. Sci.) — loneliness epidemic evidence
- Ruhm (2003, JHE) — good times make you sick (reference for recession-health link)

---

## Ranking

| RQ | Topic | Feasibility | Novelty | Identification Strength | Priority |
|----|-------|-------------|---------|------------------------|----------|
| RQ1 | Unemployment × welfare state → MH | **High** | Medium | Strong (DiD + IV) | **1st** |
| RQ2 | COVID-19 mental health burden | **High** | Medium-High | Strong (pre-post DiD) | **2nd** |
| RQ5 | Loneliness gap over 20 years | **High** | **High** | Good (triple-diff) | **3rd** |
| RQ3 | Social trust → depression | **High** | Medium | Moderate (IV needed) | **4th** |
| RQ4 | Physical activity → MH channels | Medium-High | Medium | Moderate (IV needed) | **5th** |

---

## Suggested Next Steps

### Immediate (no new data needed)
1. **RQ2 (COVID):** Stack ESS8, ESS9, ESS10 by `cntry` + year; run pre-post DiD on `stflife` and `happy`. No external data merge needed — purely within ESS. First results within 1–2 hours of Stata coding.

2. **RQ5 (Loneliness gap):** Pool ESS3/5/6/7/11, define `lonely = (fltlnl >= 3)`, plot mean `fltdpr` / `stflife` by lonely × round — pure descriptive, publishable as "stylized facts" figure.

3. **RQ1 heterogeneity (quick version):** Using all 10 rounds, regress `stflife` on `uempla` × `hincfel` — does financial hardship moderate the unemployment-MH link? No external data needed.

### Short-term (requires external data merge)
4. **Merge Eurostat/OECD country-year data** (unemployment rate, UI replacement rate, GDP growth) to ESS by `cntry` × round year. This enables RQ1 full specification and RQ5 triple-diff. ~1 day of data work.

5. **Merge Eurobarometer sport data** for RQ4 country-level IV. ~half day.

### Journals to target
- **JHE (Journal of Health Economics)**: RQ1, RQ2 — economic shocks + welfare state
- **Health Economics**: RQ3, RQ4 — behavioral/social determinants
- **AEJ: Applied Economics**: RQ2 (COVID), RQ5 (inequality/loneliness)
- **Journal of Public Economics**: RQ1 (welfare state policy angle)

### Literature to read next
- Stuckler et al. (2009, Lancet) — recession and mental health Europe
- Eurobarometer mental health reports (2010, 2019, 2023) — benchmark statistics
- Rodgers et al. (2021, Lancet Regional Health Europe) — loneliness and depression meta-analysis
