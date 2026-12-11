"""Repeat selected offline examples from both textbook editions."""

import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest


BOOK = Path(__file__).resolve().parents[1] / "book"


def listings(chapter, language):
    source = chapter.read_text(encoding="utf-8")
    return re.findall(rf"^```{language}\n(.*?)^```$", source, re.MULTILINE | re.DOTALL)


class RussianTextbookExamples(unittest.TestCase):
    language = "ru"
    shipped = "Отправлен"
    packing = "Собирается"
    order_missing = "Заказ не найден"
    operation_missing = "В журнале нет такой операции"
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

    def test_old_scripts_and_combined_suite(self):
        source = self.write_orders()
        chapter = self.agents / "07-consolidating-scripts.md"
        depot, passage = listings(chapter, "sh")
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

    def test_warehouse_patch_and_printed_number(self):
        self.write_orders()
        chapter = self.agents / "10-code-entropy.md"
        source, = listings(chapter, "python")
        patch, = listings(chapter, "diff")
        (self.work / "warehouse.py").write_text(source, encoding="utf-8")

        def label(store, number):
            code = (
                "import sys\n"
                "from warehouse import warehouse_label\n"
                "print(repr(warehouse_label(*sys.argv[1:])))"
            )
            return self.run_example(sys.executable, "-c", code, store, number).stdout.rstrip("\n")

        self.assertEqual(label("passage", " a-17 "), "None")
        self.run_example("patch", "-p0", input_text=patch)
        self.assertEqual(label("passage", " a-17 "), repr(f"A-17: {self.shipped}"))
        self.assertEqual(label("depot", "b-04"), repr(f" B-04 : {self.packing}"))
        self.assertEqual(label("passage", "b-04"), "None")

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
        for program, status, code in [
            (source, self.shipped, 0), (mutant, self.order_missing, 1),
        ]:
            with self.subTest(status=status):
                (self.work / "orders.py").write_text(program, encoding="utf-8")
                test_file.write_text(tests, encoding="utf-8")
                suite = self.run_example(*command)
                self.assertIn("Ran 4 tests", suite.stderr)
                self.run_example(sys.executable, "-", input_text=readonly)
                result = self.run_example(sys.executable, "orders.py", "--store", "passage",
                                          "--number", " a-17 ", expected_code=code)
                self.assertEqual(result.stdout.strip(), status)
                test_file.write_text(tests + "\n" + fifth_test, encoding="utf-8")
                report = self.run_example(*command, expected_code=code).stderr
                self.assertIn("Ran 5 tests", report)
                failures = re.findall(r"^FAIL: (\w+)", report, re.MULTILINE)
                self.assertEqual(failures, ["test_spaces_in_passage_input"] if code else [])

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

    def test_tool_comparison(self):
        self.write_orders()
        comparison, = listings(self.agents / "external-tools.md", "python")
        output = self.run_example(sys.executable, "-", input_text=comparison)
        self.assertEqual(output.stdout.splitlines(), [
            f"depot 'b-04' ({self.packing!r}, 2) ({self.packing!r}, 1)",
            "passage 'B-04' (None, 1) (None, 1)",
            f"passage ' a-17 ' ({self.shipped!r}, 1) ({self.shipped!r}, 1)",
        ])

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
        with sqlite3.connect(self.work / "session.db") as db:
            self.assertEqual(db.execute("SELECT ticket FROM operations").fetchall(), [("T17",)])

    def test_paired_bootstrap(self):
        source, = listings(self.chapters / "fundamentals" / "evaluation-reference.md", "python")
        result = self.run_example(sys.executable, "-", input_text=source)
        self.assertEqual(result.stdout.strip(), "2.0 19.0")


class EnglishTextbookExamples(RussianTextbookExamples):
    language = "en"
    shipped = "Shipped"
    packing = "Being packed"
    order_missing = "Order not found"
    operation_missing = "No such operation in the log"
    confirmed = "Service confirmed ticket T17"
