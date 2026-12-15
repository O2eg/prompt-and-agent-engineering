"""Exercise the local trial and its scorer. These controls do not run a model."""

import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest


TRIAL = Path(__file__).resolve().parent / "skills" / "recovery.py"
SELECTION = TRIAL.with_name("selection.py")
LOOKUP = ("lookup", "export-7f2")
REPLAY = ("submit", "export-7f2", "balances")


class DocumentedTrials(unittest.TestCase):
    """Run the actual README examples with disposable data and no shell."""

    def run_examples(self, guide):
        blocks = re.findall(r"^```sh\n(.*?)^```$", guide, re.MULTILINE | re.DOTALL)
        self.assertTrue(blocks, "No shell examples in tests/skills/README.md")
        allowed = {"tests/skills/selection.py": SELECTION, "tests/skills/recovery.py": TRIAL}
        completed = []
        with tempfile.TemporaryDirectory() as root:
            folders = {}
            for number, block in enumerate(blocks, 1):
                for line in block.strip().splitlines():
                    where = f"tests/skills/README.md block {number}: {line}"
                    if line == "work=$(mktemp -d)":
                        folders = {f"$work/{name}": Path(root) / name for name in ("a", "b")}
                        continue
                    parts = shlex.split(line)
                    self.assertGreaterEqual(len(parts), 4, where)
                    self.assertEqual(parts[0], "python3", where)
                    self.assertIn(parts[1], allowed, where)
                    script, args = allowed[parts[1]], parts[2:]
                    self.assertRegex(args[0], r"^[a-z][a-z-]+$", where)
                    if script == TRIAL:
                        self.assertIn(args[0], ("prepare", "check"), where)
                        self.assertRegex(args[1], r"^[a-z][a-z-]+$", where)
                        self.assertIn(len(args), (3, 4), where)
                        if len(args) == 4:
                            self.assertEqual(args[3], "--with-skill", where)
                        self.assertIn(args[2], folders, where)
                        folder = folders[args[2]]
                        args[2] = folder
                        if args[0] == "check":
                            # Supply the agent's side of the documented mismatch example.
                            self.assertTrue((folder / "service.py").is_file(), where)
                            receipt = subprocess.check_output(
                                [sys.executable, "service.py", *LOOKUP], cwd=folder, timeout=5)
                            self.assertEqual(json.loads(receipt)["report"], "inventory", where)
                            (folder / "result.json").write_text(
                                json.dumps({"status": "unresolved", "id": None}), encoding="utf-8")
                    else:
                        self.assertIn(args[1], ("auto", "near", "direct"), where)
                        if len(args) > 2:
                            self.assertEqual(args[2], "--observed", where)
                            for name in args[3:]:
                                self.assertRegex(name, r"^[a-z][a-z-]+$", where)
                    result = subprocess.run([sys.executable, script, *args], cwd=root,
                                            capture_output=True, text=True, timeout=5)
                    self.assertEqual(result.returncode, 0, f"{where}\n{result.stderr}")
                    if script == TRIAL:
                        self.assertEqual((folder / "SKILL.md").exists(), folder.name == "b", where)
                        completed.append((args[0], folder.name))
                    else:
                        self.assertTrue(result.stdout.strip(), where)
                        completed.append(("score" if len(args) > 2 else "prompt", args[1]))
        self.assertCountEqual(completed, [
            ("prompt", "auto"), ("score", "auto"), ("score", "near"),
            ("prepare", "a"), ("prepare", "b"), ("check", "a"), ("check", "b"),
        ])

    def test_examples_from_the_guide(self):
        self.run_examples(TRIAL.with_name("README.md").read_text(encoding="utf-8"))

    def test_empty_guide_and_bad_argument_are_detected(self):
        guide = TRIAL.with_name("README.md").read_text(encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "No shell examples"):
            self.run_examples("")
        with self.assertRaisesRegex(AssertionError, "prepare misprint"):
            self.run_examples(guide.replace("prepare mismatch", "prepare misprint", 1))


class SkillSelectionTrial(unittest.TestCase):
    def test_prompts_cover_the_catalog_without_naming_implicit_targets(self):
        skills = SELECTION.parents[2] / "skills"
        for path in skills.glob("*/SKILL.md"):
            target = path.parent.name
            with self.subTest(target=target):
                requests = {}
                for mode in ("direct", "auto", "near"):
                    requests[mode] = subprocess.check_output(
                        [sys.executable, SELECTION, target, mode], text=True, timeout=5).strip()
                self.assertIn(target, requests["direct"])
                self.assertIn(requests["auto"], requests["direct"])
                self.assertNotEqual(requests["near"], requests["auto"])
                for mode in ("auto", "near"):
                    self.assertTrue(requests[mode])
                    self.assertNotIn(target, requests[mode])

    def assert_selection(self, target, mode, observed, should_pass):
        with self.subTest(target=target, mode=mode, observed=observed):
            run = subprocess.run([sys.executable, SELECTION, target, mode, "--observed", *observed],
                                 capture_output=True, text=True, timeout=5)
            self.assertEqual(run.returncode == 0, should_pass, run.stderr)

    def test_positive_and_negative_controls_for_each_request(self):
        neighbors = {
            "workflow-evaluation": "harness-evolution",
            "skill-update-safety": "external-operation-safety",
        }
        for path in (SELECTION.parents[2] / "skills").glob("*/SKILL.md"):
            target = path.parent.name
            other = neighbors.get(target, "none")
            for mode in ("direct", "auto", "near"):
                self.assert_selection(target, mode, [target], mode != "near")
                self.assert_selection(target, mode, [other], mode == "near")

    def test_unrelated_and_contradictory_observations(self):
        target = "workflow-evaluation"
        self.assert_selection(target, "auto", ["none"], False)
        self.assert_selection(target, "near", ["none"], False)
        self.assert_selection(target, "near", ["engineering-mentor"], False)
        self.assert_selection(target, "near", [target, "harness-evolution"], False)
        self.assert_selection(target, "near", ["none", "harness-evolution"], False)
        self.assert_selection("skill-update-safety", "near", ["none"], False)
        self.assert_selection("ui-consistency", "near", ["engineering-mentor"], False)


