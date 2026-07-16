from __future__ import annotations

import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from meshcore_osmand.pipeline import prepare
from tests.helpers import node, poly


class PipelineTest(unittest.TestCase):
    def test_prepares_deduplicated_regional_osm(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            nodes = [
                node(key="01" * 32, lat=1, lon=1),
                node(key="01" * 32, lat=1, lon=1),
                node(key="02" * 32, lat=5, lon=5, name="Außerhalb"),
            ]
            (root / "nodes.json").write_text(json.dumps(nodes), encoding="utf-8")
            (root / "europe.poly").write_text(poly("europe", 0, 10), encoding="utf-8")
            (root / "germany.poly").write_text(poly("germany", 0, 2), encoding="utf-8")

            manifest = prepare(
                root / "nodes.json",
                root / "europe.poly",
                root / "germany.poly",
                root / "osm",
                root / "manifest.json",
                minimum_count=1,
            )

            self.assertEqual(2, manifest["counts"]["region_world"])
            self.assertEqual(2, manifest["counts"]["region_europe"])
            self.assertEqual(1, manifest["counts"]["region_germany"])
            tree = ET.parse(root / "osm/meshcore-repeaters-germany.osm")
            self.assertEqual("MeshCore-RPT: RPT 📡", tree.find(".//tag[@k='name']").attrib["v"])
            description = tree.find(".//tag[@k='description']").attrib["v"]
            self.assertIn("Public key", description)
            self.assertIn("Inserted: 2026-01-01T12:00:00Z", description)
            self.assertIn("Updated: 2026-07-15T12:00:00Z", description)
            self.assertIn("Last advert: 2026-07-15T12:00:00Z", description)
            self.assertIn(f"Data version: {manifest['data_version']}", description)
            self.assertEqual(
                manifest["data_version"],
                tree.find(".//tag[@k='source:date']").attrib["v"],
            )


if __name__ == "__main__":
    unittest.main()
