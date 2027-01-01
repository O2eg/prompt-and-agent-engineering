"""Check language navigation across all distributed offline books."""

from html.parser import HTMLParser
from importlib.util import find_spec
import json
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree


LANGUAGES = ("ru", "en", "es", "ko", "zh")
DIST = Path(__file__).resolve().parents[1] / "dist"
SITE = "https://o2eg.github.io/prompt-and-agent-engineering/"
SHARED_SECTIONS = json.loads((DIST.parent / "book/quiz-sections.json").read_text(encoding="utf-8"))
SHARED_HISTORY = json.loads((DIST.parent / "book/quiz-history.json").read_text(encoding="utf-8"))


class BookPage(HTMLParser):
    def __init__(self, path):
        super().__init__()
        local = DIST.parent / "book" / path.parent.name / "quiz-sections.json"
        self.extra = json.loads(local.read_text(encoding="utf-8")) if local.is_file() else {}
        self.local_chapter = False
        self.shared_targets = []
        self.language = None
        self.current = []
        self.alternates = {}
        self.search_alternates = {}
        self.canonicals = []
        self.metadata = {}
        self.links = []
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
        if tag == "link" and attrs.get("rel") == "alternate":
            self.search_alternates[attrs["hreflang"]] = attrs["href"]
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs["href"])
        if tag == "meta" and "content" in attrs:
            self.metadata[attrs.get("name") or attrs.get("property")] = attrs["content"]
        if tag == "button" and attrs.get("aria-current") == "true" and "disabled" in attrs:
            self.current.append(attrs["lang"])
        if tag == "a" and attrs.get("rel") == "alternate":
            self.alternates[attrs["hreflang"]] = attrs["href"]
        if tag == "a" and "href" in attrs:
            self.links.append(attrs)
            # Compare links within the common text. The UI tests check each edition's
            # previous/next links in its own reading order, including local chapters.
            if (not self.local_chapter and attrs.get("rel") != "alternate"
                    and not attrs.get("class", "").startswith("chapter-")
                    and attrs["href"].removeprefix("#") not in self.extra):
                self.shared_targets.append(attrs["href"])
        if "id" in attrs:
            self.anchors.add(attrs["id"])
        if tag == "article":
            self.chapter_path = attrs["data-path"]
            self.in_article = True
        if self.in_article and tag == "h1":
            self.local_chapter = attrs["id"] in self.extra
            if not self.local_chapter:
                self.chapters.append(self.chapter_path)
        if self.in_article and tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.add(attrs["id"])
        if tag == "script" and attrs.get("id") == "knowledgeBank":
            self.in_quizzes = True

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_article = False
            self.local_chapter = False
        if tag == "script":
            self.in_quizzes = False

    def handle_data(self, data):
        if self.in_quizzes:
            self.quiz_data += data


