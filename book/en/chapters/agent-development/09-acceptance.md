# Acceptance testing from the user's perspective {#agent-acceptance}

!!! principle "Engineering principle"
    Suppose every test passes. Can the user actually complete the task? **Try it with the user’s permissions and through the same interface, such as a search form or a command line. Decide in advance what the user should see.** A direct call to an internal function can miss bugs in input handling, record selection or display.

**For this exercise.** Copy `orders.py` and [test_orders.py](#agent-script-parity) to a separate folder. Start by running `python3 -m unittest -v test_orders`. Four tests should pass. To modify the code, read the lines with `-` and `+` as replacements for the old lines. At the end of this chapter, return to the correct implementation and save all five tests.

Let’s return to the educational task of finding an order. The agent reports that four automated tests have been passed. The support team asks whether you can release the fix. The buyer named A-17, and the operator chose Passage. What status will the operator see for the version that you are going to release?

## What the operator should see after looking up an order {#agent-order-criteria}

In the example used in the tutorial, the operator searches for orders through the command line. Take the corrected version of [program orders.py](#agent-order-example). The operator has already selected one of the available stores. To accept the orders, write down the expected responses from the order records in advance. Now, execute the commands in the folder containing `orders.py`, and compare the actual results with each line of the code.

| Command | Message shown to the operator | Exit code |
| --- | --- | ---: |
| `python3 orders.py --store depot --number ' a-17 '` | Ready for pickup | 0 |
| `python3 orders.py --store passage --number A-17` | Shipped | 0 |
| `python3 orders.py --store depot --number b-04` | Being packed | 0 |
| `python3 orders.py --store passage --number B-04` | Order not found | 1 |

The last two rows form a pair. The first confirms that B-04 exists at Depot and that spaces in the stored order number did not prevent a match. The “Order not found” result at Passage now tests whether the lookup respects the store boundary. If B-04 were absent from both stores, the same response would tell us very little about that boundary.

!!! result-check "How to verify the result"
    Look up B-04 at both stores. Compare the message and exit code with the table. The order is missing from Passage, so an exit code of 1 there means the check passed.

## Recording evidence that order lookup works {#agent-acceptance-evidence}

During the local verification of the order, specify the verified code version and any uncommitted changes. On the overall staging environment, [link the test request with the version of the working service](#agent-stage-delivery). Otherwise, the successful acceptance may refer to an earlier version of the product.

!!! principle "Engineering principle"
    The request for status information can return the correct answer, and at the same time, it can also change the status of another order. **Save a separate copy of the list of orders before calling the search function, and compare the entire list after the call.** If the status of one item changes, the total number of orders remains unchanged.

Save the acceptance results in a Markdown file such as `md_protocols/20261210T111000Z-order-status-acceptance.md`. Record the program version, input, expected and actual output, and exit code for each command. You can also [automate these four scenarios](#agent-script-parity). The [specification](#agent-spec-example) makes one more promise. Looking up an order must leave all order records unchanged. The program could print the right answer while modifying another record. In this prototype, each invocation recreates the list from scratch.

Save this fragment alongside `orders.py` as `check_readonly.py`. Then run `python3 check_readonly.py`. The script calls `find_status` and compares the list of orders `ORDERS` with its original copy in a single Python process. This allows us to detect changes in memory before the program terminates.

```python
from copy import deepcopy
from orders import ORDERS, find_status

before = deepcopy(ORDERS)
for store, number, expected in [
    ("passage", "A-17", "Shipped"),
    ("passage", "B-04", None),
]:
    actual = find_status(ORDERS, store, number)
    if actual != expected:
        raise AssertionError((store, number, expected, actual))
    if ORDERS != before:
        raise AssertionError("Order records changed during lookup")
print("Order records unchanged after a hit and a miss")
```

Run the check again with `python3 -O check_readonly.py`. In optimized mode, [Python removes `assert` statements](https://docs.python.org/3/using/cmdline.html#cmdoption-O), including any calls inside them. Here the lookup runs on a separate line. The `if` statements check the result and verify that the records are intact in both modes.

The four executions of `orders.py` verified the results of the search command. Two calls to `find_status` in `check_readonly.py` confirmed that the order list remained unchanged. If there’s also a web form included in the delivery package, open it in the test environment using the operator’s account. Select “Passage”, enter “A-17”, check the store’s code, and read the status **on the screen**. In the local prototype, there’s a search function and a command line interface. The functionality of the form and verifying user permissions require a separate script.

!!! result-check "How to verify the result"
    In a copy of `check_readonly.py`, insert `ORDERS[0] = ("depot", "A-17", "Canceled")` immediately before `if ORDERS != before:` at the same indentation level. Each order record is a tuple, so you replace the whole tuple to change one field. The number of records stays the same.

    Run `python3 check_readonly.py`. We searched for orders in Passage, and changed their status in Depot. The search result remains the same, but when comparing the entire list, it should indicate “The status of the orders has changed after the search.” Remove the placeholder and make sure the check is performed again.

## Checking whether acceptance tests catch an order lookup bug {#agent-independent-verification}

!!! principle "Engineering principle"
    If the test calculates the expected status of the order using the same search function that it checks, it may return an incorrect answer as correct. **Obtain the expected result from the requirements and input data, regardless of the code being tested.** In this case, any implementation errors will not affect the benchmark result either.

Suppose an operator at Passage copies the order number from a receipt. The search field now contains `' a-17 '` (the quotes mark the boundaries of the input). The order exists. The [lookup specification](#agent-spec-example) defines the same comparison procedure for both stores. Let’s see whether our acceptance checks catch a bug in this particular combination of conditions.

In a separate directory, place a working copy of [orders.py](#agent-order-example), [test_orders.py with four tests](#agent-script-parity) and [check_readonly.py](#agent-acceptance-evidence). To introduce a deliberate bug, change just the line `key = number_key(number)` **inside `find_status`** as shown below.

```diff
-    key = number_key(number)
+    key = number_key(number) if store == "depot" else number.casefold()
```

The lookup now keeps any leading and trailing spaces in the order number the operator enters at Passage. Predict the result of each command before running it.

| Command | Working version | Version with the modified line |
| --- | --- | --- |
| `python3 -m unittest -v test_orders` | All 4 tests pass | The same 4 tests pass |
| `python3 check_readonly.py` | Records unchanged | Records unchanged |
| `python3 orders.py --store passage --number ' a-17 '` | “Shipped”, exit code 0 | “Order not found”, exit code 1 |

The existing tests try an order number with spaces only at Depot. At Passage they use a number without spaces. The `check_readonly.py` script checks whether the lookup changes any order records. In a Markdown file under `md_protocols/`, record both versions of `orders.py`, the command that looks up the number with spaces and the output from each version.

**How should you determine the expected result for the fifth test?** Suppose the test derives the expected exit code from the faulty `find_status` function itself. The function returns `None`, so the test expects exit code 1. Compare the two ways of checking the result for `passage / " a-17 "`.

```{.text .ascii-diagram role="img" aria-label="The bug produces exit code 1. An expected value computed by the same lookup also gives 1 and the test passes. The specification for A-17 requires 0 and Shipped, so an independent test fails."}
passage / " a-17 "  -->  “Order not found”, exit code 1
  |
  +--> Expected result from the same find_status
  |    “Order not found”, exit code 1  --> test misses the bug
  |
  +--> Expected result from the spec and order A-17
       “Shipped”, exit code 0          --> test catches the bug
```

The specification says to ignore leading and trailing spaces in the order number. Passage lists A-17 as “Shipped”. Check both the message and exit code 0.

### A fifth test for spaces around the order number {#agent-regression-suite}

In the experimental copy of `orders.py`, `find_status` fails to strip spaces from the order number at Passage. The four existing tests miss this bug. Leave it in place for the first run of the new test. Add the method below at the end of the `OrderLookupTests` class in [test_orders.py](#agent-script-parity).

```python
    def test_spaces_in_passage_input(self):
        self.check_lookup("passage", " a-17 ", "Shipped", 0)
```

Run `python3 -m unittest -v test_orders`. Only the new test should fail because the lookup command exits with code 1 instead of 0. Restore `key = number_key(number)` and rerun the suite. All five tests should now pass. Copy the updated `test_orders.py` into the working project alongside the correct `orders.py` and run the suite there too. Keep these tests for future changes.

!!! result-check "How to verify the result"
    Open the `unittest` report for `test_spaces_in_passage_input`. The test should fail because the lookup at Passage mishandles leading or trailing spaces in the order number. If it fails while importing the module, it never gets as far as the lookup.

### Checking the acceptance tests themselves {#agent-verifier-audit}

!!! principle "Engineering principle"
    An overly strict test can reject a correct solution. **Test the behavior the specification requires.** If the only requirement is to return the correct order status, both a sequential scan and an index lookup are valid. You can switch algorithms without changing the acceptance criteria.

Give the agent responsible for acceptance the specification and the existing tests. The five tests already cover all four combinations of the two stores and order numbers A-17 and B-04. For an independent check, vary one more input condition allowed by the specification. In a separate session, ask another agent to derive the expected status from the original order records. Compare that answer with the lookup rules agreed with the operator.

**Testing with two spaces.** In the directory containing the working `orders.py` and `test_orders.py`, look up `b-04` at Depot with two spaces on each side. In Bash, quotes preserve the spaces in the argument. Print the exit code immediately after the lookup.

```sh
python3 orders.py --store depot --number '  b-04  '
echo $?
```

According to the specification, trailing spaces and character cases have no effect on search results. In the Depot, the order B-04 is in the “Being packed” status. Expect this text and code 0.

**Can the five tests catch incomplete whitespace handling?** In a separate copy using Python 3.9 or later, find `number_key` and replace `text.strip().casefold()` with `text.removeprefix(" ").removesuffix(" ").casefold()`. The new expression removes at most one space from each end. Run `python3 -m unittest -v test_orders` and repeat the lookup with two spaces. All five tests pass, but the lookup prints “Order not found” and exits with code 1. Restore `text.strip().casefold()` and check that the additional case passes again. Keep the original five tests for the exercises that follow.

Test **the version you intend to release** in a clean checkout of the source code. For instance, check out the target Git commit without any local edits. Have the test runner pass the store and order number to `orders.py`, capture the status and exit code, and compare both with the expected values. Give the program under test a separate directory for its files. It must have no way to change the expected answers or the final report.

If the agent suggested that the expected status of the order should be changed during testing, ask the person responsible for support to confirm whether the rules for searching have changed, or whether the order itself has changed.

| How the check can fail | How to detect it before release |
| --- | --- |
| Accepted a program with a known bug | Look up `" a-17 "` at Passage in both versions. The defective version prints “Order not found”. The corrected version prints “Shipped”. |
| Rejected a correct program | Suppose the program now looks up orders in an index keyed by store and order number. If the specification requires the correct status, both the index and a list scan should pass. A test that requires a particular number of function calls needs a separate justification. |

The agreement with the user determines whether an extra test case is fair. If the specification says nothing about internal hyphens in order numbers, a hidden test that imposes a new rule about hyphens adds a requirement after the fact. A missed case also tells you nothing about the author’s intentions. The term *reward hacking* describes getting a high score by taking advantage of the evaluation method while leaving the actual task unsolved. A gap between public and held-out test results is a reason to investigate.

!!! analogy "Everyday analogy"
    Imagine that after the repairs, you lift an empty suitcase by its handle. Then, you fill it with items and roll it along on wheels. Both attempts were successful. However, when lifting the suitcase with the load, the attachment becomes loose. The buyer can expect that the suitcase can be lifted along with its contents. Lifting the suitcase with the load tests this combination. The color of the screws has no effect on the strength of the handle.

Record the tested revision and actual response in the acceptance log under `md_protocols/`. Send a short summary to support. If another agent takes over, give it the [task context](#agent-context) and [log of completed checks](#agent-work-journal).

We’ve established what the program returns. The next chapter shows [how to check whether the agent’s tests would detect a wrong answer](#agent-test-audit).

!!! result-check "How to verify the result"
    Imagine replacing a loop over the orders with an index lookup. If the test starts failing even though the messages and exit codes stay the same, which requirement does it actually check? If the specification leaves the search algorithm up to the developer, remove the test’s dependence on that choice.
