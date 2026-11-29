# PRIN 2022 PNRR — project linkage, Frascati classification and annual R&D execution protocol

**Status:** implementation protocol derived from the PRIN 2022 PNRR feasibility pilot v0.2 and the policy-to-macro methodology note v0.1.  
**Scope:** PRIN 2022 PNRR, DD 1409/2022, M4C2 Investment 1.1.  
**Boundary:** this document does not expand the PNRR-only headline estimand and does not claim that a national project-level expenditure dataset has been obtained.

## 1. Evidence status: facts, calculations, assumptions and proposals

### 1.1 Observed or documented in the pilot artefacts

- The pilot perimeter is PRIN 2022 PNRR, DD 1409/2022. It is separate from national PRIN 2022, DD 104/2022.
- The MUR award table reports 1,778 projects and EUR 419,493,888 of awards: LS 629 projects / EUR 147m; SH 524 / EUR 126m; PE 625 / EUR 146,493,888.
- The stated gross envelope is EUR 420m. The arithmetic difference from the published sector-award total is EUR 506,112 (about 0.12%). The source material does not reconcile this difference.
- The ERC macrosectors LS/SH/PE describe scientific fields, not institutional performing sectors HERD/GOVERD/BERD.
- The CNR-IAC example contains five local-unit project participations, with EUR 341,839 in funded amounts and about EUR 370,216 in reported quadrimestral expenditure. The extracted report table does not reconcile the roughly EUR 28,377 (8.3%) excess.
- Q1–Q6 are quadrimesters spanning calendar years. Q6bis (30 November 2025–28 February 2026) is mentioned in university reporting but is not separately displayed in the CNR-IAC table.
- MUR's public-facing portal provides project search and procedural/reporting information; underlying researcher/research-office reporting requires authenticated access according to the pilot's source register.
- The MUR admission-decree page and the CNR-IAC report are the primary starting references recorded in the pilot. The pilot notes that direct ZIP attachment download was blocked in the research runtime.

### 1.2 Calculated from the reported observations

- Award totals sum to EUR 419,493,888 across 1,778 projects.
- Difference from the EUR 420m gross envelope: EUR 506,112.
- CNR-IAC reported quadrimestral totals sum to approximately EUR 370,216, against EUR 341,839 funded for the five local participations. The discrepancy is a data-quality flag, not an execution rate.

### 1.3 Not observed / not established by this pilot

- A complete national project-level register containing all CUPs, beneficiaries, consortium members and local units.
- National beneficiary-level or project-level rendiconti by transaction, invoice or payroll line.
- Exact transaction/payment dates for all quadrimestral costs.
- A national annual PRIN 2022 PNRR R&D-performance series.
- A national Frascati-eligible share or a causal additionality coefficient.
- A validated HERD/GOVERD/BERD split for every project and participant.

### 1.4 Assumptions and proposed procedures

All linkage rules, schemas and temporal allocation procedures below are implementation proposals. They must be tested against MUR/CINECA exports, CUP/OpenCUP records and beneficiary accounting data before they are described as observed facts.

## 2. Entity and identifier resolution

The data model must distinguish the policy/call, project, legal entity, implementing role, local operational unit and transaction. Do not flatten these entities into a single "beneficiary" field.

### 2.1 Proposed entity hierarchy

| Level | Entity | Key / identifier | Meaning |
|---|---|---|---|
| 1 | PNRR measure / investment | `Measure_ID`, CID code | Approved policy perimeter |
| 2 | Call / funding round | `Call_ID`, decree reference | Specific call and legal/administrative round |
| 3 | Funded research project | MUR project code; `Project_ID` | Research activity financed by the call |
| 4 | Public investment project | CUP | Project identifier used in Italian public-investment monitoring |
| 5 | Legal organisation | stable institution ID; tax code where lawfully available | University, EPR, firm, hospital, consortium or other legal entity |
| 6 | Project role | `ProjectEntity_ID` | Lead beneficiary, partner, affiliated unit, subcontractor, performer or implementing body |
| 7 | Local operational unit | `LocalUnit_ID`; institutional unit code/address where available | Site at which the relevant activity or cost is incurred/performed |
| 8 | Financial transaction / cost item | source ledger ID, invoice/payroll ID | Individual cost, payment, refund or adjustment |

### 2.2 Do not conflate roles

