# Methodology and project decision log

Record durable decisions here so that work does not depend on conversation history. New entries should include date, decision, rationale, alternatives considered, implications and status.

## D001 — Separate policy allocation from additional R&D expenditure

- **Status:** Adopted as a core principle.
- **Decision:** A financial envelope or budget authorisation is not automatically an R&D expenditure shock.
- **Rationale:** Policy financing, realised beneficiary expenditure and statistically measured R&D are different concepts.
- **Implication:** Maintain separate accounting stages and estimate an R&D-relevant and additional component.

## D002 — Use four policy channels

- **Status:** Adopted as initial classification.
- **Decision:** Classify interventions as direct public R&D, business R&D incentives, venture capital/financial instruments, and R&D ecosystem/enabling measures.
- **Rationale:** The channels have different transmission mechanisms, data requirements and additionality problems.
- **Implication:** Keep channel-specific data and parameters before aggregation.

## D003 — Apply the Frascati boundary

- **Status:** Adopted as the R&D activity reference.
- **Decision:** Classify activities by whether they constitute basic research, applied research or experimental development, rather than relying on policy labels.
- **Rationale:** General innovation and capital expenditure are not necessarily R&D.
- **Implication:** Record evidence and eligibility status for each measure.

## D004 — Keep performance sector and funding source separate

- **Status:** Adopted.
- **Decision:** Maintain distinct dimensions for GERD by performing sector and GERD by source of funds.
- **Rationale:** Who performs research is not necessarily who finances it.
- **Implication:** Use separate fields in statistical and shock datasets.

## D005 — Keep the model interface modular

- **Status:** Adopted.
- **Decision:** Do not impose a macroeconomic model equation or elasticity before the receiving model is supplied.
- **Rationale:** The shock data should be adaptable to the model's actual definitions and input requirements.
- **Implication:** Produce a dimensional dataset and a documented mapping layer later.

## D006 — PNRR perimeter and directly associated national co-financing

- **Status:** Adopted.
- **Decision:** The core policy perimeter includes PNRR measures and national co-financing directly associated with those measures. It excludes unrelated national measures outside the PNRR.
- **Rationale:** The exercise aims to identify the R&D shock attributable to the PNRR intervention package without broadening the counterfactual to all national industrial and R&D policy.
- **Implication:** Track EU PNRR financing and directly associated national co-financing separately, while preventing double counting of the same intervention.

## D007 — Optional extension to other EU programmes

- **Status:** Adopted as an optional scope feature.
- **Decision:** Provide a configuration option to include other EU programmes, initially Cohesion Policy and the European Innovation Council (EIC), in an expanded scenario.
- **Rationale:** These programmes may provide relevant R&D support but should not contaminate the PNRR-only headline estimate.
- **Implication:** Keep programme-level identification and produce PNRR-core and expanded-EU-programme outputs separately.

## D008 — Two distinct R&D output concepts

- **Status:** Adopted.
- **Decision:** Produce both (i) additional domestic R&D performed in Italy and (ii) the publicly financed component of domestic R&D performed in Italy.
- **Rationale:** The first measures the additional R&D activity; the second identifies its public financing dimension.
- **Implication:** The publicly financed series is a subset/view of the domestic R&D performed series and must not be added to it.

## D009 — 2019 constant-price reference year

- **Status:** Adopted.
- **Decision:** Retain nominal values and express the constant-price series in 2019 euros.
- **Rationale:** A common pre-pandemic reference year provides a consistent price basis for the historical series and shock estimates.
- **Implication:** Document the selected deflator, source and vintage. 2019 is a price base, not the counterfactual baseline.

## Open decisions

- **OD001:** Select the preferred deflator for conversion to 2019 prices after reviewing Eurostat/OECD metadata and the macroeconomic model requirements.
- **OD002:** Confirm whether the model additionally requires funding-commitment series alongside expenditure-performed series.


## D010 — Measure screening must be broader than explicit R&D labels

