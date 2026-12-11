"""Exercise the standalone knowledge checks in Chromium when Playwright is installed."""

from contextlib import ExitStack
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import threading
import unittest

try:
    from playwright.sync_api import expect, sync_playwright
except ImportError:
    sync_playwright = None


DIST = Path(__file__).resolve().parents[1] / "dist"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


@unittest.skipUnless(sync_playwright, "Playwright is optional for browser tests")
class KnowledgeChecks(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        pw = stack.enter_context(sync_playwright())
        executable = pw.chromium.executable_path
        if not Path(executable).exists():
            executable = shutil.which("chromium") or shutil.which("google-chrome")
        if not executable:
            self.skipTest("No Chromium executable available")
        server = stack.enter_context(ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(DIST))))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        stack.callback(thread.join)
        stack.callback(server.shutdown)
        browser = pw.chromium.launch(executable_path=executable)
        stack.callback(browser.close)
        context = browser.new_context(viewport={"width": 390, "height": 844})
        self.page = context.new_page()
        self.base = f"http://127.0.0.1:{server.server_port}"

    def test_site_root_opens_russian_edition_and_preserves_bookmark(self):
        suffix = "?from=bookmark#agent-practice-checklist"
        self.page.goto(f"{self.base}/{suffix}")
        self.page.wait_for_url(f"{self.base}/ru/book.html{suffix}")
        self.assertEqual(self.page.locator("html").get_attribute("lang"), "ru")
        self.assertTrue(self.page.locator("#agent-practice-checklist").is_visible())

    def test_leaderboards_dialog_in_both_editions(self):
        page = self.page
        expected_urls = [line.split("]: ", 1)[1] for line in
                         (DIST.parent / "book" / "leaderboard-links.md").read_text().splitlines()]
        for lang, width, label in (("ru", 360, "Лидерборды"), ("en", 1366, "Leaderboards")):
            with self.subTest(lang=lang):
                page.set_viewport_size({"width": width, "height": 700})
                page.goto((DIST / lang / "book.html").as_uri())
                page.locator("#themeToggle").set_checked(lang == "en")
                button = page.get_by_role("button", name=label, exact=True)
                switch = page.locator(".edition-switch").bounding_box()
                box = button.bounding_box()
                self.assertGreaterEqual(box["y"], switch["y"] + switch["height"])
                self.assertAlmostEqual(box["x"] + box["width"], switch["x"] + switch["width"], delta=1)
                button.focus()
                page.keyboard.press("Enter")
                dialog = page.get_by_role("dialog", name=label)
                expect(dialog).to_be_visible()
                self.assertTrue(dialog.evaluate("el => el.matches(':modal')"))
                self.assertEqual(page.evaluate("getComputedStyle(document.documentElement).overflowY"), "hidden")
                topics = dialog.locator("details")
                self.assertTrue(topics.first.get_attribute("open") is not None)
                topics.nth(1).locator("summary").click()
                expect(topics.nth(1).get_by_text("Artificial Analysis · Coding Agents", exact=True)).to_be_visible()
                urls = dialog.locator("a").evaluate_all("links => links.map(a => a.href)")
                self.assertCountEqual(urls, expected_urls)
                self.assertEqual(dialog.locator('a[target="_blank"][rel~="noopener"]').count(), len(urls))
                listing = dialog.locator(".leaderboards-list")
                self.assertTrue(listing.evaluate("el => el.scrollWidth <= el.clientWidth && el.scrollHeight > el.clientHeight"))
                listing.evaluate("el => el.scrollTop = el.scrollHeight")
                expect(dialog.locator(".dialog-close")).to_be_in_viewport()
                page.keyboard.press("Escape")
                expect(dialog).to_be_hidden()
                expect(button).to_be_focused()
                button.click()
                dialog.locator(".dialog-close").click()
                expect(dialog).to_be_hidden()

    def test_trends_opens_monthly_language_links_in_both_editions(self):
        languages = ["TypeScript", "Python", "JavaScript", "Java", "C#", "Shell", "PHP"]
        for lang, label, width in (("ru", "Тренды", 320), ("en", "Trends", 1280)):
            with self.subTest(lang=lang):
                page = self.page
                page.set_viewport_size({"width": width, "height": 640})
                page.goto((DIST / lang / "book.html").as_uri())
                button = page.get_by_role("button", name=label, exact=True)
                button.click()
                dialog = page.get_by_role("dialog", name=label, exact=True)
                self.assertTrue(dialog.evaluate("el => el.matches(':modal')"))
                expect(page.locator("#leaderboardsDialog")).to_be_hidden()
                links = dialog.get_by_role("list").get_by_role("link")
                self.assertEqual(links.all_text_contents(), languages)
                for link, language in zip(links.all(), languages, strict=True):
                    slug = "c%23" if language == "C#" else language.lower()
                    expect(link).to_have_attribute("href", f"https://github.com/trending/{slug}?since=monthly")
                    expect(link).to_have_attribute("target", "_blank")
                expect(dialog.get_by_role("link", name="GitHub Octoverse 2026")).to_be_visible()
                self.assertTrue(dialog.evaluate("el => el.scrollWidth <= el.clientWidth"))
                page.keyboard.press("Escape")
                expect(dialog).to_be_hidden()
                expect(button).to_be_focused()

    def test_build_date_above_progress_and_localized_storage_hint(self):
        page = self.page
        for language, width, phrase in (("ru", 360, "в этом браузере"), ("en", 1280, "in this browser")):
            with self.subTest(language=language):
                page.set_viewport_size({"width": width, "height": 800})
                page.mouse.move(0, 0)
                page.goto(f"{self.base}/{language}/book.html")
                date = page.locator(".build-date").bounding_box()
                progress = page.locator("#learningProgress")
                self.assertLess(date["y"] + date["height"], progress.bounding_box()["y"])
                hint = page.locator("#progressHint")
                self.assertFalse(hint.is_visible())
                page.locator("#progressLabel").hover()
                self.assertTrue(hint.is_visible())
                self.assertIn(phrase, hint.inner_text())
                page.keyboard.press("Escape")
                self.assertFalse(hint.is_visible())
                page.mouse.move(0, 0)
                page.locator(".header-glossary").last.focus()
                page.keyboard.press("Tab")
                self.assertTrue(progress.evaluate("el => el === document.activeElement"))
                self.assertTrue(hint.is_visible())
                page.keyboard.press("Tab")
                self.assertFalse(hint.is_visible())

    def test_partial_wrong_and_complete_answers_across_editions(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html#1-transformer")
        section = page.locator("section").filter(has=page.locator('[id="1-transformer"]')).last
        heading = page.locator('[id="1-transformer"]')
        progress = page.locator("#learningProgress")
        total = page.locator(".knowledge-panel").count()
        self.assertIn(f"Тем изучено: 0 из {total}", progress.inner_text())
        panel = section.locator(":scope > .knowledge-panel")
        dialog = page.locator("#knowledgeDialog")
        button = panel.locator(".knowledge-action")
        button.scroll_into_view_if_needed()
        position = page.evaluate("window.scrollY")
        self.assertGreater(position, 0)
        button.click()
        self.assertEqual(page.evaluate("getComputedStyle(document.documentElement).overflowY"), "hidden")
        self.assertIn("blur(", dialog.evaluate("d => getComputedStyle(d, '::backdrop').backdropFilter"))
        self.assertEqual(dialog.evaluate("d => getComputedStyle(d).filter"), "none")
        submit = dialog.locator('button[type="submit"]')
        self.assertLessEqual(submit.evaluate("""button => {
            const box = button.getBoundingClientRect();
            const form = button.form.getBoundingClientRect();
            return Math.abs((box.left + box.right - form.left - form.right) / 2);
        }"""), 1)
        page.mouse.move(2, 2)
        page.mouse.wheel(0, 500)
        page.wait_for_timeout(150)
        self.assertEqual(page.evaluate("window.scrollY"), position)
        header = dialog.locator(".knowledge-header")
        header_position = header.bounding_box()
        footer_position = submit.bounding_box()
        dialog.locator(".knowledge-questions").hover()
        page.mouse.wheel(0, 500)
        page.wait_for_function("document.querySelector('.knowledge-questions').scrollTop > 0")
        self.assertEqual(header.bounding_box(), header_position)
        self.assertEqual(submit.bounding_box(), footer_position)
        self.assertEqual(dialog.evaluate("d => d.scrollTop"), 0)
        self.assertEqual(page.evaluate("window.scrollY"), position)
        fields = dialog.locator("fieldset")
        single, multi = fields.nth(0), fields.nth(1)
        single.locator('input[value="4"]').check()
        submit.click()
        self.assertTrue(dialog.is_visible())
        self.assertEqual(single.locator(".knowledge-result").inner_text(), "Неверно")
        self.assertEqual(progress.locator("progress").evaluate("bar => bar.value"), 0)
        self.assertEqual(single.locator('label[data-result="incorrect"]').count(), 1)
        self.assertEqual(multi.locator(".knowledge-result").inner_text(), "Выберите ответ на этот вопрос.")
        page.keyboard.press("Escape")
        self.assertTrue(button.is_visible())
        self.assertEqual(page.evaluate("window.scrollY"), position)
        self.assertNotEqual(page.evaluate("getComputedStyle(document.documentElement).overflowY"), "hidden")
        page.mouse.move(2, 2)
        page.mouse.wheel(0, 300)
        page.wait_for_function("position => window.scrollY > position", arg=position)
        page.reload()
        button.click()
        self.assertTrue(single.locator('input[value="4"]').is_checked())
        single.locator('input[value="1"]').check()
        for option in multi.locator("input").all():
            option.check()
        self.assertFalse(multi.locator(".knowledge-result").is_visible())
        fields.nth(2).locator('input[value="2"]').check()
        submit.click()
        self.assertEqual(single.locator(".knowledge-result").inner_text(), "Верно")
        self.assertEqual(multi.locator('label[data-result="correct"]').count(), 3)
        self.assertEqual(multi.locator('label[data-result="incorrect"]').count(), 2)
        for theme in ("light", "dark"):
            page.evaluate("theme => document.documentElement.dataset.theme = theme", theme)
            for field, expected in ((single, "correct"), (multi, "incorrect")):
                styles = field.locator(".knowledge-result").evaluate("""p => {
                    const s = getComputedStyle(p);
                    return [s.textAlign, s.borderTopStyle, s.color];
                }""")
                self.assertEqual(styles[:2], ["center", "solid"])
                rgb = [int(c) for c in styles[2][4:-1].split(",")]
                self.assertEqual(rgb[1] > rgb[0], expected == "correct")
                self.assertEqual(field.locator(f'label[data-result="{expected}"]').first.evaluate(
                    "label => getComputedStyle(label).color"), styles[2])
        for index in (3, 4):
            multi.locator(f'input[value="{index}"]').uncheck()
        submit.click()
        expect(dialog).to_be_hidden()
        self.assertNotEqual(page.evaluate("getComputedStyle(document.documentElement).overflowY"), "hidden")
        self.assertEqual(panel.locator("strong:visible").inner_text(), "Изучено")
        self.assertEqual(page.locator("#app .topic-learned").count(), 1)
        nav_title = page.locator('#navigation a[href="#1-transformer"] > .topic-learned')
        self.assertEqual(nav_title.count(), 1)
        self.assertIn(f"Тем изучено: 1 из {total}", progress.inner_text())
        for theme in ("light", "dark"):
            page.evaluate("theme => document.documentElement.dataset.theme = theme", theme)
            for title in (heading, nav_title):
                css = title.evaluate("""el => {
                    const s = getComputedStyle(el);
                    return [s.backgroundImage, s.backgroundClip, s.textShadow];
                }""")
                self.assertIn("linear-gradient", css[0])
                self.assertEqual(css[1], "text")
                self.assertNotEqual(css[2], "none")
        page.emulate_media(reduced_motion="reduce")
        for title in (heading, nav_title):
            self.assertEqual(title.evaluate("el => getComputedStyle(el).backgroundPositionX"), "0%")
        page.reload()
        self.assertFalse(button.is_visible())
        self.assertIn(f"Тем изучено: 1 из {total}", progress.inner_text())
        page.locator("a.edition-link").click()
        page.wait_for_url("**/en/book.html*")
        self.assertEqual(panel.locator("strong:visible").inner_text(), "Learned")
        self.assertIn(f"Topics completed: 1 of {total}", progress.inner_text())
        self.assertEqual(page.locator(".knowledge-panel > strong:visible").count(), 1)

    def test_feedback_and_review_across_editions(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html#_11")
        panel = page.locator('[id="_11"]').locator("..").locator(":scope > .knowledge-panel")
        dialog = page.locator("#knowledgeDialog")
        submit = dialog.locator('[type="submit"]')
        first, second = dialog.locator("fieldset").first, dialog.locator("fieldset").last
        panel.locator(".knowledge-action").click()
        submit.click()
        expect(dialog.locator(".knowledge-feedback")).to_have_text("Ответьте на пропущенные вопросы и повторите проверку.")
        expect(page.locator("#mistakesTotal")).to_have_text("0")
        for index in (0, 1):
            first.locator(f'input[value="{index}"]').check()
        second.locator('input[value="2"]').check()
        submit.click()
        expect(second.locator(".knowledge-help")).to_contain_text("модель и набор фотографий")
        expect(page.locator("#mistakesTotal")).to_have_text("1")
        page.keyboard.press("Escape")
        page.goto(f"{self.base}/en/book.html#_11")
        panel.locator(".knowledge-action").click()
        expect(first.locator(".knowledge-result")).to_have_text("Correct")
        expect(second.locator(".knowledge-result")).to_have_text("You selected only some of the correct answers.")
        expect(second.locator(".knowledge-help")).to_contain_text("model and set of photos")
        second.locator('input[value="3"]').check()
        page.keyboard.press("Escape")
        panel.locator(".knowledge-action").click()
        expect(first.locator(".knowledge-result")).to_have_text("Correct")
        expect(second.locator(".knowledge-help")).to_be_hidden()
        expect(second.locator(".knowledge-result")).to_be_hidden()
        second.locator('input[value="4"]').check()
        submit.click()
        expect(dialog).to_be_hidden()
        expect(page.locator("#mistakesTotal")).to_have_text("1")
        saved = page.evaluate("JSON.stringify(localStorage)")
        panel.locator(".knowledge-review").click()
        expect(submit).to_be_hidden()
        self.assertEqual(second.locator("input:checked:disabled").count(), 3)
        expect(second.locator(".knowledge-help")).to_be_visible()
        second.get_by_role("link", name="Revisit this section").click()
        expect(dialog).to_be_hidden()
        self.assertEqual(page.evaluate("JSON.stringify(localStorage)"), saved)

    def test_revised_quizzes_keep_earned_credit_and_discard_superseded_draft_choices(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html")
        page.evaluate("""() => {
            const prefix = 'prompt-and-agent-engineering:knowledge:v1:';
            const old = {'order-test.1': [0, 1], 'order-test.2': [2]};
            localStorage.setItem(prefix + '_11', JSON.stringify({passed: true, totalMistakes: 2, answers: old}));
            localStorage.setItem(prefix + 'agent-first-run', JSON.stringify({passed: false, totalMistakes: 1,
                answers: {'loop.1': [4], 'stores.2': [0, 1]}, previousChoices: {'loop.1': '4'}}));
            localStorage.setItem(prefix + 'i', JSON.stringify({passed: true, answers: {'transformer.1': [1]}}));
        }""")
        page.reload()
        expect(page.locator("#mistakesTotal")).to_have_text("3")
        expect(page.locator("#app .topic-learned")).to_have_count(1)
        panel = page.locator('[id="_11"]').locator("..").locator(":scope > .knowledge-panel")
        panel.locator(".knowledge-review").click()
        dialog = page.locator("#knowledgeDialog")
        self.assertEqual(dialog.locator("fieldset").last.locator("input:checked:disabled").count(), 3)
        page.keyboard.press("Escape")
        page.locator('[id="agent-first-run"]').locator("..").locator(":scope > .knowledge-panel .knowledge-action").click()
        self.assertEqual(dialog.locator("input:checked").count(), 0)
        self.assertEqual(dialog.locator(".knowledge-result[data-result]").count(), 0)
        expect(page.locator("#mistakesTotal")).to_have_text("3")

    def test_progress_restores_valid_chapters_and_subsections_and_syncs_tabs(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html")
        en = page.context.new_page()
        en.goto(f"{self.base}/en/book.html")
        page.evaluate("""() => {
            const {sections, questions} = JSON.parse(document.getElementById('knowledgeBank').textContent);
            localStorage.setItem('prompt-and-agent-engineering:knowledge:v1:-', JSON.stringify({
                passed: true, answers: {'reading-guide.1': [0], 'reading-guide.2': [2]}
            }));
            for (const id of ['i', '1-transformer', '2-token-subword']) {
                const answers = Object.fromEntries(sections[id].map(ref => [ref, questions[ref].answers]));
                if (id === '2-token-subword') delete answers[sections[id][0]];
                localStorage.setItem('prompt-and-agent-engineering:knowledge:v1:' + id,
                    JSON.stringify({passed: true, answers}));
            }
        }""")
        page.reload()
        for tab in (page, en):
            tab.wait_for_function("document.querySelector('#learningProgress progress').value === 2")
            self.assertEqual(tab.locator('[id="-"]').locator("..").locator(".knowledge-panel").count(), 0)
            self.assertEqual(tab.locator("#learningProgress progress").evaluate("bar => bar.max"),
                             tab.locator(".knowledge-panel").count())
            self.assertEqual(set(tab.locator("#app .topic-learned").evaluate_all("els => els.map(el => el.id)")),
                             {"i", "1-transformer"})
            self.assertEqual(set(tab.locator("#navigation .topic-learned").evaluate_all(
                "els => els.map(el => el.parentElement.hash)")), {"#i", "#1-transformer"})
        page.evaluate("localStorage.clear()")
        en.wait_for_function("document.querySelector('#learningProgress progress').value === 0")
        self.assertEqual(en.locator(".topic-learned").count(), 0)

    def test_three_errors_lock_only_that_quiz_for_one_minute(self):
        page = self.page
        page.clock.install(time=1_800_000_000_000)
        page.clock.pause_at(1_800_000_010_000)
        page.goto(f"{self.base}/ru/book.html#1-transformer")
        selector = 'section:has(> [id="1-transformer"]) > .knowledge-panel > .knowledge-action'
        button = page.locator(selector)
        dialog = page.locator("#knowledgeDialog")
        fields = dialog.locator("fieldset")
        submit = dialog.locator('button[type="submit"]')
        button.click()
        submit.click()
        total = page.locator("#mistakesTotal")
        expect(total).to_have_text("0")
        fields.nth(1).locator('input[value="0"]').check()
        submit.click()
        self.assertEqual(fields.nth(1).locator(".knowledge-result").inner_text(), "Вы отметили только часть верных вариантов.")
        submit.click()
        expect(total).to_have_text("1")
        page.keyboard.press("Escape")
        page.reload()
        button.click()
        submit.click()
        expect(total).to_have_text("1")
        fields.nth(0).locator('input[value="4"]').check()
        submit.click()
        expect(total).to_have_text("2")
        other = page.context.new_page()
        other.goto(f"{self.base}/en/book.html#1-transformer")
        other.locator(selector).click()
        fields.nth(0).locator('input[value="3"]').check()
        submit.click()
        expect(dialog).to_be_hidden()
        self.assertTrue(button.is_disabled())
        self.assertEqual(button.inner_text(), "Повторить через 1:00")
        other.locator("#knowledgeDialog").wait_for(state="hidden")
        self.assertEqual(other.locator(selector).inner_text(), "Try again in 1:00")
        self.assertEqual(other.locator(".mistakes-total").inner_text(), "Total mistakes: 3")
        self.assertEqual(page.locator(".knowledge-panel > button:disabled").count(), 1)
        page.clock.fast_forward(37_000)
        page.reload()
        self.assertEqual(button.inner_text(), "Повторить через 0:23")
        page.clock.fast_forward(22_000)
        self.assertEqual(button.inner_text(), "Повторить через 0:01")
        page.clock.fast_forward(1_000)
        self.assertTrue(button.is_enabled())
        button.click()
        expect(total).to_have_text("3")
        self.assertEqual(dialog.locator("input:checked").count(), 0)
        for field, index in zip(fields.all(), (4, 0, 0), strict=True):
            field.locator(f'input[value="{index}"]').check()
        submit.click()
        expect(dialog).to_be_hidden()
        self.assertEqual(button.inner_text(), "Повторить через 1:00")
        expect(total).to_have_text("6")

    def test_book_mistakes_survive_completion_and_a_new_session(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html")
        # A legacy draft records exact mistakes; a previous cooldown records at least three.
        page.evaluate("""() => {
            const prefix = 'prompt-and-agent-engineering:knowledge:v1:';
            localStorage.setItem(prefix + '2-token-subword', JSON.stringify({mistakes: 1}));
            localStorage.setItem(prefix + '-', JSON.stringify({cooldownUntil: Date.now() - 1000}));
        }""")
        page.reload()
        total = page.locator("#mistakesTotal")
        expect(total).to_have_text("4")
        page.locator('section:has(> [id="1-transformer"]) > .knowledge-panel > .knowledge-action').click()
        dialog = page.locator("#knowledgeDialog")
        self.assertEqual(dialog.locator("form > header + .knowledge-questions").count(), 1)
        fields = dialog.locator("fieldset")
        fields.nth(0).locator('input[value="4"]').check()
        fields.nth(1).locator('input[value="0"]').check()
        submit = dialog.locator('button[type="submit"]')
        submit.click()
        expect(total).to_have_text("6")
        fields.nth(0).locator('input[value="1"]').check()
        for index in (1, 2):
            fields.nth(1).locator(f'input[value="{index}"]').check()
        fields.nth(2).locator('input[value="2"]').check()
        submit.click()
        dialog.wait_for(state="hidden")
        expect(total).to_have_text("6")
        saved = page.context.storage_state()
        page.close()
        context = self.page.context.browser.new_context(storage_state=saved)
        self.addCleanup(context.close)
        restored = context.new_page()
        restored.goto(f"{self.base}/en/book.html")
        self.assertEqual(restored.locator(".mistakes-total").inner_text(), "Total mistakes: 6")
        self.assertEqual(restored.locator("#learningProgress progress").evaluate("bar => bar.value"), 1)
