# Turning a manual check into a test {#agent-script-workshop}

The operator has shown that the two stores give different answers for A-17. Let’s keep a check we can repeat after the next change.

## Four cases in one file {#agent-script-parity}

Save the `test_orders.py` below next to the working [orders.py](#agent-order-example) and run `python3 -m unittest -v test_orders` in that directory. Each test runs the operator’s actual command. All four use `check_lookup` to check the result, supplying their own store, number, and expectations. An exit code of 1 from `orders.py` is expected for a missing order. If the program returns that code and prints “Order not found,” the test passes.

```python
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("orders.py")


class OrderLookupTests(unittest.TestCase):
    def check_lookup(self, store, number, expected_status, expected_code):
        result = subprocess.run(
            [sys.executable, str(APP), "--store", store, "--number", number],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected_code, result.stderr)
        self.assertEqual(result.stdout.strip(), expected_status)

    def test_north(self):
        self.check_lookup("north", " a-17 ", "Ready for pickup", 0)

    def test_same_number_in_south(self):
        self.check_lookup("south", "A-17", "Shipped", 0)

    def test_spaces_in_source(self):
        self.check_lookup("north", "b-04", "Being packed", 0)

    def test_missing_in_selected_store(self):
        self.check_lookup("south", "B-04", "Order not found", 1)
```

All four tests pass on the working version. Two fail with the original bug: South gets the other store’s status for A-17, and B-04 is found outside the selected store. Next, [check whether those tests are sufficient for acceptance](#agent-acceptance).

!!! analogy "Everyday analogy"
    After replacing a hotel lock, try two key cards. The guest’s card should open the door, and the neighboring guest’s card should leave it locked. Trying only the first card would miss a lock that opens for everyone. In the lookup tests, B-04 must be found in North and produce “Order not found” in South.

## If the project already has one-off scripts {#agent-script-inventory}

This example uses a POSIX `sh` shell. Suppose support wrote separate checks for North and South over the past month. Compare them with the first two tests above.

Here are the two scripts from the working directory. Save them next to `orders.py`. The first, `check-north.sh`, checks a number entered in lowercase with spaces around it.

```sh
#!/bin/sh
status=$(python3 orders.py --store north --number ' a-17 ') || exit 1
[ "$status" = "Ready for pickup" ]
```

The second, `check-south.sh`, checks the other store.

```sh
#!/bin/sh
status=$(python3 orders.py --store south --number 'A-17') || exit 1
[ "$status" = "Shipped" ]
```

Run `sh check-north.sh` and immediately check `echo $?`. Repeat for `check-south.sh`. On the working version, both checks are silent and exit with code 0. If the lookup compares only the order number, the North check still passes and the South check returns 1.

The old scripts exercise the same command with different data. In `test_orders.py`, `check_lookup` handles the shared invocation. Two separate tests preserve the original expectations. Two more cover whitespace in stored data and a miss at the selected store.

Before replacing the scripts, run the old and new checks against the same data, including a version with a known defect. If an old script exercised a real service, keep that integration check as well. Switch CI and other callers to the common command after comparing the results.