Store separate role fields/relationships for:
- **Beneficiary / recipient:** entity receiving the grant or reimbursement.
- **Lead institution / coordinator:** entity responsible for the consortium or project coordination.
- **Soggetto attuatore / implementing body:** administration or entity formally responsible for implementing the investment under the applicable legal framework.
- **Project partner:** participating legal entity receiving or using project resources.
- **Performer:** entity actually carrying out the R&D activity.
- **Subcontractor / external service provider:** entity supplying a service; it may itself perform outsourced R&D or a non-R&D service.
- **Local operational unit:** site at which the staff, equipment or activity is located.

One project may have multiple beneficiaries/partners and local units; one legal entity may participate in many projects. Use bridge tables rather than a single one-to-one mapping.

### 2.3 Identifier rules

1. Preserve the original MUR project code exactly as published; do not generate a replacement from the project title.
2. Store CUP as a separate field and preserve formatting. A CUP-to-project relationship should be verified from an official source; do not infer it from title similarity.
3. Do not treat CIG as a substitute for CUP. CIG identifies a procurement procedure/contract, while CUP identifies the public investment project.
4. Keep source-specific IDs (MUR code, CUP, ReGiS project ID, CINECA portal ID, institutional ledger ID) in separate columns and maintain an explicit crosswalk.
5. Where multiple CUPs or project codes appear for one programme or project, preserve the observed cardinality and add a relationship type; do not collapse them.
6. Retain raw names and identifiers alongside normalised values. Record the source, effective dates, matching method, confidence and human-review status for each link.
7. Do not use row counts as a reconciliation key. Reconcile on stable IDs plus call, legal basis, year and role.

### 2.4 Proposed minimum linkage tables

- `project_master`: `Measure_ID`, `Call_ID`, `Project_ID`, original MUR code, title, PI, ERC field, award amount, award date, project start/end.
- `project_identifier_bridge`: `Project_ID`, identifier type, identifier value, issuing system, source ID, valid-from/to, match method, confidence, review status.
- `project_entity_roles`: `Project_ID`, `Entity_ID`, role, funding share, expenditure share (if observed), start/end, source.
- `entity_master`: stable `Entity_ID`, legal name, tax/institution code, legal form, country/residency, institutional type, source.
- `local_unit_bridge`: `Entity_ID`, `LocalUnit_ID`, unit name/address, institution register code, project role, evidence.
- `transaction_ledger`: source transaction ID, `Project_ID`, CUP, `Entity_ID`, `LocalUnit_ID`, cost category, incurred/service date, invoice date, payment date, amount, currency, funding source, evidence.

These are proposed schemas, not populated national datasets.

## 3. Source-of-funds versus performing-sector classification

Keep two independent dimensions.

### 3.1 Funding source

Record the source that finances the cost, ideally with amounts/shares:
- RRF / EU PNRR grant;
- directly associated national co-financing;
- other EU programme;
- national public source outside the PNRR;
- beneficiary own funds;
- private co-financing;
- other / unresolved.

A transfer from MUR to a university or from a lead institution to a partner is an intermediate flow, not a new source of funds. Trace the original source through intermediaries and eliminate internal transfers in consolidated totals.

### 3.2 Performing sector

Classify the unit that actually performs the R&D:
- HERD — Higher Education sector;
- GOVERD — Government sector;
- BERD — Business Enterprise sector;
- PNP — Private Non-Profit sector.

MUR funding does not make the performer GOVERD. A university performing research is normally a HERD candidate; a CNR institute is a GOVERD candidate; a firm carrying out the R&D is a BERD candidate. These are candidate mappings only: verify the institutional unit and statistical-sector classification, especially for consortia, hospitals, foundations, spin-offs and mixed public/private bodies.

For mixed projects, split by observed personnel effort, eligible costs or another documented allocation key. Do not assign the whole award to the lead institution or the funder.

### 3.3 Required dual reporting

For each project/year/cost, preserve:
- funding source and funding amount;
- performer entity and performing sector;
- location of performance (Italy / outside Italy / unknown);
- R&D type and eligible amount.

The macro series "additional domestic R&D performed in Italy" is a performance-side measure. The "publicly financed R&D performed in Italy" series is a funding-source view of that activity and is not an extra amount to add to it.

## 4. Frascati activity and cost classification

The pilot's cost crosswalk is an initial screening protocol. The final classification must be based on the substance of the activity, not the administrative budget label.

