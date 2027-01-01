"""Build a standalone HTML book or the multilingual GitHub Pages site."""

import argparse
import base64
import json
import os
import re
from datetime import datetime, timezone
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from string import Template
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote

import markdown
from markdown.extensions.toc import slugify_unicode
from markdown.treeprocessors import Treeprocessor


ROOT = Path(__file__).resolve().parent
BOOK = ROOT / "book"
THEME = BOOK / "theme"
VENDOR = THEME / "vendor"
DIST = ROOT / "dist"
SITE = "https://o2eg.github.io/prompt-and-agent-engineering/"


class ExternalLinks(Treeprocessor):
    def run(self, root):
        for link in root.iter("a"):
            if link.get("href", "").lower().startswith(("https://", "http://", "//")):
                link.set("target", "_blank")
                link.set("rel", "noopener noreferrer")


def book_markdown(**options):
    md = markdown.Markdown(**options)
    # Apply the same policy to chapters and resource dialogs, including offline use.
    md.treeprocessors.register(ExternalLinks(md), "external_links", 1)
    return md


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


def quiz_index(edition, filename):
    sections = json.loads((BOOK / filename).read_text(encoding="utf-8"))
    # Chapters awaiting translation can add checks without replacing shared progress keys.
    local = edition / filename
    if local.is_file():
        extra = json.loads(local.read_text(encoding="utf-8"))
        overlap = sections.keys() & extra.keys()
        if overlap:
            raise ValueError(f"{local}: cannot override shared sections {sorted(overlap)}")
        sections.update(extra)
    return sections


def load_quizzes(edition):
    sections = quiz_index(edition, "quiz-sections.json")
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
                if "draftRevision" in item:
                    draft = item["draftRevision"]
                    if type(draft) is not int or draft <= item.get("revision", 1):
                        raise ValueError(f"{path}: invalid draft revision for {ref}")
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
    history = quiz_index(edition, "quiz-history.json")
    return {"sections": sections, "questions": questions, "previousKeys": history}


def editions():
    codes = sorted((p.parent.name for p in BOOK.glob("*/order.txt")), key=lambda code: (code != "ru", code))
    return {
        code: {"dash": "—", **json.loads((BOOK / code / "ui.json").read_text(encoding="utf-8"))}
        for code in codes
    }


def language_tag(code):
    return "zh-Hans" if code == "zh" else code


def metadata(language, languages, *, home=False):
    labels = languages[language]
    urls = {language_tag(code): f"{SITE}{code}/book.html" for code in languages}
    urls["x-default"] = SITE
    alternates = "\n  ".join(
        f'<link rel="alternate" hreflang="{tag}" href="{url}">' for tag, url in urls.items()
    )
    template = Template((THEME / "metadata.html").read_text(encoding="utf-8").strip())
    return template.substitute(
        canonical=SITE if home else urls[language_tag(language)],
        kind="website" if home else "book", alternates=alternates,
        book_title=escape(labels["book_title"]), description=escape(labels["description"]),
        og_locale=escape(labels["og_locale"]), image=f"{SITE}images/book-{language}.jpg",
        image_alt=escape(f'{labels["cover_label"]} {labels["dash"]} {labels["book_title"]}'),
    )


def edition_switch(edition, output, languages):
    current_output = output or DIST / edition.name / "book.html"
    links = []
    for code, other_labels in languages.items():
        name = escape(other_labels["language_name"])
        if code == edition.name:
            links.append(
                f'<button type="button" lang="{code}" aria-current="true" '
                f'aria-label="{name}" title="{name}" disabled>{code.upper()}</button>'
            )
            continue
        target = DIST / code / "book.html"
        relative = os.path.relpath(target, current_output.parent)
        href = quote(relative.replace(os.path.sep, "/"))
        # A topic can be available in several editions before every translation is ready.
        local = BOOK / code / "quiz-sections.json"
        topics = " ".join(json.loads(local.read_text(encoding="utf-8"))) if local.is_file() else ""
        extra = f' data-extra-sections="{escape(topics)}"' if topics else ""
        links.append(
            f'<a class="edition-link" href="{href}" rel="alternate" hreflang="{code}" '
            f'lang="{code}" aria-label="{name}" title="{name}"{extra}>{code.upper()}</a>'
        )
    return " ".join(links)


