# Historical national R&D fiscal census — extraction continuation

**Updated:** 29 November 2026  
**Workstream:** Complementary national fiscal measures census, 2018–2025  
**Repository:** `mapemar/italy-rd-investment-shock`

## Perimeter and status

This note records the continuation of the historical national R&D fiscal-measures census. It is separate from the core PNRR additional-R&D shock and must not be added to the PNRR headline estimate without an explicit perimeter decision.

The available evidence in this update consists of two chat-work-history notes describing extraction work and workbook versions v18 and v19. The notes are preserved as provenance records, not as primary sources or validated datasets. The source notes were visible in the conversation but could not be exported to the GitHub commit workflow in this session. Their full text has therefore not been committed as files in this update.

## v18 extraction summary — based on the uploaded work-history note

- Version described: `RD_National_Measures_Census_2018_2025_v18_extraction_round10.xlsx`.
- Reported: 106 records in `RT_Extracted_Data`.
- Coverage described: 2018–2025, with varying degrees of completeness by year.
- The note explicitly states that the census was still incomplete and not certified as a complete national census.
- Priority gaps identified: systematic extraction of budget chapters and management plans for MUR, MIMIT, Health, Agriculture and Defence; annual competence/cash profiles; reconciliation with technical reports and the three fiscal balances.
- The note identifies important classification distinctions, including R&D-only tax-credit estimates versus wider innovation/ecological innovation effects, and FOE current/capital/receipts components.

## v19 extraction continuation — based on the uploaded work-history note

- Version described: `RD_Italy_2018_2025_Extraction_Continuation_v19.xlsx`.
- Reported in the note: 71 measure/intervention entries, 236 annual-profile records, 20 fiscal-balance records, 18 documentary sources and 6 exclusions/qualitative measures.
- The note describes coverage including research recruitment, research institutions, FNR/ANR, technology-transfer funding, FOE/FIS/FISA, Chips JU, research-health funding and selected industrial/innovation measures.
- It reports methodological separations for IPCEI authorisations/refinancing, CREA annual funding, ISPRA appropriations versus fiscal-balance profiles, NATO Innovation Fund financial transactions versus current costs, and Green New Deal fund endowment versus guarantee capacity and realised R&D.
- It explicitly says v19 is an incremental package, not the consolidated v18 master. Stable `Measure_ID` values are required for reconciliation before merging.
- It proposes a later consolidated structure that keeps strict Frascati R&D, broader public research support, innovation/VC/financial instruments, and reductions/reallocations separate.

## Data availability and limitations

The two source notes were supplied as text attachments, but their original Excel workbooks were not available as binary files. The text attachments could not be exported to the GitHub commit workflow in this session. Consequently:

1. No workbook cells, sheets, formulas or underlying record-level data have been imported in this update.
2. Reported record counts and amounts remain statements in the work-history notes until checked against the original workbooks and primary source documents.
3. No reconciliation or consolidation of v18 and v19 has been performed here.
4. No national census completion claim is made.
5. Missing amounts and unresolved source gaps must remain missing/flagged, not converted to zero.

## Next steps

1. Commit the two original text notes once an exportable file copy is available.
2. Obtain the original v18 and v19 workbook binaries.
3. Inspect workbook schemas, stable IDs, annual profiles, source registers and audit sheets.
4. Reconcile v19 to v18 by `Measure_ID`, measure/legal basis and year-profile keys; do not append by row count.
5. Preserve raw extraction values and store harmonised/corrected fields separately.
6. Validate each financial observation against the cited official source, page/table and fiscal concept.
7. Keep the 2018–2025 national census isolated from the PNRR-only estimand and from the processed PNRR measure inventory.
