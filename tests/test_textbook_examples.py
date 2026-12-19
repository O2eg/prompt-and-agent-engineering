"""Repeat selected offline examples from all textbook editions."""

import ast
import itertools
import json
import os
from pathlib import Path
import re
import shlex
import sqlite3
import subprocess
import sys
import tempfile
import unittest


BOOK = Path(__file__).resolve().parents[1] / "book"


def listings(chapter, language):
    source = chapter.read_text(encoding="utf-8")
    return re.findall(rf"^```{language}\n(.*?)^```$", source, re.MULTILINE | re.DOTALL)


def quoted_values(text):
    """Extract the values quoted in prose across the five editions."""
    return re.findall(r"[«“‘]([^»”’]+)[»”’]", text)


class RussianEngineeringExamples(unittest.TestCase):
    chapters = BOOK / "ru/chapters/agent-development"
    packing = "Собирается"
    missing = "Заказ не найден"

    def test_independent_double_space_case_catches_partial_trimming(self):
        chapters = self.chapters
        program, = listings(chapters / "01-agent-loop.md", "python")
        tests, = listings(chapters / "07-consolidating-scripts.md", "python")
        chapter = chapters / "09-acceptance.md"
        _, fifth = listings(chapter, "python")
        original, partial = re.search(
            r"`number_key`[^`\n]*`(text\.strip[^`]+)`[^`\n]*`(text\.removeprefix[^`]+)`", chapter.read_text(encoding="utf-8")
        ).groups()
        command, = [s for s in listings(chapter, "sh") if "'  b-04  '" in s]
        self.assertEqual(program.count(original), 1)
        with tempfile.TemporaryDirectory() as work:
            (Path(work) / "test_orders.py").write_text(tests + "\n" + fifth, encoding="utf-8")
            for code, expected in ((program, [self.packing, "0"]),
                                   (program.replace(original, partial), [self.missing, "1"])):
                (Path(work) / "orders.py").write_text(code, encoding="utf-8")
                suite = subprocess.run([sys.executable, "-m", "unittest", "test_orders"], cwd=work,
                                       text=True, capture_output=True, timeout=15)
                self.assertEqual(suite.returncode, 0, suite.stderr)
                self.assertIn("Ran 5 tests", suite.stderr)
                lookup = subprocess.run(["sh", "-c", command], cwd=work, text=True,
                                        capture_output=True, check=True, timeout=10)
                self.assertEqual(lookup.stdout.splitlines(), expected)

    def test_attachment_limit_check_detects_boundary_mutation(self):
        chapter = self.chapters / "test-audit.md"
        source, = listings(chapter, "python")
        boundary, = re.findall(r"`(assert within_limit\(10\))`", chapter.read_text(encoding="utf-8"))
        broken = source.replace("<= 10", "< 10")
        for code, extra, expected in ((source, "", 0), (broken, "", 0),
                                      (broken, boundary, 1), (source, boundary, 0)):
            with self.subTest(code=code, extra=extra), tempfile.TemporaryDirectory() as work:
                script = Path(work) / "check_limit.py"
                script.write_text(code + "\n" + extra + "\n", encoding="utf-8")
                result = subprocess.run([sys.executable, "-I", script.name], cwd=work,
                                        text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertEqual(result.stdout, "")
                if expected:
                    self.assertIn(boundary, result.stderr)
                    self.assertTrue(result.stderr.rstrip().endswith("AssertionError"), result.stderr)

    def test_preview_consumes_iterator_but_keeps_list(self):
        chapter = self.chapters / "learning-with-agents.md"
        source, = listings(chapter, "python")
        replacement, = re.findall(r"`(rows = \[.*?\])`", chapter.read_text(encoding="utf-8"))
        variants = [
            (source, ["green", "blue"], False),
            (replacement + "\n" + source.split("\n", 1)[1], ["red", "green", "blue"], True),
        ]
        for script, remaining, independent in variants:
            with self.subTest(independent=independent), tempfile.TemporaryDirectory() as work:
                result = subprocess.run(
                    [sys.executable, "-"], input=script + "\nprint(preview is rows)\n",
                    cwd=work, text=True, capture_output=True, timeout=10,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), ["red", str(remaining), str(not independent)])


