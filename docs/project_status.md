# Project status and next actions

**Project:** Italy R&D Investment Shock  
**Status date:** 29 November 2026  
**Purpose:** Single-page management summary. For live charts and CSV exploration, open the [Research Dashboard](../dashboard/index.html).

## Executive assessment

The project has moved beyond initial architecture and policy screening. It has a documented estimand and methodology, a substantial PNRR measure inventory, selected industrial project records, and a first set of budget/execution reconciliations.

It has **not yet produced an annual estimate of additional R&D expenditure**. The central remaining challenge is to connect policy measures to actual R&D performed in Italy, establish the counterfactual, and allocate expenditure to the year of performance.

## Workstream status

**Update (29 November 2026):** The complementary national R&D fiscal census continuation is documented in `docs/historical_census_extraction_continuation_2026-11-29.md`. The v18/v19 conversation notes are archived both as summaries and as original text attachments under `documents/workstream_notes/historical_census/`. They report v18 (106 extracted-data records) and v19 (71 measures/interventions, 236 annual profiles, 20 fiscal-balance records, 18 documentary sources and 6 exclusions/qualitative measures); these counts are not independently validated. The original v18/v19 Excel binaries were not present in the current upload, and no workbook-level reconciliation or census-completion claim is made. The historical census remains separate from the PNRR-only estimand.

**QUEST-RD teaching core (20 December 2026, branch `quest-rd-teaching-core`):** a first macro evaluation of the v0.2 additional R&D shock with a small QUEST-RD-style model and a live-formula teaching workbook. Central GDP effect peaks at about +0.003% of baseline in 2025 and is about +0.002% in 2050 (public-knowledge mapping); treating the same spending as public investment (MEF practice) gives about +0.013% in 2026. Teaching benchmark, not validated. See `docs/quest_rd_teaching_core_method.md` (open points OP-1..OP-10).

**PRIN pilot update (29 November 2026):** The original PRIN pilot workbooks v0.1 and v0.2, the MUR quantification working paper and the policy-to-macro methodology DOCX are available as downloadable conversation originals. The repository now includes v0.2 sheet-level CSV exports, a reproducible exporter, and a PRIN-specific protocol covering project/CUP/entity/local-unit linkage, funding-source versus performing-sector classification, Frascati cost treatment, transaction-date allocation and additionality. This remains a feasibility pilot: no complete national project/CUP register, transaction-level rendiconti or annual national PRIN R&D-performance series has been obtained.



| Workstream | Status | Evidence / deliverable | Main remaining task |
|---|---|---|---|
| Research architecture | Established | Methodology, research framework, data dictionary and decision log | Maintain consistency |
| PNRR policy inventory | Substantial progress | MUR/MIMIT screening, CID history, industrial project register | Close gaps and validate scope |
| Legal and budget reconstruction | In progress | Treasury snapshots, OpenBDAP register, 2026 economy reconciliation | Build annual chapter-level panel and reconcile accounting layers |
| R&D statistical baseline | To consolidate | Eurostat/OECD/ISTAT source identification | Harmonise GERD/BERD/GOVERD/HERD and GBARD, 2015–2024 |
| R&D eligibility | Partial | Frascati screening and measure-level eligibility notes | Identify eligible R&D components |
| Additionality and counterfactual | Not yet estimated | Methodological framework | Gather evaluation evidence and define instrument-specific parameters |
| Annual shock and scenarios | Not yet produced | Output concepts and price base defined | Produce nominal and 2019-price annual series |
| Macro-model integration | Pending | Modular output concept | Obtain model equations, units and timing conventions |

Statuses are qualitative management judgements, not measured completion percentages.

## What is already established

- The primary estimand is **additional R&D expenditure performed in Italy**, attributable to PNRR measures and directly associated national co-financing, relative to a stated counterfactual.
- The public-financing view is a subset/view of domestic R&D, not an additional series to sum to it.
- R&D eligibility follows the Frascati Manual; generic digitalisation, machinery, infrastructure construction and ordinary capital formation do not automatically qualify.
- Appropriations, commitments, cash payments, beneficiary expenditure, ESA recording and R&D performance are separate accounting/timing concepts.
- Allocations and public support are not themselves evidence of additional R&D.
- The default policy perimeter excludes unrelated national measures. Cohesion Policy and EIC remain optional, separately identifiable extensions.

## Evidence milestones already reached

### Policy and programme mapping
- MUR M4C2 headline portfolio reconstructed at approximately **EUR 8.55bn**; this is an allocation envelope, not realised GERD.
- M4C2 I1.1 PRIN: EUR 1.8bn, with an explicit additionality issue for projects-in-being.
- Young researchers, extended partnerships, National Centres, innovation ecosystems, research/innovation infrastructures and doctoral programmes screened.
- MIMIT measures screened include IPCEIs, hydrogen R&D, innovation agreements, space, strategic supply chains, Net Zero, technology transfer, PoC and tax incentives.
- Industrial project register includes IPCEI participant/CUP records and selected industrial workstreams. A project/fund allocation is not automatically R&D performed.
- PRIN 2022 PNRR pilot: 1,778 projects and EUR 419,493,888 in published MUR award totals; the EUR 506,112 difference to the EUR 420m envelope remains unexplained. A CNR-IAC five-local-unit case study shows quadrimestral reporting but an unresolved EUR 28,377 (about 8.3%) excess of reported spend over the listed local-unit allocations. Neither figure is a national annual execution/R&D estimate.

