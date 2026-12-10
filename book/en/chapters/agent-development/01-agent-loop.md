# Part 4. Agentic software development {#agent-development}

A store operator at South looks up order A-17. The screen says “Ready for pickup,” yet the customer has received a shipping notification. Support checks the records. South’s order A-17 has indeed shipped. North has **a different order with the same number**, and that one is ready for pickup. Could the lookup be returning the other store’s status? How would you find out?

## How an agent works in a repository {#agent-loop}

For your first fix, you need Python 3 and an empty directory. Use fictional orders. Give the agent access to the exercise directory and a local Python interpreter, with no network, production credentials, or permission to change real orders. The Python listings were tested with version 3.12.

A person supplies the goal and a way to tell when it is achieved. The model suggests a step, such as locating the lookup function. The program running the agent executes a permitted command and returns the output to the model. The model can then inspect a call site, run an example, or ask a question. One turn of this loop is “act → observe → choose the next step.” [How a model calls a tool](#43-tool-use-function-calling)

## Try the first check yourself {#agent-first-observation}

### The orders and a working orders.py {#agent-order-example}

<span id="agent-index-example"></span>

Start with a **working version** so you know what the right result looks like. You will change one line in a copy to reproduce the operator’s complaint. `north` and `south` identify two stores the operator can access. Notice the third order: the register stored its number with spaces on both sides.

| Store | Number as stored | Status |
| --- | --- | --- |
| `north` (North) | `A-17` | Ready for pickup |
| `south` (South) | `A-17` | Shipped |
| `north` (North) | `" B-04 "` | Being packed |

Save the working example as `orders.py`. The command passes a store and an order number to `find_status`. The function scans the rows and returns the status of the first matching record. If nothing matches, the command prints “Order not found” and exits with code 1.

```python
import argparse

ORDERS = [
    ("north", "A-17", "Ready for pickup"),
    ("south", "A-17", "Shipped"),
    ("north", " B-04 ", "Being packed"),
]


def number_key(text):
    return text.strip().casefold()


def find_status(orders, store, number):
    key = number_key(number)
    for order_store, order_number, status in orders:
        if order_store == store and number_key(order_number) == key:
            return status
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--store", required=True)
    parser.add_argument("--number", required=True)
    args = parser.parse_args()
    status = find_status(ORDERS, args.store, args.number)
    if status is None:
        print("Order not found")
        return 1
    print(status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

### Find the bug and verify the fix {#agent-first-run}

In your working copy of `orders.py`, remove just `order_store == store and` from the lookup condition. Give the agent the operator’s request:

> Order A-17 at South has shipped, but the lookup says “Ready for pickup.” Reproduce the problem, fix the lookup, and show the commands and actual results for both stores. Preserve the original order records.

Run these commands before and after the change. You can also run them independently of the agent.

```bash
python3 orders.py --store north --number A-17
python3 orders.py --store south --number A-17
```

Before the fix, the number matches the first row for both queries. Both commands print “Ready for pickup” and exit with code 0. The fix must match the store and number in the same record. Compare the change with the working version above. North should still show “Ready for pickup,” and South should now show “Shipped.” Repeat both commands and check the agent’s results against the table. In Bash, `echo $?` displays the last command’s exit code.

!!! analogy "Everyday analogy"
    Imagine the operator keeps two paper order books, one labeled North and the other South. Both contain A-17. The entry in North says “Ready for pickup,” and the one in South says “Shipped.” An operator who always opens North’s book will answer correctly when asked about North. Ask about the same number at South and the mistake becomes visible. That is why the second command keeps A-17 and changes only the store.

Here, support already knows what the operator should see. Where do you start if an order is missing from the selected store and nobody has decided what the screen should say? [Choosing an approach](#agent-methods)
