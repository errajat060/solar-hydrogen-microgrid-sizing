"""The German and Italian pages must show the same numbers and links as the English page."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import translate


def parts(code):
    text = (ROOT / "docs" / code / "index.html").read_text(encoding="utf-8")
    body = re.sub(r'<(script|style|nav)\b.*?</\1>', "", text[text.index("<main>"):], flags=re.S)
    return text, [t.strip() for t in re.findall(r">([^<>]+)<", body) if t.strip()], re.findall(r'href="([^"]+)"', body)


class LanguageTests(unittest.TestCase):
    def test_same_numbers_and_links(self):
        english, texts, links = parts("")
        for code in ("de", "it"):
            page, own, urls = parts(code)
            self.assertIn(f'<html lang="{code}">', page)
            self.assertEqual(len(own), len(texts) + 1)  # one line more: the note about the translation
            for a, b in zip(texts, own):
                self.assertEqual(sorted(translate.NUMBER.findall(b.replace("CC BY 4.0", "CC BY 4,0"))), sorted(map(translate.local, translate.NUMBER.findall(a))), a)
            self.assertEqual([u.replace(f"energy-modelling-projects/{code}/", "energy-modelling-projects/") for u in urls], links)
            for other in ("en", "de", "it"):
                self.assertIn(f'hreflang="{other}" href="{translate.SITE}', page)


if __name__ == "__main__":
    unittest.main()
