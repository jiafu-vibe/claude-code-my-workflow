# Research Ideation: TseTse Fly, Historical Institutions, and Corruption in Africa

**Date:** 2026-03-22
**Author:** Jiafu An, HKU
**Datasets in hand:** Enterprise Survey (Table4.dta), Afrobarometer Rounds 1–7, CCFly replication data

---

## Overview

An, Hou & Lin (2022, JFE) establishes that the TseTse Suitability Index (TSI) — a pre-colonial ecological variable measuring the historical habitat of the tsetse fly — shapes financial development in Africa through an institutional and trust channel: high-TSI areas historically prevented cattle and plow adoption, weakening property rights, cooperation norms, and ultimately trust in financial intermediaries.

The natural extension is to corruption. Corruption is intimately linked to the same institutional foundations: where property rights are weak, state capacity is low, and social trust thin, bribery and informal payments become equilibrium behaviors — both demanded by underpaid officials and tolerated by citizens. Yet the TSI → corruption link is empirically unexplored, and the preliminary firm-level analysis (Table4.dta, see `03_tsi_corruption_analysis.do`) yields a **provocative null**: TSI does not predict firm-level bribery within countries once country FE are absorbed. This null itself is a finding that invites a richer research design.

The ideas below range from descriptive documentation to causal identification, from firm-level to individual-level, and from incidence to norms. All are empirically feasible with data currently in hand.

---

## Research Questions

---

### RQ1: Does historical tsetse fly exposure shape individual bribery experience in Africa? (Feasibility: **High**)

**Type:** Causal

**Hypothesis:** Citizens residing in higher-TSI ethnic homelands are more likely to report having paid a bribe to access public services (school placement, medical care, identity documents, police), because TSI → weaker pre-colonial institutions → lower state capacity and accountability → higher equilibrium bribery. The effect should be larger for services where state capacity is most essential (police, courts) and smaller for market-mediated services.

**Identification Strategy:**
- **Method:** OLS with high-dimensional fixed effects (reghdfe), ethnic group-level TSI as treatment
- **Treatment:** TSI assigned at ethnic group level via spatial match of respondent lat/lon to Murdock (1967) ethnic atlas
- **Variation exploited:** Within-country, across ethnic groups — absorb country FE to remove all country-level confounders
- **Clustering:** Standard errors clustered at TRIBE_CODE (ethnic group)
- **Key assumption:** Conditional on ethnic group geographic controls (latitude, malaria ecology, slave trade exposure, population density, distance to coast/river), TSI is uncorrelated with modern determinants of bribery
- **Preferred outcomes:** Q55B/D/F/H/J/L (Round 6); Q49C/G/K/N/R/T (Round 7) — binary bribe-paid indicators per service type

**Data Requirements:**
- Afrobarometer Round 6 (N=53,935): direct lat/lon → Murdock spatial join → TSI assignment
- Afrobarometer Round 7 (N=45,823): merge lat/lon from `00_afro2-7 lon_lat.dta` → same procedure
- Murdock ethnic atlas shapefile (already used in Table4/Table9 of CCFly paper — same workflow)
- Individual controls: education, gender, age, income, urban/rural

**Potential Pitfalls:**
1. **Spatial sorting:** Higher-ability individuals may have migrated away from high-TSI areas, creating selection. *Mitigation:* Condition on urban/rural; test in rural subsamples where mobility is lower.
2. **Country-level confounds:** Some high-TSI countries have weak governance overall. *Mitigation:* Country FE absorb all country-level variation; identification is purely within-country cross-ethnic.
3. **Ethnic group heterogeneity in survey coverage:** Murdock groups vary in size/coverage across Afrobarometer sampling frames. *Mitigation:* Weight by sampling probability; check robustness to dropping small groups.

**Related Work:**
- Alsan (2015, AER) — establishes TSI as instrument for pre-colonial institutions
- Nunn & Wantchekon (2011, AER) — slave trade → trust → underdevelopment (same identification logic)
- Fisman & Svensson (2007, JDE) — firm-level bribery and growth (outcome variable benchmark)

