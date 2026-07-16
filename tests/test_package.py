from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile

from meshcore_osmand.package import build_packages


class PackageTest(unittest.TestCase):
    def test_builds_plugin_archives_and_checksums(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            obf = root / "obf"
            obf.mkdir()
            for region in ("world", "europe", "germany"):
                (obf / f"meshcore-repeaters-{region}.obf").write_bytes(b"obf" * 100)
            source = root / "source.json"
            source.write_text(
                json.dumps({"schema": 1, "generated_at": "2026-07-16T12:00:00Z", "counts": {}}),
                encoding="utf-8",
            )

            manifest = build_packages(obf, root / "dist", source, repository="owner/repository")

            self.assertEqual(3, len(manifest["assets"]))
            self.assertTrue((root / "dist/SHA256SUMS").is_file())
            self.assertTrue((root / "dist/site/index.html").is_file())
            self.assertTrue((root / "dist/site/help.html").is_file())
            self.assertTrue((root / "dist/site/version.json").is_file())
            with ZipFile(root / "dist/meshcore-repeaters.osf") as plugin:
                items = json.loads(plugin.read("items.json"))
                self.assertEqual("org.meshcore.repeaters", items["items"][0]["pluginId"])
                self.assertIn("POI overlay", items["items"][0]["description"][""])
                self.assertIn("res/meshcore-repeaters.png", plugin.namelist())

    def test_local_base_url_is_embedded_in_plugin(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            obf = root / "obf"
            obf.mkdir()
            for region in ("world", "europe", "germany"):
                (obf / f"meshcore-repeaters-{region}.obf").write_bytes(b"obf" * 100)
            source = root / "source.json"
            source.write_text(
                json.dumps({"schema": 1, "generated_at": "2026-07-16T12:00:00Z", "counts": {}}),
                encoding="utf-8",
            )

            build_packages(obf, root / "dist", source, base_url="http://192.0.2.1:8080/")

            with ZipFile(root / "dist/meshcore-repeaters.osf") as plugin:
                items = json.loads(plugin.read("items.json"))
                downloads = next(item for item in items["items"] if item["type"] == "DOWNLOADS")
                url = downloads["items"][1]["items"][0]["downloadurl"]
                self.assertEqual(
                    "http://192.0.2.1:8080/meshcore-repeaters-world.obf.zip",
                    url,
                )
                self.assertEqual(
                    "http://192.0.2.1:8080/help.html",
                    downloads["items"][0]["description"]["button"][0]["url"],
                )

    def test_new_package_version_marks_plugin_and_maps_as_newer(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            obf = root / "obf"
            obf.mkdir()
            for region in ("world", "europe", "germany"):
                (obf / f"meshcore-repeaters-{region}.obf").write_bytes(b"obf" * 100)
            source = root / "source.json"
            source.write_text(
                json.dumps(
                    {
                        "schema": 1,
                        "generated_at": "2026-07-16T12:00:00Z",
                        "data_version": "2026.07.16-120000-UTC",
                        "counts": {},
                    }
                ),
                encoding="utf-8",
            )

            versions = []
            for hour in (13, 14):
                build_packages(
                    obf,
                    root / "dist",
                    source,
                    base_url="http://192.0.2.1:8080",
                    built_at=datetime(2026, 7, 16, hour, tzinfo=timezone.utc),
                )
                with ZipFile(root / "dist/meshcore-repeaters.osf") as plugin:
                    items = json.loads(plugin.read("items.json"))["items"]
                plugin_item = next(item for item in items if item["type"] == "PLUGIN")
                downloads = next(item for item in items if item["type"] == "DOWNLOADS")
                map_item = downloads["items"][1]["items"][0]
                versions.append((plugin_item["version"], map_item["timestamp"]))

            self.assertGreater(versions[1][0], versions[0][0])
            self.assertGreater(versions[1][1], versions[0][1])


if __name__ == "__main__":
    unittest.main()
