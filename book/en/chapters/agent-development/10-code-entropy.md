# Keeping codebase entropy under control {#agent-code-entropy}

A month after the fix, the warehouse asks for an order-status screen like the one support uses. You give the task to an agent in a fresh session. It finds the warehouse module and adds a lookup function there. Both screens look fine for `A-17`. But for `a-17` at Passage, support sees “Shipped” while the warehouse sees “Order not found.” The project now has two lookup functions, and only one handles differences in case. Where would you look in the change to catch that before release?

## How a small convenience makes the next change expensive {#agent-entropy-signals}

**Codebase entropy** is an informal name for the inconsistencies and unnecessary dependencies that accumulate until the consequences of a change become hard to predict. Ask two concrete questions here: how many implementations must you find to change one rule, and which user gets the wrong answer if you miss one?

| What you notice during review | Why it matters | How to investigate |
| --- | --- | --- |
| Warehouse and support compare numbers differently | A customer receives conflicting answers | Enter `passage / a-17` on both screens and check both results against the same source record. |
| The store-selection rule is repeated in the form, service, and export | A caller that skips the condition can return another store’s status | Trace one request and identify where the store of the returned record is actually determined. |
| A shared function has accumulated `for_support` and `for_receipt` switches | Even changing a receipt label requires understanding multiple mode combinations | Compare what each caller needs. Printing and lookup may change for different reasons. |
| Three similar check scripts have appeared | Their names don’t tell you whether they verify just exit code 0 or the actual status | Try the same number in two stores known to have different answers. |

!!! analogy "Everyday analogy"
    A building’s entry code is written at the concierge’s desk, in a message for couriers, and in the guest instructions. When the code changes, someone updates only two copies. A resident gets in, but a guest following the third copy is left outside. Each note is like a separate implementation of the lookup rule. After updating the support screen, check what the warehouse actually uses, just as you would check the instructions a guest receives.

## What to review on every change and what to revisit periodically {#agent-entropy-routine}

**For each change**, trace one operation, from the number entered by the warehouse worker to the status on screen. When the author adds `strip()` and a case comparison, ask where the project already compares numbers. Search for the function name to find direct callers. Search for order fields, the error message, and the sample input to find copies with different names.

**Periodically widen the review.** After three order-related changes, for example, look at which files changed together, where the same bug needed two fixes, and which one-off support script now runs every shift. Compare metrics across equivalent revisions and the same set of modules. Exclude generated and vendor code when counting your implementations. Similar lines identify candidates. Callers and observed behavior tell you whether the fragments serve the same purpose. [Reviewing temporary scripts](#agent-script-workshop) · [Investigating apparently dead code](#agent-dead-code)

If another agent reviews the change, ask it to save a Markdown report such as `md_reviews/20261211T120000Z-order-lookup-entropy.md`. A finding after the repeat check might read: “Before the fix, support and the warehouse each had a comparison rule. For `passage / " a-17 "`, only support showed the status. After the fix, both screens use one rule and return ‘Shipped.’ The receipt still prints the original number.” A reviewer a month from now has an input and expected results with which to check that conclusion.

## Simplifying code while preserving behavior {#agent-entropy-refactor}

Ask **which operations are supposed to change together**. Support and the warehouse can use `number_key(text)` to produce the same comparison key. The receipt still needs the original number: printing the key would give `a-17` instead of `A-17`. Keep the test independent too. Write down the expected status literally. If the test computes the expectation using the same function as the implementation, both sides can share the same bug. [Sandi Metz on premature abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction)

Save `warehouse.py` next to `orders.py`. The warehouse looks up a record to print a label, so it needs the original number and the status. Support needs only the status.

```python
from orders import ORDERS


def warehouse_label(store, number):
    for order_store, raw_number, status in ORDERS:
        if order_store == store and raw_number.strip() == number.strip():
            return f"{raw_number}: {status}"
    return None
```

Run `python3 -c "from warehouse import warehouse_label; print(repr(warehouse_label('passage', ' a-17 ')))"`. The warehouse returns `None`, while support finds the order under the same conditions. The warehouse introduced a second comparison rule with a subtle difference.

Ask the agent to use the existing `number_key` for comparisons and keep the original spelling for printing. Save the change below as `warehouse.patch` and apply it in the exercise directory with `patch -p0 < warehouse.patch`. You can also make the two replacements and add the key calculation by hand.

```diff
--- warehouse.py
+++ warehouse.py
@@ -1,8 +1,9 @@
-from orders import ORDERS
+from orders import ORDERS, number_key
 
 
 def warehouse_label(store, number):
+    key = number_key(number)
     for order_store, raw_number, status in ORDERS:
-        if order_store == store and raw_number.strip() == number.strip():
+        if order_store == store and number_key(raw_number) == key:
             return f"{raw_number}: {status}"
     return None
```

Repeat the call. It should now return `'A-17: Shipped'`. For `warehouse_label('depot', 'b-04')`, use `repr` to verify the exact value `' B-04 : Being packed'`, including the original spaces. For `warehouse_label('passage', 'b-04')`, expect `None`. Lowercase input, a store boundary, and preservation of the printed number expose three different mistakes.

1. In your Markdown session log in `md_protocols/`, record each caller’s original behavior on the same data. Try an ordinary number, one with surrounding spaces, and an order from another store. Record separately what appears on the receipt.
2. If existing behavior is wrong, capture the defect and fix it. Then move the agreed rule to a shared location in a separate step and rerun the checks. This distinguishes a deliberate behavior change from an accidental consequence of moving code. [Definition of refactoring](https://martinfowler.com/bliki/DefinitionOfRefactoring.html)
3. Repeat each caller’s original scenario. Record the example, results, and decision in your [Markdown session log](#agent-work-journal) in `md_protocols/`. If sharing the code requires many client-specific exceptions, reconsider whether the clients truly have the same responsibility.

!!! analogy "Everyday analogy"
    A librarian searches for authors’ names regardless of case, but copies each name exactly from the cover for a display label. Lowercasing both the index and the label would simplify the process at a cost. Orders also have two representations: `a-17` and `A-17` must match during lookup, and the receipt must preserve the original `A-17`.

## Checking for dead code before deleting it {#agent-dead-code}

*Dead code* often means an unreachable branch, or a side-effect-free computation whose result nobody uses. Finding no direct call in a text search is a starting point for investigation. For example, the [test file](#agent-script-parity) contains no line that calls `test_same_number_in_passage()`. Nevertheless, `unittest` discovers methods with the `test` prefix on its own. [How unittest loads test methods](https://docs.python.org/3/library/unittest.html#unittest.TestLoader.testMethodPrefix)

Try this in a separate copy of the two files. Run `python3 -m unittest -v test_orders`. All five tests in the [suite after acceptance](#agent-regression-suite) should pass. Rename just `test_spaces_in_passage_input` to `example_spaces_in_passage_input` and repeat the command. The four remaining tests pass. Look for `test_same_number_in_passage` in the output: A-17 without spaces is still covered, while padded input at Passage now goes unchecked. Restore the `test_` prefix and confirm that all five tests run.

For application code, check handler registrations, plugins, public imports, scheduled jobs, and older formats you still support. Look for an input that distinguishes behavior before and after deletion. If an external client may exist, record who knows its contract. Once you establish what the code does and why it is redundant, remove it in a small change and rerun the checks through the usual entry points.

!!! analogy "Everyday analogy"
    Nobody at home uses a particular key every day, but once a year a technician uses it to open the electrical panel. A search for a direct test call can similarly overlook a real user. In this example, the `unittest` library finds the method when the suite runs.

[How to review a change independently](#agent-cross-review)
