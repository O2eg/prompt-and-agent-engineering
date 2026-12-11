# Prompt Engineering and Agentic Software Development

**Read online** · [Russian](https://o2eg.github.io/prompt-and-agent-engineering/ru/book.html) · [English](https://o2eg.github.io/prompt-and-agent-engineering/en/book.html)

To read offline, download the [dist/](dist/) directory and open `ru/book.html` or `en/book.html`. Keep the two folders side by side so the language switch works offline. The highlighted language button on the right side of the header opens the other edition. With JavaScript enabled, switching languages from a section link takes you to the same section in the other edition.

After the introductory reading guide, each section ends with a knowledge check of two to five questions. Select one answer for a radio question or all applicable answers for a checkbox question. Answer every question correctly to mark that section **Learned**. Three incorrect answers close the quiz and start a one-minute countdown on its button. Each submitted question counts at most once per check. Blank answers and resubmitting an unchanged selection do not add mistakes. When the countdown ends, the section opens for a fresh attempt.

The header shows the total number of mistakes across all topics. Two incorrectly answered questions add two to this total. It carries over after a cooldown or a successful attempt. Reopening an unfinished check restores your choices and the feedback for answers you last submitted. Missed questions link back to the material. After passing, select **Review answers** to read the current solutions. The browser saves progress locally. The two editions share progress when served from the same origin. When opening local HTML files, storage sharing between files depends on the browser.

## Build the book

Create a Python virtual environment and install the build dependency.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Each command builds one edition. Run both after changing the shared theme.

```bash
.venv/bin/python build.py --language ru
.venv/bin/python build.py --language en
```

The default language is `ru`. The build writes the book to `dist/<language>/book.html`. Use `--output` to choose a different output file.

Before a release, build both editions and run the tests. The tests read code examples directly from the Markdown chapters in both languages and run them in a temporary directory using Python 3, `sh`, and `patch`. They cover bootstrap interval calculations, script consolidation, warehouse order lookups, independent acceptance checks, comparison of two lookup tools, and recovery after a ticket creation response is lost. The recovery example uses Python’s standard library `sqlite3` module.

```bash
python3 -m unittest discover -s tests -v
```

The header shows the build date. For byte-for-byte reproducible builds, set `SOURCE_DATE_EPOCH` to the same Unix timestamp in seconds each time.

## Publish to GitHub Pages

Select **GitHub Actions** under **Settings → Pages → Build and deployment → Source**. After building and testing both editions, commit the updated `dist/` directory on `main` and push it.

```bash
git push origin main
```

The [publication workflow](.github/workflows/pages.yml) deploys the contents of `dist/` to the site root when the files or the workflow change on `main`. To publish the current build again, open **Actions → Publish textbook to GitHub Pages → Run workflow** and select `main`.

## Source files

| Path | Purpose |
| --- | --- |
| [Russian chapters](book/ru/chapters/) · [English chapters](book/en/chapters/) | The four parts of the book in Markdown |
| [Russian chapter order](book/ru/order.txt) · [English chapter order](book/en/order.txt) | One chapter path per line, relative to the language directory |
| [Section quizzes](book/quiz-sections.json) | Maps each heading ID to the questions on its knowledge check |
| [Russian questions](book/ru/quizzes/) · [English questions](book/en/quizzes/) | Translated questions and answer options, grouped by topic |
| [Russian interface](book/ru/ui.json) · [English interface](book/en/ui.json) | Edition title, language name, and interface labels |
| [Leaderboard links](book/leaderboard-links.md) · [Russian descriptions](book/ru/leaderboards.md) · [English descriptions](book/en/leaderboards.md) | Shared destinations and translated groups in the header’s Leaderboards dialog |
| [Trending languages](book/trending-languages.md) | Monthly GitHub Trending links and the source for the language selection, shared by both editions |
| [book/theme/page.html](book/theme/page.html) | Shared HTML page template |
| [book/theme/reference.css](book/theme/reference.css) | Shared styles from the reference document, `inventerra-documentation.html` |
| [book/theme/](book/theme/) | Concept map styling, search, navigation, and a bundled copy of Highlight.js |

To add a chapter, create a Markdown file and insert its path in `order.txt` where you want it to appear. The build generates the table of contents from level 1, 2, and 3 headings. Keep existing anchors such as `{#21-temperature}` when renaming a heading so links to it still work. For a shorter table of contents label, add `data-toc-label` inside the same braces. To highlight a code block, put the language name, such as `json` or `python`, after the opening triple backticks.

Each “Everyday analogy” is expanded when the page opens, including when JavaScript is disabled. Use the Markdown syntax below. Translate both the title and the text for each edition.

```markdown
!!! analogy "Everyday analogy"
    Describe a familiar situation and explain how it relates to the topic.
```

## Edit a knowledge check

Give each new heading a stable ID and list two to five question references for it in `book/quiz-sections.json`. A reference such as `nucleus.2` means the second question in the `nucleus` group. Each group in the language's `quizzes/*.json` has an `options` list and a `questions` list. A question's `answers` contains the zero-based indices of all correct options. The page shuffles the display order independently for each question.

Write each question so a reader can answer it using the section where it opens. Include any input values or rules the reader needs, even when another question already gave them. If a group's shared choices would make little sense for a particular question, set `options` on that question. Its answer indices then refer to its own choices.

Keep the question references, option order and answer indices aligned across translations so a reader can continue in either edition. Preserve existing references for wording corrections. For incompatible changes to the choices, set a question's `revision` to 2 or higher and use the revised reference (for example, `order-test.2-v2`) in the section list. This prevents an old draft from selecting unrelated choices. Give a replacement question that assesses a different skill its own reference. The optional localized `explanation` appears when a reader misses a question or reviews a completed check. The answer keys for earlier versions of revised sections in `book/quiz-history.json` preserve prior completions. A null entry designates a reading-only section, such as the introduction.

## Add a language

Create a `book/<language>/` directory with the translated chapters, question banks in `quizzes/`, an `order.txt` file, and a translated `ui.json`. Set `language_name` to the language’s name in that language. Keep section IDs such as `{#agent-loop}` consistent so links reach the corresponding section in each edition.

For the Leaderboards dialog, translate `leaderboards.md` and its `leaderboards_label` in `ui.json`. For Trends, translate `trends_label`, `trends_intro`, and `trends_note` in the same JSON file. Keep the `[octoverse]` link reference in the note.

The build discovers editions by their `order.txt` files. After adding a language, rebuild every edition so each HTML file links to the new translation. For a regional variant, use a directory such as `book/pt-BR/` and build it with `--language pt-BR`.
