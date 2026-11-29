#!/usr/bin/env python3
"""Export selected worksheets from the PRIN 2022 PNRR pilot workbook to CSV.

Formula cells are preserved as formula strings (data_only=False). This script
does not calculate formulas or validate the source workbook.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable

from openpyxl import load_workbook


SHEETS = {
    "MUR_Awards": "mur_awards.csv",
    "CNR_IAC_Q": "cnr_iac_quadrimestral.csv",
    "Frascati_Crosswalk": "frascati_cost_crosswalk.csv",
    "Agent_Backlog": "agent_backlog.csv",
    "Source_Register": "source_register.csv",
    "ANVUR_Reference": "anvur_reference.csv",
}


def export_sheet(rows: Iterable[tuple[object, ...]], destination: Path, overwrite: bool) -> None:
    """Write worksheet rows to UTF-8 CSV without coercing missing cells to zero."""
    if destination.exists() and not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing file: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        for row in rows:
            writer.writerow(["" if value is None else value for value in row])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Path to PRIN_2022_PNRR_Pilot_Final_v0.2.xlsx")
    parser.add_argument("--output-dir", required=True, type=Path, help="Directory for CSV exports")
    parser.add_argument("--overwrite", action="store_true", help="Allow replacing existing CSV files")
    args = parser.parse_args()

    if not args.input.is_file():
        raise FileNotFoundError(args.input)

    workbook = load_workbook(args.input, read_only=True, data_only=False)
    missing = set(SHEETS) - set(workbook.sheetnames)
    if missing:
        raise ValueError(f"Workbook schema mismatch; missing sheets: {sorted(missing)}")

    for sheet_name, filename in SHEETS.items():
        worksheet = workbook[sheet_name]
        export_sheet(worksheet.iter_rows(values_only=True), args.output_dir / filename, args.overwrite)

    workbook.close()


if __name__ == "__main__":
    main()
