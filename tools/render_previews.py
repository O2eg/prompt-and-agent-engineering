"""Refresh the static sharing cards and README screenshots using Playwright Chromium."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
# Break the actual title on word boundaries appropriate to the language.
BREAKS = {
    "en": (" and", " Development"),
    "ru": (" и ", " разработка"),
    "es": (" y ", " software"),
    "ko": (" 에이전트를", " 소프트웨어"),
    "zh": ("智能体",),
}


def cover(page, lang):
    labels = json.loads((ROOT / "book" / lang / "ui.json").read_text(encoding="utf-8"))
    title = labels["book_title"]
    for start in BREAKS[lang]:
        title = title.replace(start, "\n" + start.lstrip(), 1)
    page.set_viewport_size({"width": 1200, "height": 630})
    page.goto((ROOT / "book/theme/cover.html").as_uri())
    page.evaluate("""([lang, label, title]) => {
        document.documentElement.lang = lang;
        document.querySelector("header span").textContent = label;
        document.querySelector("h1").textContent = title;
        return document.fonts.ready;
    }""", [lang, labels["cover_label"], title])
    heading = page.locator("h1").bounding_box()
    if heading["width"] > 655 or heading["height"] > 245:
        raise ValueError(f"{lang}: cover title overlaps illustration or caption")
    page.screenshot(path=ROOT / f"dist/images/book-{lang}.jpg", quality=96)


def reader_screenshot(page, lang):
    width = 1440
    page.set_viewport_size({"width": width, "height": 960})
    page.goto((ROOT / f"dist/{lang}/book.html").as_uri())
    catalog = page.locator('.topic-catalog:has(a[href="#agent-loop"])')
    catalog.locator("details[open]").first.wait_for()
    page.evaluate("document.fonts.ready")
    catalog.evaluate("el => window.scrollBy(0, el.getBoundingClientRect().top - 10)")
    # Include the planning, skills, coverage and review groups in full.
    next_link = catalog.locator('a[href="#agent-ui-consistency"]').bounding_box()
    height = int(next_link["y"]) - 2
    if height > page.locator(".search-panel").bounding_box()["y"]:
        raise ValueError(f"{lang}: search bar overlaps the topic map")
    # Center the active map entry, aligning both edges with gaps between sidebar links.
    page.locator('#navigation a.active[href="#vi"]').evaluate("""(active, height) => {
        const nav = active.closest('#navigation');
        const top = nav.getBoundingClientRect().top;
        const span = height - top;
        const target = active.getBoundingClientRect().top - span / 2;
        const starts = [...nav.querySelectorAll('a')].map(a => a.getBoundingClientRect().top);
        const first = starts.filter(y => starts.some(end => Math.abs(end - y - span) < 4))
            .sort((a, b) => Math.abs(a - target) - Math.abs(b - target))[0];
        nav.scrollTop += (first ?? target) - top;
    }""", height)
    page.screenshot(path=ROOT / f"docs/screenshots/reader-{lang}.png", clip={
        "x": 0, "y": 0, "width": width, "height": height,
    })


def screenshots(page, lang):
    reader_screenshot(page, lang)
    page.set_viewport_size({"width": 1366, "height": 1400})
    panel = page.locator("#agent-cycle-harness").locator("..").locator(":scope > .knowledge-panel")
    panel.locator(".knowledge-action").click()
    dialog = page.locator("#knowledgeDialog")
    # Use the normal submission and review flow. The order of options is shuffled.
    dialog.evaluate("""dialog => {
        const {questions} = JSON.parse(document.getElementById("knowledgeBank").textContent);
        for (const field of dialog.querySelectorAll("fieldset")) {
            for (const index of questions[field.dataset.ref].answers)
                field.querySelector('input[value="' + index + '"]').click();
        }
    }""")
    dialog.locator("button[type=submit]").click()
    panel.locator(".knowledge-review").click()
    page.mouse.move(0, 0)
    if dialog.locator(".knowledge-questions").evaluate("el => el.scrollHeight > el.clientHeight + 1"):
        raise ValueError(f"{lang}: quiz is clipped")
    dialog.screenshot(path=ROOT / f"docs/screenshots/quiz-{lang}.png")


if __name__ == "__main__":
    with sync_playwright() as pw:
        # Keep the shuffled answers in the same order on subsequent captures.
        browser = pw.chromium.launch(args=["--js-flags=--random-seed=42"])
        for code in BREAKS:
            tab = browser.new_page(locale=code, timezone_id="UTC", reduced_motion="reduce")
            cover(tab, code)
            screenshots(tab, code)
            tab.close()
        browser.close()
