# Classifying PNRR measures for an R&D macro model — framework v0.1

**Status:** Proposed (see decision D023 in `docs/decisions_log.md`). Classification design only: no amounts, shares or coefficients are estimated here.
**Date:** 29 November 2026.
**Companion dataset:** [`data/intermediate/measure_model_variable_crosswalk_v0_1.csv`](../data/intermediate/measure_model_variable_crosswalk_v0_1.csv).
**Builds on:** D002 (four policy channels), D003 (Frascati), D004 (performer vs funder), D005 (modular model interface), D019 (DTF/GTF broad proxy, second entry dated 2026-11-16).

## 1. Problem

The four policy channels of D002 say *who is supported*. A macro model needs to know *how the money enters the economy*: as R&D performed by public institutions, as a lower cost of business R&D, as more researchers, as public capital, or not at all. Two measures in the same channel can enter a model in completely different ways (for example, PRIN grants and the researcher-recruitment fund are both "direct public R&D", but one is an R&D expenditure flow and the other is mainly a researcher-supply change).

The literature already in the repository points the same way:

| Source (repo note) | Lesson for classification |
|---|---|
| Pfeiffer, Varga and in 't Veld (2024), QUEST-RD — `docs/quest_rd_macro_model_input_specification.md` | The only R&D policy entry is `s_RD`, a wage subsidy on private R&D labour. Section 4.5 warns that public research institutions may transmit differently. So public research should not be forced into `s_RD`. |
| Varga and in 't Veld (2009), QUEST III Cohesion — `macro_rd_variable_interface_round2.md` (branch `feat/macro-rd-variable-interface`) | Separate channels for productive public capital, RTDI support and human capital; RTDI is broader than Frascati R&D. |
| Fieldhouse and Mertens (2026) — `docs/literature_review/fieldhouse_mertens_2026_government_rd_returns.md` | Government-funded R&D enters as a **government R&D capital stock**, separate from public infrastructure capital; long lags (8–15 years); private R&D crowd-in is estimated, not assumed. |
| OECD microBeRD (Appelt et al. 2020); OECD Economic Survey of Italy 2026 — round 2 and round 6 notes (same branch) | Tax incentives enter as a **user-cost wedge** (B-index / implied subsidy rate), kept separate from fiscal cost (GTARD) and from direct grants. Tax incentives tend to support experimental development more than directed support does. |
| Herzer (2022); van Elk et al. (2015) — round 2 note | Public and private R&D stocks should be separate inputs; estimated public-R&D effects are fragile. |
| Dimos and Pugh (2016); Dimos et al. (2022) — round 2 note | Additionality is heterogeneous by instrument and design: no single coefficient. |
| Bloom, Sadun and Van Reenen (2012) — `docs/literature_notes/americans_do_it_better_2012.md` | Returns depend on organisational/absorptive capability: a mechanism for enabling measures, not an expenditure input. |
| Garicano, Li and Wu (2026), *Messy Jobs* — `docs/literature/messy_jobs_ai_and_work_2026.md` | Not used for classification; outside the estimand. |

## 2. Two-level classification

### Level 1 — Component, not measure

Classify **components** of a measure, because most PNRR measures are mixed (a National Centre funds research, buildings, start-ups and training). Each component gets exactly one transmission archetype. The measure-level `rd_eligibility_share_factor` in the inventory then becomes a component split rather than one blended number.

### Level 2 — Transmission archetype

| Code | Archetype | Typical Frascati status | How it enters a model (primary variable) | Literature anchor |
|---|---|---|---|---|
| T1 | Public-performed R&D grant | R&D performed by HERD / GOVERD / PNP | Publicly funded R&D flow by performer (MVI046) → government R&D capital stock (MVI044) | Fieldhouse–Mertens; Herzer |
| T2 | Business R&D direct support (grant, subsidised loan for R&D) | BERD; only eligible R&D costs | Subsidy rate on business R&D cost (MVI006 if labour-based, else MVI007), or BERD flow plus estimated crowd-in | QUEST-RD `s_RD`; microBeRD; Dimos–Pugh |
| T3 | Business R&D tax incentive | BERD; fiscal cost is not R&D | User-cost wedge (MVI005), with GTARD (MVI004) kept as a fiscal series | microBeRD; OECD Survey 2026 |
| T4 | Research infrastructure / R&D capital goods | Capital expenditure on R&D-used assets (see issue 7.1) | Public capital or R&D capital stock with a commissioning date (MVI008 / MVI045) | QUEST III Cohesion; Fieldhouse–Mertens |
| T5 | Researcher supply and doctoral training | Doctoral research time counts as R&D; training time does not | High-skilled / R&D labour supply (MVI009, MVI017), `L_RD` in QUEST-RD | QUEST-RD eq. 8; Frascati ch. 5 |
| T6 | Equity / VC / financial instrument | Not R&D; only evidenced portfolio R&D is | Excluded from the strict shock; separate broad proxy (D019 of 2026-11-16) | D018–D019 |
| T7 | Technology transfer, diffusion and ecosystem services | Mostly not R&D (services, networking) | Mechanism on knowledge-production efficiency or absorptive capacity (MVI039, MVI040); satellite only | Bloom–Sadun–Van Reenen; spillover literature |
| T8 | Regulatory / administrative reform | Not R&D | No quantitative shock; qualitative register only | QUEST-RD section 1 caution |
| T9 | Non-R&D capex / energy / productive investment | Not R&D | Outside the R&D estimand (could be a physical-capital shock in another model) | AGENTS.md rules |
| T0 | Exited or historical measure | — | Record only | CID history |