def render_chapters(edition, files, rendered, headings, labels):
    """Keep reading links available offline and before JavaScript runs."""
    guide = json.loads((BOOK / "reading-path.json").read_text(encoding="utf-8"))
    ids = [heading["id"] for heading in headings]
    if [key for key in ids if key in guide["parts"]] != guide["parts"]:
        raise ValueError("Check the part headings and their order in reading-path.json")
    optional = {key: track for track in ("reference", "advanced") for key in guide[track]}
    if (len(optional) != len(guide["reference"]) + len(guide["advanced"])
            or optional.keys() - set(ids[1:-1]) or optional.keys() & set(guide["parts"])):
        raise ValueError("Unknown or duplicate optional chapter in reading-path.json")

    def link(index, label, relation):
        heading = headings[index]
        name = escape(unescape(heading["data-toc-label"] or heading["name"]))
        return (f'<a class="chapter-{relation}" href="#{escape(ids[index])}">'
                f'<span>{escape(labels[label])}</span>{name}</a>')

    part = 0
    for i, (path, section, key) in enumerate(zip(files, rendered, ids, strict=True)):
        if key in guide["parts"]:
            part += 1
        track = optional.get(key, "core")
        if i == 0:
            caption = labels["reading_guide"]
        elif i == len(ids) - 1:
            caption = labels["end_label"]
        else:
            caption = labels["part"].format(number=part) + " · " + labels[track]
        title, end, body = section.strip().partition("</h1>")
        if not end or not title.startswith("<h1 "):
            raise ValueError(f"{path}: expected an opening level-one heading")
        links = []
        if i:
            links.append(link(i - 1, "previous_chapter", "previous"))
        if i + 1 < len(ids):
            links.append(link(i + 1, "next_chapter", "next"))
            if ids[i + 1] in optional:
                target = next(j for j in range(i + 2, len(ids)) if ids[j] not in optional)
                links.append(link(target, "next_core", "core"))
        else:
            links.append(link(0, "reading_guide", "next"))
        yield (
            f'<article class="document markdown-body" data-path="{escape(path.relative_to(edition).as_posix())}" '
            f'data-track="{track}">\n{title}{end}\n<p class="document-path">{escape(caption)}</p>{body}\n'
            f'<nav class="chapter-nav" aria-label="{escape(labels["chapter_navigation"])}">'
            f'{"".join(links)}</nav>\n</article>'
        )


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
    md = book_markdown(
        extensions=["attr_list", "tables", "fenced_code", "admonition", "toc"],
        extension_configs={"toc": {"toc_depth": 3, "slugify": slugify_unicode}},
        output_format="html5",
    )
    rendered = md.convert(source).split(boundary)
    languages = editions()
    labels = languages[language].copy()
    chapters = "\n".join(render_chapters(edition, files, rendered, md.toc_tokens, labels))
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
    leaderboards_label = labels.pop("leaderboards_label", "")
    leaderboard_file = edition / "leaderboards.md"
    leaderboards = ""
    if leaderboards_label and leaderboard_file.is_file():
        leaderboard_links = (BOOK / "leaderboard-links.md").read_text(encoding="utf-8")
        leaderboards = book_markdown(extensions=["md_in_html"]).convert(
            leaderboard_file.read_text(encoding="utf-8") + "\n" + leaderboard_links
        )
    trends_label = labels.pop("trends_label", "")
    trends = ""
    if trends_label:
        trending = (BOOK / "trending-languages.md").read_text(encoding="utf-8")
        trends = book_markdown().convert("\n\n".join((labels.pop("trends_intro"), trending, labels.pop("trends_note"))))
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
        metadata=metadata(language, languages),
        language_links=edition_switch(edition, output, languages),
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


def write_file(output, content):
    output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        path = Path(temp) / output.name
        path.write_text(content, encoding="utf-8")
        if output.exists():
            path.chmod(output.stat().st_mode & 0o777)
        path.replace(output)
    print(output.resolve())


def build_site():
    languages = editions()
    for code in languages:
        write_file(DIST / code / "book.html", build(code))
    # Crawlers without JavaScript get the English cover and links to every edition.
    template = Template((THEME / "index.html").read_text(encoding="utf-8"))
    links = " ·\n    ".join(
        f'<a href="{code}/book.html" lang="{language_tag(code)}">{escape(labels["language_name"])}</a>'
        for code, labels in languages.items()
    )
    write_file(DIST / "index.html", template.substitute(
        metadata=metadata("en", languages, home=True), languages=json.dumps(list(languages)), links=links,
    ))
    # Only the books have indexable content. The language redirect is x-default.
    entries = "".join(f"  <url><loc>{SITE}{code}/book.html</loc></url>\n" for code in languages)
    write_file(DIST / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + '</urlset>\n')
    # robots.txt is effective only at the host root, not in a Pages project subdirectory.
    write_file(DIST / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--language", default="ru", help="Language directory under book/ (default: ru)")
    target.add_argument("--all", action="store_true", help="Build all editions, index, sitemap and robots.txt")
    parser.add_argument("--output", type=Path, help="Override dist/<language>/book.html")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*", args.language):
        parser.error("--language должен содержать код языка, например ru или pt-BR")
    if args.all and args.output:
        parser.error("--output requires a single language")
    try:
        if args.all:
            build_site()
        else:
            output = args.output or DIST / args.language / "book.html"
            write_file(output, build(args.language, output))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
