# PRIN 2022 PNRR pilot v0.2 — structured exports

These CSV files are sheet-level exports of the corresponding worksheets in `PRIN_2022_PNRR_Pilot_Final_v0.2.xlsx`.

## Files

- `mur_awards.csv`: award totals by ERC macrosector and reconciliation against the EUR 420m envelope.
- `cnr_iac_quadrimestral.csv`: five CNR-IAC local-unit participations, Q1–Q6 reported amounts and quality flags.
- `frascati_cost_crosswalk.csv`: initial treatment of personnel, equipment, services, materials, travel, dissemination, overhead and doctoral/research contracts.
- `agent_backlog.csv`: the 13 automation workflows.
- `source_register.csv`: source URLs, evidence scope and access caveats.
- `anvur_reference.csv`: publication date, data vintage and PRIN-scope caveats for the ANVUR 2026 report.

## Provenance and limitations

- Source workbook: `PRIN_2022_PNRR_Pilot_Final_v0.2.xlsx`, dated 20 November 2026.
- The CSVs preserve formula strings where the worksheet contains formulas; they do not include calculated/cached formula values.
- The CSVs are convenience exports, not a separate validated dataset.
- ERC macrosectors are scientific fields, not HERD/GOVERD/BERD.
- CNR-IAC is a five-local-unit case study; the expenditure/allocation discrepancy is unresolved.
- The pilot does not provide a complete national project/CUP/beneficiary register, transaction-level data or a national annual R&D-performance series.
- Missing values remain blank.

## Re-export

From the repository root, install `openpyxl` and run:

```bash
python scripts/export_prin_pilot_sheets.py \
  --input path/to/PRIN_2022_PNRR_Pilot_Final_v0.2.xlsx \
  --output-dir data/intermediate/pilots/prin_2022_pnrr_v0.2 \
  --overwrite
```

The script preserves formula strings and refuses to overwrite existing CSVs unless `--overwrite` is supplied.