---

### RQ2: Does historical disease burden shape corruption norms — not just experience? (Feasibility: **High**)

**Type:** Mechanism / Causal

**Hypothesis:** TSI affects not only whether citizens pay bribes, but whether they *view bribery as acceptable*. High-TSI areas, having historically weaker enforcement institutions, may have developed norm systems that rationalize informal payments as necessary — creating a cultural equilibrium in which bribery is tolerated rather than condemned. This "normalization channel" is distinct from the incidence channel (RQ1) and can be tested separately using Round 7's unique attitudinal module.

**Identification Strategy:**
- **Outcome:** Q48A–F (Round 7): "Is it acceptable for an ordinary person / a wealthy person to pay a bribe to...?" — 6 service types, each coded Yes/No
- **Supplementary:** Q71A–B (Round 6): "Ordinary citizens can make a difference in the fight against corruption" — tests agency beliefs
- **Method:** Same reghdfe design as RQ1; TSI at ethnic group level within-country
- **Mechanism test:** Use causal mediation: does bribery *incidence* (RQ1) mediate the norms effect, or does norms predict incidence independently? Baron-Kenny or Imai et al. (2010) mediation decomposition.

**Data Requirements:**
- Afrobarometer Round 7 (Q48 attitudinal module) — matched to TSI via lat/lon
- Afrobarometer Round 6 (Q71 agency beliefs) — has direct lat/lon
- Both rounds have standard individual demographics for controls

**Potential Pitfalls:**
1. **Social desirability bias:** Attitudes toward bribery may be underreported in countries where anti-corruption discourse is prominent. *Mitigation:* Test whether response patterns differ by survey mode or interviewer characteristics if available.
2. **Reverse causality in mediation:** Norms and incidence are jointly determined. *Mitigation:* Focus on reduced-form TSI → norms, not the mediation, as primary result; mediation as suggestive mechanism test.
3. **Round 7 coverage:** 45,823 obs across fewer countries than Round 6. *Mitigation:* Cross-validate key results using Round 6 perception variables.

**Related Work:**
- Fisman & Miguel (2007, JPE) — cultural norms and corruption (UN diplomat parking fines)
- Lowes et al. (2017, AER) — Kuba Kingdom pre-colonial institutions → modern norms
- Alesina & Giuliano (2015, JEL) — culture and economic outcomes survey

---

### RQ3: Why is the firm-level TSI–corruption link weak? Unpacking the null (Feasibility: **High**)

**Type:** Descriptive / Causal

**Hypothesis:** The preliminary finding (TSI → firm bribery: β ≈ 0, within-country) may mask heterogeneity: (a) foreign-owned and state-connected firms may be insulated from local corruption norms; (b) within high-TSI countries, local vs. national government corruption diverges; (c) the effect may be concentrated in younger or smaller firms that lack political connections to bypass informal payment demands; (d) industry heterogeneity — construction and licensing (where individual bribe-per-transaction outcomes showed significant effects) vs. tax inspections (where it did not).

**Identification Strategy:**
- **Primary test:** Heterogeneity regressions: TSI × firm_size, TSI × state, TSI × foreign, TSI × CEO_experience
- **Prediction:** TSI effect is stronger for small, domestic, young firms (β more negative, meaning *less* corruption — consistent with the construction permit result showing higher TSI → less gift-seeking in that domain)
- **Cross-dataset check:** Compare firm-level with individual-level (RQ1) — if TSI predicts individual bribery but not firm bribery, this implies firms have adaptive strategies (gifts, connections) that citizens cannot access
- **Data:** Table4.dta already in hand, all interactions feasible

