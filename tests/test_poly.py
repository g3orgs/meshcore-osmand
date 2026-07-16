from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from meshcore_osmand.poly import load_poly


class PolygonTest(unittest.TestCase):
    def test_outer_ring_and_hole(self) -> None:
        content = """test
outer
  0 0
  10 0
  10 10
  0 10
  0 0
END
!hole
  4 4
  6 4
  6 6
  4 6
  4 4
END
END
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.poly"
            path.write_text(content, encoding="utf-8")
            polygon = load_poly(path)
        self.assertTrue(polygon.contains(2, 2))
        self.assertFalse(polygon.contains(5, 5))
        self.assertFalse(polygon.contains(12, 2))


if __name__ == "__main__":
    unittest.main()
