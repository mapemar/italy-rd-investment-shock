"""Schema and integrity checks for the measure-to-model-variable crosswalk (v0.1).

Standard library only. Run from the repository root:
    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CROSSWALK = ROOT / "data" / "intermediate" / "measure_model_variable_crosswalk_v0_1.csv"
INVENTORY = ROOT / "data" / "processed" / "pnrr_rd_measure_inventory.csv"

EXPECTED_HEADER = [
    "measure_id", "component_id", "component_description", "archetype",
    "primary_model_variable", "primary_mvi_ids", "secondary_mechanisms_non_additive",
    "quest_rd_entry", "bridge_parameters", "double_counting_risk",
    "classification_confidence", "evidence_needed", "status",
]
ARCHETYPES = {f"T{i}" for i in range(10)}
# Archetypes that never enter the strict additional-R&D shock.
NON_SHOCK = {"T0", "T6", "T8", "T9"}
CONFIDENCE = {"high", "medium", "low"}


def _read_rows(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    return rows[0], rows[1:]


class CrosswalkSchemaTest(unittest.TestCase):
    """Fail loudly on schema drift, malformed rows or broken identifiers."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.header, cls.rows = _read_rows(CROSSWALK)
        cls.records = [dict(zip(cls.header, r)) for r in cls.rows]

    def test_header(self) -> None:
        self.assertEqual(self.header, EXPECTED_HEADER)

    def test_every_row_has_header_width(self) -> None:
        bad = [i + 2 for i, r in enumerate(self.rows) if len(r) != len(self.header)]
        self.assertEqual(bad, [], f"malformed CSV lines: {bad}")

    def test_component_keys_unique(self) -> None:
        keys = [(r["measure_id"], r["component_id"]) for r in self.records]
        self.assertEqual(len(keys), len(set(keys)))

    def test_controlled_vocabularies(self) -> None:
        for r in self.records:
            self.assertIn(r["archetype"], ARCHETYPES, r)
            self.assertIn(r["classification_confidence"], CONFIDENCE, r)

    def test_measures_match_inventory(self) -> None:
        with INVENTORY.open(newline="", encoding="utf-8") as handle:
            inventory = {row["measure_id"] for row in csv.DictReader(handle)}
        crosswalk = {r["measure_id"] for r in self.records}
        self.assertEqual(crosswalk - inventory, set(), "unknown measure IDs")
        self.assertEqual(inventory - crosswalk, set(), "inventory measures not classified")

    def test_non_shock_archetypes_carry_no_bridge_parameters(self) -> None:
        # VC, reforms, non-R&D capex and exited measures must not be given R&D bridge parameters.
        for r in self.records:
            if r["archetype"] in NON_SHOCK and r["archetype"] != "T6":
                self.assertEqual(r["bridge_parameters"], "none", r)
                self.assertEqual(r["primary_mvi_ids"], "", r)

    def test_crosswalk_contains_no_amounts(self) -> None:
        # Classification only: no EUR values or numeric shares may be stored here.
        for r in self.records:
            for field in ("bridge_parameters", "primary_model_variable"):
                self.assertNotRegex(r[field], r"\d+\.\d+|EUR", r)


if __name__ == "__main__":
    unittest.main()