| Cost category in pilot | Initial treatment | Required evidence / validation |
|---|---|---|
| Personnel A1/A2 | Strongest candidate for direct R&D labour | Contract/appointment, payroll, timesheets, person-level hours, project tasks and period; avoid counting full salary and standard hourly cost twice |
| Equipment / instruments | Potential R&D capital expenditure if directly used for R&D | Purchase procedure, invoice, payment, CUP/CIG, acquisition/commissioning date, useful life and R&D-use share; distinguish capital expenditure from depreciation |
| Consultancy / services | Include only where the service is directly part of R&D performed for the project | Contract, invoice, deliverable/report, payment, provider identity and location; separate outsourced R&D from routine testing, legal, administrative and other services |
| Materials / consumables | Include if directly consumed in R&D | Purchase record, invoice, payment, project linkage and use; exclude general-purpose items without evidence |
| Travel / missions | Potential supporting R&D cost | Authorisation, receipts, payment and activity report; include only when directly supporting research; separately assess dissemination/conference activity |
| Dissemination / publications / open access | Not automatically R&D performance | Invoice and project link; distinguish communication/dissemination from the conduct of R&D |
| General costs / flat rate | Keep separate pending a rule-based statistical treatment | The CNR report describes a 15% flat rate on personnel; do not automatically add this as direct R&D or double-count overhead |
| Doctoral / research contracts | Count actual research effort, not training as such | Contract, payroll, hours and work packages; separate research tasks from coursework and generic training |

For each cost line, store:
- original cost label and amount;
- normalised cost category;
- Frascati activity type: basic research / applied research / experimental development / not R&D / unresolved;
- eligible amount or share, if evidenced;
- rationale and source;
- confidence and reviewer status.

A mixed category should be split only where records support the split. Otherwise retain an unresolved amount and show it separately rather than allocating it mechanically.

## 5. Annual allocation using transaction dates

### 5.1 Separate all relevant dates

For each financial event, preserve at least:
- service/work period or date the cost is incurred;
- invoice/document date;
- accounting recognition/competence date;
- cash payment date;
- refund/reversal date;
- quadrimester/reporting-period start and end;
- R&D performance period/year, if directly reported.

The primary R&D shock belongs to the year in which the R&D is actually performed in Italy, where the evidence permits. Payment year remains a separate fiscal/cash dimension.

### 5.2 Cost-specific allocation

- **Personnel:** allocate payroll cost to the period in which the person performs the project work, using timesheets or hours/FTE by month or other sufficiently granular period. Keep payroll/payment date separately.
- **Equipment:** record acquisition/payment year separately from the period in which the equipment is used for R&D. For the Frascati capital-expenditure view, record acquisition in the relevant year; do not turn depreciation into an additional purchase. For R&D operating activity, record research use only when the facility/equipment is operational and R&D is performed.
- **Consultancy / outsourced R&D:** allocate to the period covered by the service/deliverable, with invoice and payment dates retained separately. Identify whether the provider performs R&D and where.
- **Materials:** allocate to the period of consumption/use in the R&D activity, not automatically to the purchase/payment date if material stocks are held.
- **Travel:** allocate to the mission/activity date; preserve reimbursement/payment date.
- **Refunds and reversals:** retain the original transaction link and the date/value of the reversal. Show both gross and net profiles; do not silently delete the original expense or shift the entire adjustment into an unrelated year.

### 5.3 Quadrimester rule

The pilot's Q1–Q6 periods cross calendar years. A quadrimester total is not a calendar-year total.

- If transaction-level dates or monthly/personnel effort are available, allocate each item to its actual performance/incurrence period and retain the payment date.
- If only a quadrimester aggregate is available, do not prorate it mechanically across calendar years. Retain it as a quadrimester observation and leave the calendar-year R&D-performance amount missing/unknown.
- If a model requires annual estimates before granular data are obtained, any proxy must be a separately labelled assumption with low/central/high sensitivity and must never be presented as observed.
- Reconcile quadrimester totals to cumulative reports to avoid treating cumulative amounts as incremental flows.

### 5.4 Proposed annual panel

The preferred long-format key is:
`Project_ID × Entity_ID × LocalUnit_ID × Cost_ID × Performance_Year × Funding_Source`.

Keep parallel measures:
- authorised / awarded amount;
- commitment;
- cash paid;
- beneficiary expenditure incurred;
- Frascati-eligible R&D expenditure performed;
- domestic share;
- additionality estimate.