**Potential Pitfalls:**
1. **Multiple testing in interactions:** With 8+ firm characteristics, some interactions significant by chance. *Mitigation:* Pre-register or use Bonferroni/Romano-Wolf corrections.
2. **Sample restrictions:** The preferred spec (with country + industry + year FE) reduces to N≈6,000 — may be underpowered for interactions. *Mitigation:* Use less restrictive specs (no ISIC_3digit FE) to recover sample size; check robustness.

**Related Work:**
- Svensson (2003, QJE) — who must pay bribes? (small vs. large firms, local vs. foreign)
- Clarke & Xu (2004, JCMS) — firm size and corruption in transition economies
- Sequeira & Djankov (2014, EJ) — corruption and firm performance in Africa

---

### RQ4: Does tsetse fly exposure shape the full corruption ecosystem — from incidence to reporting to accountability? (Feasibility: **Medium-High**)

**Type:** Mechanism / Policy

**Hypothesis:** TSI affects the *entire corruption ecosystem*, not just bribe payment: (1) higher TSI → more bribery incidence (if RQ1 is confirmed); (2) higher TSI → lower reporting rates (Q57–58, Round 6: fear of retaliation, lack of confidence in institutions); (3) higher TSI → lower perceived government anti-corruption effectiveness (Q54, Q71). This maps a complete behavioral chain from pre-colonial ecology to modern governance failure.

**Identification Strategy:**
- **Step 1:** TSI → bribery incidence (Q55/Q49, RQ1)
- **Step 2:** TSI → reporting conditional on bribery experience (Q57A: "Did you report it?" — sample restricted to those who paid bribes)
- **Step 3:** TSI → corruption perception (Q54: "How corrupt is the current government?")
- **Step 4:** TSI → agency beliefs (Q71: "Can ordinary citizens fight corruption?")
- **Method:** Sequential OLS regressions, same identification design. Steps 2–4 test whether TSI shapes the *institutional response* independent of incidence.
- **Key test:** Does TSI predict lower reporting even *conditional on incidence*? If yes, the channel is institutional pessimism/fear, not just higher exposure.

**Data Requirements:**
- Afrobarometer Round 6 (N=53,935): Q55 (incidence), Q56 (overall), Q57–58 (reporting), Q54 (perceptions), Q71 (agency) — all in one dataset
- After lat/lon → TSI spatial match, a single dataset covers all four steps

**Potential Pitfalls:**
1. **Sample selection in Step 2:** Only bribe-payers are observed reporting — classic selection problem. *Mitigation:* Model reporting unconditionally (ever reported a bribe in the last year, not conditional on having paid) if available; else Heckman correction.
2. **Contemporaneous perceptions:** Q54 and Q71 may reflect current government performance, not historical TSI. *Mitigation:* Country FE remove this; residual variation is within-country cross-ethnic.

**Related Work:**
- Persson, Tabellini & Trebbi (2003, AER) — electoral rules and corruption
- Ferraz & Finan (2008, AER) — electoral accountability and corruption (audit exposure)
- Banerjee et al. (2010) — citizen engagement and corruption in India

---

### RQ5: Cross-country panel — Does country-level TSI predict corruption indices over time? (Feasibility: **Medium**)

**Type:** Causal / Policy

**Hypothesis:** At the country level, higher average TSI → higher Transparency International Corruption Perceptions Index (CPI) / World Bank Control of Corruption scores, even controlling for the standard determinants (legal origins, geography, religion, colonial history). This extends the An et al. (2022) country-level analysis from financial development to governance.

**Identification Strategy:**
- **Method:** OLS cross-section (same structure as Table2 of CCFly paper); IV using TSI as instrument for institutional quality → corruption
- **Treatment:** wa_TSI (country-level weighted average TSI) already in Table2.dta
- **Controls:** Full set from CCFly Table2: ln_export_area, legor_fr, logem4, wa_malaria_index, wa_SI, abs_latitude, tropical, independence, ln_coastline_area, protmg80, catholic, muslim, gold, diamonds, oil, colony1/2, GDP
- **Outcome:** Add CPI or WB Control of Corruption to Table2.dta (public data, easy to merge by country ISO code)
- **IV extension:** Use TSI → financial underdevelopment → corruption (two-stage: first stage is the JFE paper itself; second stage adds corruption)