- **Status:** Adopted.
- **Decision:** Initial screening covers M4C1, M4C2, potentially R&D-relevant measures in M6, and M1C2 measures such as R&D tax credits and the Digital and Green Transition Funds. The screening is not a presumption that every euro in these components is R&D.
- **Rationale:** Relevant research activity may be embedded in education, health, business incentives and financial instruments.
- **Implication:** Assess each investment/measure and, where necessary, each eligible activity or beneficiary expenditure line against the Frascati definition.

## D011 — Version-aware CID comparison

- **Status:** Adopted.
- **Decision:** Use the original 2021 CID and annex as the starting point and the latest adopted 2026 CID and annex as the end point, while retaining intermediate adopted revisions for change tracking.
- **Rationale:** The annex has been replaced/amended multiple times; a simple comparison of two files may conceal when and why a measure changed.
- **Implication:** Build a measure crosswalk with stable IDs, version-specific codes, descriptions, envelopes, milestones, targets and status. Do not assume measure codes or descriptions remain unchanged.

## D012 — Italia Domani as implementation and project-level source

- **Status:** Adopted.
- **Decision:** Use Italia Domani, including its open-data catalogue, calls/notices and project/financial monitoring information, to complement CID and legal sources.
- **Rationale:** CID defines the approved plan, while implementation data and calls provide information on beneficiaries, procedures, projects and actual progress.
- **Implication:** Record dataset version, extraction date, project/measure identifiers and coverage limitations; do not treat portal data as a substitute for primary legal or accounting evidence.

## D013 — Preserve cash, ESA accrual and R&D performance timing separately

- **Status:** Adopted.
- **Decision:** Record appropriations, commitments, cash payments, ESA accrual recognition where relevant, beneficiary eligible expenditure and the year of R&D performance as distinct time dimensions.
- **Rationale:** ESA 2010 accrual accounting supports government fiscal statistics, but it does not provide a universal conversion of cash disbursements into the year in which firms, universities or hospitals perform R&D.
- **Implication:** The macroeconomic R&D shock is assigned to the year of R&D performance where observable. Apply transaction-specific ESA rules for fiscal reconciliation, particularly for tax credits, grants and financial instruments. Never use a mechanical cash-to-accrual multiplier.


| D014 | 2026-11-15 | Expand the candidate inventory beyond direct research measures to include mixed industrial, space, health-data, IP/PoC, IPCEI, innovation-agreement, net-zero and boundary/control measures. Maintain separate R&D-eligibility, domestic-performance and additionality factors; do not apply a blanket haircut. |


## D015 — Use beneficiary/CUP-level implementation register for industrial measures

- **Date:** 2026-11-15.
- **Decision:** Maintain a separate project register for industrial measures. Use the 4 November 2025 MIMIT IPCEI list (including CUPs) as the current participant crosswalk, and retain the 28 June 2023 list as historical evidence.
- **Rationale:** Participant status, concession, payment, eligible R&D cost and R&D performance are distinct stages. The MIMIT 2025 monitoring report supplies aggregate implementation data but does not provide all beneficiary-level R&D costs.
- **Implication:** Match CUPs to concession decrees and work packages; keep national co-financing separate from PNRR. For aggregate-only data (space, supply chains, centres, PoC), record the source vintage and do not invent beneficiary identities or project-level amounts.


## D016 — Separate State-budget, Treasury and ESA accounting views

- **Date:** 2026-11-15.
- **Status:** Adopted.
- **Decision:** Reconstruct annual State-budget appropriations and outturns, dedicated PNRR Treasury flows and ESA 2010 general-government transactions as three linked but distinct layers. Use OpenBDAP chapter-level datasets and parliamentary monitoring reports; use GBARD as an aggregate public-R&D-allocation cross-check.
- **Rationale:** PNRR financing is channelled through dedicated Treasury accounts and special accounting arrangements, so it is not necessarily visible as a single line of final expenditure in annual Budget Laws. This does not imply that the underlying transaction is outside the general-government perimeter. Cash transfers, budget payments, beneficiary expenditure and R&D performed are different concepts.
- **Implication:** Eliminate internal transfers; preserve competence, cash, commitments, residuals, ReGiS declared/approved expenditure, ESA treatment and R&D performance separately. Do not use Treasury outflows or transfers as proxies for final expenditure or R&D.


