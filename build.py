"""Build a standalone HTML book for one language."""

import argparse
import base64
import json
import os
import re
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from string import Template
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote

import markdown
from markdown.extensions.toc import slugify_unicode


ROOT = Path(__file__).resolve().parent
BOOK = ROOT / "book"
THEME = BOOK / "theme"
VENDOR = THEME / "vendor"


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = set()
        self.headings = set()
        self.in_article = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article":
            self.in_article = True
        if self.in_article and tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            if not attrs.get("id"):
                raise ValueError("A textbook heading needs a stable section ID")
            self.headings.add(attrs["id"])
        if "id" in attrs:
            anchor = attrs["id"]
            if anchor in self.ids:
                raise ValueError(f"Повторяется id={anchor!r}")
            self.ids.add(anchor)
        href = attrs.get("href", "")
        if tag == "a" and href.startswith("#") and len(href) > 1:
            self.targets.add(unquote(href[1:]))

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_article = False


def load_quizzes(edition):
    sections = json.loads((BOOK / "quiz-sections.json").read_text(encoding="utf-8"))
    questions = {}
    for path in sorted((edition / "quizzes").glob("*.json")):
        for topic, group in json.loads(path.read_text(encoding="utf-8")).items():
            for number, item in enumerate(group["questions"], 1):
                ref = f"{topic}.{number}"
                if "revision" in item:
                    revision = item["revision"]
                    if type(revision) is not int or revision < 2:
                        raise ValueError(f"{path}: invalid revision for {ref}")
                    ref += f"-v{revision}"
                options = item.get("options", group["options"])
                if (not isinstance(options, list) or len(options) < 4
                        or not all(isinstance(s, str) and s.strip() for s in options)
                        or len(set(options)) != len(options)):
                    raise ValueError(f"{path}: invalid answer options for {ref}")
                answers = item["answers"]
                if (ref in questions or not item["prompt"].strip()
                        or not 0 < len(answers) < len(options)
                        or len(set(answers)) != len(answers)
                        or any(type(i) is not int or not 0 <= i < len(options) for i in answers)):
                    raise ValueError(f"{path}: invalid quiz question {ref}")
                questions[ref] = {**item, "options": options}
    for section, refs in sections.items():
        if refs is None:
            continue
        if not 2 <= len(refs) <= 5 or len(set(refs)) != len(refs) or set(refs) - questions.keys():
            raise ValueError(f"Invalid quiz for section {section}: {refs}")
    history = json.loads((BOOK / "quiz-history.json").read_text(encoding="utf-8"))
    return {"sections": sections, "questions": questions, "previousKeys": history}


def edition_switch(edition, output):
    dist = ROOT / "dist"
    current_output = output or dist / edition.name / "book.html"
    links = []
    manifests = sorted(BOOK.glob("*/order.txt"), key=lambda path: (path.parent.name != "ru", path.parent.name))
    for manifest in manifests:
        other = manifest.parent
        other_labels = json.loads((other / "ui.json").read_text(encoding="utf-8"))
        code = escape(other.name)
        name = escape(other_labels.get("language_name", other.name))
        if other == edition:
            links.append(
                f'<button type="button" lang="{code}" aria-current="true" '
                f'aria-label="{name}" title="{name}" disabled>{code.upper()}</button>'
            )
            continue
        target = dist / other.name / "book.html"
        href = quote(os.path.relpath(target, current_output.parent))
        links.append(
            f'<a class="edition-link" href="{href}" rel="alternate" hreflang="{code}" '
            f'lang="{code}" aria-label="{name}" title="{name}">{code.upper()}</a>'
        )
    return " ".join(links)