### Rule: one euro, one primary variable

A euro of a component enters **one** primary model variable. Secondary mechanisms (for example, a T1 grant also hires researchers) are recorded as `secondary_mechanisms` and are **not additive**. Without this rule, the same researcher could be counted as a T1 R&D flow and again as a T5 labour-supply shock.

## 3. Chain from measure to model variable

For each component *c* and performance year *t* (parameters stay separate, as required by `CLAUDE.md`):

1. `S_c,t` — observed spend at the stage available (cash, beneficiary expenditure); the stage is recorded, never mixed.
2. `ρ_c` — R&D relevance (Frascati-eligible share).
3. `d_c` — domestic-performance share.
4. `τ_c,t` — profile from spend year to R&D performance year.
5. `α_c` — additionality against the stated counterfactual (deadweight, substitution, crowd-in).
6. `P_t` — deflator (nominal and 2019 prices).
7. `M_k` — archetype-specific transformation to the model variable, for example:
   - T1: flow → stock by perpetual inventory with depreciation `δ` (Fieldhouse–Mertens, Herzer);
   - T2: grant ÷ business R&D labour cost → subsidy-rate change (QUEST-RD `s_RD`);
   - T3: tax rules → change in B-index / implied subsidy rate;
   - T5: additional doctoral and researcher FTE → `L_RD` supply.

Additional domestic R&D (the project estimand) is `Σ S·ρ·d·τ·α`. `M_k` only reshapes that quantity for a chosen model; it must not create R&D.

## 4. Variables by model family (D005: keep modular)

| Archetype | QUEST-RD type (semi-endogenous DSGE) | Production function with public/private R&D stocks | Micro-to-macro user cost |
|---|---|---|---|
| T1 | No native entry. Options: exogenous public `L_RD` absorbing high-skilled labour, or direct addition to `A`. **Modelling choice to document.** | Government R&D capital stock | — |
| T2 | `s_RD` (when the subsidy is on R&D labour) | Private R&D stock via induced BERD | Effective user-cost reduction |
| T3 | `s_RD` equivalent only through a documented conversion | Private R&D stock via induced BERD | B-index (MVI005) |
| T4 | Public capital `K_G` | Public infrastructure stock (separate from R&D capital) | — |
| T5 | High-skilled labour supply | Human capital index / researcher FTE | — |
| T7 | Parameters (`υ`, spillover elasticities) as scenarios | Absorptive-capacity interaction | — |
| T6, T8, T9 | Not part of the R&D shock | — | — |

Why this matters: in a semi-endogenous model with limited researcher supply, a T2 or T3 demand-side subsidy can raise researcher wages more than R&D volume. T5 measures relax that constraint. So the T2/T3 and T5 classes interact and must stay separate.

## 5. Evidence grade per classification

| Grade | Meaning |
|---|---|
| A | Project- or cost-level evidence (for example, PRIN rendiconti) supports the component split |
| B | Measure-level reported spend and official component descriptions |
| C | Allocation and legal description only |
| D | Label only; classification provisional |

The crosswalk records `classification_confidence` (high / medium / low) and the evidence still needed.

## 6. How to use the crosswalk

- `data/intermediate/` holds candidate records; the crosswalk moves to `data/processed/` only after human review of each row.
- The crosswalk carries **no amounts and no coefficients**. Shares and parameters belong in a parameter register (data dictionary §7) with sources and ranges.
- MVI identifiers refer to `data/intermediate/macro_rd_variable_interface.csv` on branch `feat/macro-rd-variable-interface` (not yet merged into `main`).

## 7. Open issues

1. **Frascati capital expenditure.** Frascati GERD includes capital expenditure on assets used for R&D, while the MVI008 note says "construction allocation is not R&D expenditure". The relevant Frascati chapter 4 paragraphs must be checked. Likely treatment: R&D-used capex enters GERD in the acquisition year for the R&D-use share, and enters a model as a capital stock from commissioning. Needs a decision.
2. **QUEST-RD entry for public research (T1).** The paper has no native channel; choosing between public `L_RD` and direct knowledge-stock entry is a modelling decision for the receiving-model owner.
3. **T3 conversion to `s_RD`.** Converting a tax credit to a wage-subsidy rate requires the cost-composition data (MVI016) and the credit's base; not yet available.
4. **Transizione 4.0 / 5.0 component split.** Only the R&D tax-credit component is T3; capex credits are T9. A legal-basis split by credit line is needed.
5. **Recruitment fund vs project personnel.** Researchers paid by the recruitment fund (T5) may also charge time to T1 projects; needs a person-level control.
6. **IPCEI.** The Frascati R&D phase versus first industrial deployment (FID) is a T2/T9 split that needs project-level evidence.
7. **Literature not yet in the repository** (for example, evidence on researcher-wage incidence of R&D subsidies) should be added through the literature agent with full citations before it is used.
