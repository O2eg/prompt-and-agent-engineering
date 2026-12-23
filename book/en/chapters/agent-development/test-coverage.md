# Using test coverage to improve code quality {#agent-coverage data-edition-fallback="agent-independent-verification"}

Suppose your CI report shows code coverage rising from 82% to 90%. Your manager asks which bugs the team will now catch before release. The agent reports how many tests it added. How can you tell whether those tests would detect lost data, a calculation error or a failure at the boundary of an allowed range?

The *code coverage* report shows which parts of the program ran during measurement. It helps you locate code the tests never exercised. To judge test quality, look at **what each test expected and which errors it could detect**.

!!! misconception "Common misconception"
    “A test that executes every line of a function will catch every bug in it.”

    Suppose a test calculates an order total and checks only that no exception was raised. Even if shipping is added twice, every line could run and the test still pass. Compare the total with an independent calculation from the order terms.

## Reading line and branch coverage reports {#agent-coverage-report}

!!! principle "Engineering principle"
    **First identify what the coverage tool counts and what it divides that count by.** Two reports can show the same percentage while measuring different files, test runs or units of execution. Check what the tests actually verified.

| Metric | How to read the result | What the metric cannot tell you |
| --- | --- | --- |
| Line coverage | The tests executed 164 of the module’s 200 executable lines, giving 82% line coverage. | Did the tests check the results of the calculations on those lines? |
| Branch coverage | The tests took one of the two possible paths out of a condition, covering 50% of its branches. | Did the tests exercise the exact value where the condition changes its outcome? |
| Coverage of changed lines (*diff coverage*) | Compared with the baseline revision, the change adds or modifies 20 executable lines. The tests executed 15 of them, giving 75% coverage of the change. | Which lines in the existing code called by the new function remain untested? |

**How overall coverage can hide a local risk.** Suppose tests exercise 9,500 of the project’s 10,000 executable lines. An agent adds 20 lines to recover a document after a crash. The tests execute none of them. Overall coverage is still high at 9,500 / 10,020 ≈ 94.8%, so the change passes a 90% threshold. Yet coverage of the new recovery logic is 0%.

Ask the agent to list the files and lines the tests missed and the branches they never took. Check that the report includes modules the tests never imported. If a queue worker runs in a separate process, verify that it collected coverage data and that the report includes those data. A file missing from the report calls for a different investigation than a file with 0% coverage.

!!! result-check "How to verify the result"
    Suppose yesterday’s report showed 80 of 100 lines executed. Today it shows the same 80 out of 90. Before claiming that coverage improved from 80% to 88.9%, find out whether someone deleted unused code or simply excluded ten untested lines from the report. Either way, the tests haven’t exercised any additional lines.

## Exercise. What can tests with 100% coverage miss? {#agent-coverage-lab}

!!! principle "Engineering principle"
    **Check which branches the tests executed and which incorrect results they would catch.** Two inputs can exercise both branches yet miss an error exactly at the boundary.

**For practice** you need Python 3.12 with the `venv` module, a terminal and an empty directory. These commands apply to Linux and macOS. Installation requires access to the coverage.py package. On Windows, use `.venv\Scripts\python.exe` in place of `.venv/bin/python`. Run every command from the directory you created.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install coverage==7.6.1
```

The editor must choose a large thumbnail whenever the **source image is at least 1920 pixels wide**, including at exactly 1920 pixels. Save this implementation in `preview.py`.

```python
def preview_size(width):
    size = "small"
    if width >= 1920:
        size = "large"
    return size
```

Save the following three tests in `test_preview.py` in the same directory. Run just the first test to begin with.

```python
import unittest
from preview import preview_size


class PreviewTests(unittest.TestCase):
    def test_wide(self):
        self.assertEqual(preview_size(2560), "large")

    def test_narrow(self):
        self.assertEqual(preview_size(1280), "small")

    def test_boundary(self):
        self.assertEqual(preview_size(1920), "large")