**Data Requirements:**
- Table2.dta (already has wa_TSI + all controls, N≈60 countries)
- Transparency International CPI (1995–present, annual, downloadable)
- OR World Bank Worldwide Governance Indicators: Control of Corruption (1996–present)
- Merge by ISO country code — 30 minutes of data work

**Potential Pitfalls:**
1. **Small N (≈60 countries):** Country-level cross-sections are underpowered and fragile to outliers. *Mitigation:* Robustness to excluding extreme cases; report leverage/influence statistics.
2. **Reverse causality:** Corrupt countries may have invested less in disease eradication, making TSI endogenous. *Mitigation:* TSI is determined by pre-colonial temperature/humidity/vegetation — exogenous to modern institutions. This is the paper's core identification claim.
3. **Measurement error in CPI:** Well-documented perception bias in corruption indices. *Mitigation:* Use multiple measures (CPI, WGI, ICRG); check against objective bribery incidence from Afrobarometer aggregated to country level.

**Related Work:**
- Mauro (1995, QJE) — corruption and growth (original country-level study)
- Treisman (2000, EJPE) — determinants of corruption cross-country
- An, Hou & Lin (2022, JFE) — TSI and financial development (direct predecessor)

---

## Ranking

| RQ | Feasibility | Novelty | Mechanism Clarity | Priority |
|----|-------------|---------|-------------------|----------|
| RQ1: Individual bribery incidence | **High** | **High** | Strong | **1st — Start here** |
| RQ2: Corruption norms/tolerance | **High** | **Very High** | Novel | **2nd — Unique dataset advantage** |
| RQ3: Unpack the firm-level null | **High** | Medium | Moderate | **3rd — Quick extension of existing analysis** |
| RQ4: Full corruption ecosystem | **Medium-High** | High | Strong | **4th — Round 6 deep dive** |
| RQ5: Country-level panel | **Medium** | Medium | Low | 5th — Easy data assembly, weaker identification |

---

## Suggested Next Steps

### Immediate (this week)
1. **Run the Afrobarometer Round 6 → TSI match:** The spatial join of lat/lon to Murdock ethnic atlas is already validated in Table9 of the CCFly replication. Replicate that Stata workflow on Round 6 (N=53,935) with Q55 bribery outcomes. This is 1–2 days of data work and directly tests RQ1.

2. **Merge CPI/WGI into Table2.dta:** Download World Bank WGI Control of Corruption, merge by ISO code, run 6 regressions replicating Table2 structure with corruption as outcome. This is 2–3 hours and answers RQ5.

3. **Run RQ3 heterogeneity tests on Table4.dta** (data already in hand): Add TSI × firm_size + TSI × foreign + TSI × state interactions to the existing do-file. Marginal effort.

### Short-term (1–2 weeks)
4. **Afrobarometer Round 7 → TSI match** for the norms module (Q48): Same spatial join, new outcome. Answers RQ2 with the most unique data asset in this inventory.

5. **Draft paper structure:** Given the CCFly paper's existing framework, a natural paper structure is:
   - Section 3: Country-level (RQ5) — replicates JFE approach, establishes pattern
   - Section 4: Individual-level (RQ1+RQ4) — individual bribery incidence + ecosystem
   - Section 5: Norms (RQ2) — corruption tolerance as cultural equilibrium
   - Section 6: Firm-level (RQ3) — why firms differ; connects to JFE finance results

### Literature to review
- Dell, Jones & Olken (2012, AER P&P) — temperature and economic performance (same geographic IV logic)
- Michalopoulos & Papaioannou (2013, AER) — pre-colonial ethnic institutions and regional development
- Olken & Pande (2012, JEL) — corruption in developing countries survey
