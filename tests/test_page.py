"""The numbers on the animated page must be the numbers of the model."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reading_page import study


class PageTests(unittest.TestCase):
    def test_page_matches_model(self):
        html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        start = html.index("const S=") + len("const S=")
        data, _ = json.JSONDecoder().raw_decode(html[start:])
        now = study()
        for old, new in zip(data["tool"]["val"], now["tool"]["val"], strict=True):
            for a, b in zip(old, new, strict=True):
                self.assertAlmostEqual(a, b, places=2)
        self.assertEqual([c["h"] for c in data["chapters"]], [c["h"] for c in now["chapters"]])


if __name__ == "__main__":
    unittest.main()
