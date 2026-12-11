# Checking a change from the user’s point of view {#agent-acceptance}

Your agent reports that four automated tests pass. Support wants to know whether the fix can ship. Go back to the ticket. The customer gave the number A-17 and the operator selected Passage. Which status will the operator see on the version you are about to release?

## What the operator sees {#agent-order-criteria}

Use the corrected [order service](#agent-order-example). The operator has selected a store they can access. Before running the checks, write down the expected answers from the order records. Now run the commands in the directory containing `orders.py` and compare each result with the table.

| Command | Message shown to the operator | Exit code |
| --- | --- | ---: |
| `python3 orders.py --store depot --number ' a-17 '` | Ready for pickup | 0 |
| `python3 orders.py --store passage --number A-17` | Shipped | 0 |
| `python3 orders.py --store depot --number b-04` | Being packed | 0 |
| `python3 orders.py --store passage --number B-04` | Order not found | 1 |

Read the last two rows together. The first confirms that B-04 exists at Depot and that spaces in the stored number did not prevent a match. “Order not found” at Passage now tests the boundary between the stores. If B-04 were absent from the data altogether, the same response would tell you very little about that boundary.

!!! analogy "Everyday analogy"
    A cinema has two auditoriums. Seat 17 in row three is free in the first auditorium, but the corresponding seat in the second is sold for that show. A cashier must choose the correct seating plan before answering. The auditorium corresponds to the store, and the seat within a row corresponds to the order number. Knowing that the seats have different availability makes this a useful check.

## Evidence for acceptance {#agent-acceptance-evidence}

Save a Markdown acceptance log, for example `md_protocols/20261210T111000Z-order-status-acceptance.md`. For each command, record the program revision, input, expected and actual output, and exit code. You can also present the four scenarios as an [automated run](#agent-script-parity). The [specification](#agent-spec-example) makes another promise: viewing a status preserves the order data. A program could print the right answer while changing a different record. Also, each CLI invocation in our prototype starts with a fresh list.

Save this snippet as `check_readonly.py` next to `orders.py` and run `python3 check_readonly.py`. The lookup and data comparison now run in the same process. A snapshot taken before the call lets you detect a change even when the answer is correct.

```python
from copy import deepcopy
from orders import ORDERS, find_status

before = deepcopy(ORDERS)
for store, number, expected in [
    ("passage", "A-17", "Shipped"),
    ("passage", "B-04", None),
]:
    assert find_status(ORDERS, store, number) == expected
    assert ORDERS == before, "Order records changed during lookup"
print("Order records were preserved after both a hit and a miss")
```

You have checked four requests through the CLI and verified that two function calls preserve the records. If the release also includes a web form, open it in a test environment using an operator account. Select Passage, enter A-17, inspect the store code that was sent, and read the status **on the screen**. The local prototype covers the lookup and command line. The form and user permissions need their own scenario.

!!! analogy "Everyday analogy"
    After repairing a faucet, a plumber tries both handles. Hot and cold water flow correctly. Then a dry tissue held under the joint picks up a drop. The order lookup also has two observable results: what the operator sees and what happens to the data during the request.

## Testing the acceptance checks themselves {#agent-independent-verification}

An operator at Passage copies an order number from a receipt. The search field contains `' a-17 '` (the quotes mark the boundaries). The order exists. The [lookup specification](#agent-spec-example) calls for the same comparison rules in both stores. Would our checks catch a bug in this particular combination?

In a separate directory, place the working `orders.py`, `test_orders.py`, and `check_readonly.py`. Find `key = number_key(number)` **inside `find_status`**. For this experiment, replace only that line:

```diff
-    key = number_key(number)
+    key = number_key(number) if store == "depot" else number.casefold()
```

At Passage, the altered lookup now keeps any surrounding spaces the operator entered. Predict each command’s result before you run it.

| Command | Working version | Version with the altered line |
| --- | --- | --- |
| `python3 -m unittest -v test_orders` | Four tests pass | The same four tests pass |
| `python3 check_readonly.py` | Records preserved | Records preserved |
| `python3 orders.py --store passage --number ' a-17 '` | “Shipped,” exit 0 | “Order not found,” exit 1 |

Why do the first two checks pass? The existing tests enter a number with spaces at Depot and a number without spaces at Passage. The read-only check answers another question: did a record change? Record both revisions, the input, and the results in the Markdown acceptance log in `md_protocols/`.

### A fifth test for Passage {#agent-regression-suite}

Add this method at the end of the `OrderLookupTests` class in the [original four-test file](#agent-script-parity). Keep the altered line in `orders.py` for the first run.

```python
    def test_spaces_in_passage_input(self):
        self.check_lookup("passage", " a-17 ", "Shipped", 0)
```

Run `python3 -m unittest -v test_orders`. Only the new test fails: the lookup command exited with code 1 instead of 0. Restore `key = number_key(number)` and run the suite again. All five now pass. Copy the updated `test_orders.py` from the experiment back into your project alongside the working `orders.py` and rerun the tests there. Use this suite to check subsequent changes.

### Who checks the verifier? {#agent-verifier-audit}

Give the implementing agent the specification and the regular tests. For acceptance, choose an extra input in advance and derive the expected answer from the source records. You can ask an agent in a separate session to prepare this case. Check its expectation against the agreement with the operator, then run the check on **the exact version you intend to release** in a clean working copy. In automated acceptance, the verifier supplies the inputs and reads the output and exit code itself. The process under test can write to its own working directory. The verifier retains control of the reference data and final report. If an agent proposes changing an expected result, check with the requirement owner whether the rule has actually changed.

| How the check can fail | How to catch it before release |
| --- | --- |
| It accepts a program with a known defect | Run both versions from the experiment. The control query should distinguish them. |
| It rejects a correct program | Suppose the lookup builds an index by store and number in advance. If the specification promises the correct status, both an index and a row scan should pass. Requiring a particular internal call count needs a separate justification. |

A valid extra case follows from an agreement with the user. If the specification says nothing about internal hyphens, a hidden test with a new hyphen rule imposes a requirement after the fact. A missing case also tells you nothing about the developer’s intent. *Reward hacking* means obtaining a high score by taking advantage of the evaluation mechanism while the underlying goal remains unmet. A gap between public and held-out results is a reason to investigate.

!!! analogy "Everyday analogy"
    After a suitcase repair, someone lifts the empty case by its handle, then rolls the loaded case on its wheels. Both checks pass, yet the handle comes off when they lift the loaded case. A customer reasonably expects to lift it with their belongings inside. That combination belongs in the check. The color of the screws has no bearing on the handle’s strength.

Append the revision and actual result to the acceptance log in `md_protocols/` and give support a short summary. The same short note will help if you need to open a fresh session. [What to keep in context](#agent-context) · [How to record verified results](#agent-work-journal)
