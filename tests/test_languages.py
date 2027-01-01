"""The other languages must show the same numbers and links as the English page."""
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
            for other in ("en", "de", "it", "pa"):
                self.assertIn(f'hreflang="{other}" href="{translate.SITE}', page)

    def test_punjabi_page_adds_no_number(self):
        """The Punjabi page leaves parts out, but every number and link on it stands on the English page."""
        full, texts, links = parts("")
        page, own, urls = parts("pa")
        numbers = lambda x: set(translate.NUMBER.findall(x))
        self.assertIn('<html lang="pa">', page)
        self.assertLessEqual(numbers(" ".join(own).replace("CC BY 4.0", "")), numbers(" ".join(texts)))
        self.assertLessEqual({u.replace("energy-modelling-projects/pa/", "energy-modelling-projects/") for u in urls}, set(links))
        self.assertIn('id="rd-play"', page)

    def test_voice_can_be_stopped_and_page_can_be_cited(self):
        for code, word in (("", "Stop"), ("de", "Stopp"), ("it", "Ferma"), ("pa", "ਬੰਦ ਕਰੋ")):
            page = parts(code)[0]
            self.assertIn(word + "</button>", page[page.index('id="rd-close"'):][:400])
            self.assertEqual(page.count('name="citation_title"'), 1)
            self.assertEqual(page.count("application/ld+json"), 1)


if __name__ == "__main__":
    unittest.main()
