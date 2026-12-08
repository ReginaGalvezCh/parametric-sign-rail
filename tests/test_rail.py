import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from rail import GeometryError, cross_section, read_dimensions, write_parameters


DEFAULT = Path(__file__).resolve().parents[1] / "configs" / "default.json"


class RailTests(unittest.TestCase):
    def test_default_slot_has_panel_thickness_plus_clearance(self):
        section = cross_section(read_dimensions(DEFAULT))
        self.assertEqual(section[5][0] - section[6][0], Decimal("3.36"))
        self.assertEqual(section[3][0] - section[8][0], Decimal("5.76"))
        self.assertEqual(section[1][0], Decimal("10.16"))

    def test_minimum_clearance_is_inclusive(self):
        data = json.loads(DEFAULT.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "case.json"
            data["clearance_mm"] = 0.20
            config.write_text(json.dumps(data), encoding="utf-8")
            read_dimensions(config)
            data["clearance_mm"] = 0.19
            config.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(GeometryError) as result:
                read_dimensions(config)
        self.assertEqual(result.exception.rule, "SLOT_CLEARANCE_MIN")

    def test_boolean_is_not_a_dimension(self):
        data = json.loads(DEFAULT.read_text(encoding="utf-8"))
        data["wall_mm"] = True
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "case.json"
            config.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(GeometryError, "INVALID_DIMENSION"):
                read_dimensions(config)

    def test_lead_in_must_leave_wall_material(self):
        data = json.loads(DEFAULT.read_text(encoding="utf-8"))
        data["lead_in_mm"] = data["wall_mm"]
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "case.json"
            config.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(GeometryError, "LEAD_IN_LIMIT"):
                read_dimensions(config)

    def test_generated_parameters_use_validated_slot(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            write_parameters(read_dimensions(DEFAULT), output)
            report = json.loads((output / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["slot_mm"], "3.36")
            self.assertIn("[6.76, 4.00]", (output / "parameters.scad").read_text())
            self.assertIn("Point(6) = {6.76, 4.00, 0", (output / "section.geo").read_text())
