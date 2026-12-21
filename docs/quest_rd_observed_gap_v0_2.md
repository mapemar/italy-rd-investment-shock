# QUEST-RD teaching core v0.2: the observed public R&D gap as the PNRR shock

**Date:** 21 December 2026 · **Status:** teaching model, not validated; identifying assumption set by Marco, implementation proposed (decision D023) · **Branch:** `quest-rd-observed-gap-v0-2` (from `quest-rd-teaching-core`)

## 1. What changes from v0.1

The model (equations, calibration, solver) is unchanged. Only the public shock changes:

| | v0.1 (measure-based) | v0.2 (observed gap) |
|---|---|---|
| Public shock G_RD | Additional R&D built bottom-up from PNRR measures (repo v0.2) | GOVERD + HERD above its 2016-2019 log-linear trend |
| Private shock PRIV_RD | Co-financed additional R&D, EUR 72.1m | 0 (not observable in the data) |
| Total 2021-2026 | EUR 1,575m (current prices) | EUR 4,140m (2019 prices) |
| Attribution | Measure by measure (execution x R&D relevance x additionality) | Whole gap attributed to the PNRR (assumption) |

## 2. Data and method

- **Sources:** Eurostat `rd_e_gerdtot` (intramural R&D by performing sector, EUR m), `rd_p_persocc` (R&D personnel and researchers, FTE), `nama_10_gdp` (nominal GDP, GDP deflator 2015 = 100). Editions of 7 Dec 2026 (R&D) and 18 Dec 2026 (GDP); 2025 R&D values are provisional. Raw file: `data/intermediate/quest_rd_teaching/eurostat_observed_gap.csv`, written by `scripts/quest_rd_fetch_calibration_data.py --observed-gap`.
- **Public R&D:** GOV + HES performers. PNP stays in the baseline.
- **Prices:** 2019 prices with the GDP deflator (project rule). The model input is the real gap divided by real GDP, which equals the share of same-year nominal GDP.
- **Counterfactual:** log-linear trend fitted by OLS on 2016-2019 (project counterfactual period). Trend growth is 1.98% a year for real spending, 1.39% for R&D personnel FTE and 2.28% for researcher FTE.
- **Window:** 2021-2025 observed. For 2026, the gap is held at its 2025 level (assumption, since the PNRR runs to 31 August 2026). A sensitivity run halves it. The gap is zero in 2020 (Covid) and from 2027 (D020).
- **Code:** `scripts/quest_rd_observed_gap.py` (gap), `scripts/quest_rd_teaching_core_v0_2.py` (run and outputs), `config/quest_rd_teaching_core_v0_2.json`. Output files: `data/intermediate/quest_rd_teaching/observed_public_rd_gap_v0_2.csv` and `outputs/quest_rd_teaching/v0_2/`.

### Observed gap (GOV + HES)

| Year | Real spending, observed (EUR m 2019) | Trend | Gap | Gap, % GDP | R&D personnel FTE, observed | Trend | Gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 9,625 | 9,529 | 96 | 0.005 | 127,933 | 126,527 | 1,406 |
| 2022 | 9,909 | 9,718 | 191 | 0.010 | 132,328 | 128,286 | 4,042 |
| 2023 | 10,418 | 9,910 | 507 | 0.027 | 140,768 | 130,069 | 10,699 |
| 2024 | 11,238 | 10,107 | 1,132 | 0.059 | 156,311 | 131,876 | 24,435 |
| 2025 (p) | 11,413 | 10,307 | 1,106 | 0.057 | 158,302 | 133,709 | 24,593 |
| 2026 (assumption) | n.a. | 10,511 | 1,106 | 0.057 | n.a. | 135,567 | 24,593 |

FTE rose faster than spending: +18% against +11% above trend in 2024. This fits PNRR hiring of fixed-term researchers and PhD students, who cost less than the average FTE (EUR 74k in 2019).

## 3. Scenarios

- **obs_spend (central):** real spending gap fed to G_RD.
- **obs_spend_2026half (low):** the same, with the 2026 gap halved.
- **obs_fte (high):** FTE gap valued at the 2019 average cost per FTE (EUR 6.7bn in total). This is an upper bound, because new hires cost less than the average.
- **Comparison runs:** central with mapping B (public capital) and mapping A1 (substitute), and the v0.1 measure-based central shock.

