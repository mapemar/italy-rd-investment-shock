# QUEST-RD teaching core: method note and state of play

**Version:** quest-rd-teaching-core v0.1 — 20 December 2026
**Status:** teaching model, not validated; not the Commission's QUEST-RD. Branch `quest-rd-teaching-core`.
**Question:** what does the additional R&D attributed to PNRR research measures (repo v0.2: EUR 1,575.3m central, 2021–2026) do to Italian GDP, the knowledge stock and the high-skilled labour market, in a QUEST-RD-style semi-endogenous growth model?

## 1. Files (single source of truth)

| Role | File |
|---|---|
| Config (parameters central/low/high with basis, shock rules, benchmark) | `config/quest_rd_teaching_core_v0_1.json` |
| Data fetch (Eurostat, edition dates and URLs kept) | `scripts/quest_rd_fetch_calibration_data.py` -> `data/intermediate/quest_rd_teaching/eurostat_calibration.csv` |
| Shock inputs (copied unchanged from branch `m4c2-aggregate-quantification-v0-1`, commit 7bcd2c5) | `data/intermediate/quest_rd_teaching/inputs/` |
| Model (shock -> calibration -> linearisation -> solution -> results) | `scripts/quest_rd_teaching_core.py` |
| Teaching workbook (re-runs the model with runpy) | `scripts/build_quest_rd_teaching_workbook.py` -> `outputs/quest_rd_teaching/quest_rd_teaching_core_v0_1.xlsx` |
| Results | `outputs/quest_rd_teaching/results_summary.md`, `results_by_year.csv`, `shock_by_instrument.csv`, `sensitivity.csv` |
| Tests | `tests/test_quest_rd_teaching_core.py` |

Rebuild: `python3 scripts/quest_rd_fetch_calibration_data.py` (optional, refreshes data) then `python3 scripts/build_quest_rd_teaching_workbook.py`, then recalculate the xlsx (LibreOffice) and read the Check sheet.

## 2. Shock (model input)

- Model input = **additional R&D performed**, by performance year (EUR m, current prices), from the repo's v0.2 aggregate (M4C2 research measures, M4C1 doctoral measures, co-financing). Allocations, non-R&D spending and non-additional R&D are off-model (Reconciliation sheet).
- Central annual profile: repo v0.2. Low/high annual profiles are **derived here**: v0.1 low/high plus the v0.2 extensions scaled by the scenario's extension total (54.3 / 200.8 / 415.1). Totals: 629.7 / 1,575.3 / 2,658.4.
- Instruments: private co-financed additional R&D (8.1 / 72.1 / 192.5) -> `PRIV_RD` (no fiscal cost); the rest -> `G_RD` (public purchase of research labour). Constant share per year.
- Units: % of same-year nominal GDP (= ratio in 2019 prices with the GDP deflator, project decision Dec 2026), applied to baseline GDP = 1. GDP 2026 is an assumption (2025 x 2025/2024 growth).
- Timing: agents learn the whole programme in 2021 (perfect foresight). A surprise variant is reported.

## 3. Model

Annual, small open economy, flexible prices, no trend growth (level effects). 31 equations (workbook sheet Equations):

- Final goods: `Y = Z A(-1)^chi K(-1)^alpha (Hy^sigma N^(1-sigma))^(1-alpha) KG(-1)^eta_G`.
- Knowledge (QUEST-RD eq. 8): `A = (1-delta_A)A(-1) + upsilon A(-1)^phi A*^psi (AG(-1)/AG_ss)^psi_G LR^lambda`, with lambda 0.59, phi 0.44, psi 0.54, delta_A 0.05 (DP 192).
- Business R&D labour demand (QUEST-RD eq. 10) with wage subsidy `s` and quadratic adjustment cost; patent value `PA` from rents `mu Y/A`.
- High-skilled labour: one pool for production, business R&D and public R&D; supply elasticity eps_H = 0.2 → crowding out through the wage `WH`.
- Public R&D (`G_RD`): fixed euro budget buys researchers at the market wage. **Mapping A2 "complement" (central)**: public research accumulates a public knowledge stock `AG` that raises business research productivity (psi_G set so the steady-state elasticity of ideas to public research equals mapping A1 with theta_g = 0.75). **A1 "substitute"**: public researchers enter the QUEST-RD R&D labour input (literal QUEST reading). **B**: shock treated as public investment (MEF/UPB practice, eta_G 0.07/0.12/0.17).
- Households: Ricardian (Euler) and liquidity-constrained (omega 0.25). Interest rate with NFA premium. Government: lump-sum taxes with debt rule; a share of the fiscal cost (37%, pro-rata RRF grants) is financed from abroad.
- GDP = market output + R&D output at cost (ESA 2010 capitalisation).

Calibration (Calibration sheet, live): Italy 2019 Eurostat — BERD 0.92% and public/PNP R&D 0.54% of GDP, debt 134.2%, public investment 2.4%, government consumption 18.7%, tertiary share of employment 23.4%; R&D subsidy 0.16% of GDP (DP 192 Table 1). `chi` (TFP elasticity to knowledge) is **fitted** by least squares to the QUEST-RD EU benchmark (DP 192 Table 3: permanent +0.065% GDP subsidy → GDP 0.0/0.1/0.2/0.2/0.4 at 5/10/15/20 years/long run): chi = 0.031; fit 0.02/0.07/0.11/0.14/0.44.