Do not fill missing years with zero. Do not interpolate a quarterly or quadrimestral total without a documented method and uncertainty range.

## 6. Gross R&D performance and additionality

The pilot's objective is to reconstruct the chain:

`public grant → beneficiary expenditure → Frascati-eligible R&D performed in Italy → additional domestic R&D`.

These are distinct stages.

### 6.1 Proposed decomposition

At project/entity/year level:

`Gross domestic R&D performed = beneficiary expenditure × Frascati eligibility share × domestic-performance share`

`Additional domestic R&D = gross domestic R&D performed × additionality share`

The additionality share is not observed in the pilot. It must not be set to 100% by default.

### 6.2 Counterfactual options to test

The pilot's Agent_Backlog proposes:
- project scores and award cut-offs;
- rejected proposals or close non-funded applicants;
- beneficiary-level panel data;
- comparisons of funded and non-funded entities;
- evaluation evidence and quasi-experimental designs.

A credible design may use a score threshold or discontinuity only if the award rule and score data support it and the threshold was not manipulated. Otherwise consider matched difference-in-differences / event-study designs with pre-trend tests and explicit selection assumptions. Separate effects on research effort from substitution of existing funding, displacement across years/entities and additional private co-financing.

### 6.3 Reporting rule

Publish gross eligible domestic R&D before net additionality. If no defensible counterfactual is available, report additionality as not estimated and provide scenario parameters only as clearly labelled assumptions. Do not call a scenario coefficient a causal estimate.

## 7. Agent automation backlog

The final pilot v0.2 retains 13 workflows (see `agent_backlog.csv`):

| ID | Workflow | Priority | Output |
|---|---|---|---|
| A01 | Source discovery and versioning | High | Source register and version history |
| A02 | PDF/ZIP extraction and OCR | High | Structured project-award table with provenance |
| A03 | Project/entity resolution (project code, CUP, PI, lead institution, local units) | High | Project master table |
| A04 | Institution classification | High | Performer-sector mapping with confidence |
| A05 | Financial-report extraction | High | Project × beneficiary × period × cost-category panel |
| A06 | Date-to-year allocation | High | Annual expenditure profile |
| A07 | Frascati cost classification | High | Eligible R&D cost plus rationale/confidence |
| A08 | Funding and double-counting reconciliation | High | Reconciliation / exception log |
| A09 | Cross-check and anomaly detection | High | Automated QA report |
| A10 | Research-output linkage | Medium | Output panel and evidence links |
| A11 | Macro/statistical aggregation | High | Annual HERD/GOVERD/BERD inputs |
| A12 | Causal additionality | Later | Separate additionality estimate |
| A13 | Database publishing | High | Versioned database, source-to-cell lineage and QA log |

Automation can support extraction, matching, classification suggestions, date parsing, reconciliation and anomaly flags. Human review remains mandatory for source authority, ambiguous R&D classification, mixed institutional sectors, material discrepancies and causal identification.

## 8. Pilot source register and access constraints

See `source_register.csv` for the URLs and source descriptions. The core sources recorded are:
- MUR admission decrees for PRIN 2022 PNRR (DD 1409/2022);
- MUR PRIN portal and reporting documentation;
- MUR PNRR Investment 1.1 page;
- CNR-IAC technical report 04/2026;
- MUR reporting guidelines dated 8 February 2024;
- University of Chieti reporting page and University of Cagliari performance report;
- ANVUR 2026 report, Focus 1, with its underlying data-vintage caveats.

The pilot records that the MUR ZIP award attachments were not directly downloadable in the research runtime and that detailed project reporting requires authenticated access. This access constraint is a reason the national project-level dataset is not yet complete.

## 9. Reproducibility and versioning

- Preserve the original v0.1 and v0.2 pilot workbooks as separate vintages.
- The v0.2 workbook adds `ANVUR_Reference`; it does not invalidate v0.1.
- The CSV files in this folder are sheet-level exports from v0.2. Formula strings are retained where present; they are not independent validation or recalculation.
- Preserve original source values and store any harmonised or corrected values in separate fields.
- Record SHA-256, source filename, workbook version and extraction date in the manifest.
- Do not overwrite the canonical PNRR database or merge this pilot into the aggregate MUR PRIN/PNR measure without a scope crosswalk.
