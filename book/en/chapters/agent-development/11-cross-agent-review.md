# Independent review based on what can go wrong {#agent-cross-review}

A colleague has simplified the order lookup. Before accepting the change, ask three questions. Which input exposes the bug? Does the neighboring case that used to work still work? Which test can tell the cases apart?

## What to give a reviewer {#agent-review-input}

One independent reviewer is enough for a small fix. Give them the original revision, the proposed revision, the diff, and the agreement with the operator. Ask for the command, expected status, actual response, and exit code. Choose review angles appropriate to each increment. An interface change calls for tracing a request from form to service. Adding an external tool calls for checking permissions and what goes into the log.

## Combining findings and deciding whether to merge {#agent-review-decision}

You can give an agent the revision under review and this assignment:

```text
Check the interface boundaries. Trace one request from store selection to the operator’s message.
For each finding, identify the location, affected user, input, expected result, and observed result.
If you ran an example, give the command. If the finding comes from reading code, name the function and condition.
List unresolved requirements and scenarios you did not check. Give the results to the person responsible for the change.
```

A finding might read: “In `orders.py`, `find_status` returns ‘Ready for pickup’ for `south / A-17`. We expected ‘Shipped.’ A South operator would give the customer another store’s status. Reproduce with `python3 orders.py --store south --number A-17`. The caller passes `store`, but the selection condition ignores it.” In a real report, also identify the revision you examined.

The owner groups findings by cause and consequence. Two reports of a missing store condition describe one defect. A whitespace discrepancy has a different input and fix. If reviewers disagree about whether orders can be indexed by number alone, ask them to retrieve both A-17 statuses in turn. The requirement owner decides disputes about intended behavior.

| Review outcome | Action before merge |
| --- | --- |
| A criterion is demonstrably violated | The author fixes the cause. The reviewer repeats the original input and then checks the other store. |
| A promised scenario is missing | The author and requirement owner decide whether it belongs in this release. If so, add the implementation and check. If it is deferred, record the decision. |
| A simplification is proposed or an older defect discovered | Establish its effect on the current change. If deferred, identify an owner and when to revisit it. |
| Two machines give different results | Compare revisions, data, commands, and environments. Record a reproduction on a shared snapshot or the remaining question. |

After the fix, identify the new revision. The reviewer repeats their example. The owner checks the affected areas and runs the operator’s end-to-end scenario on the final version. Support needs a short result: “For A-17, the verified version shows ‘Shipped’ at South. North’s order still shows ‘Ready for pickup.’” Keep the commands and revision details in the [task log](#agent-work-journal).

The main path ends here. [Book conclusions](#book-conclusion) · [When to use a repeatable skill](#agent-skills)

## A single implementer, an independent reviewer, or parallel work {#agent-work-patterns}

| Arrangement | When to use it | What to provide |
| --- | --- | --- |
| One agent works sequentially | The cause is unknown and each step depends on the last observation | The operator’s report, fictional orders, and expected status. |
| An implementer and a separate reviewer | Self-review might repeat the author’s blind spot | The specification, changes, and service startup instructions. The reviewer looks for an input that violates the rule. |
| Two implementers work in parallel | The contract is agreed and changes touch separate files | Assign the lookup and command in `orders.py` to one person and the checks in `test_orders.py` to the other. Give both the expected-results table. |

If a lookup returns `None` for a miss while its caller expects an exception, their integration might display a literal `None` in place of “Order not found.” Each part could pass isolated tests written around incompatible expectations. Agree on one miss example before splitting the work. Separate Git worktrees let people edit files and run checks independently. After merging, repeat the shared scenario. [Agent workflow patterns](https://www.anthropic.com/research/building-effective-agents) · [Git worktrees](https://git-scm.com/docs/git-worktree)

!!! analogy "Everyday analogy"
    During a move, one person packs dishes and another packs books. Parallel work helps if they label the destination rooms consistently. Otherwise, some of the time saved is lost at unloading. The labeling convention serves the same purpose as the contract between a function and its caller.

## When a change crosses several boundaries {#agent-review-example}

Give several agents the same revision if the change warrants it. Choose viewpoints according to risk. One reviewer can cover several.

| Viewpoint | What to ask | Evidence to request |
| --- | --- | --- |
| Architecture and anti-patterns | Trace the order number from input to response. Has a global “current store” made one request depend on another? | The decision point, dependency direction, and a possible failure scenario. |
| Implementation coverage | Match each promise to the operator with behavior the operator can reach. What happens after a miss at South? | The rule, the path checked, and any remaining gap. |
| Bugs and regressions | Try the same number at two stores and a number stored with surrounding spaces. | A minimal input, expected output, and actual output. |
| Code and module simplicity | How many places must change for one comparison rule? Which callers justify new classes or modes? | Concrete callers and a simpler implementation with equivalent behavior. |
| Interface boundaries | Who supplies the store, who finds the order, and who turns `None` into a message? | Boundary inputs and outputs, plus a check using the actual caller. |
| Test quality | Which input distinguishes the broken version from the fixed one? If a test changed, what agreed requirement justifies its new expectation? | The control query on both versions and the changes to the tests. [Independent acceptance example](#agent-independent-verification) |
| Permissions and data | If an external tool is involved, who checks the operator’s store access? What changed in executed scripts and dependencies? | One permitted and one denied case using test data, the verified tool revision, and a log without unnecessary fields. |

Save the [working service](#agent-order-example) and [four tests](#agent-script-parity) in a separate directory and confirm that `python3 -m unittest -v test_orders` passes. Suppose a colleague “shortened the lookup.” In this copy only, replace the definition of `find_status` with the following code. Keep the rest of the files as they are.

```python
def find_status(orders, store, number):
    key = number.strip().casefold()
    for order_store, order_number, status in orders:
        if order_number.casefold() == key:
            return status
    return None
```

First write down your own observation from each viewpoint, then compare it with the analysis.

| Reviewer | Observation | Implication |
| --- | --- | --- |
| Behavior | `python3 orders.py --store south --number A-17` prints “Ready for pickup.” Expected “Shipped.” | The operator’s request reproduces the defect. The status exists, but it belongs to another store. |
| Interface | The command passes `store`. The function also receives `order_store`, then returns the first row with a matching number. | This explains the first finding. The fix does not require changing the command’s interface. |
| Simplicity | The query passes through `strip().casefold()`, but the stored number goes through only `casefold()`. For `north / b-04`, the program says “Order not found.” | This is a separate discrepancy. The existing `number_key` rule suits both sides of the comparison. |

**Why did one test pass by accident?** Only North has `" B-04 "`. In the broken function, spaces in the stored value mask another bug: the missing store comparison. Watch the two results as you restore the rules one at a time.

| Lookup version | `north / b-04` | `south / B-04` |
| --- | --- | --- |
| Code above | Order not found — wrong | Order not found — expected, but only because of the spaces |
| Only number comparison fixed | Being packed — correct | Being packed — belongs to the other store |
| Store comparison restored as well | Being packed — correct | Order not found — correct |

!!! analogy "Everyday analogy"
    A shopper notices that a loaf of bread appears twice on a receipt. The cashier finds two scans of the same loaf in the transaction log. One saw the consequence, the other found its cause. If the milk price on the receipt is also wrong, voiding the extra loaf won’t fix it. The missing store filter and the incorrect handling of spaces likewise need different checks.