Solution: numerical Jacobians in levels (`F x(t+1) + G x(t) + H x(t-1) + M e(t) = 0`), P from `F P² + G P + H = 0` (Rendahl iteration; QZ count of stable/unstable roots 31/31), anticipated shocks `x(t) = P x(t-1) + Σ_j Θ_j e(t+j)`, `Θ_j = (K F)^j K M`, `K = -(F P + G)^-1`. In the workbook P and Θ are blue inputs; the simulation is live MMULT.

## 4. Results (central, GDP % deviation from baseline)

| 2021 | 2024 | 2025 | 2026 | 2030 | 2040 | 2050 |
|---:|---:|---:|---:|---:|---:|---:|
| 0.0000 | 0.0030 | 0.0033 | 0.0008 | -0.0003 | 0.0015 | 0.0022 |

- Size: the shock is about 0.02–0.025% of GDP a year at its 2024–25 peak, so GDP effects are in the thousandths of a percent (low 0.0014%, high 0.0054% at peak).
- Profile: during the programme GDP rises because public research output is counted in GDP and some extra high-skilled labour is supplied (high-skilled wage +0.08%), while market output falls (−0.02% in 2025) and business R&D labour is crowded out (up to −0.17%). After 2026 researchers return to production (small negative GDP 2027–2031); the public knowledge stock then raises business research productivity, business R&D is crowded in (+0.08% in 2030), the knowledge stock reaches +0.07% by 2050 and GDP rises slowly (+0.002% in 2050).
- Mapping matters more than the shock range: mapping B (public investment) gives 0.013% in 2026 and 0.0085% in 2050; A1 gives a short bump with little long-run effect.
- Multipliers (GDP % per 0.1% of GDP for one year): G_RD 0.19 on impact, 0.03 after 20 years; S_RD 0.11 sustained; IG 0.21 from year 2.

## 5. Checks

- Workbook vs Python at shipped parameters: GDP 2021–2050 differences < 3e-9; steady state 0; multipliers 0 (Check sheet; LibreOffice recalc 0 errors, 5,340 formulas).
- Alternative solution method: stacked perfect-foresight vs recursive news solution, max diff 5e-10.
- Linearity: TOTAL = G_RD + PRIV_RD (diff 1e-18).
- Published result: QUEST-RD benchmark reproduced at the long run (0.44 vs 0.4); medium-run path slower than QUEST (0.14 vs 0.2 at 20 years).
- Reconciliation: 8,823.4 allocation → 5,779.2 execution base → 4,200.9 R&D performed → 1,575.3 additional (model) → G_RD 1,503.2 + PRIV_RD 72.1.
- Tests: `python3 -m pytest -q tests/test_quest_rd_teaching_core.py` → 7 passed.

## 6. Open points (for Marco)

1. **OP-1 Mapping of public R&D**: A2 complement (central) vs A1 substitute vs B public capital. Drives the sign/timing after 2026.
2. **OP-2 Demand side**: flexible prices, so no Keynesian short-run multiplier; short-run effects are a lower bound relative to QUEST.
3. **OP-3 Performing sector**: share of public funds in partnerships/centres/ecosystems performed by firms (s_RD-like) not quantified; all mapped to G_RD.
4. **OP-4 Financing closure**: RRF grant share 37% pro-rata; measure-level attribution unknown.
5. **OP-5 Data inconsistency in the repo**: the v0.1 measure CSV sums to EUR 1,421.2m central (PNRR rows 1,369.4m) while the v0.1 note and annual profile give 1,374.5m (PNRR-only 1,322.7m): a EUR 46.6m gap. Measure results use normalised shares.
6. **OP-6 Non-R&D spending** (about EUR 1.6bn of the execution base) is off-model; could be mapped to IG/GC.
7. **OP-7 chi** fitted to the EU QUEST-RD benchmark (0.031), below empirical R&D-capital elasticities (high case 0.10).
8. **OP-8 Announcement** in 2021 (perfect foresight) vs surprises.
9. **OP-9 Low/high annual profiles** derived here, not published in the repo.
10. **OP-10 Upgrade to full QUEST-RD (Dynare)**: needs the Commission's model files or full technical documentation; the shock file by instrument (% GDP, annual) and the parameter register are already in the format a `.mod` file would read.

## 7. State of play

| Step | Status |
|---|---|
| Shock read from repo v0.2 and mapped to instruments | Done (rule-based; no agent coding needed) |
| Data fetch (Eurostat, 20 Dec 2026 editions) | Done |
| Config + model + solver + checks | Done |
| Teaching workbook (18 sheets, diagram) | Done, recalculated, Check OK |
| Decisions on OP-1..OP-4 | Pending Marco |
| Demand block / full QUEST-RD upgrade | Not started |

## 8. v0.2: observed public R&D gap (21 December 2026)

A second shock route uses the observed rise of GOVERD + HERD above its 2016-2019 log-linear trend, attributed to the PNRR (decision D023). It uses the same model, with outputs in `outputs/quest_rd_teaching/v0_2/`. See `docs/quest_rd_observed_gap_v0_2.md`.
