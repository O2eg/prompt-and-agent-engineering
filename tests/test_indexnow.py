"""Exercise the Pages to IndexNow handoff without sending network requests."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import indexnow


SITE = "https://o2eg.github.io/prompt-and-agent-engineering/"
KEY = "a" * 32


def sitemap(*paths):
    entries = "".join(f"<url><loc>{SITE}{path}</loc></url>" for path in paths)
    return f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>'.encode()


class IndexNowTest(unittest.TestCase):
    def setUp(self):
        self.dist = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(indexnow, "DIST", self.dist))
        self.enterContext(patch("builtins.print"))
        self.request = self.enterContext(patch.object(indexnow, "request"))
        self.request.side_effect = self.serve
        self.write(KEY + ".txt", KEY.encode())
        self.write("sitemap.xml", sitemap("en/book.html", "ru/book.html"))
        self.write("en/book.html", b'Hello <time id="buildDate" datetime="2">2</time>')
        self.write("ru/book.html", b"New")

    def write(self, name, data):
        path = self.dist / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def serve(self, host, path, body=None):
        if body is not None:
            return 202, b""
        self.assertEqual(host, "o2eg.github.io")
        self.assertTrue(path.startswith("/prompt-and-agent-engineering/"))
        source = self.dist / path.removeprefix("/prompt-and-agent-engineering/")
        return (200, source.read_bytes()) if source.exists() else (404, b"")

    def test_submit_one_batch_in_project_scope(self):
        indexnow.notify(None, True)
        self.assertEqual(self.request.call_count, 5)
        host, path, body = self.request.call_args.args
        self.assertEqual((host, path), ("api.indexnow.org", "/indexnow"))
        self.assertEqual(json.loads(body), {
            "host": "o2eg.github.io", "key": KEY, "keyLocation": SITE + KEY + ".txt",
            "urlList": [SITE + "en/book.html", SITE + "ru/book.html"],
        })

    def test_only_substantive_changes_additions_and_deletions(self):
        previous = {
            "sitemap.xml": sitemap("en/book.html", "ru/book.html", "fr/book.html"),
            "en/book.html": b'Hello <time id="buildDate" datetime="1">1</time>',
            "ru/book.html": b"Old",
        }
        self.write("es/book.html", b"Hola")
        self.write("sitemap.xml", sitemap("en/book.html", "ru/book.html", "es/book.html"))
        with patch.object(indexnow.subprocess, "check_output") as git:
            git.side_effect = lambda cmd, cwd: previous[cmd[-1].split(":dist/")[1]]
            indexnow.notify("b" * 40, True)
        urls = json.loads(self.request.call_args.args[2])["urlList"]
        self.assertEqual(urls, [SITE + lang + "/book.html" for lang in ("es", "fr", "ru")])

    def test_no_changes_skip_all_requests(self):
        with patch.object(indexnow.subprocess, "check_output") as git:
            git.side_effect = lambda cmd, cwd: (self.dist / cmd[-1].split(":dist/")[1]).read_bytes()
            indexnow.notify("c" * 40, True)
        self.request.assert_not_called()

    def test_dry_run_checks_files_without_posting(self):
        indexnow.notify(None, False)
        self.assertEqual(self.request.call_count, 4)
        self.assertTrue(all(len(call.args) == 2 for call in self.request.call_args_list))

    def test_invalid_key_or_sitemap_stops_before_network(self):
        for path in ("../en/book.html", "en/book.html#lesson", "index.html"):
            with self.assertRaises(ValueError):
                indexnow.editions(sitemap(path))
        with self.assertRaises(ValueError):
            indexnow.editions(sitemap("en/book.html").replace(SITE.encode(), b"https://o2eg.github.io/"))
        self.write(KEY + ".txt", b"other")
        with self.assertRaises(ValueError):
            indexnow.notify(None, True)
        self.request.assert_not_called()

    def test_stale_live_page_blocks_submission(self):
        def stale(host, path):
            return (200, b"Old") if path.endswith("ru/book.html") else self.serve(host, path)

        self.request.side_effect = stale
        with patch.object(indexnow.time, "monotonic", side_effect=[0, 361]):
            with self.assertRaisesRegex(SystemExit, "ru/book.html"):
                indexnow.notify(None, True)

    def test_wait_for_key_then_submit_once(self):
        def delayed(host, path, body=None):
            if self.request.call_count == 1:
                self.assertEqual(path, "/prompt-and-agent-engineering/" + KEY + ".txt")
                return 404, b""
            if body is not None:
                return 200, b""
            return self.serve(host, path)

        self.request.side_effect = delayed
        with patch.object(indexnow.time, "sleep") as sleep:
            indexnow.notify(None, True)
        sleep.assert_called_once()
        self.assertEqual(self.request.call_count, 6)
        self.assertEqual(self.request.call_args.args[0], "api.indexnow.org")

    def test_failed_or_uncertain_post_is_never_replayed(self):
        for result, error in [((403, b""), SystemExit), (TimeoutError(), TimeoutError)]:
            with self.subTest(result=result):
                self.request.side_effect = [result]
                with patch.object(indexnow, "verify_live"), self.assertRaises(error):
                    indexnow.notify(None, True)