class EditionLinks(unittest.TestCase):
    @unittest.skipUnless(find_spec("markdown"), "Building the book requires Markdown")
    def test_windows_build_uses_url_separators_in_edition_switch(self):
        import ntpath
        from unittest.mock import patch

        import build

        languages = {"en": {"language_name": "English"}, "ru": {"language_name": "Русский"}}
        with patch.object(build, "os", path=ntpath):
            links = build.edition_switch(build.BOOK / "en", None, languages)
            nested = build.edition_switch(build.BOOK / "en", DIST / "my books" / "en" / "book.html", languages)
        self.assertIn('href="../ru/book.html"', links)
        self.assertIn('href="../../ru/book.html"', nested)

    def test_skill_catalog_and_localized_textbook_links(self):
        root = DIST.parent / "skills"
        catalog = root / "README.md"
        skills = sorted(root.glob("*/SKILL.md"))
        self.assertTrue(skills)
        entries = re.findall(r"\]\(([^)]+/SKILL\.md)\)", catalog.read_text(encoding="utf-8"))
        self.assertCountEqual(entries, [path.relative_to(root).as_posix() for path in skills])

        # Skills localize each English reference by changing only the language path.
        headings = {lang: BookPage(DIST / lang / "book.html").headings for lang in LANGUAGES}
        prefix = f"{SITE}en/book.html#"
        for path in [catalog, *skills]:
            with self.subTest(path=path):
                content = path.read_text(encoding="utf-8")
                links = {url for url in re.findall(r"\]\(([^)]+)\)", content)
                         if url.startswith(SITE) or "book.html" in url}
                self.assertTrue(links)
                for link in links:
                    self.assertTrue(link.startswith(prefix), link)
                anchors = {link.removeprefix(prefix) for link in links}
                for lang, available in headings.items():
                    with self.subTest(language=lang):
                        self.assertFalse(anchors - available)

    def test_static_search_and_sharing_metadata(self):
        editions = {code: f"{SITE}{code}/book.html" for code in LANGUAGES}
        alternates = {**editions, "x-default": SITE}
        alternates["zh-Hans"] = alternates.pop("zh")
        for code, url in {**editions, "": SITE}.items():
            with self.subTest(page=url):
                language = code or "en"
                page = BookPage(DIST / (f"{code}/book.html" if code else "index.html"))
                labels = json.loads((DIST.parent / "book" / language / "ui.json").read_text(encoding="utf-8"))
                self.assertEqual(page.canonicals, [url])
                self.assertEqual(page.search_alternates, alternates)
                meta = page.metadata
                self.assertNotIn("noindex", meta["robots"])
                self.assertEqual(meta["description"], labels["description"])
                self.assertEqual(meta["og:url"], url)
                self.assertEqual(meta["og:locale"], labels["og_locale"])
                self.assertEqual(meta["og:type"], "book" if code else "website")
                self.assertEqual(meta["twitter:card"], "summary_large_image")
                image = f"images/book-{language}.jpg"
                self.assertTrue((DIST / image).is_file())
                for prefix in ("og", "twitter"):
                    self.assertEqual(meta[f"{prefix}:title"], labels["book_title"])
                    self.assertEqual(meta[f"{prefix}:description"], labels["description"])
                    self.assertEqual(meta[f"{prefix}:image"], SITE + image)
                    self.assertIn(labels["book_title"], meta[f"{prefix}:image:alt"])

    def test_sitemap_lists_each_book_once(self):
        sitemap = ElementTree.parse(DIST / "sitemap.xml")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        self.assertCountEqual(
            [loc.text for loc in sitemap.findall("s:url/s:loc", ns)],
            [f"{SITE}{code}/book.html" for code in LANGUAGES],
        )
        self.assertIn(f"Sitemap: {SITE}sitemap.xml", (DIST / "robots.txt").read_text().splitlines())

    def test_only_external_links_open_new_tabs_without_javascript(self):
        for language in LANGUAGES:
            page = BookPage(DIST / language / "book.html")
            self.assertIn("https://aclanthology.org/2024.tacl-1.9/", [a["href"] for a in page.links])
            for link in page.links:
                href = link["href"]
                with self.subTest(language=language, href=href):
                    if href.lower().startswith(("https://", "http://", "//")):
                        self.assertEqual(link.get("target"), "_blank")
                        self.assertTrue({"noopener", "noreferrer"} <= set(link.get("rel", "").split()))
                    else:
                        self.assertNotIn("target", link)

    def test_quizzes_cover_headings_and_preserve_answers_across_languages(self):
        banks = {}
        for language in LANGUAGES:
            page = BookPage(DIST / language / "book.html")
            bank = banks[language] = json.loads(page.quiz_data)
            self.assertFalse(page.extra.keys() & SHARED_SECTIONS.keys())
            self.assertEqual(bank["sections"], SHARED_SECTIONS | page.extra)
            path = DIST.parent / "book" / language / "quiz-history.json"
            local_history = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
            self.assertLessEqual(local_history.keys(), page.extra.keys())
            self.assertEqual(bank["previousKeys"], SHARED_HISTORY | local_history)
            self.assertEqual(page.headings, set(bank["sections"]))
            self.assertIsNone(bank["sections"]["-"])
            used = set()
            for section, refs in bank["sections"].items():
                with self.subTest(section=section, lang=language):
                    if refs is None:  # Reading guide or a subsection assessed in its parent.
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
        for language, bank in banks.items():
            self.assertEqual(bank["sections"], banks["en"]["sections"], language)
            self.assertEqual(bank["questions"].keys(), banks["en"]["questions"].keys(), language)
            self.assertEqual(bank["previousKeys"], banks["en"]["previousKeys"], language)
            for ref, item in bank["questions"].items():
                with self.subTest(lang=language, ref=ref):
                    original = banks["ru"]["questions"][ref]
                    self.assertEqual(len(item["options"]), len(original["options"]))
                    self.assertEqual(sorted(item["answers"]), sorted(original["answers"]))
                    self.assertTrue(item["explanation"].strip())
                    self.assertNotIn(item["explanation"], item["options"])

    def test_offline_switch_and_shared_sections(self):
        paths = {code: DIST / code / "book.html" for code in LANGUAGES}
        pages = {code: BookPage(path) for code, path in paths.items()}
        for code, page in pages.items():
            with self.subTest(language=code):
                self.assertEqual(page.language, code)
                self.assertEqual(page.current, [code])
                self.assertEqual(page.alternates.keys(), paths.keys() - {code})
                for other, href in page.alternates.items():
                    self.assertEqual((paths[code].parent / href).resolve(), paths[other])
                self.assertEqual(page.chapters, pages["ru"].chapters)
                self.assertEqual(page.anchors, pages["ru"].anchors)
                self.assertCountEqual(page.shared_targets, pages["ru"].shared_targets)
                for link in page.links:
                    if link["href"].startswith("#"):
                        self.assertIn(link["href"][1:], page.anchors)