## 4. Results (GDP, % deviation from baseline)

| Scenario | 2021 | 2023 | 2024 | 2025 | 2026 | 2030 | 2040 | 2050 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v0.2 observed gap, spending (central) | 0.0008 | 0.0027 | 0.0079 | 0.0070 | 0.0070 | -0.0010 | 0.0046 | 0.0070 | 0.0079 |
| v0.2 spending, 2026 halved (low) | 0.0008 | 0.0030 | 0.0083 | 0.0076 | 0.0022 | -0.0006 | 0.0041 | 0.0062 | 0.0083 |
| v0.2 FTE valued at 2019 cost (high) | 0.0008 | 0.0041 | 0.0127 | 0.0117 | 0.0116 | -0.0017 | 0.0074 | 0.0113 | 0.0127 |
| v0.2 central, mapping B (public capital) | 0.0000 | 0.0043 | 0.0102 | 0.0227 | 0.0344 | 0.0425 | 0.0334 | 0.0259 | 0.0456 |
| v0.2 central, mapping A1 (substitute) | -0.0001 | 0.0006 | 0.0054 | 0.0060 | 0.0078 | 0.0005 | 0.0008 | 0.0008 | 0.0078 |
| v0.1 measure-based (central) | 0.0000 | 0.0011 | 0.0030 | 0.0033 | 0.0008 | -0.0003 | 0.0015 | 0.0022 | 0.0033 |

- The central shock is about 2.6 times the v0.1 shock in total and is still large in 2026, where v0.1 falls. The GDP effect is 0.008% at its 2024 peak and 0.007% in 2050, against 0.003% and 0.002% in v0.1. The pattern is the same: a dip after the programme ends, then the effect of the public knowledge stock.
- **Researchers in the model:** the central run adds about 14,100 public FTE in 2024, valued at the 2019 average cost. The observed gap is 24,400 FTE, consistent with cheaper new hires. Business R&D personnel is crowded out by about 700 FTE in 2024 and crowded in by about 600 FTE in 2030.
- **FTE calibration check:** in 2019, R&D personnel (business 225,056 + public 130,798 FTE) was 6.8% of tertiary-educated employment (5.25m). The model's R&D share of high-skilled labour, calibrated on spending, is 7.1%. The spending-based calibration is therefore consistent with the FTE data, and the steady state was not changed.

## 5. Justification for the paper (draft)

> We identify the public component of the shock from observed data rather than from measure-level reconstruction. Public-sector R&D expenditure (government and higher-education performers) grew at about 2% a year in real terms over 2016-2019; from 2021 it rose well above that path, reaching 11% above trend in 2024, while R&D personnel in the same sectors was 18% above trend. We attribute this deviation to the Recovery and Resilience Facility. The RRF is a temporary and extraordinary programme whose research and higher-education measures (Mission 4) are concentrated in exactly these performers and years. Recurrent funding sources, including cohesion programmes and the ordinary university and research budgets, were already active before 2020 and are therefore embedded in the trend that defines the counterfactual. We do not apply the same reasoning to business R&D, which remained below its pre-2020 trend and was not the target of any large RRF instrument. Business R&D is instead determined endogenously in the model, so that crowding-out and crowding-in effects are part of the result rather than an input. The attribution is an identifying assumption, not an estimate. The deviation may also include a non-RRF acceleration of public research spending after 2020. We therefore report the measure-based reconstruction (about 40% of the observed gap) as a lower bound.

## 6. Open points

1. **Attribution share:** 100% central. A partial share (for example the measure-based ratio, about 40%) is a natural low case and can be set in the config.
2. **2026:** no data yet. The gap is held at its 2025 level, and the 50% sensitivity is reported. Revise when Eurostat publishes 2026 (late 2027 for the final release).
3. **Post-2026 persistence:** the shock is set to zero from 2027. Fixed-term contracts may continue into 2027-2028. Check against Istat when available.
4. **Provisional 2025** and HES values flagged as estimated (`e`) by Eurostat.
5. **Workbook:** the teaching workbook still shows v0.1. A v0.2 shock sheet has not been added yet.
6. **Trend window:** a four-point trend is short. A robustness run on 2014-2019 could be added if Marco wants one; the project period is 2016-2019.