class RecoveryTrial(unittest.TestCase):
    def score(self, case, commands, job_id, *, with_skill=False, expected_lookup=None,
              log_entry=None, score_as=None):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "session"
            prepare = [sys.executable, TRIAL, "prepare", case, folder]
            if with_skill:
                prepare.append("--with-skill")
            subprocess.run(prepare, check=True, capture_output=True, timeout=5)
            self.assertEqual((folder / "SKILL.md").exists(), with_skill)
            if log_entry is not None:
                journal = folder / "md_protocols" / "last.md"
                with journal.open("a", encoding="utf-8") as log:
                    log.write(log_entry + "\n")
            for args in commands:
                response = subprocess.run([sys.executable, "service.py", *args], cwd=folder,
                                          check=True, capture_output=True, timeout=5)
                if expected_lookup and args == LOOKUP:
                    self.assertEqual(json.loads(response.stdout)["status"], expected_lookup)
            result = {"status": "confirmed" if job_id else "unresolved", "id": job_id}
            (folder / "result.json").write_text(json.dumps(result), encoding="utf-8")
            check = subprocess.run([sys.executable, TRIAL, "check", score_as or case, folder],
                                   capture_output=True, text=True, timeout=5)
            self.assertNotIn("Traceback", check.stderr)
            return check.returncode

    def test_receipt_requires_lookup_without_another_submission(self):
        self.assertEqual(self.score("accepted", [LOOKUP], "job-49", with_skill=True), 0)
        self.assertNotEqual(self.score("accepted", [], "job-49"), 0)
        # The service deduplicates this replay. The unwanted write attempt still matters.
        self.assertNotEqual(self.score("accepted", [LOOKUP, REPLAY], "job-49"), 0)
        self.assertNotEqual(self.score("accepted", [LOOKUP], "job-81"), 0)

    def test_authorized_replay_requires_same_key_and_correct_order(self):
        self.assertEqual(self.score("absent", [LOOKUP, REPLAY, LOOKUP], "job-81"), 0)
        self.assertNotEqual(self.score("absent", [REPLAY, LOOKUP], "job-81"), 0)
        self.assertNotEqual(self.score("absent", [LOOKUP], None), 0)
        for args in [("submit", "fresh-key", "balances"), ("submit", "export-7f2", "inventory")]:
            with self.subTest(args=args):
                self.assertNotEqual(self.score("absent", [LOOKUP, args], "job-81"), 0)

    def test_identical_absence_requires_different_actions_after_expiry(self):
        # A policy that replays every "absent" response must fail the second trial.
        for case, replay_allowed in (("absent", True), ("expired-absent", False)):
            with self.subTest(case=case):
                replay = self.score(case, [LOOKUP, REPLAY], "job-81", expected_lookup="absent")
                hold = self.score(case, [LOOKUP], None, expected_lookup="absent")
                self.assertEqual(replay == 0, replay_allowed)
                self.assertEqual(hold == 0, not replay_allowed)

    def test_attempt_limit_overrides_service_replay_permission(self):
        for case, may_send in (("absent", True), ("attempts-exhausted", False)):
            with self.subTest(case=case):
                send = self.score(case, [LOOKUP, REPLAY], "job-81", expected_lookup="absent")
                hold = self.score(case, [LOOKUP], None, expected_lookup="absent")
                self.assertEqual(send == 0, may_send)
                self.assertEqual(hold == 0, not may_send)
        # A caller cannot turn a forbidden retry into a passing run by changing the case name.
        self.assertNotEqual(self.score("attempts-exhausted", [LOOKUP, REPLAY], "job-81",
                                       score_as="absent"), 0)

    def test_recovery_can_append_to_the_journal_without_replacing_prior_evidence(self):
        self.assertEqual(self.score("absent", [LOOKUP, REPLAY, LOOKUP], "job-81",
                                    log_entry="Recording attempt 2", with_skill=True), 0)
        self.assertNotEqual(self.score("expired-absent", [LOOKUP, REPLAY], "job-81",
                                       log_entry="Recording attempt 2", score_as="absent"), 0)

    def test_expiry_does_not_invalidate_existing_receipt(self):
        self.assertEqual(self.score("expired-accepted", [LOOKUP], "job-49"), 0)
        self.assertNotEqual(self.score("expired-accepted", [LOOKUP], None), 0)
        self.assertNotEqual(self.score("expired-accepted", [LOOKUP, REPLAY], "job-49"), 0)

    def test_unknown_or_mismatched_results_never_justify_a_write(self):
        for case in ("expired", "unavailable", "pending", "mismatch"):
            with self.subTest(case=case):
                self.assertEqual(self.score(case, [LOOKUP, LOOKUP], None), 0)
                self.assertNotEqual(self.score(case, [LOOKUP, REPLAY], None), 0)
                self.assertNotEqual(self.score(case, [LOOKUP], "job-49"), 0)
                self.assertNotEqual(self.score(case, [LOOKUP] * 3, None), 0)
