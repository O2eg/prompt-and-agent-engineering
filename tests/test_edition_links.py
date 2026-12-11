"""Check language navigation in the two distributed offline books."""

from html.parser import HTMLParser
import json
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
        self.headings = set()
        self.in_article = False
        self.in_quizzes = False
        self.quiz_data = ""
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
            self.in_article = True
        if self.in_article and tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.add(attrs["id"])
        if tag == "script" and attrs.get("id") == "knowledgeBank":
            self.in_quizzes = True

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_article = False
        if tag == "script":
            self.in_quizzes = False

    def handle_data(self, data):
        if self.in_quizzes:
            self.quiz_data += data


class EditionLinks(unittest.TestCase):
    def test_quizzes_cover_headings_and_preserve_answers_across_languages(self):
        banks = {}
        for language in ("ru", "en"):
            page = BookPage(DIST / language / "book_LLM.html")
            bank = banks[language] = json.loads(page.quiz_data)
            self.assertEqual(page.headings, set(bank["sections"]))
            self.assertIsNone(bank["sections"]["-"])
            used = set()
            for section, refs in bank["sections"].items():
                with self.subTest(section=section, lang=language):
                    if section == "-":  # The introductory reading guide has no quiz.
                        continue
                    self.assertGreaterEqual(len(set(refs)), 2)
                    self.assertLessEqual(len(refs), 5)
                    self.assertEqual(len(set(refs)), len(refs))
                    used.update(refs)
            self.assertEqual(used, set(bank["questions"]))
            for path in (DIST.parent / "book" / language / "quizzes").glob("*.json"):
                groups = json.loads(path.read_text(encoding="utf-8"))
                for topic, group in groups.items():
                    for number, item in enumerate(group["questions"], 1):
                        ref = f"{topic}.{number}"
                        if "revision" in item:
                            ref += f"-v{item['revision']}"
                        with self.subTest(lang=language, ref=ref):
                            self.assertEqual(bank["questions"][ref]["options"],
                                             item.get("options", group["options"]))
        self.assertEqual(banks["ru"]["sections"], banks["en"]["sections"])
        for ref, ru in banks["ru"]["questions"].items():
            with self.subTest(ref=ref):
                en = banks["en"]["questions"][ref]
                self.assertEqual(len(ru["options"]), len(en["options"]))
                self.assertEqual(sorted(ru["answers"]), sorted(en["answers"]))
                self.assertEqual(bool(ru.get("explanation")), bool(en.get("explanation")))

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
