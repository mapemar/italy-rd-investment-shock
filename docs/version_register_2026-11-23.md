# Working-file and version register

**Updated:** 29 November 2026  
**Repository:** `mapemar/italy-rd-investment-shock`

This register prevents chat names, workbook vintages and analytical outputs from being confused. It supplements `data/README.md`; it does not replace the canonical methodology or decision log.

## Canonical repository documents

| Path | Role |
|---|---|
| `AGENTS.md` | Mandatory agent and data-integrity instructions |
| `docs/methodology.md` | Canonical analytical methodology |
| `docs/research_framework.md` | Research question, workstreams and staged gates |
| `docs/data_dictionary.md` | Dataset concepts and fields |
| `docs/decisions_log.md` | Adopted project decisions |
| `docs/project_status.md` | Live management status |
| `docs/first_quantitative_shock_estimate_nov2026.md` | Existing preliminary macro/R&D diagnostic; not a causal annual shock |
| `docs/chat_consolidation_2026-11-23.md` | Reconciliation of recent chat work with repository state |
| `docs/project_status_addendum_2026-11-23.md` | Supplementary status update from recent chat work |

## Text and data exports added in this update

| File | Source version | Role | Status / caveat |
|---|---|---|---|
| `data/intermediate/working_papers/RD_Quantification_Working_Paper_v0.1.json` | v0.1 XLSX export | Worksheet cell data and formula strings for MUR cumulative scenarios and annual-input gap | JSON export; formulas preserved as strings; not the original Excel binary |
| `data/intermediate/pilots/PRIN_2022_PNRR_Pilot_Final_v0.2.md` | v0.2 XLSX content note | Pilot award totals, CNR-IAC case study, Frascati crosswalk, automation backlog and source register | Text companion; original Excel binary is available as a conversation attachment but is not committed to GitHub |
| `data/intermediate/pilots/prin_2022_pnrr_v0.2/*.csv` | v0.2 XLSX exports | Six structured sheet exports: awards, CNR-IAC quadrimesters, Frascati crosswalk, agent backlog, source register and ANVUR reference | Derived exports; formula strings preserved; not a separate validated dataset |
| `docs/prin_2022_pnrr_data_reconstruction_protocol.md` | v0.1 methodology + v0.2 pilot | Entity/CUP/local-unit linkage, funding/performance sectors, cost classification, transaction timing and additionality workflow | Explicitly separates observed pilot evidence from proposed implementation rules |
| `scripts/export_prin_pilot_sheets.py` | New reproducibility utility | Re-exports six selected v0.2 worksheets to CSV | Requires original workbook and openpyxl; preserves formulas as strings |
| `documents/workstream_notes/historical_census/source_attachments/*.txt` | Original uploaded text attachments | Exact v18/v19 conversation note content, including embedded historical sandbox links | Not the v18/v19 Excel workbooks; preserve separately from parent-folder summaries |
| `documents/methodology/RD_Policy_to_Macro_Methodology_v0.1.md` | v0.1 DOCX transcription | 20 Nov 2026 methodology note and PRIN direct-research pilot protocol | Historical working note; canonical rules remain in `docs/methodology.md` |
| `documents/workstream_notes/historical_census/Continua Stima PNRR R&D.txt` | v18 notes | Chat extraction summary | Not the original v18 workbook or primary evidence |
| `documents/workstream_notes/historical_census/Continua lestrazione.txt` | v19 notes | Chat extraction summary | Conversation attachment; full text not committed in this update due to export restriction |
| `docs/historical_census_extraction_continuation_2026-11-29.md` | v18/v19 notes | Consolidated continuation/status record, including extraction scope, caveats and next actions | Work-history synthesis only; not a validated dataset |

## Original attachments available in the conversation but not committed as GitHub binaries

The following originals were present in the 29 November 2026 conversation upload and are available to the user as a downloadable archive. They are not yet stored as binary Git objects in this repository: `PRIN_2022_PNRR_Pilot_Agent_Backlog_v0.1.xlsx`, `PRIN_2022_PNRR_Pilot_Final_v0.2.xlsx`, `RD_Quantification_Working_Paper_v0.1.xlsx`, and `RD_Policy_to_Macro_Methodology_v0.1.docx`. The two text attachments are archived under `documents/workstream_notes/historical_census/source_attachments/`.

## Referenced but not uploaded as original binaries

| Artefact | Reason |
|---|---|
| `Italy_RD_Investment_Shock_Database_v15.xlsx` | Master workbook is referenced in the Project Library, but its binary was not among the current conversation uploads. Existing repository CSVs and documentation remain in place. |
| `RD_National_Measures_Census_2018_2025_v18_extraction_round10.xlsx` | Original binary was not available; only the v18 chat-note text was available. |
| `RD_Italy_2018_2025_Extraction_Continuation_v19.xlsx` | Original binary was not available; only the v19 chat-note text was available. |
| `PRIN_2022_PNRR_Pilot_Final_v0.2.xlsx` | Original binary was present in the current conversation and is available in the user download bundle; not committed to GitHub. |
| `RD_Quantification_Working_Paper_v0.1.xlsx` | Original binary was present in the current conversation and is available in the user download bundle; worksheet cell data and formula strings are also represented by the JSON export. |
| `PRIN_2022_PNRR_Pilot_Agent_Backlog_v0.1.xlsx` | Original v0.1 binary is preserved in the user download bundle; it is a distinct earlier vintage and is not deleted or replaced by v0.2. |

## Versioning rules

1. Never overwrite a prior workbook vintage.
2. Record version, date, checksum, source lineage and relationship to processed CSVs for every binary workbook.
3. Treat chat summaries as work-history notes, not primary source evidence.
4. Reconcile records using stable identifiers such as `Measure_ID`, not row counts.
5. Keep the national 2018–2025 fiscal census separate from the default PNRR-only shock perimeter.
6. Keep observed values, official allocations, estimates, proxies and assumptions distinct.
7. Missing values remain missing; they are not zeros.
8. Do not describe a workbook as validated or reconciled unless those steps were actually completed.