```

**Step 1. Measure one test.** Only run the test for wide images.

```sh
.venv/bin/python -m coverage run --branch -m unittest test_preview.PreviewTests.test_wide
.venv/bin/python -m coverage report -m preview.py
```

In the report for `preview.py`, `Stmts` lists 5 executable statements and `Miss` shows 0 missed. The count includes executing the function definition at import time. Line coverage is 100%. The test has yet to take the branch from the condition straight to `return`, skipping the assignment of `"large"`.

With `--branch`, coverage.py counts both statements and branch destinations in the final `Cover` percentage. This run exercised five statements and one of two branch destinations. That gives `(5 + 1) / (5 + 2) ≈ 86%`. The `Missing` column shows `3->5`, the missing transition from line 3 to line 5. [How coverage.py measures branch coverage](https://coverage.readthedocs.io/en/latest/branch.html)

**Step 2. Exercise both outcomes of the condition.** Include a narrow image in the run. In this example each `coverage run` records results for that run alone.

```sh
.venv/bin/python -m coverage run --branch -m unittest test_preview.PreviewTests.test_wide test_preview.PreviewTests.test_narrow
.venv/bin/python -m coverage report -m preview.py
```

Both tests pass and `Cover` is 100%. Now replace `>= 1920` with `> 1920` in the exercise copy of `preview.py` and repeat the commands from step 2. Both tests still pass. They still exercise both branches and coverage remains at 100%. Yet the editor now selects a small thumbnail for images exactly 1920 pixels wide.

**Step 3. Test the requirement.** Run all three tests against the faulty version.

```sh
.venv/bin/python -m coverage run --branch -m unittest -v test_preview
.venv/bin/python -m coverage report -m preview.py
```

The `test_boundary` test catches the difference between `"small"` and `"large"`. The first command fails, yet the second still reports 100% coverage. In CI, check the test exit status separately from the coverage report. A successful report must never mask a failed test.

!!! result-check "How to verify the result"
    Restore `>= 1920` in `preview.py` and repeat step 3. All three tests should pass. The two tests in step 2 already gave 100% coverage. The third test adds something the percentage misses. It catches the error at exactly 1920 pixels. Ask the agent to report that improvement.

## Setting a coverage target and assessing the value of new tests {#agent-coverage-target}

!!! principle "Engineering principle"
    **Tie the coverage target to a risk users face.** Agree on what to measure, which scenarios are mandatory and which defects the tests must catch. No single percentage suits every project.

Suppose a team is improving document import. The module has 200 executable lines. The initial run exercises 164 of them, or 82%. The team chooses a target of 90% line coverage for this exercise. With the code and measurement settings unchanged, the tests must exercise at least 180 lines, another 16. This number alone cannot tell you how many tests to write.

1. **Record the baseline.** Save the code revision, command, configuration, test suite, coverage exclusions and per-file report. For a line coverage target, use the line counts. In the exercise, `--branch` made the overall percentage include branch destinations too.
2. **Prioritize failures by their impact.** First check that the original document remains available if the last page fails to load and that retrying the import does not duplicate pages. A test of the help text might execute more lines while leaving both risks unchecked.
3. **Use an independent reference.** Import a file with two distinct pages. Compare the page count, contents and order with the source file. In a separate copy of the code, introduce a known defect by replacing the second page with a copy of the first. Verify that the test fails when it compares the contents.
4. **Measure the cost.** Time the new tests both in isolation and in the full suite. If a test passes only after another test runs, look for shared state. Start by replacing slow tests that duplicate the same scenario.
5. **Enforce the checks in CI.** Compare coverage for the module and for the changed lines with their respective thresholds. In a legacy project, you can start by preventing a drop in coverage and tracking new branches separately. Keep critical scenarios mandatory regardless of the percentage.

**When a coverage gap points to a design problem.** Suppose the only way to test a failure on the last page is to launch the entire editor and wait for a network outage. Ask the agent to trace where the importer reads each page and where it decides whether to save the document.

If the importer accepts a function for reading pages, a test can pass in a function that returns two pages and fails on the third. The test can then verify on every run that the previously stored document is intact. Keep an integration test that reads a real file too. If the agent was asked only to add tests, agree separately on any changes to the importer.

**Try a coverage threshold in the exercise directory.** The commands below measure line coverage again for a single file, this time without branch tracking. The 90% threshold is an example.

```sh
.venv/bin/python -m coverage run -m unittest test_preview
.venv/bin/python -m coverage report --fail-under=90 preview.py
```

If coverage falls below the threshold, `coverage report` exits with code `2`. The threshold applies to the combined coverage of the files in the report. To check only changed lines, compare the line-by-line execution data with the diff against the chosen baseline revision. [Setting a coverage threshold in coverage.py](https://coverage.readthedocs.io/en/latest/commands/cmd_reporting.html)

!!! result-check "How to verify the result"
    Suppose the agent raises the importer’s coverage to 91%, yet all tests still pass when the second page is replaced with a copy of the first. The percentage meets the target, but the tests missed a required content check. Ask the agent to show a test that passes on the correct version and fails on the defective one because the page contents differ. For a larger batch of checks, see [assigning autonomous work to an agent](#agent-autonomy-coverage).