class EnglishEngineeringExamples(RussianEngineeringExamples):
    chapters = BOOK / "en/chapters/agent-development"
    packing = "Being packed"
    missing = "Order not found"


class SpanishEngineeringExamples(RussianEngineeringExamples):
    chapters = BOOK / "es/chapters/agent-development"
    packing = "En preparación"
    missing = "Pedido no encontrado"


class SimplifiedChineseEngineeringExamples(RussianEngineeringExamples):
    chapters = BOOK / "zh/chapters/agent-development"
    packing = "打包中"
    missing = "未找到订单"


class RussianTextbookExamples(unittest.TestCase):
    language = "ru"
    shipped = "Отправлен"
    packing = "Собирается"
    order_missing = "Заказ не найден"
    operation_missing = "В журнале нет такой операции"
    unconfirmed = "Создание пока не подтверждено"
    confirmed = "Сервис подтвердил обращение T17"

    def setUp(self):
        self.chapters = BOOK / self.language / "chapters"
        self.agents = self.chapters / "agent-development"
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)

    def run_example(self, *args, expected_code=0, input_text=None):
        result = subprocess.run(
            args, cwd=self.work, input=input_text, text=True, capture_output=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=30,
        )
        self.assertEqual(result.returncode, expected_code, result.stdout + result.stderr)
        return result

    def write_orders(self):
        source, = listings(self.agents / "01-agent-loop.md", "python")
        (self.work / "orders.py").write_text(source, encoding="utf-8")
        return source

    def example_table(self, chapter, marker):
        """Read a simple exercise table without stripping spaces inside literals."""
        tables = [block for block in chapter.read_text(encoding="utf-8").split("\n\n")
                  if block.startswith("|") and marker in block]
        self.assertEqual(len(tables), 1, (chapter, marker))
        header, _, *rows = tables[0].splitlines()
        return header, [[cell.strip() for cell in row.strip("|").split("|")] for row in rows]

    def test_order_table_matches_example_data(self):
        self.write_orders()
        _, rows = self.example_table(self.agents / "01-agent-loop.md", "`depot`")
        result = self.run_example(sys.executable, "-c",
                                  "import json, orders; print(json.dumps(orders.ORDERS))")
        records = json.loads(result.stdout)
        self.assertEqual(len(records), 3)
        for (shop, number, status), (label, raw, message) in zip(records, rows, strict=True):
            self.assertEqual(label.split()[0], f"`{shop}`")
            stored = json.dumps(number) if number != number.strip() else number
            self.assertEqual(raw, f"`{stored}`")
            self.assertEqual(message, status)

    def test_skill_matches_command_output_and_exit_codes(self):
        chapter = self.agents / "05-skills.md"
        skill, = listings(chapter, "markdown")
        script, = listings(chapter, "python")
        (self.work / "tools").mkdir()
        (self.work / "tools/check_keys.py").write_text(script, encoding="utf-8")
        (self.work / "locales").mkdir()
        dictionaries = re.findall(r'`(\{"save":.*?\})`', chapter.read_text(encoding="utf-8"))
        en, ru = dictionaries
        (self.work / "locales/en.json").write_text(en, encoding="utf-8")
        translated = self.work / "locales/ru.json"
        translated.write_text(ru, encoding="utf-8")
        command, = re.findall(r"^ +python3 (tools/check_keys\.py .+)$", skill, re.M)
        args = [sys.executable, *command.split()]
        self.assertEqual(self.run_example(*args).stdout, "missing: []\nextra: []\n")
        renamed = ru.replace('"cancel"', '"close"')
        translated.write_text(renamed, encoding="utf-8")
        self.assertEqual(self.run_example(*args, expected_code=1).stdout,
                         "missing: ['cancel']\nextra: ['close']\n")
        translated.write_text(ru[:-1], encoding="utf-8")
        unreadable = self.run_example(*args, expected_code=1)
        self.assertFalse(unreadable.stdout)
        self.assertIn("JSONDecodeError", unreadable.stderr)

    def test_order_quiz_inputs_distinguish_the_documented_bug(self):
        quizzes = json.loads((self.chapters.parent / "quizzes/agents.json").read_text(encoding="utf-8"))
        group = quizzes["padded"]
        first, second = group["questions"]
        # A space inside the quotes is part of the argument passed to orders.py.
        cases = []
        for option in first["options"]:
            match = re.fullmatch(r"(passage|depot) · «([^»]+)»", option)
            self.assertIsNotNone(match, option)
            cases.append(match.groups())

        def outcomes():
            return [subprocess.run(
                [sys.executable, "orders.py", "--store", store, "--number", number],
                cwd=self.work, text=True, capture_output=True, timeout=10,
            ) for store, number in cases]

        source = self.write_orders()
        original = outcomes()
        self.assertTrue(all(result.returncode == 0 for result in original))
        patch, = listings(self.agents / "09-acceptance.md", "diff")
        before, after = re.findall(r"^[-+] ( +key = .+)$", patch, re.M)
        self.assertEqual(source.count(before), 1)
        (self.work / "orders.py").write_text(source.replace(before, after), encoding="utf-8")
        changed = [i for i, result in enumerate(outcomes()) if result.returncode == 1]
        self.assertEqual(changed, first["answers"])
        case, = changed
        self.assertEqual(cases[case], ("passage", " a-17 "))
        self.assertEqual(original[case].stdout.strip(), self.shipped)
        answers = [group["options"][i] for i in second["answers"]]
        self.assertTrue(any(" a-17 " in option for option in answers))
        self.assertTrue(any(self.shipped in option and "0" in option for option in answers))

    def test_fundamentals_quiz_expressions(self):
        quizzes = json.loads((self.chapters.parent / "quizzes/fundamentals.json").read_text(encoding="utf-8"))
        ratio = quizzes["logit-ratio"]
        question, = ratio["questions"]
        options = question.get("options", ratio["options"])
        self.assertCountEqual(options, ["4/2", "exp(2)", "exp(4)/exp(5)", "exp(−2)"])
        self.assertEqual(question["answers"], [options.index(f"exp({4 - 2})")])

        costs = quizzes["reasoning-payoff"]
        question, = costs["questions"]
        options = [value.replace(",", ".") for value in question.get("options", costs["options"])]
        self.assertIn(f"${12 / 100:.2f}", options)
        self.assertEqual(question["answers"], [options.index(f"${12 / 80:.2f}")])

    def test_decoding_quizzes_match_the_examples(self):
        quizzes = json.loads((self.chapters.parent / "quizzes/decoding.json").read_text(encoding="utf-8"))
        chapter = self.chapters / "decoding"
        request, = listings(chapter / "grammar.md", "json")
        schema = json.loads(request)["response_format"]["json_schema"]["schema"]
        question = quizzes["json-type"]["questions"][1]
        valid = []
        for i, raw in enumerate(question["options"]):
            obj = json.loads(raw)
            if (set(obj) == set(schema["required"])
                    and obj["label"] in schema["properties"]["label"]["enum"]
                    and type(obj["confidence"]) in (int, float)):
                valid.append(i)
        self.assertEqual(question["answers"], valid)

        # This exercise has two literal completions. Whitespace is significant.
        requests = map(json.loads, listings(chapter / "configurations.md", "json"))
        grammar, = [req["grammar"] for req in requests if "grammar" in req]
        self.assertEqual(grammar, r'root ::= "{\"code\":\"" ("red" | "blue") "\"}"')
        group = quizzes["gbnf-enum"]
        question, = group["questions"]
        options = question.get("options", group["options"])
        allowed = {'{"code":"red"}', '{"code":"blue"}'}
        self.assertEqual(question["answers"], [i for i, text in enumerate(options) if text not in allowed])

    def test_template_and_penalty_snippets(self):
        template, = listings(self.chapters / "fundamentals" / "prompting.md", "python")
        rendered = self.run_example(sys.executable, "-", input_text=template + "\nprint(prompt, end='')")
        text = rendered.stdout
        self.assertEqual(text.count("<|end_header_id|>\n\n"), 3)
        self.assertEqual(text.count("<|eot_id|><|start_header_id|>"), 2)
        self.assertTrue(text.endswith("assistant<|end_header_id|>\n\n"))

        snippet, = listings(self.chapters / "decoding" / "repetition.md", "python")
        for recent, expected in [([7, 9], -3.6), ([8, 9], -3)]:
            program = f"token, recent_tokens, logit, penalty = 7, {recent}, -3, 1.2\n"
            program += snippet + "\nprint(logit)"
            output = self.run_example(sys.executable, "-", input_text=program)
            self.assertAlmostEqual(float(output.stdout), expected)

    def test_old_scripts_and_combined_suite(self):
        source = self.write_orders()
        chapter = self.agents / "07-consolidating-scripts.md"
        depot, passage = listings(chapter, "sh")[-2:]
        tests, = listings(chapter, "python")
        (self.work / "test_orders.py").write_text(tests, encoding="utf-8")
        self.run_example("sh", "-s", input_text=depot)
        self.run_example("sh", "-s", input_text=passage)
        suite = (sys.executable, "-m", "unittest", "-v", "test_orders")
        self.assertIn("Ran 4 tests", self.run_example(*suite).stderr)

        broken = source.replace("order_store == store and ", "")
        self.assertNotEqual(broken, source)
        (self.work / "orders.py").write_text(broken, encoding="utf-8")
        self.run_example("sh", "-s", input_text=depot)
        self.run_example("sh", "-s", expected_code=1, input_text=passage)
        report = self.run_example(*suite, expected_code=1).stderr
        self.assertCountEqual(
            re.findall(r"^FAIL: (\w+)", report, re.MULTILINE),
            ["test_same_number_in_passage", "test_missing_in_selected_store"],
        )

    def test_harness_catalog_and_focused_run(self):
        source = self.write_orders()
        tests, = listings(self.agents / "07-consolidating-scripts.md", "python")
        (self.work / "test_orders.py").write_text(tests, encoding="utf-8")
        commands, _, _ = listings(self.agents / "07-consolidating-scripts.md", "sh")
        catalog, single, suite = commands.splitlines()
        names = self.run_example("sh", "-c", catalog)
        self.assertFalse(names.stderr)
        self.assertCountEqual(ast.literal_eval(names.stdout), [
            "test_depot", "test_same_number_in_passage", "test_spaces_in_source",
            "test_missing_in_selected_store",
        ])
        self.assertIn("Ran 1 test", self.run_example("sh", "-c", single).stderr)
        self.assertIn("Ran 4 tests", self.run_example("sh", "-c", suite).stderr)

        broken = source.replace("order_store == store and ", "")
        (self.work / "orders.py").write_text(broken, encoding="utf-8")
        result = self.run_example("sh", "-c", single, expected_code=1)
        self.assertIn("FAIL: test_same_number_in_passage", result.stderr)
        self.assertIn(self.shipped, result.stderr)
        self.assertIn("Ran 1 test", result.stderr)
        report = self.run_example("sh", "-c", suite, expected_code=1).stderr
        self.assertCountEqual(re.findall(r"^FAIL: (\w+)", report, re.MULTILINE),
                              ["test_same_number_in_passage", "test_missing_in_selected_store"])

    def test_status_padding_fails_both_checks(self):
        source = self.write_orders()
        padded = source.replace("print(status)", 'print("  " + status + "  ")')
        self.assertNotEqual(padded, source)
        (self.work / "orders.py").write_text(padded, encoding="utf-8")
        chapter = self.agents / "07-consolidating-scripts.md"
        depot, _ = listings(chapter, "sh")[-2:]
        self.run_example("sh", "-s", input_text=depot, expected_code=1)
        tests, = listings(chapter, "python")
        (self.work / "test_orders.py").write_text(tests, encoding="utf-8")
        report = self.run_example(sys.executable, "-m", "unittest", "test_orders", expected_code=1)
        self.assertIn("failures=3", report.stderr)

    def test_readonly_check_with_optimization(self):
        source = self.write_orders()
        readonly, _ = listings(self.agents / "09-acceptance.md", "python")
        command = (sys.executable, "-O", "-")
        self.run_example(*command, input_text=readonly)
        signature = "def find_status(orders, store, number):"
        self.assertIn(signature, source)
        for change in ('return "wrong status"', "orders.reverse()"):
            with self.subTest(change=change):
                broken = source.replace(signature, signature + "\n    " + change)
                (self.work / "orders.py").write_text(broken, encoding="utf-8")
                report = self.run_example(*command, input_text=readonly, expected_code=1)
                self.assertIn("AssertionError", report.stderr)

    def test_warehouse_patch_and_printed_number(self):
        self.write_orders()
        chapter = self.agents / "10-code-entropy.md"
        source, = listings(chapter, "python")
        fix, refactor = listings(chapter, "diff")
        (self.work / "warehouse.py").write_text(source, encoding="utf-8")

        def label(store, number):
            code = (
                "import sys\n"
                "from warehouse import warehouse_label\n"
                "print(repr(warehouse_label(*sys.argv[1:])))"
            )
            return self.run_example(sys.executable, "-c", code, store, number).stdout.rstrip("\n")

        self.assertEqual(label("passage", " a-17 "), "None")
        _, rows = self.example_table(chapter, "`warehouse_label(")
        cases = [
            ("passage", " a-17 ", f"A-17: {self.shipped}"),
            ("depot", "b-04", f" B-04 : {self.packing}"),
            ("passage", "b-04", None),
        ]
        for stage, patch in (("fix", fix), ("refactor", refactor)):
            self.run_example("patch", "-p0", input_text=patch)
            for store, number, expected in cases:
                with self.subTest(stage=stage, store=store, number=number):
                    actual = label(store, number)
                    self.assertEqual(actual, repr(expected))
                    self.assertIn([f"`warehouse_label({store!r}, {number!r})`", f"`{actual}`"], rows)
        self.assertEqual(len(rows), len(cases))

    def test_order_spec_matches_program_output(self):
        self.write_orders()
        _, rules = self.example_table(self.agents / "03-spec-driven.md", '`" B-04 "`')
        self.assertEqual(len(rules), 4)
        for rule, number, stores, code in [
            (0, "A-17", ["depot", "passage"], 0),
            (2, "B-04", ["passage"], 1),
        ]:
            with self.subTest(number=number):
                example = rules[rule][1]
                self.assertIn(number, example)
                self.assertEqual(re.findall(r"\d+", example.replace(number, "")), [str(code)])
                outputs = []
                for store in stores:
                    result = self.run_example(sys.executable, "orders.py", "--store", store,
                                              "--number", number, expected_code=code)
                    outputs.append(result.stdout.rstrip("\n"))
                # The Russian example also quotes the store names.
                statuses = [value for value in quoted_values(example) if value in outputs]
                self.assertEqual(statuses, outputs, example)

    def test_order_lookup_table_matches_program_output(self):
        self.write_orders()
        _, rows = self.example_table(self.agents / "09-acceptance.md", "`python3 orders.py --store depot")
        self.assertEqual(len(rows), 4)
        for command, message, code in rows:
            with self.subTest(command=command):
                match = re.fullmatch(r"`python3 orders\.py ([^`]+)`", command)
                self.assertIsNotNone(match)
                result = self.run_example(
                    sys.executable, "orders.py", *shlex.split(match[1]), expected_code=int(code)
                )
                self.assertEqual(result.stdout, message + "\n")

    def test_independent_acceptance(self):
        source = self.write_orders()
        tests, = listings(self.agents / "07-consolidating-scripts.md", "python")
        test_file = self.work / "test_orders.py"
        command = (sys.executable, "-m", "unittest", "-v", "test_orders")
        chapter = self.agents / "09-acceptance.md"
        readonly, fifth_test = listings(chapter, "python")
        change, = listings(chapter, "diff")
        removed, added = change.splitlines()
        self.assertTrue(removed.startswith("-") and added.startswith("+"))
        self.assertEqual(source.count(removed[1:]), 1)
        mutant = source.replace(removed[1:], added[1:])
        _, rows = self.example_table(chapter, "`python3 check_readonly.py`")
        suite_row, readonly_row, (lookup, working, modified) = rows
        self.assertEqual(suite_row[0], "`python3 -m unittest -v test_orders`")
        self.assertEqual(readonly_row[0], "`python3 check_readonly.py`")
        self.assertEqual(lookup, "`python3 orders.py --store passage --number ' a-17 '`")
        observed = []
        for column, (program, status, code, cell) in enumerate([
            (source, self.shipped, 0, working), (mutant, self.order_missing, 1, modified),
        ], start=1):
            with self.subTest(status=status):
                (self.work / "orders.py").write_text(program, encoding="utf-8")
                test_file.write_text(tests, encoding="utf-8")
                suite = self.run_example(*command)
                self.assertIn("Ran 4 tests", suite.stderr)
                self.assertEqual(re.findall(r"\d+", suite_row[column]), ["4"])
                self.run_example(sys.executable, "-", input_text=readonly)
                result = self.run_example(sys.executable, "orders.py", "--store", "passage",
                                          "--number", " a-17 ", expected_code=code)
                self.assertEqual(result.stdout.rstrip("\n"), status)
                observed.append(result.stdout.rstrip("\n"))
                self.assertEqual(quoted_values(cell), [status])
                self.assertEqual(re.findall(r"\d+", cell), [str(result.returncode)])
                test_file.write_text(tests + "\n" + fifth_test, encoding="utf-8")
                report = self.run_example(*command, expected_code=code).stderr
                self.assertIn("Ran 5 tests", report)
                failures = re.findall(r"^FAIL: (\w+)", report, re.MULTILINE)
                self.assertEqual(failures, ["test_spaces_in_passage_input"] if code else [])

        # The later table describes the faulty version first, then the repaired one.
        _, checks = self.example_table(chapter, '`" a-17 "`')
        self.assertEqual(quoted_values(checks[0][1])[-2:], observed[::-1])

    def test_review_uncovers_a_masked_store_error(self):
        source = self.write_orders()
        tests, = listings(self.agents / "07-consolidating-scripts.md", "python")
        _, fifth = listings(self.agents / "09-acceptance.md", "python")
        test_file = self.work / "test_orders.py"
        suite = (sys.executable, "-m", "unittest", "-v", "test_orders")
        renamed = fifth.replace("test_spaces_in_passage_input", "example_spaces_in_passage_input")
        for method, count in [(fifth, 5), (renamed, 4), (fifth, 5)]:
            test_file.write_text(tests + "\n" + method, encoding="utf-8")
            self.assertIn(f"Ran {count} tests", self.run_example(*suite).stderr)

        chapter = self.agents / "11-cross-agent-review.md"
        lookup, = listings(chapter, "python")
        broken, count = re.subn(r"(?ms)^def find_status\(.*?^    return None\n", lookup, source)
        self.assertEqual(count, 1)
        fixed_number = broken.replace("order_number.casefold()", "number_key(order_number)")
        _, review = self.example_table(chapter, "`python3 orders.py --store passage --number A-17`")
        observed = []
        for program in (broken, source):
            (self.work / "orders.py").write_text(program, encoding="utf-8")
            lookup = self.run_example(sys.executable, "orders.py", "--store", "passage", "--number", "A-17")
            observed.append(lookup.stdout.rstrip("\n"))
        self.assertNotEqual(*observed)
        self.assertEqual(quoted_values(review[0][1]), observed)
        self.assertEqual(quoted_values(review[2][1]), [self.order_missing])

        header, rows = self.example_table(chapter, "`passage / B-04`")
        self.assertEqual(re.findall(r"`([^`]+)`", header), ["depot / b-04", "passage / B-04"])
        variants = [
            (broken, None, None),
            (fixed_number, self.packing, self.packing),
            (source, self.packing, None),
        ]
        for (program, depot, passage), (_, left, right) in zip(variants, rows, strict=True):
            (self.work / "orders.py").write_text(program, encoding="utf-8")
            for store, number, expected, cell in [
                ("depot", "b-04", depot, left), ("passage", "B-04", passage, right),
            ]:
                output = self.run_example(sys.executable, "orders.py", "--store", store,
                                          "--number", number, expected_code=int(expected is None))
                status = output.stdout.rstrip("\n")
                self.assertEqual(status, expected or self.order_missing)
                self.assertRegex(cell, rf"^[«“]?{re.escape(status)}(?:[»”（(]| - | \()")
            self.run_example(*suite, expected_code=int(program != source))

    def test_prompt_order_requests(self):
        source, = listings(self.chapters / "prompt-order" / "case-study.md", "python")
        self.run_example(sys.executable, "-", input_text=source)
        requests = {p.stem: json.loads(p.read_text(encoding="utf-8"))
                    for p in self.work.glob("*.json")}
        expected_names = {f"{variant}-{flag}" for variant in "ABCD" for flag in ("YES", "NO")}
        self.assertEqual(set(requests), expected_names)
        settings = requests["A-YES"].copy()
        del settings["prompt"]
        for flag, prefix in [("YES", "This is a famous person."),
                             ("NO", "This is not a famous person.")]:
            task, data = requests[f"B-{flag}"]["prompt"].split("\n\n")
            self.assertTrue(task.startswith("## TASK\n"))
            self.assertIn(f"Famous person: {flag}", data.splitlines())
            explained = data + "\n\n" + prefix + " The image is a real photograph."
            for name, blocks in {"A": [explained, task], "B": [task, data],
                                 "C": [data, task], "D": [task, explained]}.items():
                self.assertEqual(requests[f"{name}-{flag}"], dict(settings, prompt="\n\n".join(blocks)))

    def test_classification_with_missing_fields(self):
        source, = listings(self.chapters / "prompt-order" / "prompt-template.md", "python")
        (self.work / "policy.py").write_text(source, encoding="utf-8")
        fields = ["Famous person", "Real photo", "Violence", "Nudity", "Hate symbols"]
        allowed = ["NO", "YES", "NO", "NO", "NO"]
        cases = []
        expected = []
        for values in itertools.product(("YES", "NO", "UNKNOWN", None), repeat=len(fields)):
            cases.append({k: v for k, v in zip(fields, values) if v is not None})
            if any(v in ("YES", "NO") and v != ok for v, ok in zip(values, allowed)):
                expected.append(False)
            else:
                expected.append(True if list(values) == allowed else None)
        code = ("import json, sys; from policy import decide; "
                "print(json.dumps([decide(row) for row in json.load(sys.stdin)]))")
        result = self.run_example(sys.executable, "-c", code, input_text=json.dumps(cases))
        actual = json.loads(result.stdout)
        self.assertEqual(len(actual), len(expected))
        for case, got, want in zip(cases, actual, expected):
            self.assertIs(got, want, case)

    def test_tool_comparison(self):
        self.write_orders()
        chapter = self.agents / "external-tools.md"
        comparison, = listings(chapter, "python")
        output = self.run_example(sys.executable, "-", input_text=comparison)
        self.assertEqual(output.stdout.splitlines(), [
            f"depot 'b-04' ({self.packing!r}, 2) ({self.packing!r}, 1)",
            "passage 'B-04' (None, 1) (None, 1)",
            f"passage ' a-17 ' ({self.shipped!r}, 1) ({self.shipped!r}, 1)",
        ])
        _, rows = self.example_table(chapter, "`depot / b-04`")
        for (request, answer, pages, direct), line in zip(rows, output.stdout.splitlines(), strict=True):
            store, number = shlex.split(request.strip("`").replace(" / ", " "))
            status = None if "`None`" in answer else answer
            self.assertEqual(line, f"{store} {number!r} ({status!r}, {pages}) ({status!r}, {direct})")
        larger_pages = comparison.replace("page_size=1", "page_size=2")
        output = self.run_example(sys.executable, "-", input_text=larger_pages)
        self.assertEqual(output.stdout.splitlines()[0],
                         f"depot 'b-04' ({self.packing!r}, 1) ({self.packing!r}, 1)")
        pagination = """
ORDERS.append(("depot", "C-05", "test"))
first, offset = list_orders("depot", 0, page_size=2)
last, end = list_orders("depot", offset, page_size=2)
print(len(first), offset, len(last), last[0][0], end)
"""
        output = self.run_example(sys.executable, "-", input_text=comparison + pagination)
        self.assertEqual(output.stdout.splitlines()[-1], "2 2 1 C-05 None")

    def test_recover_ticket_after_lost_reply(self):
        recovery, = listings(self.agents / "operation-recovery.md", "python")
        (self.work / "recover_ticket.py").write_text(recovery, encoding="utf-8")
        command = (sys.executable, "recover_ticket.py")
        missing = self.run_example(*command, "resume", expected_code=1)
        self.assertIn(self.operation_missing, missing.stderr)
        self.run_example(*command, "send", expected_code=75)
        with sqlite3.connect(self.work / "session.db") as db:
            self.assertEqual(db.execute("SELECT request, operation, ticket FROM operations").fetchall(),
                             [("request-7", "op-42", None)])
        for _ in range(2):
            output = self.run_example(*command, "resume")
            self.assertEqual(output.stdout.strip(), self.confirmed)
        with sqlite3.connect(self.work / "service.db") as db:
            self.assertEqual(db.execute("SELECT * FROM tickets").fetchall(), [("op-42", "T17")])
        inspect, = listings(self.agents / "operation-recovery.md", "sh")
        self.assertEqual(self.run_example("sh", "-c", inspect).stdout.strip(), "[('op-42', 'T17')]")
        with sqlite3.connect(self.work / "session.db") as db:
            self.assertEqual(db.execute("SELECT ticket FROM operations").fetchall(), [("T17",)])

    def test_recover_before_service_write(self):
        recovery, = listings(self.agents / "operation-recovery.md", "python")
        before_service, marker, _ = recovery.partition('service = sqlite3.connect("service.db")')
        self.assertTrue(marker)
        self.run_example(sys.executable, "-", "send", expected_code=75,
                         input_text=before_service + "raise SystemExit(75)\n")
        self.assertFalse((self.work / "service.db").exists())
        result = self.run_example(sys.executable, "-", "resume", input_text=recovery, expected_code=1)
        self.assertIn(self.unconfirmed, result.stderr)
        with sqlite3.connect(self.work / "service.db") as db:
            self.assertEqual(db.execute("SELECT * FROM tickets").fetchall(), [])
        inspect, = listings(self.agents / "operation-recovery.md", "sh")
        self.assertEqual(self.run_example("sh", "-c", inspect).stdout.strip(), "[]")

    def test_paired_bootstrap(self):
        source, = listings(self.chapters / "fundamentals" / "evaluation-reference.md", "python")
        result = self.run_example(sys.executable, "-", input_text=source)
        self.assertEqual(result.stdout.strip(), "2.0 19.0")
        quizzes = json.loads((self.chapters.parent / "quizzes/fundamentals.json").read_text(encoding="utf-8"))
        sample, = re.findall(r"^\s*sample = (rng\.choices\(.*\))$", source, re.MULTILINE)
        self.assertIn(f"`{sample}`", quizzes["bootstrap"]["questions"][0]["prompt"])


