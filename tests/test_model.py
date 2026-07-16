from __future__ import annotations

import unittest

from meshcore_osmand.model import DataValidationError, Repeater
from tests.helpers import node


class RepeaterTest(unittest.TestCase):
    def test_parses_valid_repeater(self) -> None:
        repeater = Repeater.from_api(node())
        self.assertEqual("RPT 📡", repeater.name)
        self.assertEqual(869.618, repeater.frequency)
        self.assertEqual(8, repeater.spreading_factor)

    def test_rejects_invalid_coordinates(self) -> None:
        value = node(lat=91)
        with self.assertRaisesRegex(DataValidationError, "outside WGS84"):
            Repeater.from_api(value)

    def test_rejects_non_hexadecimal_key(self) -> None:
        with self.assertRaisesRegex(DataValidationError, "hexadecimal"):
            Repeater.from_api(node(key="z" * 64))

    def test_removes_xml_control_characters(self) -> None:
        repeater = Repeater.from_api(node(name="\tBad\x00\x01 name\n"))
        self.assertEqual("Bad name", repeater.name)


if __name__ == "__main__":
    unittest.main()
