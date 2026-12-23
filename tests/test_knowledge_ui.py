"""Exercise the standalone knowledge checks in Chromium when Playwright is installed."""

from contextlib import ExitStack
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import threading
import unittest

try:
    from playwright.sync_api import expect, sync_playwright
except ImportError:
    sync_playwright = None


DIST = Path(__file__).resolve().parents[1] / "dist"
SHARED_SECTIONS = json.loads((DIST.parent / "book/quiz-sections.json").read_text(encoding="utf-8"))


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

    def test_site_root_uses_primary_browser_language_and_preserves_bookmark(self):
        suffix = "?from=bookmark#agent-practice-checklist"
        browser = self.page.context.browser
        for locale, edition in (("ru", "ru"), ("ru-RU", "ru"), ("ru-KZ", "ru"),
                                ("es-ES", "es"), ("es-MX", "es"), ("ko-KR", "ko"), ("zh-CN", "zh"),
                                ("zh-Hans-SG", "zh"), ("en-US", "en"), ("de-DE", "en"), ("uk-UA", "en")):
            with self.subTest(locale=locale):
                page = browser.new_page(locale=locale)
                try:
                    page.goto(f"{self.base}/{suffix}")
                    expect(page).to_have_url(f"{self.base}/{edition}/book.html{suffix}")
                    expect(page.locator("html")).to_have_attribute("lang", edition)
                    expect(page.locator("#agent-practice-checklist")).to_be_visible()
                    other = "en" if edition == "ru" else "ru"
                    page.goto(f"{self.base}/{other}/book.html{suffix}")
                    expect(page.locator("html")).to_have_attribute("lang", other)
                finally:
                    page.close()

    def test_site_root_does_not_choose_secondary_russian_language(self):
        self.page.add_init_script("""Object.defineProperties(navigator, {
            language: {get: () => 'en-US'}, languages: {get: () => ['en-US', 'ru-RU']}
        })""")
        self.page.goto(f"{self.base}/")
        expect(self.page).to_have_url(f"{self.base}/en/book.html")

    def test_site_root_remembers_only_explicit_language_switches(self):
        context = self.page.context.browser.new_context(locale="ru-RU")
        page = context.new_page()
        anchor = "#agent-practice-checklist"
        page.goto(f"{self.base}/en/book.html{anchor}")
        page.goto(f"{self.base}/{anchor}")
        expect(page).to_have_url(f"{self.base}/ru/book.html{anchor}")
        page.locator('a.edition-link[hreflang="en"]').click()
        expect(page).to_have_url(f"{self.base}/en/book.html{anchor}")
        page.close()

        page = context.new_page()
        page.goto(f"{self.base}/ru/book.html{anchor}")
        expect(page.locator("html")).to_have_attribute("lang", "ru")
        page.goto(f"{self.base}/?from=bookmark{anchor}")
        expect(page).to_have_url(f"{self.base}/en/book.html?from=bookmark{anchor}")
        page.locator('a.edition-link[hreflang="ru"]').click()
        expect(page.locator("html")).to_have_attribute("lang", "ru")
        restored = self.page.context.browser.new_page(locale="en-US", storage_state=context.storage_state())
        restored.goto(f"{self.base}/")
        expect(restored).to_have_url(f"{self.base}/ru/book.html")

    def test_new_editions_keep_bookmark_preference_and_support_local_search(self):
        page = self.page
        anchor = "#2-token-subword"
        page.goto(f"{self.base}/ru/book.html{anchor}")
        for language, term in (("es", "token"), ("ko", "토큰"), ("zh", "词元")):
            page.locator(f'a.edition-link[hreflang="{language}"]').click()
            expect(page).to_have_url(f"{self.base}/{language}/book.html{anchor}")
            page.goto(f"{self.base}/{anchor}")
            expect(page).to_have_url(f"{self.base}/{language}/book.html{anchor}")
            search = page.locator("#documentationSearch")
            search.fill(term)
            expect(page.locator('[id="2-token-subword"] mark.search-highlight').first).to_be_visible()
            search.clear()
            expect(page.locator("body.search-active")).to_have_count(0)

    def test_language_fallback_with_invalid_or_blocked_storage(self):
        page = self.page
        page.add_init_script("Object.defineProperty(navigator, 'language', {value: 'de-DE'})")
        page.goto(f"{self.base}/ru/book.html")
        page.evaluate("localStorage.setItem('prompt-and-agent-engineering:language', 'other')")
        page.goto(f"{self.base}/")
        expect(page).to_have_url(f"{self.base}/en/book.html")
        page.add_init_script("""Object.defineProperty(window, 'localStorage', {
            get() { throw new DOMException('Storage denied', 'SecurityError') }
        })""")
        page.goto(f"{self.base}/")
        expect(page).to_have_url(f"{self.base}/en/book.html")
        page.locator('a.edition-link[hreflang="ru"]').click()
        expect(page).to_have_url(f"{self.base}/ru/book.html")

    def test_site_root_defaults_to_english_without_javascript(self):
        page = self.page.context.browser.new_page(locale="ru-RU", java_script_enabled=False)
        try:
            page.goto(f"{self.base}/")
            expect(page).to_have_url(f"{self.base}/en/book.html")
        finally:
            page.close()

    def test_checklist_keeps_old_ratings_separate_from_increment_readiness(self):
        page = self.page
        page.goto(f"{self.base}/en/book.html")
        page.evaluate("""() => localStorage.setItem(
            'prompt-and-agent-engineering:practice:agent-entropy-routine', 'regular')""")
        ids = None
        for language, value in (("ru", ""), ("en", "next"), ("es", "next"), ("ko", "next"), ("zh", "next"), ("ru", "next")):
            page.goto(f"{self.base}/{language}/book.html#agent-practice-checklist")
            rows = page.locator("article:has(#agent-practice-checklist) tbody tr")
            keys = rows.evaluate_all("rs => rs.map(r => r.querySelector('[data-practice]').dataset.practice)")
            self.assertEqual(len(keys), len(set(keys)))
            if ids is None:
                ids = keys
            self.assertEqual(keys, ids)
            duplicate = rows.filter(has=page.locator('a[href="#agent-entropy-signals"]'))
            readiness = rows.filter(has=page.locator('a[href="#agent-entropy-routine"]'))
            expect(duplicate.locator("select")).to_have_value("regular")
            expect(readiness.locator("select")).to_have_value(value)
            if not value:
                readiness.locator("select").select_option("next")

    def test_technical_terms_are_searchable_in_all_editions(self):
        terms = {
            "Retrieval-Augmented Generation": "40-rag-retrieval-augmented-generation",
            "nearest neighbor": "41a-vector-db",
            "loss": "pretraining-next-token",
            "log-probability": "20-token-probability-log-probability",
            "benchmark saturation": "29-benchmark-mmlu-humaneval-gsm8k",
            "beams": "19-beam-search",
        }
        for language in ("ru", "en", "es", "ko", "zh"):
            self.page.goto(f"{self.base}/{language}/book.html")
            for term, section in terms.items():
                with self.subTest(language=language, term=term):
                    self.page.locator("#documentationSearch").fill(term)
                    scope = self.page.locator(f'[id="{section}"]').locator("..")
                    expect(scope.locator("mark.search-highlight").first).to_be_visible()

    def test_search_keeps_experiment_conditions_and_tracing_guidance_reachable(self):
        page = self.page
        search = page.locator("#documentationSearch")
        for language in ("ru", "en", "es", "ko", "zh"):
            with self.subTest(language=language):
                page.goto(f"{self.base}/{language}/book.html")
                search.fill("can_be_used")
                rule = page.locator('[id="1-llm"]').locator("..")
                expect(rule.locator("mark.search-highlight").first).to_be_visible()
                for value in ("YES", "NO", "True", "False"):
                    self.assertIn(value, rule.inner_text())
                search.fill("n_ctx_slot")
                slots = page.locator('[id="81"]').locator("..")
                expect(slots.locator("table mark.search-highlight")).to_be_visible()
                self.assertIn("--ctx-size 8192 --parallel 2", slots.inner_text())
                self.assertIn("8642541", slots.inner_text())
                search.fill("OpenTelemetry")
                trace = page.locator("#observability-trace").locator("..")
                expect(trace.locator("mark.search-highlight").first).to_be_visible()
                trace.locator('a[href="#langsmith-data"]').click()
                for flag in ("LANGSMITH_HIDE_INPUTS=true", "LANGSMITH_HIDE_OUTPUTS=true"):
                    expect(trace.get_by_text(flag, exact=True)).to_be_visible()

    def test_research_link_leaves_book_open_at_the_original_section(self):
        article = "https://aclanthology.org/2024.tacl-1.9/"
        self.page.context.route(article, lambda route: route.fulfill(body="Test article"))
        for language in ("ru", "en", "es", "ko", "zh"):
            url = f"{self.base}/{language}/book.html#54-lost-in-middle"
            self.page.goto(url)
            with self.page.expect_popup() as popup:
                self.page.locator(f'#app a[href="{article}"]').first.click()
            popup.value.wait_for_url(article)
            self.assertTrue(popup.value.evaluate("window.opener === null"))
            self.assertEqual(self.page.url, url)
            popup.value.close()

    def test_entity_labels_in_lessons_and_quizzes(self):
        for language in ("ru", "en", "es", "ko", "zh"):
            with self.subTest(language=language):
                self.page.goto(f"{self.base}/{language}/book.html#agent-reverse-review")
                lesson = self.page.locator("#agent-reverse-review").locator("..")
                example = lesson.locator("p").filter(has_text="10:01")
                self.assertEqual(set(example.locator("code").all_text_contents()), {"A", "B"})

                self.page.locator("#i").locator("..").locator(
                    ":scope > .knowledge-panel .knowledge-action").click()
                dialog = self.page.locator("#knowledgeDialog")
                question = dialog.locator('fieldset[data-ref="mask-future.1-v2"]')
                self.assertEqual(question.locator("legend code").all_text_contents()[:4], list("ABCD"))
                option = question.locator('label:has(input[value="0"])')
                expect(option.locator("code")).to_have_text("A")
                option.locator("code").click()
                dialog.locator('button[type="submit"]').click()
                expect(question.locator(".knowledge-help code").first).to_have_text("D")
                self.assertNotIn("`", question.text_content())

    def test_adjacent_checks_have_distinct_questions_in_reading_order(self):
        for language in ("ru", "en", "es", "ko", "zh"):
            self.page.goto(f"{self.base}/{language}/book.html")
            # A parent section's quiz follows its children in the rendered book.
            checks = self.page.evaluate("""() => {
                const {sections, questions} = JSON.parse(document.getElementById("knowledgeBank").textContent);
                return Array.from(document.querySelectorAll("#app .knowledge-panel"), panel => {
                    const id = panel.parentElement.querySelector("h1,h2,h3,h4,h5,h6").id;
                    return [id, sections[id].map(ref => questions[ref].prompt),
                            panel.closest('article').dataset.track];
                });
            }""")
            self.assertGreater(len(checks), 1)
            for path in ("full", "core"):
                route = [(id_, prompts) for id_, prompts, track in checks
                         if path == "full" or track == path]
                self.assertGreater(len(route), 1)
                for (left, first), (right, second) in zip(route, route[1:]):
                    with self.subTest(lang=language, path=path, left=left, right=right):
                        self.assertFalse(set(first).intersection(second))

    def test_short_subsections_share_a_check_without_stacking_three_forms(self):
        for language in ("ru", "en", "es", "ko", "zh"):
            self.page.goto(f"{self.base}/{language}/book.html")
            issues = self.page.evaluate("""() => {
                const issues = [];
                for (const article of document.querySelectorAll('#app article')) {
                    if (article.firstElementChild.id === '-') continue;
                    if (!article.querySelector(':scope > .knowledge-panel'))
                        issues.push(article.firstElementChild.id);
                    let consecutive = 0;
                    for (const block of article.querySelectorAll('.doc-block, .knowledge-panel')) {
                        if (block.matches('.knowledge-panel')) {
                            if (++consecutive > 2) issues.push(block.parentElement.firstElementChild.id);
                        } else if (block.innerText.trim()) consecutive = 0;
                    }
                }
                return issues;
            }""")
            self.assertEqual(issues, [])
            group = self.page.locator('[id="24-min-p"]').locator("..")
            expect(group.locator(".knowledge-panel")).to_have_count(1)
            group.locator(".knowledge-action").click()
            expect(self.page.locator("#knowledgeDialog fieldset")).to_have_count(3)

    def test_consolidated_checks_restore_previous_results_and_show_edition_progress(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html")
        page.evaluate("""() => {
            const prefix = 'prompt-and-agent-engineering:knowledge:v1:';
            const save = (id, answers) => localStorage.setItem(prefix + id,
                JSON.stringify({passed: true, answers, totalMistakes: 1}));
            save('_4', {'minp.1': [1], 'minp.2': [1, 2, 3]});
            save('24-min-p', {'minp-cutoff.1': [0], 'minp-flat.1': [2], 'minp-tune.1': [3]});
            save('eval-statistics', {'bootstrap.1-v2': [0, 1], 'bootstrap.2-v2': [2], 'difference.2': [4]});
            localStorage.setItem(prefix + 'agent-spec', JSON.stringify({
                answers: {'spec-acceptance-case.1-v2': [0]}, graded: ['spec-acceptance-case.1-v2']}));
        }""")
        for language, summary in (
                ("ru", "Тем изучено: 2 из {total}"), ("en", "Topics completed: 2 of {total}"),
                ("es", "Temas completados: 2 de {total}"), ("ko", "완료한 주제 2/{total}개"),
                ("zh", "已完成 2/{total} 个主题")):
            page.goto(f"{self.base}/{language}/book.html")
            total = page.locator(".knowledge-panel").count()
            expect(page.locator(".progress-count")).to_have_text(summary.format(total=total))
            self.assertEqual(page.locator("#learningProgress progress").evaluate("bar => bar.value"), 2)
            expect(page.locator("#mistakesTotal")).to_have_text("3")
            page.locator('[id="agent-spec"]').locator("..").locator(":scope > .knowledge-panel .knowledge-action").click()
            expect(page.locator("#knowledgeDialog input:checked")).to_have_count(0)
            expect(page.locator("#knowledgeDialog .knowledge-result[data-result]")).to_have_count(0)

    def test_task_routes_match_and_reach_their_sections(self):
        editions = []
        for language in ("ru", "en", "es", "ko", "zh"):
            self.page.goto(f"{self.base}/{language}/book.html")
            table = self.page.locator("#app article").first.locator("table").first
            routes = table.evaluate("""table => [...table.tBodies[0].rows].map(row =>
                [...row.cells[1].querySelectorAll('a')].map(link => {
                    const id = decodeURIComponent(link.hash.slice(1));
                    return document.getElementById(id)?.id;
                }))""")
            editions.append(routes)
            for route in routes:
                self.assertTrue(route)
                self.assertNotIn(None, route)
            self.assertIn(["agent-project-records", "agent-repo-instructions", "agent-session-warmup"], routes)
            self.assertIn(["agent-harness", "agent-action-permissions", "agent-harness-levels"], routes)
            growth = ["agent-harness-growth", "agent-harness-interfaces", "agent-harness-cost"]
            self.assertIn(growth, routes)
            for section in growth:
                self.assertEqual(self.page.locator(f'#app .concept-group a[href="#{section}"]').count(), 1)
            self.assertIn(["agent-feature-milestones", "agent-order-criteria", "agent-entropy-routine"], routes)
            self.assertIn(["agent-review-input", "agent-review-example", "agent-review-decision"], routes)
            self.assertIn(["agent-compact", "agent-compact-check"], routes)
            self.assertIn(["agent-docs-timing", "agent-docs-rules", "agent-docs-audit"], routes)
            self.assertIn(["agent-done-criteria", "agent-diminishing-returns", "agent-iteration-budget",
                           "agent-good-enough-rules"], routes)
            self.assertIn(["agent-growth-timing", "agent-growth-boundaries", "agent-growth-lab",
                           "agent-growth-migration"], routes)
        for edition in editions[1:]:
            self.assertEqual(edition, editions[0])

    def test_agent_map_fills_available_width_in_all_editions(self):
        page = self.page
        for language in ("ru", "en", "es", "ko", "zh"):
            page.goto(f"{self.base}/{language}/book.html#vi")
            catalog = page.locator("#app .topic-catalog")
            for width, stacked in ((1537, False), (320, True)):
                with self.subTest(language=language, width=width):
                    page.set_viewport_size({"width": width, "height": 900})
                    first, second = catalog.locator(".topic-column").evaluate_all(
                        "columns => columns.map(el => el.getBoundingClientRect().toJSON())"
                    )
                    self.assertAlmostEqual(first["width"], second["width"], delta=1)
                    if stacked:
                        self.assertGreaterEqual(second["top"], first["bottom"])
                    else:
                        self.assertAlmostEqual(first["top"], second["top"], delta=1)
                    header = catalog.locator(":scope > .admonition-title").bounding_box()
                    self.assertAlmostEqual(first["left"], header["x"], delta=1)
                    self.assertAlmostEqual(second["right"], header["x"] + header["width"], delta=1)
                    self.assertTrue(catalog.evaluate("el => el.scrollWidth <= el.clientWidth"))

    def test_agent_map_groups_keep_links_reachable_during_and_after_search(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html#vi")
        catalog = page.locator("#app .topic-catalog")
        groups = catalog.locator("details")
        targets = catalog.locator("a").evaluate_all("links => links.map(a => a.hash)")
        self.assertGreaterEqual(len(targets), 78)
        self.assertEqual(len(set(targets)), len(targets))
        for group in groups.all():
            count = group.locator("a").count()
            self.assertGreater(count, 0)
            expect(group.locator("summary")).to_have_attribute("data-count", str(count))
        button = catalog.locator(".topic-toggle-all")
        expect(button).to_have_text("Свернуть все")
        expect(catalog.locator("a:visible")).to_have_count(len(targets))
        button.click()
        expect(button).to_have_text("Развернуть все")
        expect(catalog.locator("details[open]")).to_have_count(0)
        button.click()
        expect(catalog.locator("a:visible")).to_have_count(len(targets))
        button.click()
        expect(catalog.locator("details[open]")).to_have_count(0)
        docs = catalog.locator('a[href="#agent-docs"]')
        groups.filter(has=page.locator('a[href="#agent-docs"]')).locator("summary").press("Enter")
        expect(docs).to_be_visible()
        search = page.locator("#documentationSearch")
        search.fill("избыточный код")
        expect(catalog.locator('a[href="#agent-growth-duplicates"]')).to_be_visible()
        expect(docs).to_be_hidden()
        search.press("Escape")
        expect(docs).to_be_visible()
        expect(catalog.locator("details[open]")).to_have_count(1)
        docs.click()
        expect(page).to_have_url(f"{self.base}/ru/book.html#agent-docs")

    def test_corrected_ui_example_starts_open_and_search_restores_manual_collapse(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html#agent-ui-composition")
        example = page.locator("article:has(> #agent-ui-consistency) details")
        mockup = example.locator('[role="img"]')
        expect(mockup).to_be_visible()
        example.locator("summary").press("Enter")
        expect(mockup).to_be_hidden()
        search = page.locator("#documentationSearch")
        search.fill("Это название уже занято")
        expect(mockup.locator("mark.search-highlight")).to_be_visible()
        search.press("Escape")
        expect(mockup).to_be_hidden()
        example.locator("summary").click()
        expect(mockup).to_be_visible()

    def test_codebase_growth_route_quizzes_and_language_switch(self):
        page = self.page
        url = f"{self.base}/ru/book.html#agent-growth-lab"
        page.goto(url)
        chapter = page.locator("article:has(> #agent-codebase-growth)")
        expect(chapter.locator(".chapter-previous")).to_have_attribute("href", "#agent-cross-review")
        expect(chapter.locator(".chapter-next")).to_have_attribute("href", "#agent-skills")
        page.locator("#documentationSearch").fill("стоимость самого переноса")
        expect(chapter.locator("mark.search-highlight").first).to_be_visible()
        page.locator("#documentationSearch").press("Escape")
        expect(chapter.locator(".knowledge-panel:visible")).to_have_count(9)
        # Choose by content, independently of the answer keys and randomized display order.
        answers = [
            (["Изменить подпись"], ["на том же ролике"]),
            (["3 из 4"], ["Сгруппировать коммиты", "Проследить, где сейчас каждый пакет"]),
            (["Два запуска одного задания, две попытки библиотеки в первом"], ["Форма предупреждает"]),
            (["Передавать период и валюту"], ["Запрашивает ли выгрузка"]),
            (["4 изменения"], ["Объединить разбор переданной строки"]),
            (["Преобразовывать версию 1 при чтении"], ["Сверить внешние расписания"]),
            (["Старые потребители примут", "прочитают ранее записанные события"],
             ["восстановить отчёты из исходных событий"]),
            (["Сравнить текущие места чтения"], ["с разными значениями параметра"]),
            (["Сравнить время от начала задач до выпуска"], ["Какие версии клиентов"]),
        ]
        dialog = page.locator("#knowledgeDialog")
        for panel, choices in zip(chapter.locator(".knowledge-panel").all(), answers, strict=True):
            panel.locator(".knowledge-action").click()
            for field, texts in zip(dialog.locator("fieldset").all(), choices, strict=True):
                for text in texts:
                    field.locator("label").filter(has_text=text).locator("input").check()
            dialog.locator('[type="submit"]').click()
            expect(dialog).to_be_hidden()
        page.reload()
        expect(chapter.locator(".topic-learned")).to_have_count(9)
        page.locator('a.edition-link[hreflang="en"]').click()
        page.wait_for_url("**/en/book.html#agent-growth-lab")
        expect(page.locator("#agent-growth-lab")).to_be_visible()
        expect(chapter.locator(".topic-learned")).to_have_count(9)
        self.assertEqual(page.locator("#learningProgress progress").evaluate("bar => bar.value"), 9)
        page.locator('a.edition-link[hreflang="ru"]').click()
        page.wait_for_url(url)
        expect(chapter.locator(".topic-learned")).to_have_count(9)

    def test_topic_links_keep_the_same_section_in_every_edition(self):
        page = self.page
        local = json.loads((DIST.parent / "book/ru/quiz-sections.json").read_text(encoding="utf-8"))
        languages = ("ru", "en", "es", "ko", "zh")
        for source in languages:
            page.goto(f"{self.base}/{source}/book.html")
            for section in local:
                with self.subTest(source=source, section=section):
                    page.goto(f"{self.base}/{source}/book.html#{section}")
                    heading = page.locator(f'#{section}')
                    expect(heading).to_be_visible()
                    fallback = heading.get_attribute("data-edition-fallback") or heading.locator(
                        "xpath=ancestor::article/h1").get_attribute("data-edition-fallback")
                    self.assertIn(fallback, SHARED_SECTIONS)
                    for language in languages:
                        if language == source:
                            continue
                        link = page.locator(f'a.edition-link[hreflang="{language}"]')
                        expect(link).to_have_attribute("href", f"{self.base}/{language}/book.html#{section}")
        page.goto(f"{self.base}/en/book.html#agent-spec-challenge")
        page.locator('a.edition-link[hreflang="es"]').click()
        page.wait_for_url("**/es/book.html#agent-spec-challenge")
        expect(page.locator("#agent-spec-challenge")).to_be_visible()

    def test_growth_quiz_revision_preserves_credit_without_prefilling_old_choices(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html#agent-growth-lab")
        page.evaluate("""() => {
            const prefix = 'prompt-and-agent-engineering:knowledge:v1:';
            localStorage.setItem(prefix + 'agent-growth-lab', JSON.stringify({
                passed: true, answers: {'growth-lab.1': [0], 'growth-lab.2': [2]}
            }));
            localStorage.setItem(prefix + 'agent-growth-timing', JSON.stringify({
                answers: {'growth-timing.1': [1]}, graded: ['growth-timing.1']
            }));
        }""")
        page.reload()
        expect(page.locator("#agent-growth-lab.topic-learned")).to_have_count(1)
        page.locator('section:has(> #agent-growth-timing) > .knowledge-panel .knowledge-action').click()
        expect(page.locator("#knowledgeDialog input:checked")).to_have_count(0)

    def test_diagrams_match_across_editions_and_fit_the_reading_column(self):
        self.page.set_viewport_size({"width": 1280, "height": 800})
        editions = []
        for language in ("ru", "en", "es", "ko", "zh"):
            self.page.goto(f"{self.base}/{language}/book.html")
            diagrams = self.page.locator("#app pre.ascii-diagram").evaluate_all("""blocks =>
                blocks.map(pre => {
                    const code = pre.querySelector('code[role="img"]');
                    return {
                        section: pre.closest('section, article').firstElementChild.id,
                        description: code?.getAttribute('aria-label')?.trim(),
                        fits: !!code && pre.clientWidth > 0 && pre.scrollWidth <= pre.clientWidth
                            && code.scrollWidth <= code.clientWidth
                    };
                })""")
            self.assertTrue(diagrams)
            for diagram in diagrams:
                with self.subTest(language=language, section=diagram["section"]):
                    self.assertTrue(diagram.get("description"))
                    self.assertTrue(diagram["fits"])
            sections = [diagram["section"] for diagram in diagrams]
            self.assertIn("agent-trace-behavior", sections)
            self.assertIn("agent-compact", sections)
            self.assertIn("agent-docs-timing", sections)
            self.assertIn("agent-improvement-loop", sections)
            self.assertEqual(sections.count("agent-diminishing-returns"), 2)
            self.assertIn("agent-quality-gates", sections)
            self.assertIn("agent-iteration-budget", sections)
            self.assertIn("agent-growth-boundaries", sections)
            self.assertIn("agent-growth-migration", sections)
            editions.append(sections)
        for edition in editions[1:]:
            self.assertEqual(edition, editions[0])

    def test_topic_notes_keep_icons_and_explanations_during_search(self):
        page = self.page
        samples = {
            "principle": "agent-repo-instructions",
            "result-check": "agent-portable-workflow",
            "analogy": "11-context-window",
            "use-cases": "10-kv-cache",
            "distinction": "37-prompt-caching",
            "misconception": "38-hallucination",
        }
        titles = {
            "ru": ("Инженерный принцип", "Как проверить результат", "Бытовая аналогия",
                   "Когда вам это пригодится", "С чем легко перепутать", "Распространённое заблуждение"),
            "en": ("Engineering principle", "How to verify the result", "Everyday analogy",
                   "When this helps", "Commonly confused terms", "Common misconception"),
            "es": ("Principio de ingeniería", "Cómo comprobar el resultado", "Analogía cotidiana",
                   "Cuándo te será útil", "Conceptos que suelen confundirse", "Error frecuente"),
            "ko": ("엔지니어링 원칙", "결과 확인 방법", "일상 속 비유",
                   "이럴 때 유용합니다", "혼동하기 쉬운 개념", "흔한 오해"),
            "zh": ("工程原则", "如何验证结果", "生活中的类比", "什么时候用得上", "容易混淆的概念", "常见误解"),
        }
        baseline = None
        for language, labels in titles.items():
            page.goto(f"{self.base}/{language}/book.html#10-kv-cache")
            # Compare the section, kind, order and list length of every translated note.
            layout = page.locator("#app .use-cases, #app .distinction, #app .misconception").evaluate_all(
                """boxes => boxes.map(box => [
                    box.parentElement.firstElementChild.id, box.className, box.querySelectorAll('li').length
                ])"""
            )
            if baseline is None:
                baseline = layout
            self.assertEqual(layout, baseline, language)
            search = page.locator("#documentationSearch")
            icons = set()
            for (kind, section), title in zip(samples.items(), labels, strict=True):
                with self.subTest(language=language, kind=kind):
                    boxes = page.locator(f"#app .admonition.{kind}")
                    self.assertGreater(boxes.count(), 0)
                    self.assertEqual(boxes.locator(".admonition-title").all_text_contents(),
                                     [title] * boxes.count())
                    has_list = kind in {"use-cases", "distinction"}
                    body = "ul > li" if has_list else "p:not(.admonition-title)"
                    counts = boxes.evaluate_all(
                        "(boxes, selector) => boxes.map(box => box.querySelectorAll(selector).length)", body
                    )
                    if kind == "misconception":
                        # Keep each quoted claim with a single explanation, even in search results.
                        self.assertEqual(counts, [2] * len(counts))
                    else:
                        self.assertGreaterEqual(min(counts), 2 if has_list else 1)
                    self.assertTrue(boxes.evaluate_all(
                        "boxes => boxes.every(box => box.scrollWidth <= box.clientWidth)"
                    ))
                    sample = page.locator(f'[id="{section}"]').locator("..").locator(f".{kind}")
                    search.fill(title)
                    heading = sample.locator(".admonition-title")
                    expect(heading.locator("mark.search-highlight")).to_be_visible()
                    expect(sample.locator(body).last).to_be_visible()
                    icon = heading.evaluate("el => getComputedStyle(el, '::before').maskImage")
                    self.assertIn("data:image/svg+xml", icon)
                    if kind == "result-check":
                        self.assertTrue(heading.evaluate("""el =>
                            getComputedStyle(el, '::before').backgroundColor ===
                            getComputedStyle(el.parentElement).color"""))
                    icons.add(icon)
                    search.clear()
                    expect(page.locator("body.search-active")).to_have_count(0)
            self.assertEqual(len(icons), len(samples), language)

    def test_agent_principles_lead_to_practice_and_checks_in_all_editions(self):
        baseline = None
        for language in ("ru", "en", "es", "ko", "zh"):
            self.page.goto(f"{self.base}/{language}/book.html")
            chapters = self.page.locator('article[data-path^="chapters/agent-development/"]')
            self.assertGreater(chapters.count(), 0)
            # A chapter can introduce its first exercise. Each leaf section
            # still needs its own result check, even if all editions omit it.
            uncovered = chapters.locator('.doc-section').evaluate_all("""sections => sections
                .filter(s => !s.querySelector(':scope > .doc-section, :scope > .result-check'))
                .map(s => s.firstElementChild.id)""")
            self.assertEqual(uncovered, [], language)
            layout = chapters.evaluate_all("""articles => articles.map(article => {
                const steps = [...article.querySelectorAll('.principle, .result-check, .knowledge-panel')];
                return steps.flatMap((step, index) => {
                    if (step.matches('.knowledge-panel')) return [];
                    const next = steps[index + 1];
                    const section = step.parentElement.firstElementChild.id;
                    if (step.matches('.result-check')) {
                        return [[section, 'check', next?.matches('.knowledge-panel')]];
                    }
                    const hasExample = next && [...article.querySelectorAll('.doc-block')].some(block =>
                        (step.compareDocumentPosition(block) & Node.DOCUMENT_POSITION_FOLLOWING) &&
                        (block.compareDocumentPosition(next) & Node.DOCUMENT_POSITION_FOLLOWING));
                    return [[section, 'principle', !!step.querySelector('strong') &&
                        !!next?.matches('.result-check') && hasExample]];
                });
            })""")
            for chapter in layout:
                self.assertTrue(chapter, language)
                self.assertEqual([kind for _, kind, _ in chapter], ["principle", "check"] * (len(chapter) // 2))
                for section, _, valid in chapter:
                    self.assertTrue(valid, (language, section))
            if baseline is None:
                baseline = layout
            self.assertEqual(layout, baseline, language)

    def test_reading_paths_and_chapter_navigation(self):
        editions = []
        for language in ("ru", "en", "es", "ko", "zh"):
            page = self.page
            page.goto(f"{self.base}/{language}/book.html")
            headings = page.locator("#app h1, #app h2, #app h3").evaluate_all(
                "elements => elements.map(el => el.id)"
            )
            contents = page.locator("#navigation a").evaluate_all(
                "links => links.map(link => decodeURIComponent(link.hash.slice(1)))"
            )
            self.assertEqual(contents, headings)
            chapters = page.evaluate("""() => [...document.querySelectorAll('#app article')].map(a => ({
                id: a.firstElementChild.id, track: a.dataset.track,
                footer: a.lastElementChild.matches('nav.chapter-nav'),
                links: [...a.querySelectorAll('.chapter-nav a')].map(link => link.hash.slice(1)),
                analogies: [...a.querySelectorAll('.analogy')].map(box =>
                    box.closest('section, article').firstElementChild.id)
            }))""")
            editions.append([(c["id"], c["track"], c["analogies"]) for c in chapters])
            ids = [chapter["id"] for chapter in chapters]
            for i, chapter in enumerate(chapters):
                with self.subTest(language=language, chapter=chapter["id"]):
                    self.assertTrue(chapter["footer"])
                    expected = [ids[i - 1]] if i else []
                    expected.append(ids[(i + 1) % len(ids)])
                    if i + 1 < len(ids) and chapters[i + 1]["track"] != "core":
                        expected.append(next(c["id"] for c in chapters[i + 2:] if c["track"] == "core"))
                    self.assertEqual(chapter["links"], expected)

            steps = ["task-acceptance", "eval-paired-holdout", "rag-evidence",
                     "greedy-sampling", "11-temperature00-top_k1-grammar"]
            guide = page.locator("#app article").first.locator("ol a")
            self.assertEqual(guide.evaluate_all("links => links.map(a => a.hash.slice(1))"), steps)
            guide.first.click()
            for step, target in zip(steps, steps[1:] + ["i"]):
                page.wait_for_url(f"**/book.html#{step}")
                section = page.locator(f'[id="{step}"]').locator("..")
                section.locator(f':scope > p a[href="#{target}"]').last.click()
            page.wait_for_url("**/book.html#i")
            page.locator('#documentationSearch').fill("agent-development/01-agent-loop.md")
            expect(page.locator("#app article:visible")).to_have_count(1)
            expect(page.locator("#agent-development")).to_be_visible()
        for edition in editions[1:]:
            self.assertEqual(edition, editions[0])

    def test_leaderboards_dialog_in_all_editions(self):
        page = self.page
        expected_urls = [line.split("]: ", 1)[1] for line in
                         (DIST.parent / "book" / "leaderboard-links.md").read_text().splitlines()]
        for lang, width, label in (("ru", 360, "Лидерборды"), ("en", 1366, "Leaderboards"),
                                   ("es", 1366, "Clasificaciones"), ("ko", 1366, "리더보드"), ("zh", 1366, "排行榜")):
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
                expect(dialog.locator("details[open]")).to_have_count(topics.count())
                topics.nth(1).locator("summary").click()
                expect(topics.nth(1).locator("ul")).to_be_hidden()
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

    def test_trends_opens_monthly_language_links_in_all_editions(self):
        languages = ["TypeScript", "Python", "JavaScript", "Java", "C#", "Shell", "PHP"]
        for lang, label, width in (("ru", "Тренды", 320), ("en", "Trends", 1280),
                                   ("es", "Tendencias", 1366), ("ko", "인기 프로젝트", 1366), ("zh", "热门项目", 1366)):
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
        for language, width, phrase in (("ru", 360, "в этом браузере"), ("en", 1280, "in this browser"),
                                        ("es", 1366, "en este navegador"), ("ko", 1366, "이 브라우저에"), ("zh", 1366, "此浏览器")):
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
        page.locator('a.edition-link[hreflang="en"]').click()
        page.wait_for_url("**/en/book.html*")
        self.assertEqual(panel.locator("strong:visible").inner_text(), "Learned")
        en_total = page.locator(".knowledge-panel").count()
        self.assertIn(f"Topics completed: 1 of {en_total}", progress.inner_text())
        self.assertEqual(page.locator(".knowledge-panel > strong:visible").count(), 1)

        for language, learned in (("es", "Completado"), ("ko", "학습 완료"), ("zh", "已掌握")):
            page.locator(f'a.edition-link[hreflang="{language}"]').click()
            page.wait_for_url(f"**/{language}/book.html*")
            expect(panel.locator("strong:visible")).to_have_text(learned)
            expect(page.locator(".knowledge-panel > strong:visible")).to_have_count(1)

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

    def test_moderation_quizzes_keep_credit_and_ignore_old_label_choices(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html")
        page.evaluate("""() => {
            const prefix = 'prompt-and-agent-engineering:knowledge:v1:';
            const save = (id, answers) => localStorage.setItem(prefix + id,
                JSON.stringify({passed: true, answers}));
            save('2', {'factor-pair.1': [1], 'factorial.2': [1, 2], 'classification-error.1': [0],
                'factorial-inference.1-v2': [0], 'factorial-inference.2-v2': [2]});
            save('6_1', {'classification-error.1': [0], 'classification-error.2': [2],
                'parse-before-score.1': [2], 'classification-error.3': [1]});
            save('11_1', {'decision-table.1': [0], 'unknown-type.1': [1],
                'classification-contract.1-v2': [0], 'classification-contract.2-v2': [1]});
            save('14-', {'reproduce.1-v2': [0, 1], 'release-checklist-case.1-v2': [0],
                'classification-error.2': [2]});
        }""")
        for language in ("ru", "en", "es", "ko", "zh"):
            page.goto(f"{self.base}/{language}/book.html")
            for section in ("2", "6_1", "11_1", "14-"):
                expect(page.locator(f'[id="{section}"].topic-learned')).to_have_count(1)
        page.evaluate("""() => localStorage.setItem('prompt-and-agent-engineering:knowledge:v1:2',
            JSON.stringify({answers: {'factorial-inference.2-v2': [2], 'factor-pair.1': [1]},
                graded: ['factorial-inference.2-v2']}))""")
        page.reload()
        page.locator('[id="2"]').locator("..").locator(":scope > .knowledge-panel .knowledge-action").click()
        dialog = page.locator("#knowledgeDialog")
        expect(dialog.locator('[data-ref="factorial-inference.2-v3"] input:checked')).to_have_count(0)
        expect(dialog.locator('[data-ref="factor-pair.1"] input:checked')).to_have_count(1)

    def test_local_quiz_revision_drops_old_drafts_and_shares_matching_editions(self):
        page = self.page
        page.goto(f"{self.base}/ru/book.html#agent-method-fit")
        page.evaluate("""() => {
            const prefix = 'prompt-and-agent-engineering:knowledge:v1:';
            localStorage.setItem(prefix + 'agent-methods', JSON.stringify({
                passed: true, answers: {'method.1-v2': [1], 'method-unknown-case.1-v2': [0]}
            }));
            localStorage.setItem(prefix + 'agent-method-fit', JSON.stringify({
                answers: {'method.1-v2': [0]}, graded: ['method.1-v2'],
                previousChoices: {'method.1-v2': '0'}, totalMistakes: 1
            }));
        }""")
        page.reload()
        expect(page.locator("#agent-methods.topic-learned")).to_have_count(1)
        panel = page.locator('#agent-method-fit').locator('..').locator(':scope > .knowledge-panel')
        dialog = page.locator('#knowledgeDialog')
        panel.locator('.knowledge-action').click()
        expect(dialog.locator('input:checked, .knowledge-result[data-result]')).to_have_count(0)
        dialog.locator('fieldset').first.locator('input[value="0"]').check()
        dialog.locator('[type="submit"]').click()
        expect(page.locator('#mistakesTotal')).to_have_text("2")
        page.reload()
        panel.locator('.knowledge-action').click()
        expect(dialog.locator('input:checked')).to_have_count(1)
        expect(dialog.locator('.knowledge-result[data-result="incorrect"]')).to_have_count(1)
        dialog.locator('[type="submit"]').click()
        expect(page.locator('#mistakesTotal')).to_have_text("2")
        for language in ("en", "es", "ko", "zh"):
            page.goto(f"{self.base}/{language}/book.html#agent-method-fit")
            panel.locator('.knowledge-action').click()
            expect(dialog.locator('input:checked')).to_have_count(1)
            expect(dialog.locator('.knowledge-result[data-result="incorrect"]')).to_have_count(1)
        page.goto(f"{self.base}/ru/book.html#agent-method-fit")
        panel.locator('.knowledge-action').click()
        for field, answer in zip(dialog.locator("fieldset").all(), [1, 2, 0], strict=True):
            field.locator(f'input[value="{answer}"]').check()
        dialog.locator('[type="submit"]').click()
        expect(dialog).to_be_hidden()
        page.goto(f"{self.base}/en/book.html#agent-method-fit")
        expect(page.locator("#agent-method-fit.topic-learned")).to_have_count(1)
        expect(page.locator("#mistakesTotal")).to_have_text("2")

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

    def test_trainer_confirmation_reset_and_restore_across_editions(self):
        page = self.page
        page.set_viewport_size({"width": 1366, "height": 768})
        page.goto(f"{self.base}/ru/book.html")
        page.evaluate("""() => {
            const prefix = 'prompt-and-agent-engineering:knowledge:v1:';
            const {sections, questions} = JSON.parse(document.getElementById('knowledgeBank').textContent);
            const answers = Object.fromEntries(sections.i.map(ref => [ref, questions[ref].answers]));
            localStorage.setItem(prefix + 'i', JSON.stringify({passed: true, answers, totalMistakes: 2}));
            localStorage.setItem(prefix + '-', JSON.stringify({mistakes: 1}));
            localStorage.setItem(prefix + '2-token-subword', JSON.stringify({cooldownUntil: Date.now() + 60000}));
            localStorage.setItem('theme', 'light');
            localStorage.setItem('prompt-and-agent-engineering:practice:agent-entropy-routine', 'regular');
        }""")
        page.reload()
        total = page.locator(".knowledge-panel").count()
        progress = page.locator("#learningProgress")
        toggle = page.get_by_role("button", name="Отключить тренажер")
        self.assertGreater(toggle.bounding_box()["x"], progress.bounding_box()["x"])
        self.assertLess(toggle.bounding_box()["y"], progress.bounding_box()["y"] + progress.bounding_box()["height"])
        before = page.evaluate("({...localStorage})")
        confirmation = page.get_by_role("dialog", name="Отключить тренажер?")
        cancel = confirmation.get_by_role("button", name="Отмена")
        for action in ("Отмена", "Закрыть", "Escape"):
            toggle.click()
            expect(confirmation).to_be_visible()
            expect(confirmation).to_contain_text("Проверки знаний скроются.")
            expect(confirmation).to_contain_text("сохранённые ответы и статистика ошибок")
            expect(confirmation).to_contain_text("Восстановить прогресс будет нельзя")
            expect(cancel).to_be_focused()
            if action == "Escape":
                page.keyboard.press("Escape")
            else:
                confirmation.get_by_role("button", name=action).click()
            expect(confirmation).to_be_hidden()
            expect(toggle).to_be_focused()
            self.assertEqual(page.evaluate("({...localStorage})"), before)
        expect(progress).to_contain_text(f"Тем изучено: 1 из {total}")
        expect(page.locator("#mistakesTotal")).to_have_text("6")
        expect(page.locator(".knowledge-panel:visible")).to_have_count(total)

        en = page.context.new_page()
        en.goto(f"{self.base}/en/book.html")
        quiz = en.locator('section:has(> [id="1-transformer"]) > .knowledge-panel > button.knowledge-action')
        quiz.click()
        en.locator("#knowledgeDialog input").first.check()
        page.wait_for_function("localStorage.getItem('prompt-and-agent-engineering:knowledge:v1:1-transformer')")
        toggle.click()
        confirmation.get_by_role("button", name="Отключить и сбросить прогресс").click()
        expect(confirmation).to_be_hidden()
        for tab, label in ((page, "Включить тренажер"), (en, "Turn on knowledge checks")):
            expect(tab.get_by_role("button", name=label)).to_be_visible()
            expect(tab.locator("#learningProgress")).to_be_hidden()
            expect(tab.locator("#knowledgeDialog")).to_be_hidden()
            expect(tab.locator(".knowledge-panel:visible, .topic-learned")).to_have_count(0)
            expect(tab.locator("#mistakesTotal")).to_have_text("0")
            tab.reload()
            expect(tab.get_by_role("button", name=label)).to_be_visible()
            expect(tab.locator(".knowledge-panel:visible")).to_have_count(0)

        en.get_by_role("button", name="Turn on knowledge checks").click()
        expect(toggle).to_be_visible()
        self.assertEqual(page.evaluate("({...localStorage})"), {
            "theme": "light", "prompt-and-agent-engineering:practice:agent-entropy-routine": "regular",
        })
        page.reload()
        expect(progress).to_contain_text(f"Тем изучено: 0 из {total}")
        expect(page.locator("#mistakesTotal")).to_have_text("0")
        expect(page.locator(".knowledge-panel .knowledge-action:visible:enabled")).to_have_count(total)
        quiz.click()
        expect(en.locator("#knowledgeDialog input:checked")).to_have_count(0)

    def test_trainer_works_for_current_page_without_storage(self):
        page = self.page
        page.add_init_script("""Object.defineProperty(window, 'localStorage', {
            get() { throw new DOMException('Storage blocked', 'SecurityError'); }
        })""")
        page.goto(f"{self.base}/en/book.html")
        quiz = page.locator(".knowledge-panel .knowledge-action").first
        quiz.click()
        page.locator("#knowledgeDialog input").first.check()
        page.keyboard.press("Escape")
        page.get_by_role("button", name="Turn off knowledge checks").click()
        confirmation = page.get_by_role("dialog", name="Turn off knowledge checks?")
        expect(confirmation.get_by_role("button", name="Cancel")).to_be_focused()
        confirmation.get_by_role("button", name="Turn off and reset progress").click()
        expect(quiz).to_be_hidden()
        page.get_by_role("button", name="Turn on knowledge checks").click()
        quiz.click()
        expect(page.locator("#knowledgeDialog input:checked")).to_have_count(0)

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