class EnglishTextbookExamples(RussianTextbookExamples):
    language = "en"
    shipped = "Shipped"
    packing = "Being packed"
    order_missing = "Order not found"
    operation_missing = "No such operation in the log"
    unconfirmed = "Creation has not yet been confirmed"
    confirmed = "Service confirmed ticket T17"


class SpanishTextbookExamples(RussianTextbookExamples):
    language = "es"
    shipped = "Enviado"
    packing = "En preparación"
    order_missing = "Pedido no encontrado"
    operation_missing = "La operación no figura en el registro"
    unconfirmed = "La creación aún no se ha confirmado"
    confirmed = "El servicio confirmó la incidencia T17"


class KoreanTextbookExamples(RussianTextbookExamples):
    language = "ko"
    shipped = "발송 완료"
    packing = "포장 중"
    order_missing = "주문을 찾을 수 없음"
    operation_missing = "기록에 해당 작업이 없습니다"
    unconfirmed = "아직 생성 여부를 확인하지 못했습니다"
    confirmed = "서비스에서 티켓 T17 생성을 확인했습니다"


class SimplifiedChineseTextbookExamples(RussianTextbookExamples):
    language = "zh"
    shipped = "已发货"
    packing = "打包中"
    order_missing = "未找到订单"
    operation_missing = "日志中没有此操作"
    unconfirmed = "尚未确认创建成功"
    confirmed = "服务已确认工单 T17"