## D017 — Treat PNRR relabelling and economies separately from new expenditure

- **Date:** 2026-11-15.
- **Status:** Adopted.
- **Decision:** Record separately nationally financed expenditure relabelled as PNRR, Treasury returns, ministry-level economies and measure-level economies.
- **Rationale:** The November 2025 PNRR revision included approximately EUR 6.5bn of expenditure already financed under national legislation and largely incurred in previous years. The 2026 Budget Law provides for EUR 7.102bn of returns from NGEU Treasury accounts over 2026–2028. Separate parliamentary annexes identify EUR 1,587.510m of ministry-level economies and a further EUR 1,698m measure-level cohort.
- **Implication:** Do not count relabelled national expenditure as additional PNRR spending; do not treat Treasury returns as negative expenditure in the return year; do not assign ministry-level economies to R&D measures without the RGS/ReGiS breakdown; do not treat programme economies as negative GERD.


## D018 — Include DTF/GTF and institutional VC reform as a separate innovation-finance channel

- **Date:** 2026-11-15.
- **Status:** Adopted.
- **Decision:** Include the Digital Transition Fund (M4C2 I3.2), Green Transition Fund (M2C2 I5.4) and Law 193/2024 Article 33 in the policy inventory under venture finance / start-up ecosystem and institutional-capital mobilisation.
- **Rationale:** Both funds support start-ups/SMEs directly and indirectly through venture funds, and the Competition Law introduces incentives/requirements intended to mobilise institutional investment in venture-capital funds.
- **Implication:** Show VC financing and start-up creation in the extended innovation-finance dashboard, but do not equate total VC investments with GERD. Count only evidenced R&D performed in Italy, in the relevant performance year, and estimate additionality separately. Preserve fund commitments, capital calls, portfolio-company investments and private co-investment as distinct flows. The DTF envelope discrepancy (EUR 300m vs EUR 400m across MIMIT pages) and any claimed 2x leverage remain unresolved and must not be assumed.


## D019 — Clarify DTF scale-up and indirect leverage evidence

- **Date:** 2026-11-15.
- **Status:** Adopted.
- **Decision:** Treat the DTF's EUR 400m as the revised envelope following the EUR 100m scale-up from the original EUR 300m allocation in the December 2023 CID. Record a minimum cumulative 1x1 private-capital leverage condition for the indirect investment channel only, as stated in the July 2024 DTF indirect-investment call.
- **Rationale:** The MIMIT overview page still displays the initial EUR 300m, while the updated PNRR measure page, CDP fund page and implementation reporting state EUR 400m. The DTF indirect call explicitly requires private investors to commit at least an amount equal to the DTF investment.
- **Implication:** Do not describe the DTF envelope as an unresolved EUR 300m/EUR 400m discrepancy. Do not generalise the indirect 1x1 condition to direct investments or describe it as a 2x multiplier. Direct-investment leverage remains unverified.


## D020 — Separate the PNRR implementation window from post-2026 fiscal flows

- **Date:** 2026-11-15.
- **Status:** Adopted.
- **Decision:** Set 2020–2026 as the default PNRR policy/implementation window and the initial annual reporting window for the PNRR-attributable R&D shock. Maintain separate year dimensions for policy implementation, R&D performance, budget authorisation, commitments, cash flows and ESA recording.
- **Rationale:** The RRF permits eligible measures initiated from 1 February 2020; milestones and targets had to be completed by 31 August 2026 and final Commission payments are due by 31 December 2026. Financial records may nevertheless contain later years.
- **Implication:** The EUR 1.000bn return in 2027 and EUR 0.159bn return in 2028 under the 2026 Budget Law are return-to-budget flows, not new PNRR implementation or negative R&D expenditure. Any post-2026 R&D performance must be separately evidenced, for example where a financial instrument continues financing eligible R&D after the RRF implementation deadline.


## D019 — Count the full DTF/GTF deployment as a broad innovation-shock proxy

