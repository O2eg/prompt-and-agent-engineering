"""Check language navigation in the two distributed offline books."""

from html.parser import HTMLParser
from pathlib import Path
import unittest


DIST = Path(__file__).resolve().parents[1] / "dist"


class BookPage(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.language = None
        self.current = []
        self.alternates = {}
        self.anchors = set()
        self.chapters = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.language = attrs["lang"]
        if tag == "button" and attrs.get("aria-current") == "true" and "disabled" in attrs:
            self.current.append(attrs["lang"])
        if tag == "a" and attrs.get("rel") == "alternate":
            self.alternates[attrs["hreflang"]] = attrs["href"]
        if "id" in attrs:
            self.anchors.add(attrs["id"])
        if tag == "article":
            self.chapters.append(attrs["data-path"])


class EditionLinks(unittest.TestCase):
    def test_offline_switch_and_shared_sections(self):
        paths = {code: DIST / code / "book_LLM.html" for code in ("ru", "en")}
        pages = {code: BookPage(path) for code, path in paths.items()}
        for code, other in (("ru", "en"), ("en", "ru")):
            with self.subTest(language=code):
                page = pages[code]
                self.assertEqual(page.language, code)
                self.assertEqual(page.current, [code])
                self.assertNotIn(code, page.alternates)
                self.assertEqual((paths[code].parent / page.alternates[other]).resolve(), paths[other])
        self.assertEqual(pages["ru"].chapters, pages["en"].chapters)
        self.assertEqual(pages["ru"].anchors, pages["en"].anchors)