def build(language, output=None):
    edition = BOOK / language
    order = edition / "order.txt"
    if not order.is_file():
        raise ValueError(f"Для языка {language!r} не найден {order}")
    files = [
        edition / line.strip()
        for line in order.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not files or len(files) != len(set(files)):
        raise ValueError("order.txt пуст или содержит повторяющиеся главы")
    # Render together so cross-chapter reference links and heading IDs share one namespace.
    boundary = "<!--book:chapter-boundary-->"
    source = f"\n\n{boundary}\n\n".join(path.read_text(encoding="utf-8") for path in files)
    md = markdown.Markdown(
        extensions=["attr_list", "tables", "fenced_code", "admonition", "toc"],
        extension_configs={"toc": {"toc_depth": 3, "slugify": slugify_unicode}},
        output_format="html5",
    )
    rendered = md.convert(source).split(boundary)
    chapters = "\n".join(
        f'<article class="document markdown-body" data-path="{escape(path.relative_to(edition).as_posix())}">\n'
        f'{section.strip()}\n</article>'
        for path, section in zip(files, rendered, strict=True)
    )
    assets = {
        "highlight_css": VENDOR / "highlight-github-dark-11.11.1.min.css",
        "theme_css": THEME / "reference.css",
        "book_css": THEME / "book.css",
        "highlight_js": VENDOR / "highlight-11.11.1.min.js",
        "book_js": THEME / "book.js",
        "knowledge_js": THEME / "knowledge.js",
    }
    parts = {key: path.read_text(encoding="utf-8") for key, path in assets.items()}
    licenses = (VENDOR / "highlight-11.11.1.LICENSE.txt").read_text(encoding="utf-8")
    template = Template((THEME / "page.html").read_text(encoding="utf-8"))
    labels = json.loads((edition / "ui.json").read_text(encoding="utf-8"))
    leaderboards_label = labels.pop("leaderboards_label", "")
    leaderboard_file = edition / "leaderboards.md"
    leaderboards = ""
    if leaderboards_label and leaderboard_file.is_file():
        leaderboard_links = (BOOK / "leaderboard-links.md").read_text(encoding="utf-8")
        leaderboards = markdown.markdown(
            leaderboard_file.read_text(encoding="utf-8") + "\n" + leaderboard_links, extensions=["md_in_html"]
        )
    trends_label = labels.pop("trends_label", "")
    trends = ""
    if trends_label:
        languages = (BOOK / "trending-languages.md").read_text(encoding="utf-8")
        trends = markdown.markdown("\n\n".join((labels.pop("trends_intro"), languages, labels.pop("trends_note"))))
    previous_shortcut = labels.pop("header_shortcut", None)
    shortcuts = labels.pop("header_shortcuts", [previous_shortcut] if previous_shortcut else [])
    header_links = "\n".join(
        f'<a class="header-glossary" href="#{escape(shortcut["id"])}">{escape(shortcut["label"])}</a>'
        for shortcut in shortcuts
    )
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    built_at = datetime.fromtimestamp(int(epoch), timezone.utc) if epoch is not None else datetime.now(timezone.utc)
    quizzes = load_quizzes(edition)
    page = template.substitute(
        quizzes=json.dumps(quizzes, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        language=language, chapters=chapters, toc=md.toc, licenses=licenses, header_links=header_links,
        favicon=base64.b64encode((THEME / "favicon.png").read_bytes()).decode("ascii"),
        leaderboards=leaderboards, leaderboards_label=escape(leaderboards_label),
        trends=trends, trends_label=escape(trends_label),
        language_links=edition_switch(edition, output),
        language_label=escape(labels.pop("language_label", "Language")),
        built_at=built_at.isoformat(timespec="seconds"), chapter_count=len(files),
        **{key: escape(value) for key, value in labels.items()}, **parts,
    )
    anchors = Anchors()
    anchors.feed(page)
    anchors.close()
    unmatched = anchors.headings.symmetric_difference(quizzes["sections"])
    if unmatched:
        raise ValueError("Quiz sections and headings differ: " + ", ".join(sorted(unmatched)))
    missing = sorted(anchors.targets - anchors.ids)
    if missing:
        raise ValueError("Отсутствуют цели ссылок: " + ", ".join(missing))
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", default="ru", help="Language directory under book/ (default: ru)")
    parser.add_argument("--output", type=Path, help="Override dist/<language>/book.html")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*", args.language):
        parser.error("--language должен содержать код языка, например ru или pt-BR")
    output = args.output or ROOT / "dist" / args.language / "book.html"
    try:
        page = build(args.language, output)
        output.parent.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=output.parent) as temp:
            path = Path(temp) / output.name
            path.write_text(page, encoding="utf-8")
            if output.exists():
                path.chmod(output.stat().st_mode & 0o777)
            path.replace(output)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{error}\n")
    print(output.resolve())


if __name__ == "__main__":
    main()