- **Date:** 2026-11-16.
- **Status:** Adopted.
- **Decision:** For the project's extended innovation-shock measure, apply a 100% proxy coefficient to the actual annual investment capital deployed by the Digital Transition Fund (DTF, EUR 400m envelope) and Green Transition Fund (GTF, EUR 250m envelope). Treat the full deployed amount as VC-backed innovation/technology-business-creation exposure.
- **Rationale:** The funds target start-ups and innovative companies, whose selection framework is strongly associated with high-technology products, R&D, qualified human capital and/or intellectual property. The user accepts this as a reasonable approximation for the broader innovation shock.
- **Boundary and caveat:** This is a project-specific proxy, not a Frascati-compliant measurement of R&D performed and not an official GERD/BERD amount. Keep it separate from the official-boundary additional domestic R&D estimate. Do not count the entire EUR 650m approved envelope as annual realised expenditure; phase the proxy by actual deployment year. Do not assume additional private leverage or co-investment without evidence.
- **Implication:** Publish two parallel results: (i) official-boundary additional domestic R&D; and (ii) an extended innovation shock including 100% of DTF/GTF deployed capital. Show the VC component separately and transparently.


## D021 — QUEST-RD teaching core for the PNRR additional R&D shock

- **Date:** 2026-12-20.
- **Status:** Adopted for scope (Marco chose the teaching core over a full QUEST-RD/Dynare replication); modelling choices proposed, pending review.
- **Decision:** Evaluate the v0.2 additional R&D shock with a small QUEST-RD-style teaching model (`scripts/quest_rd_teaching_core.py`, `config/quest_rd_teaching_core_v0_1.json`) and a live-formula teaching workbook. Only additional R&D performed enters the model; private co-financed R&D is a separate instrument with no fiscal cost.
- **Proposed (pending):** public R&D mapped as a complement (public knowledge stock) in the central case, with QUEST-literal substitute and MEF-style public-capital mappings as alternatives; chi fitted to the QUEST-RD EU benchmark; 37% RRF-grant financing; perfect foresight from 2021.
- **Implication:** Results are a teaching benchmark, not official estimates. Open points OP-1..OP-10 in `docs/quest_rd_teaching_core_method.md`. The model can be upgraded to full QUEST-RD in Dynare once the model files are obtained; the shock interface stays the same.


## D023 — Observed public R&D gap as the PNRR public shock (QUEST-RD teaching core v0.2)

- **Date:** 2026-12-21.
- **Status:** Identifying assumption set by Marco (21 Dec 2026); implementation details proposed, pending review. (D022, patents as an outcome check, is proposed on branch `feat/patent-series`.)
- **Decision:** For the public channel (G_RD), the model shock is the observed rise of public-sector R&D (GOVERD + HERD, 2019 prices with the GDP deflator) above its log-linear trend estimated on 2016-2019, attributed to the PNRR/RRF. The RRF is an extraordinary programme; cohesion funds and ordinary university and research budgets are recurrent and are therefore in the trend (baseline). Public R&D personnel (FTE) is treated the same way and used as the high variant and as a check.
- **Boundaries:** Business R&D is not attributed in this way: BERD is below trend from 2020 and no large PNRR measure finances it, so private R&D stays endogenous in the model. PNP stays in the baseline. 2020 (Covid) is excluded from both the trend and the shock. 2021-2025 are observed (2025 provisional); 2026 = 2025 gap is an assumption (sensitivity: 50%); zero from 2027 (D020).
- **Relation to the measure-based estimate:** The bottom-up estimate (repo v0.2, EUR 1,575m) is kept as a comparison and as a lower bound of what is documented measure by measure. The observed gap (about EUR 4.1bn in 2019 prices, 2021-2026) also contains any non-PNRR acceleration of public R&D after 2020; attribution to the PNRR is an assumption, not an estimate.
- **Implementation:** `scripts/quest_rd_observed_gap.py`, `scripts/quest_rd_teaching_core_v0_2.py`, `config/quest_rd_teaching_core_v0_2.json`; outputs in `outputs/quest_rd_teaching/v0_2/`; note `docs/quest_rd_observed_gap_v0_2.md`.