### Budget and execution
- 2026 Budget Law Treasury returns: EUR 7.102bn over 2026–2028. This is a financing/budget operation, not negative R&D expenditure in those years.
- February 2026 central-administration economy cohort: EUR 1,587.510m. The published annex gives ministry totals, not individual measure attribution.
- September 2026 measure-level economy cohort: EUR 1,698m overall. The R&D-relevant extracted subset contains six MUR measures (EUR 8,040.9m budget; EUR 180.2m economies) and two hydrogen R&D measures (EUR 300m budget; EUR 21.9m economies).
- The cohorts must remain separately identified until their legal and accounting coverage is fully reconciled. Do not sum them mechanically.
- OpenBDAP catalogue was under extraordinary maintenance on 15 November 2026; the annual dataset register identifies sources but does not mean chapter-level data have been downloaded.

## Main analytical gaps

1. Annual State-budget chapter appropriations and final accounts, linked to PNRR measures and funding sources.
2. Consistent annual statistical baseline (GERD and sectors of performance; funding sources; GBARD as a distinct budget indicator).
3. Measure-level actual expenditure and the fraction that meets the Frascati R&D definition. For PRIN, obtain national project/CUP/beneficiary/local-unit registers and transaction-level or monthly/quadrimestral rendiconti with exact dates.
4. Additionality evidence and counterfactuals, especially for tax credits, projects-in-being, financial instruments and mixed industrial schemes.
5. Performance-year profiles and conversion to 2019 constant prices.
6. Model-specific variable mapping.

## Prioritised next actions

### Priority 1 — Build the analytical backbone
- Create a master measure table linking CID, national legal basis, budget chapters, implementing body and processed datasets.
- Consolidate a versioned annual financial profile: initial/revised allocations, commitments, payments, final beneficiary expenditure and identified economies. Keep accounting layers separate.
- Build the 2015–2024 statistical baseline from Eurostat/OECD and ISTAT GBARD, preserving dataset codes, units, metadata, vintages and breaks.

### Priority 2 — Move from financial support to R&D
- For each high-priority measure, identify eligible R&D activity, performing sector and domestic location.
- Retrieve beneficiary/project-level data only where it materially identifies eligible R&D cost, year of performance or additionality.
- Prioritise direct research funding and explicit R&D grants before mixed industrial instruments and venture-capital channels.
- Review evaluation literature and administrative evidence to define additionality ranges by instrument. Do not use a single coefficient for all measures.

### Priority 3 — Produce a first transparent estimate
- Build a pilot calculation for a small number of high-evidence measures.
- Show every step: eligible expenditure, R&D share, performance-year allocation, additionality and price conversion.
- Produce conservative/central/high scenarios only where parameter ranges are supported.
- Validate against official GERD/BERD/HERD/GOVERD trends and GBARD, without forcing accounting equality.

### Priority 4 — Prepare the macro interface
- Obtain the receiving model's equations, variable names, units, sectoral split and timing conventions.
- Export a modular annual shock dataset with source lineage and uncertainty.

## Decision rules / red lines

- Never present a PNRR allocation, fund commitment, Treasury transfer or economy as realised R&D expenditure.
- Never treat a Treasury return as negative GERD in the return year.
- Do not assign ministry-level economies to MUR/MIMIT measures without measure-level evidence.
- Do not infer that zero reported economies means full execution or full R&D performance.
- Do not count national expenditure relabelled as PNRR as newly additional at the date of relabelling.
- Do not add public-financed R&D to total domestic R&D.
- Keep unknowns explicit; no invented values or false precision.

## Key documents

- [Research framework](research_framework.md)
- [Methodology](methodology.md)
- [Policy measure screening](policy_measure_screening.md)
- [Budget and execution reconciliation](budget_execution_reconciliation.md)
- [2026 PNRR budget reconciliation](pnrr_2026_budget_reconciliation.md)
- [Data dictionary](data_dictionary.md)
- [Decision log](decisions_log.md)
- [PRIN 2022 PNRR project linkage and annual R&D execution protocol](prin_2022_pnrr_data_reconstruction_protocol.md)
- [PRIN pilot v0.2 structured CSV exports](../data/intermediate/pilots/prin_2022_pnrr_v0.2/README.md)
- [Original attachment manifest](../documents/attachment_manifests/RD_Policy_Data_Engine_Conversation_Originals_2026-11-29.json)
- [Source catalogue](../config/sources.yaml)
